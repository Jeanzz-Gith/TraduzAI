from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from traduzai.core.ocr import normalize_ocr_output, persist_ocr_result
from traduzai.core.types import OCRResult


def test_normalize_ocr_output_handles_nested_payloads() -> None:
    payload = [
        ([(0, 0, 1, 1)], "Hello", 0.95),
        {"text": "World", "confidence": 0.8},
        [["Line 1"], ["Line 2"]],
    ]

    text, confidence = normalize_ocr_output(payload)

    assert text == "Hello\nWorld\nLine 1\nLine 2"
    assert confidence == 0.85


def test_persist_ocr_result_writes_history_file(tmp_path: Path) -> None:
    history_path = tmp_path / "ocr_history.json"
    result = OCRResult(
        text="Texto persistido",
        timestamp=datetime(2024, 1, 2, 3, 4, 5),
        image_path="/tmp/image.png",
        confidence=0.77,
    )

    entries = persist_ocr_result(result, history_path)

    assert history_path.exists()
    assert len(entries) == 1
    assert entries[0]["text"] == "Texto persistido"
    assert entries[0]["confidence"] == 0.77

    payload = json.loads(history_path.read_text(encoding="utf-8"))
    assert payload[0]["text"] == "Texto persistido"
