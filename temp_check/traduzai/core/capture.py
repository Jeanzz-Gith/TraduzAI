"""Screen capture using mss."""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

import mss
from PIL import Image

from traduzai.config import TEMP_DIR

logger = logging.getLogger(__name__)


class ScreenCapture:
    """Captures screenshots from specified screen regions."""

    def __init__(self) -> None:
        """Initialize the screen capture engine."""
        self.mss = mss.mss()
        self._ensure_screenshot_dir()

    def _ensure_screenshot_dir(self) -> None:
        """Ensure screenshot directory exists."""
        screenshot_dir = TEMP_DIR / "screenshots"
        screenshot_dir.mkdir(parents=True, exist_ok=True)

    def grab(self, region: tuple[int, int, int, int]) -> str:
        """
        Capture a region of the screen and save as PNG.

        Args:
            region: Tuple (x, y, width, height) in screen coordinates.

        Returns:
            Path to the saved PNG file.

        Raises:
            ValueError: If region coordinates are invalid.
        """
        x, y, width, height = region

        if width <= 0 or height <= 0:
            raise ValueError(f"Invalid region dimensions: {width}x{height}")

        screenshot_dir = TEMP_DIR / "screenshots"

        # mss uses {'top': y, 'left': x, 'width': w, 'height': h}
        monitor = {
            "top": y,
            "left": x,
            "width": width,
            "height": height,
        }

        try:
            # Capture the region
            screenshot = self.mss.grab(monitor)

            # Convert to PIL Image
            image = Image.frombytes("RGB", screenshot.size, screenshot.rgb)

            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"capture_{timestamp}.png"
            filepath = screenshot_dir / filename

            # Save as PNG
            image.save(str(filepath), "PNG")

            logger.info(f"Screenshot saved: {filepath} ({width}x{height})")
            return str(filepath)

        except Exception as e:
            logger.error(f"Failed to capture region: {e}", exc_info=True)
            raise

    def cleanup_old_captures(self, keep_count: int = 10) -> None:
        """
        Clean up old screenshots, keeping only the most recent ones.

        Args:
            keep_count: Number of recent screenshots to keep.
        """
        screenshot_dir = TEMP_DIR / "screenshots"

        if not screenshot_dir.exists():
            return

        # Get all PNG files sorted by modification time (newest first)
        pngs = sorted(
            screenshot_dir.glob("capture_*.png"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )

        # Delete old ones
        for old_png in pngs[keep_count:]:
            try:
                old_png.unlink()
                logger.debug(f"Deleted old screenshot: {old_png.name}")
            except Exception as e:
                logger.warning(f"Could not delete {old_png.name}: {e}")
