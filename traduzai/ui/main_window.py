from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRect, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from traduzai.config import APP_NAME, ASSETS_DIR


@dataclass(frozen=True)
class UIAssets:
    moon: Path | None = None
    rebecca: Path | None = None
    lucy: Path | None = None
    concept: Path | None = None


def discover_ui_assets() -> UIAssets:
    """Find optional visual references extracted from the inspiration ZIP."""
    reference_root = ASSETS_DIR / "ui_references"
    if not reference_root.exists():
        return UIAssets()

    files = [path for path in reference_root.rglob("*") if path.is_file()]

    def find(name_part: str) -> Path | None:
        """Find the reference image for a character.

        Usa `startswith` no nome do arquivo (não `in`) porque os nomes
        de arquivo são frases descritivas que citam as DUAS personagens
        (ex: o arquivo da Lucy se chama "Lucy que vai aparecer junto da
        rebecca..."). Uma busca por substring simples ("rebecca" in
        nome) batia no arquivo errado. Ambos os arquivos começam pelo
        nome da própria personagem, então startswith resolve a
        ambiguidade sem precisar renomear nada.
        """
        lowered = name_part.lower()
        for path in files:
            if path.stem.lower().startswith(lowered) and path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                return path
        return None

    return UIAssets(
        moon=find("lua"),
        rebecca=find("rebecca"),
        lucy=find("lucy"),
        concept=find("gemini"),
    )


class ScanlineOverlay(QWidget):
    """Lightweight scanline layer for the home screen."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._offset = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(80)

    def _tick(self) -> None:
        self._offset = (self._offset + 1) % 12
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setPen(QPen(QColor(0, 229, 255, 24), 1))
        for y in range(self._offset, self.height(), 12):
            painter.drawLine(0, y, self.width(), y)


class HudFrame(QFrame):
    """Reusable dark neon frame used by panels."""

    def __init__(self, title: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("HudFrame")
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        if title:
            label = QLabel(title)
            label.setObjectName("HudTitle")
            layout.addWidget(label)


class AssetLabel(QLabel):
    """Image label that scales while preserving aspect ratio."""

    def __init__(self, image_path: Path | None, fallback_text: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._source = QPixmap(str(image_path)) if image_path and image_path.exists() else QPixmap()
        self._fallback_text = fallback_text
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(220, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        if self._source.isNull():
            self.setText(fallback_text)

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().resizeEvent(event)
        if self._source.isNull():
            return
        pixmap = self._source.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.setPixmap(pixmap)


class CharacterPanel(HudFrame):
    def __init__(
        self,
        name: str,
        image_path: Path | None,
        parent: QWidget | None = None,
        role: str | None = None,
    ) -> None:
        super().__init__(name.upper(), parent)
        self.setObjectName("CharacterPanel")

        image = AssetLabel(image_path, name)
        image.setObjectName("CharacterImage")
        self.layout().addWidget(image, 1)

        if role:
            role_label = QLabel(role)
            role_label.setObjectName("CharacterRole")
            role_label.setWordWrap(True)
            self.layout().addWidget(role_label)


class RebeccaPanel(CharacterPanel):
    def __init__(self, image_path: Path | None, parent: QWidget | None = None) -> None:
        super().__init__("Rebecca", image_path, parent)


class LucyPanel(CharacterPanel):
    def __init__(self, image_path: Path | None, parent: QWidget | None = None) -> None:
        super().__init__("Lucy", image_path, parent)


class StatusPanel(HudFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("SYSTEM STATUS", parent)
        self.indicators: dict[str, QLabel] = {}
        for label, value in (
            ("OCR", "READY"),
            ("TRANSLATION", "READY"),
            ("OVERLAY", "STANDBY"),
            ("BACKEND", "STARTING"),
        ):
            row = QLabel(f"{label:<12} {value}")
            row.setObjectName("StatusRow")
            self.layout().addWidget(row)
            self.indicators[label] = row

        self._blink = False
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._pulse)
        self._timer.start(700)

    def _pulse(self) -> None:
        self._blink = not self._blink
        color = "#8CFF3D" if self._blink else "#00E5FF"
        self.indicators["BACKEND"].setStyleSheet(f"color: {color};")

    def set_status(self, key: str, value: str) -> None:
        label = self.indicators.get(key.upper())
        if label:
            label.setText(f"{key.upper():<12} {value.upper()}")


class NavigationPanel(HudFrame):
    start_translation = pyqtSignal()
    open_ocr_diagnostic = pyqtSignal()
    open_history = pyqtSignal()
    open_settings = pyqtSignal()
    exit_requested = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("OPERATIONS", parent)
        self.buttons: dict[str, QPushButton] = {}
        button_specs = (
            ("START TRANSLATION", self.start_translation),
            ("OCR DIAGNOSTIC", self.open_ocr_diagnostic),
            ("HISTORY", self.open_history),
            ("SETTINGS", self.open_settings),
            ("EXIT", self.exit_requested),
        )
        for text, signal in button_specs:
            button = QPushButton(text)
            button.setObjectName("NavButton")
            button.setMinimumHeight(44)
            button.clicked.connect(signal.emit)
            self.layout().addWidget(button)
            self.buttons[text] = button
        self.layout().addStretch(1)


class OverlayWindow(QWidget):
    """Base class for future translation/OCR/status overlays."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)


class TranslationOverlay(OverlayWindow):
    pass


class OCROverlay(OverlayWindow):
    pass


class StatusOverlay(OverlayWindow):
    pass


class MoonBackdrop(QWidget):
    def __init__(self, image_path: Path | None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._moon = QPixmap(str(image_path)) if image_path and image_path.exists() else QPixmap()
        self.setMinimumSize(360, 360)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(3, 8, 12))
        gradient.setColorAt(0.5, QColor(7, 18, 22))
        gradient.setColorAt(1, QColor(5, 4, 10))
        painter.fillRect(self.rect(), gradient)

        if not self._moon.isNull():
            target = self.rect().adjusted(20, 10, -20, -10)
            pixmap = self._moon.scaled(
                target.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = (self.width() - pixmap.width()) // 2
            y = (self.height() - pixmap.height()) // 2
            painter.setOpacity(0.78)
            painter.drawPixmap(x, y, pixmap)
            painter.setOpacity(1.0)

        pen = QPen(QColor(0, 229, 255, 110), 1)
        painter.setPen(pen)
        for inset in (18, 34, 50):
            painter.drawRect(self.rect().adjusted(inset, inset, -inset, -inset))


class CentralPanel(HudFrame):
    def __init__(self, assets: UIAssets, parent: QWidget | None = None) -> None:
        super().__init__("TACTICAL TRANSLATION CORE", parent)
        self.setObjectName("CentralPanel")
        self.moon = MoonBackdrop(assets.moon)
        self.layout().addWidget(self.moon, 1)

        telemetry = QLabel("OCR -> TRANSLATOR -> UI LINK VERIFIED")
        telemetry.setObjectName("Telemetry")
        telemetry.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout().addWidget(telemetry)


class HomePage(QWidget):
    def __init__(self, assets: UIAssets, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.assets = assets

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 14)
        root.setSpacing(12)

        header = QHBoxLayout()
        logo = QLabel("TRADUZ AI")
        logo.setObjectName("Logo")
        subtitle = QLabel("NETRUNNER OCR TRANSLATION SUITE")
        subtitle.setObjectName("Subtitle")
        header.addWidget(logo)
        header.addStretch(1)
        header.addWidget(subtitle)
        root.addLayout(header)

        body = QHBoxLayout()
        body.setSpacing(14)

        self.rebecca_panel = RebeccaPanel(assets.rebecca)
        self.navigation_panel = NavigationPanel()
        self.central_panel = CentralPanel(assets)
        self.lucy_panel = LucyPanel(assets.lucy)

        left_stack = QVBoxLayout()
        left_stack.addWidget(self.rebecca_panel, 1)
        left_stack.addWidget(self.navigation_panel)

        left_widget = QWidget()
        left_widget.setLayout(left_stack)

        body.addWidget(left_widget, 3)
        body.addWidget(self.central_panel, 4)
        body.addWidget(self.lucy_panel, 3)
        root.addLayout(body, 1)

        self.status_panel = StatusPanel()
        root.addWidget(self.status_panel)


class TraduzAIMainWindow(QMainWindow):
    def __init__(self, assets: UIAssets | None = None) -> None:
        super().__init__()
        self.assets = assets or discover_ui_assets()
        self.tray = None
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(1180, 720)
        self.resize(1600, 900)

        self.stack = QStackedWidget()
        self.home = HomePage(self.assets)
        self.stack.addWidget(self.home)
        self.setCentralWidget(self.stack)

        self.scanlines = ScanlineOverlay(self)
        self.scanlines.raise_()

        self._wire_home_actions()
        self._apply_style()
        self._fade_in()

    def bind_tray(self, tray: object) -> None:
        self.tray = tray
        pipeline = getattr(tray, "pipeline", None)
        if pipeline is not None:
            pipeline.ready.connect(self._on_backend_ready)
            pipeline.initialization_failed.connect(self._on_backend_failed)
            if pipeline.is_ready:
                self._on_backend_ready()
            elif pipeline.initialization_error is not None:
                self._on_backend_failed(pipeline.initialization_error)
        else:
            self._on_backend_ready()

    def _on_backend_ready(self) -> None:
        self.home.status_panel.set_status("BACKEND", "READY")

    def _on_backend_failed(self, _error: str) -> None:
        self.home.status_panel.set_status("BACKEND", "OFFLINE")

    def _wire_home_actions(self) -> None:
        nav = self.home.navigation_panel
        nav.start_translation.connect(self._start_translation)
        nav.open_ocr_diagnostic.connect(self._open_ocr_diagnostic)
        nav.open_history.connect(self._open_history)
        nav.open_settings.connect(self._open_settings)
        nav.exit_requested.connect(QApplication.instance().quit)

    def _call_tray(self, method_name: str) -> bool:
        method: Callable[[], None] | None = getattr(self.tray, method_name, None) if self.tray else None
        if method is None:
            return False
        method()
        return True

    def _start_translation(self) -> None:
        """Esconde a MainWindow e abre o seletor de região.

        Antes existiam dois botões ("Start Translation" e "Select
        Region") fazendo exatamente a mesma coisa, e a janela ficava
        por cima da tela que o usuário queria traduzir. Agora só existe
        um botão, e a janela sai do caminho antes de abrir o seletor —
        ela não reaparece sozinha depois (fica disponível pelo ícone da
        bandeja) para não voltar a atrapalhar a captura seguinte.
        """
        self.home.status_panel.set_status("OVERLAY", "ARMED")
        self.home.status_panel.set_status("OCR", "SELECTING")
        self.hide()
        if not self._call_tray("_on_test_region_selector"):
            self.home.status_panel.set_status("OCR", "TRAY OFFLINE")
            self.show()  # nada foi disparado - não deixa o usuário com a janela sumida à toa

    def _open_ocr_diagnostic(self) -> None:
        self.home.status_panel.set_status("OCR", "DIAGNOSTIC")
        self._call_tray("_on_open_ocr_diagnostic")

    def _open_history(self) -> None:
        self.home.status_panel.set_status("TRANSLATION", "HISTORY")
        self._call_tray("_on_open_ocr_history")

    def _open_settings(self) -> None:
        self.home.status_panel.set_status("OVERLAY", "SETTINGS QUEUED")

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().resizeEvent(event)
        self.scanlines.setGeometry(self.rect())

    def _fade_in(self) -> None:
        effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(effect)
        self._intro_animation = QPropertyAnimation(effect, b"opacity", self)
        self._intro_animation.setDuration(520)
        self._intro_animation.setStartValue(0.0)
        self._intro_animation.setEndValue(1.0)
        self._intro_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._intro_animation.start()

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background: #03070A;
                color: #E8FBFF;
                font-family: Consolas, Courier New, monospace;
                letter-spacing: 0px;
            }
            QLabel#Logo {
                color: #00E5FF;
                font-size: 34px;
                font-weight: 900;
            }
            QLabel#Subtitle {
                color: #8CFF3D;
                font-size: 13px;
                font-weight: 700;
            }
            QFrame#HudFrame, QFrame#CharacterPanel, QFrame#CentralPanel {
                background: rgba(6, 15, 20, 210);
                border: 1px solid #00E5FF;
                border-radius: 6px;
            }
            QLabel#HudTitle {
                color: #FF3DAE;
                font-size: 12px;
                font-weight: 800;
            }
            QLabel#CharacterRole, QLabel#StatusRow, QLabel#Telemetry {
                color: #B7FFF8;
                font-size: 12px;
            }
            QLabel#CharacterImage {
                background: rgba(0, 229, 255, 18);
                border: 1px solid rgba(140, 255, 61, 130);
                border-radius: 4px;
            }
            QPushButton#NavButton {
                background: rgba(0, 229, 255, 26);
                color: #E8FBFF;
                border: 1px solid #8CFF3D;
                border-radius: 4px;
                padding: 8px 12px;
                font-size: 13px;
                font-weight: 800;
                text-align: left;
            }
            QPushButton#NavButton:hover {
                background: rgba(255, 61, 174, 60);
                border: 1px solid #FF3DAE;
                color: #FFFFFF;
            }
            QPushButton#NavButton:pressed {
                background: rgba(140, 255, 61, 70);
                color: #03070A;
            }
            """
        )
