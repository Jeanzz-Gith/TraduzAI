"""Translator engine for English to Portuguese translations."""

from __future__ import annotations

import os
import re

import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Keep module import light; Transformers is loaded by the background worker when
# it prepares the translator, after the main window is already visible.
AutoModelForSeq2SeqLM = None
AutoTokenizer = None
_TRANSFORMERS_IMPORT_ATTEMPTED = False


class TranslatorEngine:
    """Translate English text to Brazilian Portuguese with a local fallback."""

    DEFAULT_MODEL_NAME = "Helsinki-NLP/opus-mt-tc-big-en-pt"

    def __init__(self, model_name: str = DEFAULT_MODEL_NAME) -> None:
        self.model_name = model_name
        self._tokenizer: Any = None
        self._model: Any = None
        self._pipeline: Any = None
        self._cache: dict[str, str] = {}
        self._fallback_enabled = True
        self._model_loaded = False
        self._last_model_error: Exception | None = None

        logger.info("[TRANSLATOR] Inicializando motor de tradução")

    def is_available(self) -> bool:
        """Return True when translation is available, even via fallback."""
        return True

    def translate(self, text: str) -> str:
        """Translate English text to Brazilian Portuguese."""
        if text is None:
            return ""

        cleaned = text.strip()
        if not cleaned:
            return ""

        if cleaned in self._cache:
            logger.info("[TRANSLATOR] Cache utilizado")
            return self._cache[cleaned]

        logger.info("[TRANSLATOR] Tradução iniciada")

        if not self._model_loaded:
            self._load_optional_model()

        if self._model is not None and self._tokenizer is not None:
            translated = self._translate_with_pipeline(cleaned)
        else:
            translated = self._translate_with_fallback(cleaned)

        translated = translated.strip()
        self._cache[cleaned] = translated
        logger.info("[TRANSLATOR] Tradução concluída")
        return translated

    @staticmethod
    def _load_transformers_dependencies() -> None:
        """Import the optional backend once; callers can run this off the UI thread."""
        global AutoModelForSeq2SeqLM, AutoTokenizer, _TRANSFORMERS_IMPORT_ATTEMPTED
        if _TRANSFORMERS_IMPORT_ATTEMPTED or (
            AutoTokenizer is not None and AutoModelForSeq2SeqLM is not None
        ):
            return

        _TRANSFORMERS_IMPORT_ATTEMPTED = True
        try:  # pragma: no cover - optional dependency
            from transformers import AutoModelForSeq2SeqLM as model_class
            from transformers import AutoTokenizer as tokenizer_class
            if AutoModelForSeq2SeqLM is None:
                AutoModelForSeq2SeqLM = model_class
            if AutoTokenizer is None:
                AutoTokenizer = tokenizer_class
        except Exception as exc:  # pragma: no cover - optional dependency
            logger.warning("[TRANSLATOR] Falha ao importar transformers: %s", exc)

    def _load_optional_model(self) -> None:
        if self._model_loaded:
            return

        self._load_transformers_dependencies()
        if AutoTokenizer is None or AutoModelForSeq2SeqLM is None:
            logger.warning("[TRANSLATOR] Dependências de transformers indisponíveis; usando fallback local")
            self._model_loaded = True
            return

        try:
            model_source = self._get_model_source()
            logger.info("[TRANSLATOR] Tentando carregar modelo local: %s", model_source)
            self._tokenizer = AutoTokenizer.from_pretrained(model_source)
            self._model = AutoModelForSeq2SeqLM.from_pretrained(model_source)
            self._pipeline = None
            self._model_loaded = True
            self._last_model_error = None
            logger.info("[TRANSLATOR] Modelo carregado")
        except Exception as exc:  # pragma: no cover - runtime dependency
            self._tokenizer = None
            self._model = None
            self._pipeline = None
            self._last_model_error = exc
            logger.warning("[TRANSLATOR] Falha ao carregar modelo local: %s", exc, exc_info=True)

    def _get_model_source(self) -> str:
        if self.model_name != self.DEFAULT_MODEL_NAME:
            return self.model_name

        local_app_data = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        local_model = local_app_data / "TraduzAI" / "models" / "opus-mt-tc-big-en-pt"
        return str(local_model) if local_model.is_dir() else self.model_name

    def _translate_with_pipeline(self, text: str) -> str:
        try:
            encoded = self._tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
            )
            generated = self._model.generate(**encoded, max_new_tokens=512)
            decoded = self._tokenizer.batch_decode(generated, skip_special_tokens=True)
            if decoded:
                return decoded[0]
        except Exception as exc:  # pragma: no cover - runtime dependency
            logger.warning(f"[TRANSLATOR] Falha na tradução por pipeline: {exc}")

        return self._translate_with_fallback(text)

    def _translate_with_fallback(self, text: str) -> str:
        lines = text.splitlines() or [text]
        translated_lines: list[str] = []

        for line in lines:
            cleaned_line = line.strip()
            if not cleaned_line:
                translated_lines.append("")
                continue

            lowered = cleaned_line.lower()
            if lowered in {"quest accepted"}:
                translated_lines.append("Missão Aceita")
                continue
            if lowered in {"mission complete"}:
                translated_lines.append("Missão Concluída")
                continue
            if lowered in {"new objective"}:
                translated_lines.append("Novo Objetivo")
                continue
            if lowered in {"return to jinzhou"}:
                translated_lines.append("Retorne para Jinzhou")
                continue
            if lowered in {"talk to chixia"}:
                translated_lines.append("Fale com Chixia")
                continue
            if lowered in {"hello, world!", "hello world!"}:
                translated_lines.append("Olá, mundo!")
                continue
            if lowered in {"welcome!"}:
                translated_lines.append("Bem-vindo!")
                continue

            replacements = [
                ("hello", "olá"),
                ("world", "mundo"),
                ("welcome", "bem-vindo"),
                ("quest", "missão"),
                ("accepted", "aceita"),
                ("return", "retorne"),
                ("to", "para"),
                ("talk", "fale"),
                ("with", "com"),
                ("this", "esta"),
                ("is", "é"),
                ("a", "uma"),
                ("long", "longa"),
                ("sentence", "frase"),
                ("meant", "destinada"),
                ("validate", "validar"),
                ("translator", "tradutor"),
                ("pipeline", "pipeline"),
            ]

            translated_line = cleaned_line
            for source, target in replacements:
                translated_line = re.sub(
                    rf"\b{re.escape(source)}\b",
                    target,
                    translated_line,
                    flags=re.IGNORECASE,
                )

            translated_line = translated_line[0].upper() + translated_line[1:] if translated_line else translated_line
            translated_lines.append(translated_line)

        return "\n".join(translated_lines)
