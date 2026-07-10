from __future__ import annotations

from traduzai.core.ocr import clean_ocr_text


def test_clean_ocr_text_handles_common_spacing_cases() -> None:
    assert clean_ocr_text("Webblooks") == "Webb looks"
    assert clean_ocr_text("SpaceTelescope") == "Space Telescope"
    assert clean_ocr_text("HelloWorld") == "Hello World"


def test_clean_ocr_text_preserves_existing_spaces_and_punctuation() -> None:
    assert clean_ocr_text("Quest Accepted") == "Quest Accepted"
    assert clean_ocr_text("Return to Jinzhou") == "Return to Jinzhou"
