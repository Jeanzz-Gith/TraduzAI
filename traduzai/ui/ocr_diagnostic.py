"""OCR diagnostic window with cyberpunk theme."""

from __future__ import annotations

import logging
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from traduzai.core.ocr import load_ocr_history
from traduzai.core.types import OCRResult

logger = logging.getLogger(__name__)


class OCRDiagnosticWindow(QDialog):
    """Diagnostic window showing last OCR result with cyberpunk styling."""

    def __init__(self, parent=None) -> None:
        """Initialize the diagnostic window."""
        super().__init__(parent)
        self.setWindowTitle("TraduzAI — Diagnóstico OCR")
        self.setGeometry(100, 100, 500, 400)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)

        self._init_ui()
        self._apply_cyberpunk_style()

    def _init_ui(self) -> None:
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Último Texto OCR")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(title)

        meta_layout = QHBoxLayout()
        self.meta_label = QLabel("Aguardando OCR...")
        self.meta_label.setFont(QFont("Arial", 9))
        meta_layout.addWidget(self.meta_label)
        meta_layout.addStretch()
        layout.addLayout(meta_layout)

        separator = QLabel("─" * 50)
        separator.setFont(QFont("Courier", 9))
        layout.addWidget(separator)

        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setFont(QFont("Courier", 10))
        self.text_display.setPlainText("(sem resultado de OCR ainda)")
        layout.addWidget(self.text_display)

        self.translation_display = QTextEdit()
        self.translation_display.setReadOnly(True)
        self.translation_display.setFont(QFont("Courier", 10))
        self.translation_display.setPlainText("(sem tradução ainda)")
        layout.addWidget(self.translation_display)

        self.image_label = QLabel("Imagem: -")
        self.image_label.setFont(QFont("Arial", 8))
        self.image_label.setWordWrap(True)
        layout.addWidget(self.image_label)

        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.copy_button = QPushButton("Copiar Texto")
        self.copy_button.setMaximumWidth(120)
        self.copy_button.clicked.connect(self._on_copy_text)
        button_layout.addWidget(self.copy_button)

        close_button = QPushButton("Fechar")
        close_button.setMaximumWidth(100)
        close_button.clicked.connect(self.close)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def _apply_cyberpunk_style(self) -> None:
        """Apply cyberpunk theme via QSS."""
        qss = """
        QDialog {
            background-color: #0B0F14;
            color: #FFFFFF;
        }

        QLabel {
            color: #FFFFFF;
        }

        QTextEdit {
            background-color: #0F1419;
            color: #00E5FF;
            border: 1px solid #00E5FF;
            border-radius: 4px;
            padding: 8px;
            font-family: Courier New, monospace;
        }

        QTextEdit:focus {
            border: 1px solid #A855F7;
        }

        QPushButton {
            background-color: #0F7FFF;
            color: #FFFFFF;
            border: 1px solid #00E5FF;
            border-radius: 4px;
            padding: 6px 12px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #00E5FF;
            color: #0B0F14;
        }

        QPushButton:pressed {
            background-color: #A855F7;
        }
        """
        self.setStyleSheet(qss)

    def update_result(self, result: OCRResult, translated_text: str | None = None) -> None:
        """Update window with new OCR result and optionally translated text."""
        translation = translated_text if translated_text is not None else result.translated_text
        self.text_display.setPlainText(result.text if result.text else "(sem texto detectado)")
        self.translation_display.setPlainText(translation or "(sem tradução ainda)")

        time_str = result.timestamp.strftime("%H:%M:%S")
        conf_str = f"{result.confidence * 100:.1f}%" if result.confidence > 0 else "N/A"
        self.meta_label.setText(f"{time_str} | Confiança: {conf_str}")

        image_name = Path(result.image_path).name
        self.image_label.setText(f"Imagem: {image_name}")

        logger.info("[DIAG] Janela de diagnóstico atualizada com resultado OCR")
        if translation:
            logger.info(f"[DIAG] Tradução exibida: {translation}")

    def show_no_result(self) -> None:
        """Show message when no OCR result is available."""
        self.text_display.setPlainText("(nenhum resultado OCR disponível)")
        self.translation_display.setPlainText("(sem tradução ainda)")
        self.meta_label.setText("Aguardando OCR...")
        self.image_label.setText("Imagem: -")

    def update_translation(self, translated_text: str) -> None:
        """Display translated text in the diagnostic window."""
        self.translation_display.setPlainText(translated_text or "(sem tradução ainda)")

    def _on_copy_text(self) -> None:
        """Copy extracted text to clipboard."""
        from PyQt6.QtWidgets import QApplication

        text = self.text_display.toPlainText()
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        logger.info("OCR text copied to clipboard")

        self.copy_button.setText("✓ Copiado")
        self.copy_button.setEnabled(False)

        from PyQt6.QtCore import QTimer

        QTimer.singleShot(2000, self._reset_copy_button)

    def _reset_copy_button(self) -> None:
        """Reset copy button state."""
        self.copy_button.setText("Copiar Texto")
        self.copy_button.setEnabled(True)


class OCRHistoryWindow(QDialog):
    """Window showing persisted OCR history."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("TraduzAI — Histórico OCR")
        self.setGeometry(120, 120, 560, 420)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)
        self._init_ui()
        self._apply_cyberpunk_style()

    def _init_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Histórico OCR")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(title)

        self.history_list = QListWidget()
        self.history_list.setAlternatingRowColors(True)
        self.history_list.setWordWrap(True)
        layout.addWidget(self.history_list)

        button_layout = QHBoxLayout()
        button_layout.addStretch()

        refresh_button = QPushButton("Atualizar")
        refresh_button.clicked.connect(self.refresh_history)
        button_layout.addWidget(refresh_button)

        close_button = QPushButton("Fechar")
        close_button.clicked.connect(self.close)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def _apply_cyberpunk_style(self) -> None:
        qss = """
        QDialog {
            background-color: #0B0F14;
            color: #FFFFFF;
        }

        QLabel {
            color: #FFFFFF;
        }

        QListWidget {
            background-color: #0F1419;
            color: #00E5FF;
            border: 1px solid #00E5FF;
            border-radius: 4px;
            padding: 8px;
        }

        QPushButton {
            background-color: #0F7FFF;
            color: #FFFFFF;
            border: 1px solid #00E5FF;
            border-radius: 4px;
            padding: 6px 12px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #00E5FF;
            color: #0B0F14;
        }
        """
        self.setStyleSheet(qss)

    def refresh_history(self) -> None:
        entries = load_ocr_history()
        self.history_list.clear()

        if not entries:
            self.history_list.addItem("Nenhum resultado salvo ainda")
            return

        for entry in reversed(entries):
            timestamp = entry.get("timestamp", "")
            text = entry.get("text", "")
            confidence = entry.get("confidence", 0.0)
            conf_str = f"{float(confidence) * 100:.1f}%" if float(confidence) > 0 else "N/A"
            item_text = f"{timestamp} | Confiança: {conf_str}\n{text or '(sem texto)'}"
            self.history_list.addItem(item_text)
