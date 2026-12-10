from __future__ import annotations
import threading
import time
from datetime import datetime
import pytest
from PyQt6.QtCore import QCoreApplication, QTimer
from PyQt6.QtTest import QTest
from traduzai.core.types import OCRResult
from traduzai.core import ocr as ocr_module
from traduzai.core import translator as translator_module
from traduzai.ui import ocr_worker

@pytest.fixture
def app():
    return QCoreApplication.instance() or QCoreApplication([])

def wait_until(app, predicate, timeout_ms=3000):
    deadline = time.monotonic() + timeout_ms / 1000
    while not predicate() and time.monotonic() < deadline:
        QTest.qWait(5)
    assert predicate(), "timed out waiting for Qt worker signal"

class FakeOcr:
    instances = 0
    init_threads = []
    process_threads = []
    delay = 0
    result = None
    def __init__(self, use_gpu=False):
        type(self).instances += 1
        type(self).init_threads.append(threading.get_ident())
        self.available = True
    def extract_text(self, image_path):
        type(self).process_threads.append(threading.get_ident())
        time.sleep(type(self).delay)
        return type(self).result

class FakeTranslator:
    instances = 0
    threads = []
    def __init__(self):
        type(self).instances += 1
        type(self).threads.append(threading.get_ident())
    def _load_transformers_dependencies(self):
        type(self).threads.append(threading.get_ident())

    def _load_optional_model(self):
        type(self).threads.append(threading.get_ident())

    def translate(self, text):
        type(self).threads.append(threading.get_ident())
        return "traduzido: " + text

def prepare(monkeypatch):
    FakeOcr.instances = 0
    FakeOcr.init_threads = []
    FakeOcr.process_threads = []
    FakeOcr.delay = 0
    FakeTranslator.instances = 0
    FakeTranslator.threads = []
    FakeOcr.result = OCRResult("hello", datetime.now(), "capture.png", 0.9)
    monkeypatch.setattr(ocr_module, "OcrEngine", FakeOcr)
    monkeypatch.setattr(translator_module, "TranslatorEngine", FakeTranslator)

def test_pipeline_runs_engines_off_main_thread_and_returns_original_on_main_thread(app, monkeypatch):
    prepare(monkeypatch)
    pipeline = ocr_worker.OcrPipeline()
    received = []
    pipeline.completed.connect(lambda result, text: received.append((result, text, threading.get_ident())))
    try:
        wait_until(app, lambda: pipeline._ready)
        assert pipeline.submit("capture.png")
        wait_until(app, lambda: bool(received))
        result, translated, receiver_thread = received[0]
        assert result is FakeOcr.result
        assert translated == "traduzido: hello"
        assert receiver_thread == threading.get_ident()
        assert FakeOcr.init_threads[0] != threading.get_ident()
        assert FakeOcr.process_threads[0] != threading.get_ident()
        assert all(thread_id != threading.get_ident() for thread_id in FakeTranslator.threads)
        assert FakeOcr.instances == FakeTranslator.instances == 1
    finally:
        pipeline.shutdown()
    assert not pipeline._thread.isRunning()

def test_pipeline_rejects_overlap_and_event_loop_remains_responsive(app, monkeypatch):
    prepare(monkeypatch)
    FakeOcr.delay = 0.2
    pipeline = ocr_worker.OcrPipeline()
    rejected = []
    completed = []
    timer_fired = []
    pipeline.busy_rejected.connect(lambda: rejected.append(True))
    pipeline.completed.connect(lambda *_: completed.append(True))
    try:
        wait_until(app, lambda: pipeline._ready)
        assert pipeline.submit("first.png")
        assert not pipeline.submit("second.png")
        QTimer.singleShot(20, lambda: timer_fired.append(True))
        wait_until(app, lambda: bool(completed))
        assert timer_fired
        assert rejected
        assert len(FakeOcr.process_threads) == 1
        assert not pipeline.busy
    finally:
        pipeline.shutdown()

def test_pipeline_reports_worker_errors_and_releases_busy(app, monkeypatch):
    prepare(monkeypatch)
    class BrokenOcr(FakeOcr):
        def extract_text(self, image_path):
            raise RuntimeError("simulated OCR failure")
    monkeypatch.setattr(ocr_module, "OcrEngine", BrokenOcr)
    pipeline = ocr_worker.OcrPipeline()
    errors = []
    pipeline.failed.connect(errors.append)
    try:
        wait_until(app, lambda: pipeline._ready)
        assert pipeline.submit("capture.png")
        wait_until(app, lambda: bool(errors))
        assert "simulated OCR failure" in errors[0]
        assert not pipeline.busy
    finally:
        pipeline.shutdown()


def test_shutdown_waits_for_active_job_and_keeps_original_result(app, monkeypatch, tmp_path):
    prepare(monkeypatch)
    FakeOcr.delay = 0.12
    pipeline = ocr_worker.OcrPipeline()
    received = []
    pipeline.completed.connect(lambda result, text: received.append((result, text)))
    try:
        wait_until(app, lambda: pipeline._ready)
        assert pipeline.submit("capture.png")
        pipeline.shutdown()
        assert not pipeline._thread.isRunning()
        assert received and received[0][0] is FakeOcr.result
        assert received[0][1] == "traduzido: hello"
        from traduzai.core.ocr import persist_ocr_result
        history_path = tmp_path / "history.json"
        entries = persist_ocr_result(received[0][0], history_path, translated_text=received[0][1])
        assert entries[0]["text"] == "hello"
        assert entries[0]["translated_text"] == "traduzido: hello"
    finally:
        pipeline.shutdown()
