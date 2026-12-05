"""Foxai Settings — yerel, gizlilik odaklı Linux/Fedora sistem ayarları."""

from __future__ import annotations

import sys

from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QColor, QIcon
from PyQt6.QtWidgets import (
    QScrollArea,
    QApplication,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QColorDialog,
)

from database import (
    create_profile,
    delete_profile,
    get_profiles,
    init_db,
    set_default_profile,
)
from pages.accounts import AccountsPage
from pages.ai import AiPage
from pages.panel import PanelPage
from pages.appearance import AppearancePage
from pages.bluetooth import BluetoothPage
from pages.display import DisplayPage
from pages.keyboard import KeyboardPage
from pages.mouse import MousePage
from pages.network import NetworkPage
from pages.notifications import NotificationsPage
from pages.power import PowerPage
from pages.privacy import PrivacyPage
from pages.software import SoftwarePage
from pages.system_info import SystemInfoPage
from pages.boot import BootPage
from pages.users import UsersPage
from pages.firewall import FirewallPage
from pages.audio import AudioPage
from pages.system_services import SystemServicesPage
from theme import (
    ACCENT,
    ACCENT_HOVER,
    BG,
    BORDER,
    CARD,
    DANGER,
    INPUT,
    SIDEBAR,
    SIDEBAR_ACTIVE,
    SIDEBAR_HOVER,
    STYLESHEET,
    TEXT,
    TEXT_MUTED,
)


class NavItem(QPushButton):
    def __init__(self, text: str, icon_name: str = "", parent=None):
        super().__init__(text, parent)
        self.setObjectName("navItem")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(44)
        if icon_name:
            icon = QIcon.fromTheme(icon_name)
            if not icon.isNull():
                self.setIcon(icon)
                self.setIconSize(QSize(18, 18))


class ProfileItem(QPushButton):
    def __init__(
        self, pid: int, name: str, color: str, active: bool, on_click, parent=None
    ):
        super().__init__(name, parent)
        self.pid = pid
        self.setCheckable(True)
        self.setChecked(active)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(40)
        self.clicked.connect(lambda: on_click(pid))
        self._refresh(color, active)

    def _refresh(self, color: str, active: bool) -> None:
        if active:
            self.setStyleSheet(
                f"QPushButton {{ background: {SIDEBAR_ACTIVE}; color: {TEXT}; "
                f"border: none; border-radius: 10px; text-align: left; padding: 8px 14px; "
                f"font-weight: 700; border-left: 4px solid {ACCENT}; }}"
            )
        else:
            self.setStyleSheet(
                f"QPushButton {{ background: transparent; color: {TEXT_MUTED}; "
                f"border: none; border-radius: 10px; text-align: left; padding: 8px 14px; "
                f"font-size: 13px; }}"
                f"QPushButton:hover {{ background: {SIDEBAR_HOVER}; color: {TEXT}; }}"
            )


class MainWindow(QWidget):
    """Ana ayarlar penceresi — 19 modül, yerel ve gizlilik odaklı."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.active_profile_id = self._load_default_profile()
        self.setWindowTitle("Foxai Settings")
        self.resize(1200, 800)
        self.setMinimumSize(1000, 700)
        self.setStyleSheet(STYLESHEET)
        self.pages: list[QWidget] = []
        self.nav_items: list[NavItem] = []
        self._build_ui()
        self._show_page(0)

    def _load_default_profile(self) -> int:
        profiles = get_profiles()
        for p in profiles:
            if p["is_default"]:
                return p["id"]
        return profiles[0]["id"] if profiles else -1

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ---------- Kenar çubuğu ----------
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sl = QVBoxLayout(sidebar)
        sl.setContentsMargins(0, 26, 0, 0)
        sl.setSpacing(0)

        title = QLabel("foxai")
        title.setObjectName("appTitle")
        title.setStyleSheet(
            f"color: {ACCENT}; font-size: 22px; font-weight: 700; background: transparent;"
            f"padding: 0 20px 0 20px;"
        )
        sub = QLabel("Sistem ayarları · Fedora 45")
        sub.setObjectName("appSubtitle")
        sl.addWidget(title)
        sl.addWidget(sub)
        sl.addSpacing(20)

        # 19 modül 8xx px yüksekliğe taşar — kaydırılabilir nav alanına alındı,
        # "Çıkış yap" altta sabit kalır.
        nav_scroll = QScrollArea(sidebar)
        nav_scroll.setObjectName("navScroll")
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        nav_scroll.setStyleSheet(
            "QScrollArea#navScroll { background: transparent; border: none; }"
        )
        nav_container = QWidget()
        nav_container.setStyleSheet("background: transparent;")
        nl = QVBoxLayout(nav_container)
        nl.setContentsMargins(0, 0, 0, 0)
        nl.setSpacing(0)
        nav_scroll.setWidget(nav_container)
        sl.addWidget(nav_scroll, 1)

        nav_defs = [
            ("Panel", "view-grid", 0),
            ("AI Asistan", "applications-science", 1),
            ("Hesap & Profiller", "user-identity", 2),
            ("Görünüm", "preferences-desktop-icons", 3),
            ("Ekran", "video-display", 4),
            ("Bildirimler", "notifications", 5),
            ("Gizlilik & Güvenlik", "security-high", 6),
            ("Klavye", "input-keyboard", 7),
            ("Fare & Touchpad", "input-mouse", 8),
            ("Güç & Pil", "battery", 9),
            ("Ağ & İnternet", "network-wireless", 10),
            ("Bluetooth", "network-bluetooth", 11),
            ("Ses & Aygıt", "audio-volume-high", 12),
            ("Yazılım & Güncelleme", "system-software-install", 13),
            ("Donanım & Bilgi", "computer", 14),
            ("Önyükleyici (GRUB2)", "system-reboot", 15),
            ("Kullanıcılar & Gruplar", "system-users", 16),
            ("Güvenlik Duvarı", "firewall-config", 17),
            ("Sistem Servisleri", "services", 18),
        ]
        for text, icon, idx in nav_defs:
            btn = NavItem(text, icon)
            btn.clicked.connect(lambda _, i=idx: self._show_page(i))
            nl.addWidget(btn)
            self.nav_items.append(btn)
        nl.addStretch()

        sl.addWidget(self._section_label("Profillerim"))
        self.profile_box = QVBoxLayout()
        self.profile_box.setContentsMargins(12, 0, 12, 0)
        self.profile_box.setSpacing(6)
        sl.addLayout(self.profile_box)

        btn_new_prof = QPushButton("+ Yeni profil")
        btn_new_prof.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_new_prof.setStyleSheet(
            f"QPushButton {{ background: transparent; border: 1px dashed {BORDER}; "
            f"color: {TEXT_MUTED}; border-radius: 10px; padding: 8px 14px; font-size: 12px; }}"
            f"QPushButton:hover {{ background: {SIDEBAR_HOVER}; color: {TEXT}; border-color: {TEXT_MUTED}; }}"
        )
        btn_new_prof.clicked.connect(self._add_profile)
        sl.addWidget(btn_new_prof)
        sl.addSpacing(16)

        root.addWidget(sidebar)

        # ---------- Ana içerik ----------
        content = QFrame()
        content.setObjectName("contentFrame")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)

        top = QFrame()
        top.setFixedHeight(70)
        top.setStyleSheet("background: transparent;")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(30, 12, 30, 12)
        tl.setSpacing(14)
        self.avatar = QLabel("●")
        self.avatar.setFixedSize(32, 32)
        self.avatar.setStyleSheet(
            f"color: {ACCENT}; font-size: 20px; background: transparent;"
        )
        self.lbl_profile_name = QLabel("Profil")
        self.lbl_profile_name.setStyleSheet(
            f"color: {TEXT}; font-size: 16px; font-weight: 700; background: transparent;"
        )
        self.lbl_profile_email = QLabel("Hesap · Fedora")
        self.lbl_profile_email.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 12px; background: transparent;"
        )
        info = QVBoxLayout()
        info.setContentsMargins(0, 0, 0, 0)
        info.setSpacing(2)
        info.addWidget(self.lbl_profile_name)
        info.addWidget(self.lbl_profile_email)
        tl.addWidget(self.avatar)
        tl.addLayout(info, 1)
        tl.addStretch()
        cl.addWidget(top)

        self.page_title = QLabel("Panel")
        self.page_title.setObjectName("pageTitle")
        self.page_title.setStyleSheet(
            f"color: {TEXT}; font-size: 26px; font-weight: 800; background: transparent;"
        )
        self.page_desc = QLabel("Sistem durumuna hızlı bakış.")
        self.page_desc.setObjectName("pageDesc")
        self.page_desc.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 14px; background: transparent;"
        )
        header = QVBoxLayout()
        header.setContentsMargins(30, 18, 30, 0)
        header.setSpacing(4)
        header.addWidget(self.page_title)
        header.addWidget(self.page_desc)
        cl.addLayout(header)

        self.stack = QStackedWidget()
        cl.addWidget(self.stack, 1)

        root.addWidget(content, 1)

        self._refresh_profiles()
        self._update_top_bar()

    def _section_label(self, text: str) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(16, 10, 16, 4)
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 11px; font-weight: 800; "
            f"text-transform: uppercase; letter-spacing: 1px; background: transparent;"
        )
        l.addWidget(lbl)
        return w

    def _refresh_profiles(self) -> None:
        while self.profile_box.count():
            item = self.profile_box.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        profiles = get_profiles()
        for p in profiles:
            item = ProfileItem(
                p["id"],
                p["name"],
                p["avatar_color"],
                p["id"] == self.active_profile_id,
                on_click=self._switch_profile,
            )
            self.profile_box.addWidget(item)

        self.profile_box.addStretch()

    def _update_top_bar(self) -> None:
        profiles = get_profiles()
        active = None
        for p in profiles:
            if p["id"] == self.active_profile_id:
                active = p
                break
        if active:
            self.avatar.setStyleSheet(
                f"color: {active['avatar_color']}; font-size: 20px; background: transparent;"
            )
            self.lbl_profile_name.setText(active["name"])
            self.lbl_profile_email.setText(
                f"Profil #{active['id']}"
            )
        else:
            self.lbl_profile_name.setText("Profil yok")

    def _switch_profile(self, pid: int) -> None:
        self.active_profile_id = pid
        set_default_profile(pid)
        self._refresh_profiles()
        self._update_top_bar()
        self._reload_pages()

    def _add_profile(self) -> None:
        name, ok = QInputDialog.getText(self, "Yeni profil", "Profil adı:")
        if not ok or not name.strip():
            return
        color = QColorDialog.getColor(QColor(ACCENT), self, "Avatar rengi")
        if not color.isValid():
            return
        pid = create_profile(name.strip(), color.name())
        self.active_profile_id = pid
        set_default_profile(pid)
        self._refresh_profiles()
        self._update_top_bar()
        self._reload_pages()

    def _reload_pages(self) -> None:
        while self.stack.count():
            w = self.stack.widget(0)
            self.stack.removeWidget(w)
            w.deleteLater()
        self.pages = []
        self._show_page(0)

    def _show_page(self, index: int) -> None:
        for i, btn in enumerate(self.nav_items):
            btn.setChecked(i == index)

        while self.stack.count() <= index:
            self._create_page(self.stack.count())

        self.stack.setCurrentIndex(index)
        page = self.stack.widget(index)
        if hasattr(page, "refresh_profiles"):
            page.refresh_profiles()

        titles = [
            "Panel",
            "AI Asistan",
            "Hesap & Profiller",
            "Görünüm",
            "Ekran",
            "Bildirimler",
            "Gizlilik & Güvenlik",
            "Klavye",
            "Fare & Touchpad",
            "Güç & Pil",
            "Ağ & İnternet",
            "Bluetooth",
            "Ses & Ayagıt",
            "Yazılım & Güncelleme",
            "Donanım & Sistem Bilgisi",
            "Önyükleyici (GRUB2)",
            "Kullanıcılar & Gruplar",
            "Güvenlik Duvarı",
            "Sistem Servisleri",
        ]
        descs = [
            "Kaynaklar, güncellemeler ve güvenlik durumuna hızlı bakış.",
            "Yerel Ollama modeliyle sohbet edin; sistem bağlamını ekleyin.",
            "Hesabınızı ve profillerinizi yönetin.",
            "Tema, renk ve yazı tipi ayarlarını özelleştirin.",
            "Ekran çözünürlüğü, yenileme hızı ve parlaklık.",
            "Sistem ve uygulama bildirimlerini yapılandırın.",
            "Konum, kamera, mikrofon ve telemetri ayarları.",
            "Klavye dili, tuş tekrarı ve erişilebilirlik.",
            "Fare hassasiyeti, kaydırma ve davranış ayarları.",
            "Güç modu, uyku süresi ve ekran kilidi.",
            "Wi-Fi, Ethernet, VPN ve proxy bağlantıları.",
            "Bluetooth cihazlarını yönetin ve eşleştirin.",
            "Çıkış aygıtı, ses seviyeleri ve sistem sesleri.",
            "Yazılım depoları, paket güncellemeleri ve kurulumlar.",
            "İşlemci, bellek, disk, GPU ve sistem sürüm bilgileri.",
            "GRUB önyükleyici, çekirdek parametreleri ve önyükleme sırası.",
            "Sistem kullanıcı hesapları, gruplar ve yetkiler.",
            "Güvenlik duvarı kuralları, portlar ve erişim politikaları.",
            "Arka plan servislerini etkinleştirin veya devre dışı bırakın.",
        ]
        self.page_title.setText(titles[index])
        self.page_desc.setText(descs[index])

    def _create_page(self, index: int) -> None:
        pid = self.active_profile_id if self.active_profile_id != -1 else 0
        if index == 0:
            page = PanelPage(pid)
            page.navigate.connect(self._navigate_target)
        elif index == 1:
            page = AiPage(pid)
        elif index == 2:
            page = AccountsPage(pid, self._switch_profile)
        elif index == 3:
            page = AppearancePage(pid)
        elif index == 4:
            page = DisplayPage(pid)
        elif index == 5:
            page = NotificationsPage(pid)
        elif index == 6:
            page = PrivacyPage(pid)
        elif index == 7:
            page = KeyboardPage(pid)
        elif index == 8:
            page = MousePage(pid)
        elif index == 9:
            page = PowerPage(pid)
        elif index == 10:
            page = NetworkPage(pid)
        elif index == 11:
            page = BluetoothPage(pid)
        elif index == 12:
            page = AudioPage(pid)
        elif index == 13:
            page = SoftwarePage(pid)
        elif index == 14:
            page = SystemInfoPage(pid)
        elif index == 15:
            page = BootPage(pid)
        elif index == 16:
            page = UsersPage(pid)
        elif index == 17:
            page = FirewallPage(pid)
        elif index == 18:
            page = SystemServicesPage(pid)
        else:
            page = QWidget()
        self.pages.append(page)
        self.stack.addWidget(page)

    def _navigate_target(self, key: str) -> None:
        mapping = {
            "ai": 1,
            "software": 13,
            "boot": 15,
            "services": 18,
            "firewall": 17,
            "users": 16,
        }
        self._show_page(mapping.get(key, 0))


class App(QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        self.setStyle("Fusion")
        init_db()
        self.main = MainWindow()
        self.main.show()


def main() -> None:
    app = App(sys.argv)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
