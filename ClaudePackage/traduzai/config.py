from __future__ import annotations

from pathlib import Path

APP_NAME = "TraduzAI"
APP_VERSION = "0.1.0"
HOTKEY = "alt+q"
POPUP_TIMEOUT_SECONDS = 5.0
DEFAULT_LOG_LEVEL = "INFO"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
LOG_FILE = DATA_DIR / "traduzai.log"
TEMP_DIR = DATA_DIR / "temp"
HISTORY_FILE = DATA_DIR / "ocr_history.json"


def ensure_dirs() -> None:
    for path in (DATA_DIR, MODELS_DIR, ASSETS_DIR, ICONS_DIR, TEMP_DIR):
        path.mkdir(parents=True, exist_ok=True)
