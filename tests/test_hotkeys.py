from __future__ import annotations

import sys
import threading
from unittest.mock import MagicMock

import pytest

pytest.importorskip("PyQt6")

from PyQt6.QtCore import QTimer  # noqa: E402
from PyQt6.QtWidgets import QApplication, QWidget  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication(sys.argv)
    yield app


def _reload_hotkeys_with_fake_keyboard(monkeypatch, keyboard_module):
    monkeypatch.setitem(sys.modules, "keyboard", keyboard_module)
    sys.modules.pop("traduzai.core.hotkeys", None)
    import traduzai.core.hotkeys as hotkeys_module

    return hotkeys_module


def test_register_returns_false_when_keyboard_unavailable(monkeypatch, qapp):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "keyboard":
            raise ImportError("simulado: keyboard não instalado")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    sys.modules.pop("traduzai.core.hotkeys", None)
    import traduzai.core.hotkeys as hotkeys_module

    manager = hotkeys_module.HotkeyManager("alt+q", lambda: None)
    assert manager.register() is False


def test_register_calls_keyboard_add_hotkey(monkeypatch, qapp):
    fake_keyboard = MagicMock()
    hotkeys_module = _reload_hotkeys_with_fake_keyboard(monkeypatch, fake_keyboard)

    manager = hotkeys_module.HotkeyManager("alt+q", lambda: None)
    assert manager.register() is True
    fake_keyboard.add_hotkey.assert_called_once()
    args, _ = fake_keyboard.add_hotkey.call_args
    assert args[0] == "alt+q"


def test_callback_runs_on_main_thread_even_when_triggered_from_another_thread(monkeypatch, qapp):
    """O teste mais importante: reproduz o bug real (QObject::setParent
    ... different thread) e confirma que ele não acontece mais."""
    fake_keyboard = MagicMock()
    hotkeys_module = _reload_hotkeys_with_fake_keyboard(monkeypatch, fake_keyboard)

    created_widgets = []
    thread_names = []

    def callback_that_creates_a_widget():
        # Exatamente o que tray._on_test_region_selector faz de verdade:
        # cria um QWidget. Se isso rodar fora da thread do Qt, o Qt
        # emite o aviso de setParent e o widget fica com comportamento
        # indefinido.
        thread_names.append(threading.current_thread().name)
        widget = QWidget()
        created_widgets.append(widget)

    manager = hotkeys_module.HotkeyManager("alt+q", callback_that_creates_a_widget)

    def fire_from_keyboard_thread():
        manager._on_hotkey_pressed()

    thread = threading.Thread(target=fire_from_keyboard_thread, name="simulated-keyboard-thread")
    thread.start()
    thread.join()

    QTimer.singleShot(50, qapp.quit)
    qapp.exec()

    assert len(created_widgets) == 1
    assert thread_names == ["MainThread"]  # NUNCA "simulated-keyboard-thread"


def test_callback_exception_is_logged_not_raised(monkeypatch, qapp, caplog):
    fake_keyboard = MagicMock()
    hotkeys_module = _reload_hotkeys_with_fake_keyboard(monkeypatch, fake_keyboard)

    def broken_callback():
        raise RuntimeError("erro proposital")

    manager = hotkeys_module.HotkeyManager("alt+q", broken_callback)

    with caplog.at_level("ERROR"):
        manager._on_hotkey_pressed()
        QTimer.singleShot(50, qapp.quit)
        qapp.exec()

    assert any("falhou" in record.message for record in caplog.records)


def test_unregister_removes_hotkey(monkeypatch, qapp):
    fake_keyboard = MagicMock()
    hotkeys_module = _reload_hotkeys_with_fake_keyboard(monkeypatch, fake_keyboard)

    manager = hotkeys_module.HotkeyManager("alt+q", lambda: None)
    manager.register()
    manager.unregister()

    fake_keyboard.remove_hotkey.assert_called_once_with("alt+q")
    assert manager.is_registered() is False


def test_unregister_is_noop_when_never_registered(monkeypatch, qapp):
    fake_keyboard = MagicMock()
    hotkeys_module = _reload_hotkeys_with_fake_keyboard(monkeypatch, fake_keyboard)

    manager = hotkeys_module.HotkeyManager("alt+q", lambda: None)
    manager.unregister()

    fake_keyboard.remove_hotkey.assert_not_called()
