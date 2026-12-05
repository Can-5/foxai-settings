"""Tüm ayar sayfalarının temel sınıfı — Apple Liquid Glass.

Anchor scroll (scroll_to_anchor), refresh_profiles() hook,
profil-id'siz çalışma (tek profil modu).
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QWidget, QScrollArea

from database import get_setting, set_setting
from widgets import (
    ScrollPage,
    SettingRow,
    ToggleControl,
    SelectControl,
    SliderControl,
    SpinControl,
    TextControl,
    ActionRow,
    Card,
    SectionLabel,
    Divider,
)


class BasePage(ScrollPage):
    """Kaydırılabilir ayar sayfası temeli.

    Özellikler:
    - Anchor scroll: scroll_to_anchor("section-id") ile bölüme kaydır
    - refresh_profiles(): profil değişiminde alt sınıflar override eder
    - get/set: profil-aware ayar erişimi (profile_id None ise varsayılan profili kullanır)
    """

    def __init__(self, profile_id: int | None = None, parent=None):
        super().__init__(parent)
        self.profile_id = profile_id
        self._anchors: dict[str, QWidget] = {}

    # ─── Ayar erişimi ────────────────────────────────────────

    def get(self, key: str, default=None):
        pid = self.profile_id
        return get_setting(pid, key, default)

    def set(self, key: str, value) -> None:
        pid = self.profile_id
        set_setting(pid, key, value)

    # ─── Yardımcı satır oluşturucular ────────────────────────

    def _bool_row(self, title: str, desc: str, key: str) -> SettingRow:
        ctrl = ToggleControl(self.get(key, True))
        ctrl.toggled_value.connect(lambda v: self.set(key, v))
        return SettingRow(title, desc, ctrl)

    def _select_row(self, title: str, desc: str, key: str,
                    items: list[tuple[str, object]]) -> SettingRow:
        ctrl = SelectControl(items, self.get(key, items[0][1]))
        ctrl.changed.connect(lambda v: self.set(key, v))
        return SettingRow(title, desc, ctrl)

    def _slider_row(self, title: str, desc: str, key: str,
                    minimum: int = 0, maximum: int = 100, unit: str = "") -> SettingRow:
        ctrl = SliderControl(minimum, maximum, self.get(key, (minimum + maximum) // 2), unit)
        ctrl.changed.connect(lambda v: self.set(key, v))
        return SettingRow(title, desc, ctrl)

    def _spin_row(self, title: str, desc: str, key: str,
                  minimum: int = 0, maximum: int = 9999) -> SettingRow:
        ctrl = SpinControl(minimum, maximum, self.get(key, minimum))
        ctrl.valueChanged.connect(lambda v: self.set(key, v))
        return SettingRow(title, desc, ctrl)

    def _text_row(self, title: str, desc: str, key: str, placeholder: str = "") -> SettingRow:
        ctrl = TextControl(self.get(key, ""), placeholder)
        ctrl.changed.connect(lambda v: self.set(key, v))
        return SettingRow(title, desc, ctrl)

    def _action_row(self, title: str, desc: str, button_text: str,
                    on_click) -> ActionRow:
        row = ActionRow(title, desc, button_text)
        row.clicked.connect(on_click)
        return row

    # ─── Anchor scroll ──────────────────────────────────────

    def register_anchor(self, anchor_id: str, widget: QWidget) -> None:
        """Bir widget'ı anchor olarak kaydet (scroll_to_anchor için)."""
        self._anchors[anchor_id] = widget

    def scroll_to_anchor(self, anchor_id: str, animate: bool = True) -> bool:
        """Kaydetmiş anchor'a kaydır. Bulunmazsa False döner."""
        widget = self._anchors.get(anchor_id)
        if widget is None:
            return False

        # ScrollArea viewport'una göre pozisyon
        target_y = widget.mapTo(self.widget(), widget.rect().topLeft()).y()
        viewport = self.viewport()
        current_y = viewport.y() if hasattr(viewport, 'y') else self.verticalScrollBar().value()

        if animate:
            # Basit animasyon: QTimer ile yumuşak scroll
            scrollbar = self.verticalScrollBar()
            start = scrollbar.value()
            end = target_y
            duration = 300  # ms
            steps = 20
            step_val = (end - start) / steps

            def _animate(step: int = 0):
                if step <= steps:
                    val = int(start + step_val * step)
                    scrollbar.setValue(val)
                    QTimer.singleShot(duration // steps, lambda: _animate(step + 1))

            _animate()
        else:
            self.verticalScrollBar().setValue(target_y)

        return True

    # ─── Profil yenileme hook ───────────────────────────────

    def refresh_profiles(self) -> None:
        """Profil değiştiğinde çağrılır. Alt sınıflar override edip UI'ı yeniler."""
        pass

    # ─── Kart / Bölüm yardımcıları ──────────────────────────

    def add_card(self, title: str = "", desc: str = "") -> Card:
        """Yeni bir kart ekle ve döndür."""
        card = Card(title, desc)
        self.lay.addWidget(card)
        return card

    def add_section(self, text: str) -> SectionLabel:
        """Bölüm başlığı ekle ve döndür."""
        lbl = SectionLabel(text)
        self.lay.addWidget(lbl)
        return lbl

    def add_divider(self) -> Divider:
        """Ayırıcı ekle ve döndür."""
        div = Divider()
        self.lay.addWidget(div)
        return div