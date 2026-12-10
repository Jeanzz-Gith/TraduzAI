from __future__ import annotations
import logging
import subprocess
from pathlib import Path
from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon
from traduzai.config import ASSETS_DIR, BASE_DIR, DATA_DIR, LOG_FILE
from traduzai.ui.ocr_worker import OcrPipeline
from traduzai.ui.selector import RegionSelector

logger = logging.getLogger(__name__)

class _MainThreadInvoker(QObject):
    request = pyqtSignal()

class SystemTrayApp:
    """Gerencia a bandeja, a seleção e o pipeline OCR assíncrono."""
    def __init__(self, app: QApplication, parent_window) -> None:
        self.app = app
        self.parent_window = parent_window
        from traduzai.core.capture import ScreenCapture

        self.screen_capture = ScreenCapture()
        self.pipeline = OcrPipeline()
        self.pipeline.completed.connect(self._on_pipeline_completed, Qt.ConnectionType.QueuedConnection)
        self.pipeline.failed.connect(self._on_pipeline_failed, Qt.ConnectionType.QueuedConnection)
        self.pipeline.ocr_unavailable.connect(self._on_ocr_unavailable, Qt.ConnectionType.QueuedConnection)
        self.pipeline.busy_rejected.connect(self._on_busy_rejected, Qt.ConnectionType.QueuedConnection)
        self._last_ocr_result = None
        self._active_selector = None
        self._main_thread_invoker = _MainThreadInvoker()
        self._main_thread_invoker.request.connect(self._on_test_region_selector, Qt.ConnectionType.QueuedConnection)
        self.diagnostic_window = None
        self.history_window = None
        self.tray = QSystemTrayIcon()
        self._create_menu()
        self.tray.setIcon(self._load_tray_icon())
        self.tray.show()
        logger.info("[INIT] Bandeja iniciada com sucesso")

    def _load_tray_icon(self) -> QIcon:
        icon_path = ASSETS_DIR / "icons" / "tray_icon.png"
        if icon_path.exists():
            return QIcon(str(icon_path))
        logger.warning("[INIT] Ícone da bandeja não encontrado em %s - usando ícone genérico", icon_path)
        return self.app.style().standardIcon(self.app.style().StandardPixmap.SP_FileIcon)

    def _create_menu(self) -> None:
        menu = QMenu()
        menu.addAction("Abrir TraduzAI", self._on_open)
        menu.addSeparator()
        menu.addAction("Selecionar Região (Teste)", self._on_test_region_selector)
        menu.addSeparator()
        menu.addAction("Último Texto OCR", self._on_open_ocr_diagnostic)
        menu.addAction("Histórico OCR", self._on_open_ocr_history)
        menu.addSeparator()
        menu.addAction("Abrir Logs", self._on_open_logs)
        menu.addAction("Abrir Pasta Screenshots", self._on_open_screenshots)
        menu.addAction("Abrir Pasta do Projeto", self._on_open_project)
        menu.addSeparator()
        menu.addAction("Sair", self.app.quit)
        self.tray.setContextMenu(menu)

    def _on_open(self) -> None:
        if self.parent_window.isVisible():
            self.parent_window.hide()
        else:
            self.parent_window.show()
            self.parent_window.raise_()
            self.parent_window.activateWindow()

    def request_region_selector(self) -> None:
        """Queue a global-hotkey request onto the Qt main thread."""
        self._main_thread_invoker.request.emit()

    def _on_test_region_selector(self) -> None:
        logger.info("Opening region selector")
        if self._active_selector is not None:
            return
        selector = RegionSelector(self.parent_window)
        self._active_selector = selector
        selector.region_selected.connect(self._on_region_selected)
        selector.selection_cancelled.connect(self._on_selection_cancelled)
        selector.show_overlay()

    def _on_region_selected(self, region: tuple) -> None:
        x, y, width, height = region
        logger.info("Region selected: (%s, %s, %sx%s)", x, y, width, height)
        selector, self._active_selector = self._active_selector, None
        try:
            if self.pipeline.busy:
                self._on_busy_rejected()
                return
            filepath = self.screen_capture.grab(region)
            logger.info("Screenshot saved: %s", filepath)
            self.pipeline.submit(filepath)
        except Exception as exc:
            logger.exception("Failed to capture/process region")
            self.tray.showMessage("TraduzAI", "Erro ao processar imagem", QSystemTrayIcon.MessageIcon.Critical, 5000)
        finally:
            if selector is not None:
                selector.deleteLater()

    def _on_pipeline_completed(self, ocr_result, translated_text: str) -> None:
        self._last_ocr_result = ocr_result
        ocr_result.translated_text = translated_text
        try:
            from traduzai.core.ocr import persist_ocr_result

            persist_ocr_result(ocr_result, translated_text=translated_text)
        except Exception as exc:
            logger.exception("Falha ao persistir resultado OCR")
            self.tray.showMessage("TraduzAI", "Falha ao salvar o histórico OCR", QSystemTrayIcon.MessageIcon.Warning, 5000)
        logger.info("[PIPELINE] Persistido no histórico: %s", bool(translated_text))
        logger.info("OCR Result:\n%s", ocr_result.text)
        print(f"\n[OCR]\n{ocr_result.text}\n")
        if translated_text:
            logger.info("[TRANSLATOR]\n%s", translated_text)
            print(f"\n[TRANSLATOR]\n{translated_text}\n")
        if self.diagnostic_window is not None:
            self.diagnostic_window.update_result(ocr_result, translated_text=translated_text)
            self.diagnostic_window.update_translation(translated_text)
        if self.history_window and self.history_window.isVisible():
            self.history_window.refresh_history()
        self.tray.showMessage("TraduzAI", f"OCR + tradução concluído\n{len(ocr_result.text)} caracteres", QSystemTrayIcon.MessageIcon.Information, 5000)

    def _on_pipeline_failed(self, error: str) -> None:
        logger.error("Falha ao inicializar/processar OCR: %s", error)
        self.tray.showMessage("TraduzAI", "Erro ao processar imagem", QSystemTrayIcon.MessageIcon.Critical, 5000)

    def _on_ocr_unavailable(self) -> None:
        logger.warning("OCR engine not available")
        self.tray.showMessage("TraduzAI", "Screenshot salvo\n(OCR indisponível)", QSystemTrayIcon.MessageIcon.Warning, 5000)

    def _on_busy_rejected(self) -> None:
        self.tray.showMessage("TraduzAI", "Ainda traduzindo a captura anterior...", QSystemTrayIcon.MessageIcon.Information, 2500)

    def _on_selection_cancelled(self) -> None:
        logger.info("Region selection cancelled")
        selector, self._active_selector = self._active_selector, None
        if selector is not None:
            selector.deleteLater()

    def _on_open_ocr_diagnostic(self) -> None:
        from traduzai.ui.ocr_diagnostic import OCRDiagnosticWindow

        if self.diagnostic_window is None:
            self.diagnostic_window = OCRDiagnosticWindow(self.parent_window)
        if self._last_ocr_result:
            self.diagnostic_window.update_result(self._last_ocr_result)
        self.diagnostic_window.show()
        self.diagnostic_window.raise_()
        self.diagnostic_window.activateWindow()

    def _on_open_ocr_history(self) -> None:
        from traduzai.ui.ocr_diagnostic import OCRHistoryWindow

        if self.history_window is None:
            self.history_window = OCRHistoryWindow(self.parent_window)
        self.history_window.refresh_history()
        self.history_window.show()
        self.history_window.raise_()
        self.history_window.activateWindow()

    def _on_open_logs(self) -> None:
        self._open_path(LOG_FILE.parent)

    def _on_open_screenshots(self) -> None:
        screenshots_dir = DATA_DIR / "screenshots"
        screenshots_dir.mkdir(parents=True, exist_ok=True)
        self._open_path(screenshots_dir)

    def _on_open_project(self) -> None:
        self._open_path(BASE_DIR)

    def shutdown(self) -> None:
        self.pipeline.shutdown()

    @staticmethod
    def _open_path(path: Path) -> None:
        try:
            path_str = str(path.resolve())
            subprocess.Popen(f'explorer /select,"{path_str}"')
            logger.info("Opened path: %s", path_str)
        except Exception as exc:
            logger.error("Failed to open path %s: %s", path, exc)
