from __future__ import annotations

from datetime import datetime

from PyQt6.QtWidgets import QApplication

from traduzai.core.ocr import persist_ocr_result
from traduzai.core.types import OCRResult
from traduzai.ui.ocr_diagnostic import OCRDiagnosticWindow


def test_diagnostic_window_shows_translation_when_provided(tmp_path) -> None:
    app = QApplication.instance() or QApplication([])
    window = OCRDiagnosticWindow()

    result = OCRResult(
        text="Quest Accepted",
        timestamp=datetime.now(),
        image_path=str(tmp_path / "capture.png"),
        confidence=0.95,
    )

    window.update_result(result, translated_text="Missão Aceita")

    assert window.text_display.toPlainText() == "Quest Accepted"
    assert window.translation_display.toPlainText() == "Missão Aceita"

    history_path = tmp_path / "history.json"
    persist_ocr_result(result, history_path=history_path, translated_text="Missão Aceita")

    payload = history_path.read_text(encoding="utf-8")
    assert "Missão Aceita" in payload


def test_diagnostic_window_uses_translation_stored_on_result(tmp_path) -> None:
    app = QApplication.instance() or QApplication([])
    window = OCRDiagnosticWindow()

    result = OCRResult(
        text="Hello World",
        timestamp=datetime.now(),
        image_path=str(tmp_path / "capture.png"),
        confidence=0.91,
        translated_text="Olá Mundo",
    )

    window.update_result(result)

    assert window.text_display.toPlainText() == "Hello World"
    assert window.translation_display.toPlainText() == "Olá Mundo"

    history_path = tmp_path / "history.json"
    persist_ocr_result(result, history_path=history_path)

    payload = history_path.read_text(encoding="utf-8")
    assert "Olá Mundo" in payload
