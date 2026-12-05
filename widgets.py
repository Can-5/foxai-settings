"""Kullanıcı arabirimi yapı taşları — Apple Liquid Glass token-driven.

Tüm renk/boşluk/tipografi theme.Tokens üzerinden; sayfalarda hardcoded hex YOK.
Frosted glass kartlar (#card), SettingRow, ToggleControl, SelectControl,
SliderControl, SpinControl, TextControl, ActionRow, SectionLabel, Divider, ScrollPage.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from theme import Tokens, app_font


# ──────────────────────────────────────────────────────────────
# Helper: dark mode detection from palette
# ──────────────────────────────────────────────────────────────

def _is_dark(widget: QWidget) -> bool:
    """Palette'ten dark mode mu diye bak."""
    pal = widget.palette()
    bg = pal.color(pal.ColorRole.Window)
    # Lightness < 128 ≈ dark
    return (bg.red() * 0.299 + bg.green() * 0.587 + bg.blue() * 0.114) < 128


# ──────────────────────────────────────────────────────────────
# SettingRow — tek ayar satırı (başlık + açıklama + kontrol)
# ──────────────────────────────────────────────────────────────

class SettingRow(QWidget):
    """Tek bir ayar satırı: sol tarafta başlık/açıklama, sağda kontrol."""

    def __init__(self, title: str, desc: str, control: QWidget, parent=None):
        super().__init__(parent)
        self.setObjectName("settingRow")
        self._control = control
        self._dark = _is_dark(self)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(Tokens.SPACE["4"], Tokens.SPACE["3"], Tokens.SPACE["4"], Tokens.SPACE["3"])
        lay.setSpacing(Tokens.SPACE["4"])

        # Sol: bilgi
        info = QWidget()
        ilay = QVBoxLayout(info)
        ilay.setContentsMargins(0, 0, 0, 0)
        ilay.setSpacing(Tokens.SPACE["1"])

        t = QLabel(title)
        t.setObjectName("rowTitle")
        t.setFont(app_font("subheadline"))
        self._apply_label_style(t, Tokens.text_primary(self._dark))

        d = QLabel(desc)
        d.setObjectName("rowDesc")
        d.setFont(app_font("caption1"))
        d.setWordWrap(True)
        self._apply_label_style(d, Tokens.text_tertiary(self._dark))

        ilay.addWidget(t)
        ilay.addWidget(d)

        lay.addWidget(info, 1)
        lay.addWidget(control, 0, Qt.AlignmentFlag.AlignVCenter)

    def _apply_label_style(self, lbl: QWidget, color: str) -> None:
        lbl.setStyleSheet(f"""
            color: {color};
            background: transparent;
        """)

    def set_selected(self, selected: bool) -> None:
        """Satır vurgulama (örn. klavye navigasyonunda)."""
        if selected:
            bg = Tokens.bg_overlay(self._dark)
            self.setStyleSheet(f"""
                background: {bg};
                border-radius: {Tokens.RADIUS["md"]}px;
            """)
        else:
            self.setStyleSheet(f"background: transparent; border-radius: {Tokens.RADIUS['md']}px;")


# ──────────────────────────────────────────────────────────────
# Card — frosted glass içerik kartı
# ──────────────────────────────────────────────────────────────

class Card(QFrame):
    """Frosted glass içerik kartı (#card). İçerik alanı .content altına eklenir."""

    def __init__(self, title: str = "", desc: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self._dark = _is_dark(self)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(Tokens.SPACE["5"], Tokens.SPACE["5"], Tokens.SPACE["5"], Tokens.SPACE["5"])
        lay.setSpacing(Tokens.SPACE["3"])

        if title:
            t = QLabel(title)
            t.setObjectName("cardTitle")
            t.setFont(app_font("subheadline"))
            self._apply_label_style(t, Tokens.text_primary(self._dark))
            lay.addWidget(t)

        if desc:
            d = QLabel(desc)
            d.setObjectName("cardDesc")
            d.setFont(app_font("footnote"))
            d.setWordWrap(True)
            self._apply_label_style(d, Tokens.text_tertiary(self._dark))
            lay.addWidget(d)

        self.content = QWidget()
        self.content_lay = QVBoxLayout(self.content)
        self.content_lay.setContentsMargins(0, Tokens.SPACE["3"], 0, 0)
        self.content_lay.setSpacing(Tokens.SPACE["3"])
        lay.addWidget(self.content)

    def _apply_label_style(self, lbl: QWidget, color: str) -> None:
        lbl.setStyleSheet(f"color: {color}; background: transparent;")

    def add_widget(self, widget: QWidget) -> None:
        self.content_lay.addWidget(widget)

    def add_stretch(self) -> None:
        self.content_lay.addStretch()

    def add_layout(self, layout: QVBoxLayout) -> None:
        self.content_lay.addLayout(layout)


# ──────────────────────────────────────────────────────────────
# SectionLabel — bölüm başlığı
# ──────────────────────────────────────────────────────────────

class SectionLabel(QWidget):
    """Bölüm başlığı (uppercase, tracking geniş)."""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self._dark = _is_dark(self)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, Tokens.SPACE["3"], 0, Tokens.SPACE["1"])
        lbl = QLabel(text)
        lbl.setObjectName("sectionLabel")
        lbl.setFont(app_font("caption2"))
        lbl.setStyleSheet(f"""
            color: {Tokens.text_tertiary(self._dark)};
            background: transparent;
        """)
        lay.addWidget(lbl)


# ──────────────────────────────────────────────────────────────
# Divider — hairline ayırıcı
# ──────────────────────────────────────────────────────────────

class Divider(QFrame):
    """1px hairline ayırıcı."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("divider")
        self.setFixedHeight(1)


# ──────────────────────────────────────────────────────────────
# ScrollPage — kaydıralı ayar sayfası kapsayıcısı
# ──────────────────────────────────────────────────────────────

class ScrollPage(QScrollArea):
    """Kaydıralı bir ayar sayfası. .lay içine widget ekle."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        container.setObjectName("pageContainer")
        container.setStyleSheet("background: transparent;")
        self.lay = QVBoxLayout(container)
        self.lay.setContentsMargins(Tokens.SPACE["8"], Tokens.SPACE["6"], Tokens.SPACE["8"], Tokens.SPACE["6"])
        self.lay.setSpacing(Tokens.SPACE["6"])
        self.setWidget(container)


# ──────────────────────────────────────────────────────────────
# Kontrol öğeleri — Token-aware
# ──────────────────────────────────────────────────────────────

class ToggleControl(QCheckBox):
    """Switch-style toggle. toggled_value(bool) sinyali verir."""

    toggled_value = pyqtSignal(bool)

    def __init__(self, checked: bool = False, parent=None):
        super().__init__(parent)
        self.setObjectName("toggle")
        self.setChecked(checked)
        self.toggled.connect(self.toggled_value.emit)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class SelectControl(QComboBox):
    """ComboBox seçici. changed(value) sinyali verir."""

    changed = pyqtSignal(object)

    def __init__(self, items: list[tuple[str, object]], value: object, parent=None):
        super().__init__(parent)
        self._map: dict[str, object] = {}
        for label, val in items:
            self.addItem(label)
            self._map[label] = val
        self._select_value(value)
        self.currentIndexChanged.connect(self._on_change)

    def _select_value(self, value: object) -> None:
        for label, val in self._map.items():
            if val == value:
                self.setCurrentText(label)
                return
        if self.count():
            self.setCurrentIndex(0)

    def _on_change(self, index: int) -> None:
        label = self.itemText(index)
        self.changed.emit(self._map.get(label))

    def value(self) -> object:
        label = self.currentText()
        return self._map.get(label)


class SliderControl(QWidget):
    """Slider + değer etiketi. changed(int) sinyali verir."""

    changed = pyqtSignal(int)

    def __init__(
        self,
        minimum: int = 0,
        maximum: int = 100,
        value: int = 50,
        unit: str = "",
        parent=None,
    ):
        super().__init__(parent)
        self._unit = unit
        self._dark = _is_dark(self)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(Tokens.SPACE["3"])

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(minimum, maximum)
        self.slider.setValue(value)
        self.slider.valueChanged.connect(self.changed.emit)
        lay.addWidget(self.slider, 1)

        self.value_label = QLabel(f"{value}{unit}")
        self.value_label.setFixedWidth(48)
        self.value_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        self.value_label.setFont(app_font("caption1"))
        self.value_label.setStyleSheet(f"""
            color: {Tokens.text_tertiary(self._dark)};
            background: transparent;
        """)
        self.slider.valueChanged.connect(
            lambda v: self.value_label.setText(f"{v}{unit}")
        )
        lay.addWidget(self.value_label, 0)

    def value(self) -> int:
        return self.slider.value()


class SpinControl(QSpinBox):
    """SpinBox — ok butonları gizli."""

    def __init__(
        self,
        minimum: int = 0,
        maximum: int = 9999,
        value: int = 0,
        parent=None,
    ):
        super().__init__(parent)
        self.setRange(minimum, maximum)
        self.setValue(value)
        self.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.setFont(app_font("body"))


class TextControl(QWidget):
    """LineEdit sarmalayıcı. changed(str) sinyali verir."""

    changed = pyqtSignal(str)

    def __init__(self, text: str = "", placeholder: str = "", parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.edit = QLineEdit(text)
        self.edit.setPlaceholderText(placeholder)
        self.edit.setFont(app_font("body"))
        self.edit.textChanged.connect(self.changed.emit)
        lay.addWidget(self.edit)

    def value(self) -> str:
        return self.edit.text()


class ActionRow(QWidget):
    """Sağda bir eylem butonu olan ayar satırı. clicked() sinyali verir."""

    clicked = pyqtSignal()

    def __init__(
        self, title: str, desc: str, button_text: str = "Değiştir", parent=None
    ):
        super().__init__(parent)
        self._dark = _is_dark(self)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(Tokens.SPACE["4"], Tokens.SPACE["3"], Tokens.SPACE["4"], Tokens.SPACE["3"])
        lay.setSpacing(Tokens.SPACE["4"])

        info = QWidget()
        ilay = QVBoxLayout(info)
        ilay.setContentsMargins(0, 0, 0, 0)
        ilay.setSpacing(Tokens.SPACE["1"])

        t = QLabel(title)
        t.setFont(app_font("subheadline"))
        t.setStyleSheet(f"color: {Tokens.text_primary(self._dark)}; background: transparent;")

        d = QLabel(desc)
        d.setFont(app_font("caption1"))
        d.setWordWrap(True)
        d.setStyleSheet(f"color: {Tokens.text_tertiary(self._dark)}; background: transparent;")

        ilay.addWidget(t)
        ilay.addWidget(d)

        self.btn = QPushButton(button_text)
        self.btn.setObjectName("ghost")
        self.btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn.clicked.connect(self.clicked.emit)

        lay.addWidget(info, 1)
        lay.addWidget(self.btn, 0)