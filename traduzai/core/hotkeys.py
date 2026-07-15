from __future__ import annotations

import logging
import threading
from typing import Callable

from PyQt6.QtCore import QObject, pyqtSignal

logger = logging.getLogger(__name__)

try:
    import keyboard
except ImportError:  # pragma: no cover - optional dependency
    keyboard = None  # type: ignore[assignment]
    logger.warning("[HOTKEY] Dependência 'keyboard' não instalada; hotkeys globais estarão indisponíveis")


class HotkeyManager(QObject):
    """Register and unregister a global hotkey using the keyboard library.

    Mesma API pública de antes (`register()`, `unregister()`,
    `is_registered()`, mesmo construtor `HotkeyManager(hotkey,
    callback)`) — main.py não precisa mudar nenhuma linha.

    O que mudou por dentro: a lib `keyboard` dispara o hotkey numa
    thread própria dela, não na thread do Qt. Chamar o `callback`
    (que abre uma janela Qt) diretamente dessa thread é o que causava:

        QObject::setParent: Cannot set parent, new parent is in a
        different thread

    e o travamento subsequente do seletor de região. Agora o callback
    da lib `keyboard` só emite um sinal Qt (`_hotkey_triggered`); o
    próprio Qt entrega esse sinal na thread principal de forma segura
    (fila de eventos) quando emissor e receptor estão em threads
    diferentes — é o mecanismo padrão do Qt para isso.
    """

    _hotkey_triggered = pyqtSignal()

    def __init__(self, hotkey: str, callback: Callable[[], None]) -> None:
        super().__init__()
        self.hotkey = hotkey
        self.callback = callback
        self._registered = False
        self._hotkey_triggered.connect(self._invoke_callback)

    def register(self) -> bool:
        """Register the hotkey and return whether registration succeeded."""
        if keyboard is None:
            logger.error("[HOTKEY] keyboard não está disponível")
            return False

        try:
            keyboard.add_hotkey(self.hotkey, self._on_hotkey_pressed)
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

    def _on_hotkey_pressed(self) -> None:
        """Executa na thread interna da lib `keyboard` — NUNCA tocar Qt aqui.

        Por isso só loga (thread-safe, logging não é um recurso de UI)
        e emite o sinal, que o Qt entrega na thread certa.
        """
        logger.info(
            "[HOTKEY] Atalho '%s' pressionado (thread=%s) - repassando para a thread principal do Qt",
            self.hotkey,
            threading.current_thread().name,
        )
        self._hotkey_triggered.emit()

    def _invoke_callback(self) -> None:
        """Executa na thread principal do Qt (entregue via sinal) - aqui é seguro criar/mostrar UI."""
        logger.info(
            "[HOTKEY] Executando callback do atalho '%s' na thread principal (thread=%s)",
            self.hotkey,
            threading.current_thread().name,
        )
        try:
            self.callback()
        except Exception:
            # Antes, uma exceção aqui desaparecia sem log nenhum (era
            # chamado direto da thread da lib `keyboard`, que não tem
            # ninguém observando). Agora fica registrado sempre.
            logger.exception(f"[HOTKEY] Callback do atalho '{self.hotkey}' falhou")
