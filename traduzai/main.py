from __future__ import annotations

import logging
import sys

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

from traduzai.config import APP_NAME, HOTKEY, LOG_FILE, ensure_dirs
from traduzai.ui.main_window import TraduzAIMainWindow


def configure_logging() -> logging.Logger:
    """Configura logging para arquivo e console."""
    ensure_dirs()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("traduzai")


def main() -> int:
    """Ponto de entrada principal do aplicativo."""
    logger = configure_logging()
    logger.info("=" * 60)
    logger.info("TraduzAI iniciado")
    logger.info("=" * 60)

    # Cria a aplicação Qt
    app = QApplication([APP_NAME])
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)

    # Mostra a UI antes de carregar bibliotecas OCR/tradução ou registrar serviços.
    main_window = TraduzAIMainWindow()
    main_window.home.status_panel.set_status("BACKEND", "STARTING")
    main_window.show()

    tray = None
    hotkey_manager = None

    def initialize_services() -> None:
        nonlocal tray, hotkey_manager
        try:
            # Estes módulos carregam somente depois que a primeira janela já foi pintada.
            from traduzai.core.hotkeys import HotkeyManager
            from traduzai.ui.tray import SystemTrayApp

            logger.info("[STARTUP] Inicializando serviços em segundo plano")
            tray = SystemTrayApp(app, main_window)
            main_window.bind_tray(tray)
            hotkey_manager = HotkeyManager(HOTKEY, tray.request_region_selector)
            if hotkey_manager.register():
                logger.info("[HOTKEY] Registrado: %s", HOTKEY)
            else:
                logger.warning("[HOTKEY] Falhou: %s", HOTKEY)
            logger.info("[STARTUP] Serviços iniciados; motores carregando no worker")
        except Exception:
            logger.exception("Falha ao iniciar serviços do TraduzAI")
            main_window.home.status_panel.set_status("BACKEND", "STARTUP ERROR")

    # A pequena pausa permite ao Windows apresentar a primeira pintura da janela.
    QTimer.singleShot(100, initialize_services)

    logger.info("[STARTUP] Interface exibida; aguardando inicialização dos serviços")
    exit_code = app.exec()

    if hotkey_manager is not None:
        hotkey_manager.unregister()
    if tray is not None:
        tray.shutdown()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
