from __future__ import annotations

import traduzai.core.translator as translator_module
from traduzai.core.translator import TranslatorEngine


def test_model_load_failure_remains_retryable(monkeypatch) -> None:
    class FlakyTokenizer:
        attempts = 0

        @classmethod
        def from_pretrained(cls, _model_name: str) -> object:
            cls.attempts += 1
            if cls.attempts == 1:
                raise OSError("network unavailable")
            return object()

    class FakeModel:
        @classmethod
        def from_pretrained(cls, _model_name: str) -> object:
            return object()

    monkeypatch.setattr(translator_module, "AutoTokenizer", FlakyTokenizer)
    monkeypatch.setattr(translator_module, "AutoModelForSeq2SeqLM", FakeModel)

    engine = TranslatorEngine()
    engine._load_optional_model()

    assert engine._model_loaded is False
    assert isinstance(engine._last_model_error, OSError)

    engine._load_optional_model()

    assert engine._model_loaded is True
    assert engine._tokenizer is not None
    assert engine._model is not None
    assert engine._last_model_error is None


def test_translation_uses_direct_generation_api() -> None:
    class FakeTokenizer:
        def __call__(self, text: str, **kwargs: object) -> dict[str, object]:
            assert text == "Hello World"
            assert kwargs["return_tensors"] == "pt"
            return {"input_ids": object()}

        def batch_decode(self, generated: object, **kwargs: object) -> list[str]:
            assert generated == ["generated"]
            assert kwargs["skip_special_tokens"] is True
            return ["Olá Mundo"]

    class FakeModel:
        def generate(self, **encoded: object) -> list[str]:
            assert "input_ids" in encoded
            assert encoded["max_new_tokens"] == 512
            return ["generated"]

    engine = TranslatorEngine()
    engine._tokenizer = FakeTokenizer()
    engine._model = FakeModel()

    assert engine._translate_with_pipeline("Hello World") == "Olá Mundo"
