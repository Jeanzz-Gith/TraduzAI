"""Background OCR and translation pipeline owned by a dedicated QThread."""
from __future__ import annotations
import logging
from PyQt6.QtCore import QCoreApplication, QObject, QThread, Qt, pyqtSignal, pyqtSlot

logger = logging.getLogger(__name__)

class OcrTranslateWorker(QObject):
    initialized = pyqtSignal(bool, str)
    completed = pyqtSignal(object, str)
    unavailable = pyqtSignal()
    failed = pyqtSignal(str)

    def __init__(self) -> None:
        super().__init__()
        self.ocr_engine = None
        self.translator_engine = None

    @pyqtSlot()
    def initialize(self) -> None:
        try:
            # Defer native/model package imports to this worker thread so they
            # cannot delay creation or painting of the first window.
            from traduzai.core.ocr import OcrEngine
            from traduzai.core.translator import TranslatorEngine

            self.ocr_engine = OcrEngine(use_gpu=False)
            self.translator_engine = TranslatorEngine()
            self.translator_engine._load_transformers_dependencies()
            # Follow the product rule: prepare the model once at startup, but
            # keep the work off the UI thread. The window is already visible.
            self.translator_engine._load_optional_model()
            self.initialized.emit(True, "")
        except Exception as exc:
            logger.exception("Failed to initialize OCR/translator worker")
            self.initialized.emit(False, str(exc))

    @pyqtSlot(str)
    def process(self, image_path: str) -> None:
        try:
            if self.ocr_engine is None or not self.ocr_engine.available:
                self.unavailable.emit()
                return
            result = self.ocr_engine.extract_text(image_path)
            if result is None:
                self.unavailable.emit()
                return
            translated = ""
            if self.translator_engine is not None and result.text:
                translated = self.translator_engine.translate(result.text)
            self.completed.emit(result, translated)
        except Exception as exc:
            logger.exception("OCR/translation pipeline failed")
            self.failed.emit(str(exc))

class OcrPipeline(QObject):
    """Main-thread facade that serializes requests and owns worker shutdown."""
    completed = pyqtSignal(object, str)
    failed = pyqtSignal(str)
    ocr_unavailable = pyqtSignal()
    busy_rejected = pyqtSignal()
    ready = pyqtSignal()
    initialization_failed = pyqtSignal(str)
    _process_requested = pyqtSignal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._busy = False
        self._closing = False
        self._ready = False
        self._init_error: str | None = None
        self._pending_path: str | None = None
        self._thread = QThread(self)
        self._worker = OcrTranslateWorker()
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.initialize, Qt.ConnectionType.QueuedConnection)
        self._process_requested.connect(self._worker.process, Qt.ConnectionType.QueuedConnection)
        self._worker.initialized.connect(self._on_initialized, Qt.ConnectionType.QueuedConnection)
        self._worker.completed.connect(self._on_completed, Qt.ConnectionType.QueuedConnection)
        self._worker.failed.connect(self._on_failed, Qt.ConnectionType.QueuedConnection)
        self._worker.unavailable.connect(self._on_unavailable, Qt.ConnectionType.QueuedConnection)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.start()

    @property
    def busy(self) -> bool:
        return self._busy

    @property
    def is_ready(self) -> bool:
        return self._ready

    @property
    def initialization_error(self) -> str | None:
        return self._init_error

    def submit(self, image_path: str) -> bool:
        if self._closing or self._busy:
            self.busy_rejected.emit()
            return False
        if self._init_error is not None:
            self.failed.emit(self._init_error)
            return False
        self._busy = True
        if not self._ready:
            self._pending_path = image_path
        else:
            self._process_requested.emit(image_path)
        return True

    @pyqtSlot(bool, str)
    def _on_initialized(self, success: bool, error: str) -> None:
        if not success:
            self._init_error = error or "Falha ao inicializar os motores"
            if self._busy:
                self._pending_path = None
                self._busy = False
            self.failed.emit(self._init_error)
            self.initialization_failed.emit(self._init_error)
            return
        self._ready = True
        self.ready.emit()
        if self._pending_path is not None and not self._closing:
            path, self._pending_path = self._pending_path, None
            self._process_requested.emit(path)

    @pyqtSlot(object, str)
    def _on_completed(self, result: object, translated_text: str) -> None:
        self._busy = False
        self.completed.emit(result, translated_text)

    @pyqtSlot(str)
    def _on_failed(self, error: str) -> None:
        self._busy = False
        self.failed.emit(error)

    @pyqtSlot()
    def _on_unavailable(self) -> None:
        self._busy = False
        self.ocr_unavailable.emit()

    def shutdown(self) -> None:
        if self._closing:
            return
        self._closing = True
        self._pending_path = None
        if not self._ready:
            # Initialization may still be queued; a pending request has not
            # started yet and is intentionally abandoned during application exit.
            self._busy = False
        if self._thread.isRunning():
            # Keep the event loop alive until a started job sends its completion.
            # Calling quit first could discard a queued process request.
            while self._busy:
                QCoreApplication.processEvents()
                self._thread.wait(10)
            self._thread.quit()
            while not self._thread.wait(10):
                QCoreApplication.processEvents()
            QCoreApplication.processEvents()
            QCoreApplication.processEvents()
