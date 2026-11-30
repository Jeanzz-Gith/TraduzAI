from __future__ import annotations

import logging
import sys

from PyQt6.QtWidgets import QApplication

from traduzai.config import APP_NAME, HOTKEY, LOG_FILE, ensure_dirs
from traduzai.core.hotkeys import HotkeyManager
from traduzai.ui.main_window import TraduzAIMainWindow
from traduzai.ui.tray import SystemTrayApp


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

    # Janela principal
    main_window = TraduzAIMainWindow()

    # Bandeja do sistema (ícone na bandeja + menu)
    tray = SystemTrayApp(app, main_window)
    main_window.bind_tray(tray)

    # --- CORREÇÃO DA HOTKEY GLOBAL ALT+Q ---
    # Cria o gerenciador de hotkey e registra ALT+Q
    hotkey_manager = HotkeyManager(
        HOTKEY,
        tray._on_test_region_selector  # callback que abre o seletor de região
    )

    if hotkey_manager.register():
        logger.info(f"[HOTKEY] Registrado: {HOTKEY}")
    else:
        logger.warning(f"[HOTKEY] Falhou: {HOTKEY}")
    # --- FIM DA CORREÇÃO ---

    # Exibe a janela principal
    main_window.show()

    logger.info("=" * 60)
    logger.info("Inicialização completa BB - Bora Traduzir!")
    logger.info("=" * 60)

    # Loop principal do Qt
    exit_code = app.exec()

    # Remove a hotkey ao sair (boa prática)
    hotkey_manager.unregister()
    logger.info("[HOTKEY] Hotkey removida ao encerrar Mandou beijinhos")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())