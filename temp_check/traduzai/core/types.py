"""Data types for OCR results."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class OCRResult:
    """Result from OCR processing."""

    text: str
    """Extracted text."""

    timestamp: datetime
    """When the OCR was performed."""

    image_path: str
    """Path to the source image."""

    confidence: float = 0.0
    """Average confidence score (0-1). RapidOCR may not provide this."""

    translated_text: str | None = None
    """Translated text produced for this OCR result, when available."""

    def __str__(self) -> str:
        """Pretty print the result."""
        time_str = self.timestamp.strftime("%H:%M:%S")
        return f"[{time_str}] {self.text}"
