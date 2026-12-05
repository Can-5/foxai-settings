"""FoxAI Settings tema — Apple Liquid Glass / macOS Tahoe stili.

Semantic color tokens, frosted glass, SF Pro, spring motion.
Light & dark mode via QPalette; frosted glass only where layers overlap.
Accent: system blue (#007aff). No hardcoded hex in pages.
Yön gerekçesi: SPEC v2.0 / DESIGN.md
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QColor, QPalette, QFont, QFontDatabase
from PyQt6.QtWidgets import QApplication, QWidget


# ──────────────────────────────────────────────────────────────
# Semantic Color Tokens (Apple HIG aligned)
# ──────────────────────────────────────────────────────────────

# Accent — system blue, reserved for interactive elements only
ACCENT = "#007aff"
ACCENT_HOVER = "#0066cc"
ACCENT_ACTIVE = "#0052a3"
ACCENT_DISABLED = "#5a9fff"

# Semantic background layers (light → dark elevation)
BG_BASE = "#f5f5f7"           # window / page ground (light mode)
BG_ELEVATED = "#ffffff"       # cards, sheets, popovers
BG_OVERLAY = "rgba(255,255,255,0.8)"  # frosted glass (light)

# Dark mode equivalents (auto via palette)
BG_BASE_DARK = "#1d1d1f"
BG_ELEVATED_DARK = "#2c2c2e"
BG_OVERLAY_DARK = "rgba(28,28,30,0.85)"

# Separators — hairline only
SEPARATOR = "rgba(0,0,0,0.12)"      # light
SEPARATOR_DARK = "rgba(255,255,255,0.1)"

# Text — semantic, WCAG AA compliant
TEXT_PRIMARY = "#1d1d1f"           # label color
TEXT_SECONDARY = "#6e6e73"         # secondaryLabel
TEXT_TERTIARY = "#8e8e93"          # tertiaryLabel
TEXT_QUATERNARY = "#a1a1a6"        # quaternaryLabel
TEXT_ON_ACCENT = "#ffffff"         # on accent buttons

TEXT_PRIMARY_DARK = "#f5f5f7"
TEXT_SECONDARY_DARK = "#98989d"
TEXT_TERTIARY_DARK = "#8e8e93"
TEXT_QUATERNARY_DARK = "#6e6e73"

# System semantic colors (feedback states)
DANGER = "#ff3b30"
DANGER_HOVER = "#cc2e26"
DANGER_BG = "rgba(255,59,48,0.12)"

SUCCESS = "#30d158"
SUCCESS_HOVER = "#28a844"
SUCCESS_BG = "rgba(48,209,88,0.12)"

WARNING = "#ff9f0a"
WARNING_HOVER = "#cc7f08"
WARNING_BG = "rgba(255,159,10,0.12)"

# Focus ring — visible, accessible
FOCUS_RING = "rgba(0,122,255,0.4)"
FOCUS_RING_WIDTH = 3

# ──────────────────────────────────────────────────────────────
# Typography — SF Pro system font stack with negative tracking
# ──────────────────────────────────────────────────────────────

# Font family resolution: SF Pro → system UI → fallbacks
_FONT_STACK = [
    "SF Pro Display", "SF Pro Text", ".AppleSystemUIFont",
    "system-ui", "-apple-system", "BlinkMacSystemFont",
    "Segoe UI", "Roboto", "Helvetica Neue", "Arial", "sans-serif",
]
_FONT_MONO = [
    "SF Mono", "Menlo", "Monaco", "Consolas",
    "Liberation Mono", "monospace",
]

# Type scale — 4pt baseline, clamp line heights
# (size, weight, letter-spacing px, line-height)
TYPE_SCALE = {
    "largeTitle": (34, 700, -0.5, 1.20),   # page hero
    "title1": (28, 700, -0.3, 1.22),
    "title2": (22, 700, -0.2, 1.25),
    "title3": (20, 600, -0.1, 1.25),
    "headline": (17, 600, -0.1, 1.28),      # section headers
    "body": (15, 400, 0.0, 1.40),           # body text
    "callout": (15, 400, 0.0, 1.40),        # prominent body
    "subheadline": (13, 400, 0.0, 1.42),    # card titles
    "footnote": (12, 400, 0.0, 1.45),       # hints, captions
    "caption1": (11, 400, 0.0, 1.45),
    "caption2": (10, 400, 0.0, 1.50),
    "mono": (12, 400, 0.0, 1.50),           # code, terminal
}

# ──────────────────────────────────────────────────────────────
# Spacing — 8pt grid, 4pt half-step
# ──────────────────────────────────────────────────────────────

SPACE = {
    "0": 0,
    "1": 4,
    "2": 8,
    "3": 12,
    "4": 16,
    "5": 20,
    "6": 24,
    "7": 28,
    "8": 32,
    "10": 40,
    "12": 48,
    "16": 64,
}

RADIUS = {
    "xs": 4,
    "sm": 6,
    "md": 10,
    "lg": 14,
    "xl": 18,
    "full": 9999,
}

# ──────────────────────────────────────────────────────────────
# Motion — spring physics (damping=0.85, response=0.35)
# ──────────────────────────────────────────────────────────────

SPRING_DAMPING = 0.85
SPRING_RESPONSE = 0.35  # seconds

def spring_animation(widget: QWidget, prop: bytes, end_val: float, duration_ms: int = 350) -> QPropertyAnimation:
    """Apple-style spring animation for widget properties."""
    anim = QPropertyAnimation(widget, prop)
    anim.setDuration(duration_ms)
    anim.setEndValue(end_val)
    # Qt doesn't have native spring; approximate with OutCubic
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    return anim


# ──────────────────────────────────────────────────────────────
# Palette setup — Light & Dark mode via QPalette
# ──────────────────────────────────────────────────────────────

def setup_palette(app: QApplication, dark: bool = False) -> None:
    """Configure QApplication palette for light/dark mode."""
    pal = QPalette()

    if dark:
        # ── Dark mode ──
        pal.setColor(QPalette.ColorRole.Window, QColor(BG_BASE_DARK))
        pal.setColor(QPalette.ColorRole.WindowText, QColor(TEXT_PRIMARY_DARK))
        pal.setColor(QPalette.ColorRole.Base, QColor(BG_ELEVATED_DARK))
        pal.setColor(QPalette.ColorRole.AlternateBase, QColor("#3a3a3c"))
        pal.setColor(QPalette.ColorRole.ToolTipBase, QColor(BG_OVERLAY_DARK))
        pal.setColor(QPalette.ColorRole.ToolTipText, QColor(TEXT_PRIMARY_DARK))
        pal.setColor(QPalette.ColorRole.Text, QColor(TEXT_PRIMARY_DARK))
        pal.setColor(QPalette.ColorRole.Button, QColor(BG_ELEVATED_DARK))
        pal.setColor(QPalette.ColorRole.ButtonText, QColor(TEXT_PRIMARY_DARK))
        pal.setColor(QPalette.ColorRole.BrightText, QColor(ACCENT))
        pal.setColor(QPalette.ColorRole.Link, QColor(ACCENT))
        pal.setColor(QPalette.ColorRole.Highlight, QColor(ACCENT))
        pal.setColor(QPalette.ColorRole.HighlightedText, QColor(TEXT_ON_ACCENT))
        pal.setColor(QPalette.ColorRole.PlaceholderText, QColor(TEXT_QUATERNARY_DARK))
    else:
        # ── Light mode ──
        pal.setColor(QPalette.ColorRole.Window, QColor(BG_BASE))
        pal.setColor(QPalette.ColorRole.WindowText, QColor(TEXT_PRIMARY))
        pal.setColor(QPalette.ColorRole.Base, QColor(BG_ELEVATED))
        pal.setColor(QPalette.ColorRole.AlternateBase, QColor("#e8e8ed"))
        pal.setColor(QPalette.ColorRole.ToolTipBase, QColor("#fffff0"))
        pal.setColor(QPalette.ColorRole.ToolTipText, QColor(TEXT_PRIMARY))
        pal.setColor(QPalette.ColorRole.Text, QColor(TEXT_PRIMARY))
        pal.setColor(QPalette.ColorRole.Button, QColor(BG_ELEVATED))
        pal.setColor(QPalette.ColorRole.ButtonText, QColor(TEXT_PRIMARY))
        pal.setColor(QPalette.ColorRole.BrightText, QColor(ACCENT))
        pal.setColor(QPalette.ColorRole.Link, QColor(ACCENT))
        pal.setColor(QPalette.ColorRole.Highlight, QColor(ACCENT))
        pal.setColor(QPalette.ColorRole.HighlightedText, QColor(TEXT_ON_ACCENT))
        pal.setColor(QPalette.ColorRole.PlaceholderText, QColor(TEXT_QUATERNARY))

    app.setPalette(pal)


def install_fonts() -> None:
    """Register SF Pro if bundled; otherwise rely on system stack."""
    # If you ship SF Pro .ttf in resources/fonts/, register here:
    # QFontDatabase.addApplicationFont(":/fonts/SF-Pro-Display-Regular.otf")
    # QFontDatabase.addApplicationFont(":/fonts/SF-Pro-Text-Regular.otf")
    pass


def app_font(role: str = "body") -> QFont:
    """Return QFont for a semantic type role."""
    size, weight, ls, lh = TYPE_SCALE.get(role, TYPE_SCALE["body"])
    fam = ",".join(_FONT_STACK)
    f = QFont(fam, size, weight)
    f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, ls)
    # Qt doesn't expose line-height directly; use stylesheet for that
    return f


def mono_font(role: str = "mono") -> QFont:
    size, weight, ls, _ = TYPE_SCALE.get(role, TYPE_SCALE["mono"])
    fam = ",".join(_FONT_MONO)
    f = QFont(fam, size, weight)
    f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, ls)
    f.setStyleHint(QFont.StyleHint.Monospace)
    return f


# ──────────────────────────────────────────────────────────────
# Stylesheet — Token-driven, no hardcoded hex in pages
# ──────────────────────────────────────────────────────────────

def stylesheet(dark: bool = False) -> str:
    """Generate full application stylesheet from tokens."""
    # Resolve mode-dependent tokens
    bg_base = BG_BASE_DARK if dark else BG_BASE
    bg_elev = BG_ELEVATED_DARK if dark else BG_ELEVATED
    bg_overlay = BG_OVERLAY_DARK if dark else BG_OVERLAY
    sep = SEPARATOR_DARK if dark else SEPARATOR
    txt_pri = TEXT_PRIMARY_DARK if dark else TEXT_PRIMARY
    txt_sec = TEXT_SECONDARY_DARK if dark else TEXT_SECONDARY
    txt_ter = TEXT_TERTIARY_DARK if dark else TEXT_TERTIARY
    txt_qua = TEXT_QUATERNARY_DARK if dark else TEXT_QUATERNARY
    focus = FOCUS_RING
    fr = FOCUS_RING_WIDTH

    # Font CSS
    font_stack = ", ".join(f'"{f}"' for f in _FONT_STACK)
    mono_stack = ", ".join(f'"{f}"' for f in _FONT_MONO)

    return f"""
/* ─── Global ─── */
QWidget {{
    background: {bg_base};
    color: {txt_pri};
    font-family: {font_stack};
    font-size: 15px;
    selection-background-color: {ACCENT};
    selection-color: {TEXT_ON_ACCENT};
}}

QLabel {{
    background: transparent;
    color: {txt_pri};
}}

/* ─── Scrollbars ─── */
QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {sep};
    min-height: 48px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical:hover {{
    background: {txt_ter};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

/* ─── Sidebar ─── */
QFrame#sidebar {{
    background: {bg_elev};
    border-right: 1px solid {sep};
    min-width: 260px;
    max-width: 260px;
}}
QLabel#appTitle {{
    color: {txt_pri};
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.5px;
}}
QLabel#appSubtitle {{
    color: {txt_ter};
    font-size: 11px;
    font-weight: 400;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}

QPushButton#navItem {{
    background: transparent;
    border: none;
    border-left: 3px solid transparent;
    border-radius: 8px;
    text-align: left;
    padding: 12px 16px;
    font-size: 15px;
    font-weight: 500;
    color: {txt_sec};
    margin: 4px 12px;
    letter-spacing: -0.1px;
}}
QPushButton#navItem:hover {{
    background: {bg_overlay};
    color: {txt_pri};
}}
QPushButton#navItem:checked {{
    background: {bg_overlay};
    color: {ACCENT};
    border-left: 3px solid {ACCENT};
    font-weight: 600;
}}
QPushButton#navItem:checked:hover {{
    background: {bg_overlay};
    color: {ACCENT};
}}
QPushButton#navItem:focus {{
    border-left: 3px solid {ACCENT};
    outline: none;
}}

/* ─── Content Frame ─── */
QFrame#contentFrame {{
    background: {bg_base};
}}
QLabel#pageTitle {{
    color: {txt_pri};
    font-size: 34px;
    font-weight: 700;
    letter-spacing: -0.5px;
}}
QLabel#pageDesc {{
    color: {txt_sec};
    font-size: 15px;
    font-weight: 400;
}}

/* ─── Frosted Glass Cards ─── */
QFrame#card {{
    background: {bg_overlay};
    border: 1px solid {sep};
    border-radius: 14px;
}}
QLabel#cardTitle {{
    color: {txt_pri};
    font-size: 15px;
    font-weight: 600;
    letter-spacing: -0.1px;
}}
QLabel#cardDesc {{
    color: {txt_ter};
    font-size: 13px;
    font-weight: 400;
}}

/* ─── Section Labels ─── */
QLabel#sectionLabel {{
    color: {txt_qua};
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding-top: 8px;
}}

/* ─── Dividers ─── */
QFrame#divider {{
    background: {sep};
    max-height: 1px;
    border: none;
}}

/* ─── Hints / Footnotes ─── */
QLabel#hint {{
    color: {txt_ter};
    font-size: 12px;
    font-weight: 400;
}}

/* ─── Toggle (Switch) ─── */
QCheckBox#toggle::indicator {{
    width: 44px;
    height: 26px;
    border-radius: 13px;
    background: {txt_qua};
    border: none;
}}
QCheckBox#toggle::indicator:checked {{
    background: {ACCENT};
}}
QCheckBox#toggle::indicator:unchecked:hover {{
    background: {txt_ter};
}}
QCheckBox#toggle::indicator:checked:hover {{
    background: {ACCENT_HOVER};
}}
QCheckBox#toggle::indicator:focus {{
    border: {fr}px solid {focus};
}}

/* ─── ComboBox ─── */
QComboBox {{
    background: {bg_elev};
    border: 1px solid {sep};
    border-radius: 8px;
    padding: 10px 14px;
    color: {txt_pri};
    min-height: 40px;
    font-size: 15px;
}}
QComboBox:hover {{
    border-color: {ACCENT};
}}
QComboBox:focus {{
    border: 2px solid {ACCENT};
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox QAbstractItemView {{
    background: {bg_elev};
    border: 1px solid {sep};
    border-radius: 8px;
    selection-background-color: {ACCENT};
    selection-color: {TEXT_ON_ACCENT};
    color: {txt_pri};
    padding: 6px;
    outline: none;
}}

/* ─── SpinBox ─── */
QSpinBox, QDoubleSpinBox {{
    background: {bg_elev};
    border: 1px solid {sep};
    border-radius: 8px;
    padding: 8px 12px;
    color: {txt_pri};
    min-height: 38px;
    font-size: 15px;
}}
QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 2px solid {ACCENT};
}}

/* ─── Slider ─── */
QSlider::groove:horizontal {{
    border: none;
    height: 4px;
    background: {sep};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {ACCENT};
    width: 20px;
    height: 20px;
    margin: -8px 0;
    border-radius: 10px;
}}
QSlider::handle:horizontal:hover {{
    background: {ACCENT_HOVER};
}}
QSlider::handle:horizontal:focus {{
    border: {fr}px solid {focus};
}}

/* ─── LineEdit ─── */
QLineEdit {{
    background: {bg_elev};
    border: 1px solid {sep};
    border-radius: 8px;
    padding: 10px 14px;
    color: {txt_pri};
    min-height: 42px;
    font-size: 15px;
    selection-background-color: {ACCENT};
    selection-color: {TEXT_ON_ACCENT};
}}
QLineEdit:focus {{
    border: 2px solid {ACCENT};
}}
QLineEdit::placeholder {{
    color: {txt_qua};
}}

/* ─── Buttons ─── */
QPushButton#primary {{
    background: {ACCENT};
    border: none;
    border-radius: 8px;
    color: {TEXT_ON_ACCENT};
    font-weight: 600;
    padding: 12px 24px;
    min-height: 44px;
    font-size: 15px;
    letter-spacing: -0.1px;
}}
QPushButton#primary:hover {{
    background: {ACCENT_HOVER};
}}
QPushButton#primary:pressed {{
    background: {ACCENT_ACTIVE};
}}
QPushButton#primary:focus {{
    border: {fr}px solid {focus};
}}
QPushButton#primary:disabled {{
    background: {ACCENT_DISABLED};
    color: rgba(255,255,255,0.6);
}}

QPushButton#ghost {{
    background: transparent;
    border: 1px solid {sep};
    border-radius: 8px;
    color: {txt_pri};
    font-weight: 500;
    padding: 11px 20px;
    min-height: 42px;
    font-size: 15px;
}}
QPushButton#ghost:hover {{
    background: {bg_overlay};
    border-color: {ACCENT};
    color: {ACCENT};
}}
QPushButton#ghost:focus {{
    border: {fr}px solid {focus};
}}
QPushButton#ghost:disabled {{
    color: {txt_qua};
    border-color: {sep};
}}

QPushButton#danger {{
    background: {DANGER};
    border: none;
    border-radius: 8px;
    color: {TEXT_ON_ACCENT};
    font-weight: 600;
    padding: 11px 20px;
    min-height: 42px;
    font-size: 15px;
}}
QPushButton#danger:hover {{
    background: {DANGER_HOVER};
}}
QPushButton#danger:focus {{
    border: {fr}px solid {focus};
}}

QPushButton#success {{
    background: {SUCCESS};
    border: none;
    border-radius: 8px;
    color: {TEXT_ON_ACCENT};
    font-weight: 600;
    padding: 11px 20px;
    min-height: 42px;
    font-size: 15px;
}}
QPushButton#success:hover {{
    background: {SUCCESS_HOVER};
}}
QPushButton#success:focus {{
    border: {fr}px solid {focus};
}}

/* ─── List / Tree / Table ─── */
QListView, QTreeView, QTableView {{
    background: transparent;
    border: none;
    outline: none;
    color: {txt_pri};
    font-size: 15px;
}}
QListView::item, QTreeView::item {{
    padding: 10px 12px;
    border-radius: 8px;
}}
QListView::item:selected, QTreeView::item:selected {{
    background: {ACCENT};
    color: {TEXT_ON_ACCENT};
}}
QListView::item:hover, QTreeView::item:hover {{
    background: {bg_overlay};
}}
QHeaderView::section {{
    background: transparent;
    color: {txt_qua};
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 8px 12px;
    border: none;
    border-bottom: 1px solid {sep};
}}

/* ─── Tooltip ─── */
QToolTip {{
    background: {bg_overlay};
    color: {txt_pri};
    border: 1px solid {sep};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
}}

/* ─── Menu ─── */
QMenu {{
    background: {bg_overlay};
    border: 1px solid {sep};
    border-radius: 10px;
    padding: 6px;
}}
QMenu::item {{
    padding: 8px 16px;
    border-radius: 6px;
    color: {txt_pri};
    font-size: 14px;
}}
QMenu::item:selected {{
    background: {ACCENT};
    color: {TEXT_ON_ACCENT};
}}
QMenu::separator {{
    height: 1px;
    background: {sep};
    margin: 4px 8px;
}}
"""


# ──────────────────────────────────────────────────────────────
# Convenience: apply theme to application
# ──────────────────────────────────────────────────────────────

def apply_theme(app: QApplication, dark: bool = False) -> None:
    """One-call theme application: palette + fonts + stylesheet."""
    setup_palette(app, dark)
    install_fonts()
    app.setStyleSheet(stylesheet(dark))
    # Force font hinting for crisp text
    app.setFont(app_font("body"))


# ──────────────────────────────────────────────────────────────
# Token accessors for widgets (no raw hex in page code)
# ──────────────────────────────────────────────────────────────

class Tokens:
    """Runtime token access for widget code."""
    ACCENT = ACCENT
    ACCENT_HOVER = ACCENT_HOVER
    ACCENT_ACTIVE = ACCENT_ACTIVE
    FOCUS_RING = FOCUS_RING
    FOCUS_RING_WIDTH = FOCUS_RING_WIDTH
    SPACE = SPACE
    RADIUS = RADIUS
    TYPE_SCALE = TYPE_SCALE

    @staticmethod
    def bg_elevated(dark: bool) -> str:
        return BG_ELEVATED_DARK if dark else BG_ELEVATED

    @staticmethod
    def bg_overlay(dark: bool) -> str:
        return BG_OVERLAY_DARK if dark else BG_OVERLAY

    @staticmethod
    def separator(dark: bool) -> str:
        return SEPARATOR_DARK if dark else SEPARATOR

    @staticmethod
    def text_primary(dark: bool) -> str:
        return TEXT_PRIMARY_DARK if dark else TEXT_PRIMARY

    @staticmethod
    def text_secondary(dark: bool) -> str:
        return TEXT_SECONDARY_DARK if dark else TEXT_SECONDARY

    @staticmethod
    def text_tertiary(dark: bool) -> str:
        return TEXT_TERTIARY_DARK if dark else TEXT_TERTIARY

    @staticmethod
    def font(role: str) -> QFont:
        return app_font(role)

    @staticmethod
    def mono(role: str = "mono") -> QFont:
        return mono_font(role)

    @staticmethod
    def accent(dark: bool) -> str:
        return ACCENT

    @staticmethod
    def success(dark: bool) -> str:
        return SUCCESS

    @staticmethod
    def danger(dark: bool) -> str:
        return DANGER

    @staticmethod
    def warn(dark: bool) -> str:
        return WARNING

    @staticmethod
    def border(dark: bool) -> str:
        return SEPARATOR_DARK if dark else SEPARATOR

    @staticmethod
    def input_bg(dark: bool) -> str:
        return BG_ELEVATED_DARK if dark else BG_ELEVATED

    @staticmethod
    def bg_base(dark: bool) -> str:
        return BG_BASE_DARK if dark else BG_BASE