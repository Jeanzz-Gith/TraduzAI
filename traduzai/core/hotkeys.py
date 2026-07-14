from __future__ import annotations

import logging
from typing import Callable

logger = logging.getLogger(__name__)

try:
    import keyboard
except ImportError:  # pragma: no cover - optional dependency
    keyboard = None  # type: ignore[assignment]
    logger.warning("[HOTKEY] Dependência 'keyboard' não instalada; hotkeys globais estarão indisponíveis")


class HotkeyManager:
    """Register and unregister a global hotkey using the keyboard library."""

    def __init__(self, hotkey: str, callback: Callable[[], None]) -> None:
        self.hotkey = hotkey
        self.callback = callback
        self._registered = False

    def register(self) -> bool:
        """Register the hotkey and return whether registration succeeded."""
        if keyboard is None:
            logger.error("[HOTKEY] keyboard não está disponível")
            return False

        try:
            keyboard.add_hotkey(self.hotkey, self.callback)
            self._registered = True
            logger.info(f"[HOTKEY] Global hotkey registrada: {self.hotkey}")
            return True
        except Exception as exc:
            logger.error(f"[HOTKEY] Falha ao registrar hotkey {self.hotkey}: {exc}", exc_info=True)
            return False

    def unregister(self) -> None:
        """Unregister the hotkey if it was registered."""
        if keyboard is None or not self._registered:
            return

        try:
            keyboard.remove_hotkey(self.hotkey)
            logger.info(f"[HOTKEY] Hotkey removida: {self.hotkey}")
        except Exception as exc:
            logger.warning(f"[HOTKEY] Falha ao remover hotkey {self.hotkey}: {exc}", exc_info=True)
        finally:
            self._registered = False

    def is_registered(self) -> bool:
        """Return True if the hotkey is currently registered."""
        return self._registered
