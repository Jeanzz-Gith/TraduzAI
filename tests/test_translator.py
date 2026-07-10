from __future__ import annotations

from traduzai.core.translator import TranslatorEngine


def test_translate_simple_phrase() -> None:
    engine = TranslatorEngine()

    assert engine.translate("Quest Accepted") == "Missão Aceita"
    assert engine.translate("Return to Jinzhou") == "Retorne para Jinzhou"
    assert engine.translate("Talk to Chixia") == "Fale com Chixia"


def test_translate_empty_text() -> None:
    engine = TranslatorEngine()

    assert engine.translate("") == ""
    assert engine.translate("   ") == ""


def test_translate_long_text() -> None:
    engine = TranslatorEngine()

    text = "This is a long sentence meant to validate the translator pipeline."

    translated = engine.translate(text)

    assert translated
    assert "This" not in translated or translated != text


def test_translate_special_characters() -> None:
    engine = TranslatorEngine()

    translated = engine.translate("Hello, world!\nWelcome!")

    assert "Olá, mundo!" in translated
    assert "Bem-vindo!" in translated
