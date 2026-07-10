"""Region selection overlay for screenshot."""

from __future__ import annotations

import logging
from typing import Callable, Optional

from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QRect
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget

logger = logging.getLogger(__name__)


class RegionSelector(QWidget):
    """
    Fullscreen overlay for selecting a rectangular region.

    Signals:
        region_selected: Emitted with (x, y, width, height) when region is selected.
        selection_cancelled: Emitted when selection is cancelled.
    """

    region_selected = pyqtSignal(tuple)  # (x, y, width, height)
    selection_cancelled = pyqtSignal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize the region selector overlay."""
        super().__init__(parent)

        self._start_point: Optional[QPoint] = None
        self._end_point: Optional[QPoint] = None
        self._selection_rect: Optional[QRect] = None

        # Setup window
        self.setWindowTitle("Region Selector")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.CrossCursor)

        # Make fullscreen
        self.setGeometry(0, 0, 0, 0)  # Will be set in show_overlay

    def show_overlay(self) -> None:
        """Display the fullscreen overlay."""
        # Get primary screen geometry
        screen = self.screen()
        if screen:
            geometry = screen.geometry()
            self.setGeometry(geometry)

        self.showFullScreen()
        self.raise_()
        self.activateWindow()
        self.setFocus()

        logger.info("Region selector overlay shown")

    def mousePressEvent(self, event) -> None:
        """Handle mouse press to start region selection."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._start_point = event.pos()
            self._end_point = event.pos()
            self._selection_rect = QRect(self._start_point, self._end_point)
            self.update()

    def mouseMoveEvent(self, event) -> None:
        """Handle mouse move to update selection rectangle."""
        if self._start_point is not None:
            self._end_point = event.pos()

            # Normalize rect (ensure positive width/height)
            x1 = min(self._start_point.x(), self._end_point.x())
            y1 = min(self._start_point.y(), self._end_point.y())
            x2 = max(self._start_point.x(), self._end_point.x())
            y2 = max(self._start_point.y(), self._end_point.y())

            self._selection_rect = QRect(x1, y1, x2 - x1, y2 - y1)
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        """Handle mouse release to finalize selection."""
        if event.button() == Qt.MouseButton.LeftButton and self._selection_rect:
            # Emit selection with (x, y, width, height)
            rect = self._selection_rect
            region = (rect.x(), rect.y(), rect.width(), rect.height())

            logger.info(f"Region selected: x={rect.x()}, y={rect.y()}, w={rect.width()}, h={rect.height()}")

            self.region_selected.emit(region)
            self.close_overlay()

    def keyPressEvent(self, event) -> None:
        """Handle keyboard input."""
        if event.key() == Qt.Key.Key_Escape:
            logger.info("Region selection cancelled by ESC")
            self.selection_cancelled.emit()
            self.close_overlay()
        else:
            super().keyPressEvent(event)

    def paintEvent(self, event) -> None:
        """Draw the overlay and selection rectangle."""
        painter = QPainter(self)

        # Semi-transparent dark background
        painter.fillRect(self.rect(), QColor(0, 0, 0, 120))

        # Draw selection rectangle if active
        if self._selection_rect and self._selection_rect.width() > 0 and self._selection_rect.height() > 0:
            # Clear the selected area (make it brighter)
            painter.fillRect(self._selection_rect, QColor(0, 0, 0, 40))

            # Draw border around selection
            pen = QPen(QColor(0, 229, 255))  # Neon cyan
            pen.setWidth(2)
            painter.setPen(pen)
            painter.drawRect(self._selection_rect)

            # Draw corner indicators
            corner_size = 8
            for corner_x, corner_y in [
                (self._selection_rect.left(), self._selection_rect.top()),
                (self._selection_rect.right(), self._selection_rect.top()),
                (self._selection_rect.left(), self._selection_rect.bottom()),
                (self._selection_rect.right(), self._selection_rect.bottom()),
            ]:
                painter.fillRect(
                    corner_x - corner_size // 2,
                    corner_y - corner_size // 2,
                    corner_size,
                    corner_size,
                    QColor(0, 229, 255),
                )

    def close_overlay(self) -> None:
        """Close the overlay cleanly."""
        self._start_point = None
        self._end_point = None
        self._selection_rect = None
        self.close()
