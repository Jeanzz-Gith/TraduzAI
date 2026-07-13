from __future__ import annotations

from traduzai.core.translator import TranslatorEngine


def test_translation_produces_real_output_for_known_phrases() -> None:
    engine = TranslatorEngine()

    assert engine.translate("Quest Accepted") == "Missão Aceita"
    assert engine.translate("Mission Complete") == "Missão Concluída"
    assert engine.translate("New Objective") == "Novo Objetivo"


def test_translation_is_different_from_input_when_meaning_changes() -> None:
    engine = TranslatorEngine()
    translated = engine.translate("Quest Accepted")

    assert translated != "Quest Accepted"
    assert "Missão" in translated
