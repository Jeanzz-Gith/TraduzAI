from __future__ import annotations

import logging
import sys

from PyQt6.QtWidgets import QApplication

from traduzai.config import APP_NAME, LOG_FILE, ensure_dirs
from traduzai.ui.main_window import TraduzAIMainWindow
from traduzai.ui.tray import SystemTrayApp


def configure_logging() -> logging.Logger:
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
    logger = configure_logging()
    logger.info("=" * 60)
    logger.info("TraduzAI iniciado")
    logger.info("=" * 60)

    app = QApplication([APP_NAME])
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)

    main_window = TraduzAIMainWindow()

    tray = SystemTrayApp(app, main_window)
    main_window.bind_tray(tray)
    main_window.show()
    logger.info("=" * 60)
    logger.info("Inicialização completa - aguardando ações do usuário")
    logger.info("=" * 60)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
