from __future__ import annotations

from PyQt6.QtWidgets import QApplication

from traduzai.ui.main_window import TraduzAIMainWindow


class DummyTray:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def _on_test_region_selector(self) -> None:
        self.calls.append("select_region")

    def _on_open_ocr_diagnostic(self) -> None:
        self.calls.append("ocr_diagnostic")

    def _on_open_ocr_history(self) -> None:
        self.calls.append("history")


def test_main_window_navigation_calls_existing_tray_actions() -> None:
    app = QApplication.instance() or QApplication([])

    tray = DummyTray()
    window = TraduzAIMainWindow()
    window.bind_tray(tray)

    window.home.navigation_panel.buttons["SELECT REGION"].click()
    window.home.navigation_panel.buttons["OCR DIAGNOSTIC"].click()
    window.home.navigation_panel.buttons["HISTORY"].click()

    assert tray.calls == ["select_region", "ocr_diagnostic", "history"]
    assert "HISTORY" in window.home.status_panel.indicators["TRANSLATION"].text()
    assert app is not None
