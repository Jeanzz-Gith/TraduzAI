from __future__ import annotations

import logging
import subprocess
from pathlib import Path

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from traduzai.config import ASSETS_DIR, BASE_DIR, DATA_DIR, LOG_FILE
from traduzai.core.capture import ScreenCapture
from traduzai.core.ocr import OcrEngine, persist_ocr_result
from traduzai.core.translator import TranslatorEngine
from traduzai.ui.ocr_diagnostic import OCRDiagnosticWindow, OCRHistoryWindow
from traduzai.ui.selector import RegionSelector

logger = logging.getLogger(__name__)


class SystemTrayApp:
    """Gerencia o ícone na bandeja do sistema e seu menu de contexto."""

    def __init__(self, app: QApplication, parent_window) -> None:
        """
        Inicializa a bandeja do sistema.

        Args:
            app: Instância QApplication.
            parent_window: Janela pai para mostrar/ocultar.
        """
        self.app = app
        self.parent_window = parent_window
        self.screen_capture = ScreenCapture()

        logger.info("[INIT] Initializing OCR engine...")
        try:
            self.ocr_engine = OcrEngine(use_gpu=False)
            if self.ocr_engine.available:
                logger.info("[INIT] OCR engine carregada com sucesso")
            else:
                logger.warning("[INIT] OCR engine não está disponível - continuando sem OCR")
        except Exception as e:
            logger.error(f"[INIT] Falha ao inicializar OCR: {e}")
            self.ocr_engine = None

        try:
            self.translator_engine = TranslatorEngine()
            logger.info("[INIT] Translator engine inicializado")
        except Exception as e:
            logger.error(f"[INIT] Falha ao inicializar translator: {e}")
            self.translator_engine = None

        self.diagnostic_window = None
        self.history_window = None

        self.tray = QSystemTrayIcon()
        self._create_menu()
        self.tray.setIcon(self._load_tray_icon())
        self.tray.show()
        logger.info("[INIT] Bandeja iniciada com sucesso")

    def _load_tray_icon(self) -> QIcon:
        """Carrega o ícone oficial do projeto; usa o ícone genérico do
        Windows como fallback se o arquivo não existir (nunca quebra o
        app por causa de um asset ausente)."""
        icon_path = ASSETS_DIR / "icons" / "tray_icon.png"
        if icon_path.exists():
            return QIcon(str(icon_path))

        logger.warning(
            "[INIT] Ícone da bandeja não encontrado em %s - usando ícone genérico", icon_path
        )
        return self.app.style().standardIcon(self.app.style().StandardPixmap.SP_FileIcon)

    def _create_menu(self) -> None:
        """Cria o menu de contexto da bandeja."""
        menu = QMenu()

        open_action = menu.addAction("Abrir TraduzAI")
        open_action.triggered.connect(self._on_open)

        menu.addSeparator()

        test_select_action = menu.addAction("Selecionar Região (Teste)")
        test_select_action.triggered.connect(self._on_test_region_selector)

        menu.addSeparator()

        ocr_diagnostic_action = menu.addAction("Último Texto OCR")
        ocr_diagnostic_action.triggered.connect(self._on_open_ocr_diagnostic)

        ocr_history_action = menu.addAction("Histórico OCR")
        ocr_history_action.triggered.connect(self._on_open_ocr_history)

        menu.addSeparator()

        open_logs_action = menu.addAction("Abrir Logs")
        open_logs_action.triggered.connect(self._on_open_logs)

        open_screenshots_action = menu.addAction("Abrir Pasta Screenshots")
        open_screenshots_action.triggered.connect(self._on_open_screenshots)

        open_project_action = menu.addAction("Abrir Pasta do Projeto")
        open_project_action.triggered.connect(self._on_open_project)

        menu.addSeparator()

        exit_action = menu.addAction("Sair")
        exit_action.triggered.connect(self.app.quit)

        self.tray.setContextMenu(menu)

    def _on_open(self) -> None:
        """Ação de abrir a aplicação (exibir janela principal)."""
        if self.parent_window.isVisible():
            self.parent_window.hide()
        else:
            self.parent_window.show()
            self.parent_window.raise_()
            self.parent_window.activateWindow()

    def _on_test_region_selector(self) -> None:
        """Abre o seletor de região para teste."""
        logger.info("Opening region selector for testing")

        selector = RegionSelector(self.parent_window)
        selector.region_selected.connect(self._on_region_selected)
        selector.selection_cancelled.connect(self._on_selection_cancelled)
        selector.show_overlay()

    def _on_region_selected(self, region: tuple) -> None:
        """Captura a região selecionada e executa OCR."""
        x, y, width, height = region
        logger.info(f"Region selected: ({x}, {y}, {width}x{height})")

        try:
            filepath = self.screen_capture.grab(region)
            logger.info(f"Screenshot saved: {filepath}")

            if self.ocr_engine and self.ocr_engine.available:
                logger.info("Running OCR...")
                ocr_result = self.ocr_engine.extract_text(filepath)

                if ocr_result:
                    translated_text = ""
                    logger.info(f"[PIPELINE] OCR TEXT:\n{ocr_result.text}")
                    if self.translator_engine is not None and ocr_result.text:
                        logger.info("[PIPELINE] Iniciando tradução")
                        translated_text = self.translator_engine.translate(ocr_result.text)
                        logger.info(f"[PIPELINE] TRANSLATED:\n{translated_text}")

                    ocr_result.translated_text = translated_text
                    persist_ocr_result(ocr_result, translated_text=translated_text)
                    logger.info(f"[PIPELINE] Persistido no histórico: {bool(translated_text)}")
                    logger.info(f"OCR Result:\n{ocr_result.text}")
                    print(f"\n[OCR]\n{ocr_result.text}\n")
                    if translated_text:
                        logger.info(f"[PIPELINE] UI RECEIVED:\n{translated_text}")
                        logger.info(f"[TRANSLATOR]\n{translated_text}")
                        print(f"\n[TRANSLATOR]\n{translated_text}\n")

                    if self.diagnostic_window and self.diagnostic_window.isVisible():
                        self.diagnostic_window.update_result(ocr_result, translated_text=translated_text)
                        self.diagnostic_window.update_translation(translated_text)
                    elif self.diagnostic_window is not None:
                        self.diagnostic_window.update_result(ocr_result, translated_text=translated_text)

                    if self.history_window and self.history_window.isVisible():
                        self.history_window.refresh_history()

                    self.tray.showMessage(
                        "TraduzAI",
                        f"OCR + tradução concluído\n{len(ocr_result.text)} caracteres",
                        QSystemTrayIcon.MessageIcon.Information,
                        5000,
                    )
            else:
                logger.warning("OCR engine not available")
                self.tray.showMessage(
                    "TraduzAI",
                    "Screenshot salvo\n(OCR indisponível)",
                    QSystemTrayIcon.MessageIcon.Warning,
                    5000,
                )

        except Exception as e:
            logger.error(f"Failed to capture/process region: {e}")
            self.tray.showMessage(
                "TraduzAI",
                "Erro ao processar imagem",
                QSystemTrayIcon.MessageIcon.Critical,
                5000,
            )

    def _on_selection_cancelled(self) -> None:
        """Seleção foi cancelada."""
        logger.info("Region selection cancelled")

    def _on_open_ocr_diagnostic(self) -> None:
        """Abre a janela de diagnóstico OCR."""
        if self.diagnostic_window is None:
            self.diagnostic_window = OCRDiagnosticWindow(self.parent_window)

        if self.ocr_engine:
            last_result = self.ocr_engine.get_last_result()
            if last_result:
                self.diagnostic_window.update_result(last_result)

        self.diagnostic_window.show()
        self.diagnostic_window.raise_()
        self.diagnostic_window.activateWindow()

    def _on_open_ocr_history(self) -> None:
        """Abre a janela de histórico OCR."""
        if self.history_window is None:
            self.history_window = OCRHistoryWindow(self.parent_window)

        self.history_window.refresh_history()
        self.history_window.show()
        self.history_window.raise_()
        self.history_window.activateWindow()

    def _on_open_logs(self) -> None:
        """Abre a pasta de logs."""
        self._open_path(LOG_FILE.parent)

    def _on_open_screenshots(self) -> None:
        """Abre a pasta de screenshots."""
        screenshots_dir = DATA_DIR / "screenshots"
        screenshots_dir.mkdir(parents=True, exist_ok=True)
        self._open_path(screenshots_dir)

    def _on_open_project(self) -> None:
        """Abre a pasta do projeto."""
        self._open_path(BASE_DIR)

    @staticmethod
    def _open_path(path: Path) -> None:
        """Abre uma pasta no Explorer (Windows)."""
        try:
            path_str = str(path.resolve())
            subprocess.Popen(f'explorer /select,"{path_str}"')
            logger.info(f"Opened path: {path_str}")
        except Exception as e:
            logger.error(f"Failed to open path {path}: {e}")
