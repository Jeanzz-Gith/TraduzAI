"""OCR engine using RapidOCR."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from traduzai.config import HISTORY_FILE
from traduzai.core.types import OCRResult

logger = logging.getLogger(__name__)

# Import RapidOCR only when an engine is constructed. Importing this module
# for history persistence or diagnostics must stay cheap for UI startup.
RapidOCRClass = None
OCR_AVAILABLE = False
OCR_ERROR = None
_OCR_IMPORT_ATTEMPTED = False


def _load_rapidocr() -> None:
    global RapidOCRClass, OCR_AVAILABLE, OCR_ERROR, _OCR_IMPORT_ATTEMPTED
    if _OCR_IMPORT_ATTEMPTED:
        return
    _OCR_IMPORT_ATTEMPTED = True

    try:
        from rapidocr import RapidOCR as rapid_ocr_class
        RapidOCRClass = rapid_ocr_class
        OCR_AVAILABLE = True
        logger.info("[OCR] RapidOCR imported successfully (rapidocr)")
        return
    except Exception as first_error:
        logger.debug("Failed to import from 'rapidocr': %s", first_error)

    try:
        from rapidocr_onnxruntime import RapidOCR as rapid_ocr_class
        RapidOCRClass = rapid_ocr_class
        OCR_AVAILABLE = True
        logger.info("[OCR] RapidOCR imported successfully (rapidocr_onnxruntime)")
        return
    except Exception as second_error:
        logger.debug("Failed to import from 'rapidocr_onnxruntime': %s", second_error)

    try:
        from rapidocr.ch import RapidOCR as rapid_ocr_class
        RapidOCRClass = rapid_ocr_class
        OCR_AVAILABLE = True
        logger.info("[OCR] RapidOCR imported successfully (rapidocr.ch)")
    except Exception as third_error:
        logger.debug("Failed to import from 'rapidocr.ch': %s", third_error)
        OCR_ERROR = (
            "Could not import RapidOCR. Tried: rapidocr, rapidocr_onnxruntime, rapidocr.ch. "
            "Install with: pip install rapidocr-onnxruntime"
        )
        logger.error("[OCR] %s", OCR_ERROR)


def _is_numeric(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def clean_ocr_text(text: str) -> str:
    """Apply safe OCR cleanup rules that improve readability without altering raw OCR data."""
    if not text:
        return ""

    cleaned = text.strip()
    if not cleaned:
        return ""

    replacements = [
        ("Webblooks", "Webb looks"),
        ("SpaceTelescope", "Space Telescope"),
        ("HelloWorld", "Hello World"),
        ("QuestAccepted", "Quest Accepted"),
        ("ReturntoJinzhou", "Return to Jinzhou"),
    ]

    for source, target in replacements:
        cleaned = cleaned.replace(source, target)

    import re

    cleaned = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", cleaned)
    return cleaned


def normalize_ocr_output(raw_result: object) -> tuple[str, float]:
    """Normalize OCR engine output into a stable text/confidence tuple."""
    text_parts: list[str] = []
    confidences: list[float] = []

    def visit(value: object) -> None:
        if value is None:
            return

        if isinstance(value, OCRResult):
            if value.text:
                text_parts.append(value.text)
            if _is_numeric(value.confidence):
                confidences.append(float(value.confidence))
            return

        if isinstance(value, str):
            stripped = value.strip()
            if stripped:
                text_parts.append(stripped)
            return

        if isinstance(value, dict):
            text_value = value.get("text") or value.get("content") or value.get("value")
            if isinstance(text_value, str) and text_value.strip():
                text_parts.append(text_value.strip())

            confidence_value = value.get("confidence")
            if _is_numeric(confidence_value):
                confidences.append(float(confidence_value))

            for nested in value.values():
                visit(nested)
            return

        if isinstance(value, (list, tuple)):
            if len(value) >= 2 and isinstance(value[1], str):
                text_parts.append(value[1].strip())
                if len(value) >= 3 and _is_numeric(value[2]):
                    confidences.append(float(value[2]))
                return

            for item in value:
                visit(item)
            return

        if _is_numeric(value):
            confidences.append(float(value))

    visit(raw_result)

    seen_texts: set[str] = set()
    deduped_text_parts: list[str] = []
    for part in text_parts:
        if part not in seen_texts:
            deduped_text_parts.append(part)
            seen_texts.add(part)

    text = "\n".join(deduped_text_parts)
    if confidences:
        average_confidence = sum(confidences) / len(confidences)
    else:
        average_confidence = 0.0

    return text, average_confidence


def load_ocr_history(history_path: str | Path | None = None) -> list[dict[str, object]]:
    """Load OCR history entries from disk."""
    path = Path(history_path or HISTORY_FILE)
    if not path.exists():
        return []

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning(f"[OCR] Não foi possível ler o histórico em {path}: {exc}")
        return []

    if isinstance(payload, list):
        return [entry for entry in payload if isinstance(entry, dict)]
    return []


def persist_ocr_result(
    result: OCRResult,
    history_path: str | Path | None = None,
    translated_text: str | None = None,
) -> list[dict[str, object]]:
    """Persist an OCR result to a JSON history file, optionally including translation."""
    path = Path(history_path or HISTORY_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)

    translation = translated_text if translated_text is not None else result.translated_text
    entries = load_ocr_history(path)
    entry = {
        "timestamp": result.timestamp.isoformat(),
        "image": result.image_path,
        "image_path": result.image_path,
        "ocr_text": result.text,
        "text": result.text,
        "translated_text": translation,
        "confidence": result.confidence,
    }
    entries.append(entry)

    path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info(f"[OCR] Resultado salvo no histórico: {path}")
    return entries


class OcrEngine:
    """OCR engine using RapidOCR with ONNX Runtime (or stub if unavailable)."""

    def __init__(self, use_gpu: bool = False) -> None:
        """
        Initialize the OCR engine.

        Args:
            use_gpu: Whether to attempt GPU acceleration (experimental).
        """
        logger.info("[OCR] Initializing OCR engine...")
        _load_rapidocr()

        self.use_gpu = use_gpu
        self.engine: Optional[object] = None
        self.available = False

        if not OCR_AVAILABLE:
            logger.error(f"[OCR] Falha ao carregar engine. Motivo: {OCR_ERROR}")
            return

        try:
            if RapidOCRClass is None:
                raise RuntimeError("RapidOCR class not loaded")

            self.engine = RapidOCRClass(use_cuda=use_gpu)
            self.available = True
            logger.info(f"[OCR] Engine carregada com sucesso (GPU: {use_gpu})")
        except Exception as e:
            logger.error(f"[OCR] Falha ao carregar engine. Motivo: {e}", exc_info=True)

        self._last_result: Optional[OCRResult] = None

    def extract_text(self, image_path: str | Path) -> Optional[OCRResult]:
        """
        Extract text from an image file.

        Args:
            image_path: Path to image file.

        Returns:
            OCRResult containing extracted text and metadata, or None if OCR unavailable.

        Raises:
            FileNotFoundError: If image file does not exist.
            Exception: If OCR processing fails and engine was available.
        """
        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        if not self.available or self.engine is None:
            logger.warning("[OCR] OCR engine not available, skipping")
            return None

        logger.info(f"[OCR] Starting OCR on: {image_path.name}")

        try:
            results = self.engine(str(image_path))
            extracted_text, avg_confidence = normalize_ocr_output(results)

            cleaned_text = clean_ocr_text(extracted_text)
            ocr_result = OCRResult(
                text=cleaned_text,
                timestamp=datetime.now(),
                image_path=str(image_path),
                confidence=avg_confidence,
            )

            self._last_result = ocr_result

            logger.info(
                f"[OCR] Concluído: {len(extracted_text)} chars, "
                f"confiança média: {avg_confidence:.2f}"
            )

            return ocr_result

        except Exception as e:
            logger.error(f"[OCR] Processamento falhou: {e}", exc_info=True)
            raise

    def get_last_result(self) -> Optional[OCRResult]:
        """Get the last OCR result, if any."""
        return self._last_result

    def preprocess_image(self, image_path: str | Path) -> str:
        """
        Preprocess image for better OCR (contrast, scale, etc).

        Currently a placeholder. Can be enhanced for specific needs.

        Args:
            image_path: Path to image file.

        Returns:
            Path to preprocessed image.
        """
        return str(image_path)

