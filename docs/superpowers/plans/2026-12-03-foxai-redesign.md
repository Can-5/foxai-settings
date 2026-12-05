# FoxAI Settings Yeniden Tasarım ve Gerçekleştirme Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** FoxAI Settings v2.0 — Girişsiz, Apple Liquid Glass görsel dili, 19 modül + 5 yeni modül gerçek sistem entegrasyonuyla, AI asistan güçlendirme, paketlenmiş (AppImage/DEB/RPM).

**Architecture:** PyQt6 native, SQLite yerel DB, systemd/polkit/dnf/nmcli/firewall-cmd/grubby/flatpak/podman/journalctl/sysctl çağrıları QThread worker'larıyla. Tema tokenları `theme.py` merkezi, bileşenler `widgets.py`'de Glass* sınıfları. Her sayfa `BasePage` subclass, profil değişiminde `refresh_profiles()` sinyaliyle yenilenir.

**Tech Stack:** Python 3.11+, PyQt6 6.6+, psutil, pydantic, httpx (Ollama), python-dotenv. Sistem CLIs: polkit (pkexec), dnf/rpm-ostree, nmcli, firewall-cmd, grubby, flatpak, podman/docker, journalctl, sysctl, zfs/btrfs, bluetoothctl, pactl/wpctl, power-profiles-daemon, logind.

**Spec:** `docs/superpowers/specs/2026-12-03-foxai-redesign-design.md`

---

## Global Constraints

- **Sürüm:** 2.0.0 (breaking) — `VERSION=2.0.0` tüm paketlerde
- **Python:** 3.11+ (type hints, match-case, `tomllib`)
- **PyQt6:** 6.6+ (Qt 6.5+ colorScheme, styleHints)
- **Tema tokenları:** Yalnız `theme.py` içinde; sayfalarda **hiçbir hardcode hex/rgba** yok
- **Erişilebilirlik:** WCAG 2.2 AA kontrast (≥4.5:1), focus ring 2px accent, `prefers-reduced-motion` saygılı
- **Yerel-first:** Ağ/bulut yok; tüm yazma işlemleri `pkexec`/`sudo -A` ile yetkilendirilir
- **Profiller:** `database.py` şeması basitleştirilmiş (accounts tablo yok, profiles kök)
- **Paketleme:** `packaging/linux/build.sh` güncellenir; `requirements.txt` genişletilir

---

## Review Focus

| Girdi / Koşul | Beklenen Davranış | Sahip Olduğu Task |
|---------------|-------------------|-------------------|
| İlk çalışma (boş DB) | "Varsayılan" profil otomatik oluşur, ana pencere doğrudan açılır | Task 1.2 |
| Sistem light/dark değişimi | Tüm yüzeyler anında yeni tokenları alır, blur efektleri korunur | Task 2.4 |
| `prefers-reduced-motion=true` | Tüm animasyonlar (sidebar, page transition, toast, button press) anında (0ms) | Task 2.5 |
| Yetkisiz sistem yazma (ör. firewall kuralı) | `pkexec` dialogu çıkar, parola girilince işlem yürütülür, hata toast edilir | Task 4.2 (FirewallPage) |
| Ollama kurulu değilken AI sayfası açılır | "Ollama bulunamadı — Kurulum rehberi" kartı gösterilir, `ollama serve` başlatma butonu | Task 6.1 |

---

## Dosya Haritası (Oluşturulacak / Değiştirilecek)

### Yeni Dosyalar
```
theme.py                    ← YENİ (tamamen baştan)
widgets.py                  ← YENİ (Glass* bileşenler, SpringAnimation, AsyncWorker)
pages/ai_context.py         ← YENİ (sistem bağlamı motoru)
pages/ai_model_manager.py   ← YENİ (Ollama model indirme/silme UI)
pages/base_page.py          ← YENİ (BasePage + GlassPage mixin)
pages/panel.py              ← YENİ (gerçek PanelPage)
pages/accounts.py           ← YENİ (ProfilPage - hesap yok)
pages/appearance.py         ← YENİ (Gerçek AppearancePage)
pages/display.py            ← YENİ (Gerçek DisplayPage)
pages/notifications.py      ← YENİ (Gerçek NotificationsPage)
pages/privacy.py            ← YENİ (Gerçek PrivacyPage)
pages/keyboard.py           ← YENİ (Gerçek KeyboardPage)
pages/mouse.py              ← YENİ (Gerçek MousePage)
pages/power.py              ← YENİ (Gerçek PowerPage)
pages/network.py            ← YENİ (Gerçek NetworkPage)
pages/bluetooth.py          ← YENİ (Gerçek BluetoothPage)
pages/audio.py              ← YENİ (Gerçek AudioPage)
pages/software.py           ← YENİ (Gerçek SoftwarePage + Flatpak entegrasyonu)
pages/system_info.py        ← YENİ (Gerçek SystemInfoPage)
pages/boot.py               ← YENİ (Gerçek BootPage)
pages/users.py              ← YENİ (Gerçek UsersPage)
pages/firewall.py           ← YENİ (Gerçek FirewallPage)
pages/system_services.py    ← YENİ (Gerçek SystemServicesPage)
pages/flatpak.py            ← YENİ (Yeni: FlatpakPage)
pages/journal.py            ← YENİ (Yeni: JournalPage)
pages/kernel.py             ← YENİ (Yeni: KernelPage)
pages/storage.py            ← YENİ (Yeni: StoragePage - ZFS/Btrfs)
pages/containers.py         ← YENİ (Yeni: ContainersPage)
packaging/linux/build.sh    ← GÜNCELLE (yeni deps, v2.0.0)
requirements.txt            ← GÜNCELLE (psutil, httpx, pydantic, python-dotenv)
database.py                 ← GÜNCELLE (şema basitleştirme)
main.py                     ← GÜNCELLE (LoginPage sil, MainWindow girişsiz, sidebar collapse)
run.sh                      ← GÜNCELLE (gerekirse)
```

### Silinecek / Değişecek
- `main.py`: `LoginPage` sınıfı **silinir** (~170 satır)
- `database.py`: `accounts` tablo fonksiyonları **silinir**; `profiles` FK `account_id` kaldırılır
- Eski `pages/*.py` dosyaları **tamamen yeniden yazılır** (yeni tema + Glass bileşenler)

---

## Aşama 0: Temizleme ve Veritabanı Basitleştirme

### Task 0.1: `database.py` — Şema ve Fonksiyonları Yeniden Yaz

**Files:**
- Modify: `database.py` (tamamen yeniden)
- Test: `tests/test_database.py` (yeni)

**Interfaces:**
- Produces: `init_db()`, `get_profiles()`, `create_profile()`, `set_default_profile()`, `delete_profile()`, `get_setting()`, `set_setting()`, `load_all_settings()` — `account_id` parametresi **yok**

- [ ] **Step 1: Write failing tests**

```python
# tests/test_database.py
import tempfile
import os
from pathlib import Path
import database

def test_init_db_creates_tables():
    with tempfile.TemporaryDirectory() as td:
        database.DB_PATH = Path(td) / "settings.db"
        database.init_db()
        # profiles, settings tabloları var mı?
        import sqlite3
        conn = sqlite3.connect(str(database.DB_PATH))
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        assert "profiles" in tables
        assert "settings" in tables
        assert "accounts" not in tables  # KALDIRILDI
        conn.close()

def test_first_run_creates_default_profile():
    with tempfile.TemporaryDirectory() as td:
        database.DB_PATH = Path(td) / "settings.db"
        database.init_db()
        profiles = database.get_profiles()  # account_id YOK
        assert len(profiles) == 1
        assert profiles[0]["name"] == "Varsayılan"
        assert profiles[0]["is_default"] == 1

def test_profile_crud():
    with tempfile.TemporaryDirectory() as td:
        database.DB_PATH = Path(td) / "settings.db"
        database.init_db()
        pid = database.create_profile("Test", "#ff0000")
        profiles = database.get_profiles()
        assert len(profiles) == 2
        database.set_default_profile(pid)
        profiles = database.get_profiles()
        assert profiles[0]["id"] == pid
        database.delete_profile(pid)
        profiles = database.get_profiles()
        assert len(profiles) == 1

def test_settings_per_profile():
    with tempfile.TemporaryDirectory() as td:
        database.DB_PATH = Path(td) / "settings.db"
        database.init_db()
        p1 = database.create_profile("P1", "#111")
        p2 = database.create_profile("P2", "#222")
        database.set_setting(p1, "theme", "dark")
        database.set_setting(p2, "theme", "light")
        assert database.get_setting(p1, "theme") == "dark"
        assert database.get_setting(p2, "theme") == "light"
```

- [ ] **Step 2: Run tests → FAIL**

```bash
cd /home/ilkaycan/Belgeler/Varsayılan Proje/foxai-settings
pytest tests/test_database.py -v
```

- [ ] **Step 3: Implement new `database.py`**

```python
# database.py — YENİ İÇERİK
"""Veritabanı: profiller ve ayarlar (accounts YOK)."""
from __future__ import annotations
import json, os, sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

DB_PATH = Path.home() / ".local" / "share" / "foxai-settings" / "settings.db"

def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db() -> None:
    conn = _connect()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                avatar_color TEXT NOT NULL DEFAULT '#007aff',
                is_default INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(profile_id, key)
            );
            CREATE INDEX IF NOT EXISTS idx_settings_profile_key
                ON settings(profile_id, key);
        """)
        conn.commit()
        # İlk çalışma: varsayılan profil
        cur = conn.execute("SELECT COUNT(*) FROM profiles")
        if cur.fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO profiles (name, avatar_color, is_default, created_at) "
                "VALUES (?, ?, 1, ?)",
                ("Varsayılan", "#007aff", datetime.utcnow().isoformat())
            )
            conn.commit()
    finally:
        conn.close()

def get_profiles() -> list[dict[str, Any]]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT * FROM profiles ORDER BY is_default DESC, name"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def create_profile(name: str, avatar_color: str) -> int:
    conn = _connect()
    try:
        conn.execute("UPDATE profiles SET is_default = 0")
        cur = conn.execute(
            "INSERT INTO profiles (name, avatar_color, is_default, created_at) "
            "VALUES (?, ?, 1, ?)",
            (name, avatar_color, datetime.utcnow().isoformat())
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def set_default_profile(profile_id: int) -> None:
    conn = _connect()
    try:
        conn.execute("UPDATE profiles SET is_default = 0")
        conn.execute("UPDATE profiles SET is_default = 1 WHERE id = ?", (profile_id,))
        conn.commit()
    finally:
        conn.close()

def delete_profile(profile_id: int) -> None:
    conn = _connect()
    try:
        conn.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
        conn.commit()
    finally:
        conn.close()

def get_setting(profile_id: int, key: str, default: Any = None) -> Any:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT value FROM settings WHERE profile_id = ? AND key = ?",
            (profile_id, key)
        ).fetchone()
        if row is None:
            return default
        try:
            return json.loads(row["value"])
        except (json.JSONDecodeError, TypeError):
            return row["value"]
    finally:
        conn.close()

def set_setting(profile_id: int, key: str, value: Any) -> None:
    conn = _connect()
    try:
        payload = json.dumps(value, ensure_ascii=False)
        now = datetime.utcnow().isoformat()
        conn.execute(
            "INSERT INTO settings (profile_id, key, value, updated_at) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT(profile_id, key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
            (profile_id, key, payload, now)
        )
        conn.commit()
    finally:
        conn.close()

def load_all_settings(profile_id: int) -> dict[str, Any]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT key, value FROM settings WHERE profile_id = ?", (profile_id,)
        ).fetchall()
        out = {}
        for r in rows:
            try:
                out[r["key"]] = json.loads(r["value"])
            except (json.JSONDecodeError, TypeError):
                out[r["key"]] = r["value"]
        return out
    finally:
        conn.close()
```

- [ ] **Step 4: Run tests → PASS**

```bash
pytest tests/test_database.py -v
```

- [ ] **Step 5: Commit**

```bash
git add database.py tests/test_database.py
git commit -m "refactor(db): simplify schema - remove accounts, profiles become root entity"
```

---

### Task 0.2: `main.py` — LoginPage Sil, MainWindow Girişsiz Açılış

**Files:**
- Modify: `main.py` (büyük değişiklik)
- Test: `tests/test_main_startup.py` (yeni)

**Interfaces:**
- Consumes: `database.init_db()`, `database.get_profiles()`, `database.create_profile()`
- Produces: `App` sınıfı `_open_main` doğrudan `MainWindow` oluşturur; `MainWindow.__init__` `account_id` **almaz**

- [ ] **Step 1: Write failing test**

```python
# tests/test_main_startup.py
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

# Qt app singleton için
from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)

def test_app_creates_mainwindow_directly():
    with tempfile.TemporaryDirectory() as td:
        with patch('database.DB_PATH', Path(td) / "settings.db"):
            import database
            database.init_db()
            from main import App
            a = App([])
            # LoginPage OLMAMALI
            assert not hasattr(a, 'login') or a.login is None
            # MainWindow doğrudan oluşmalı
            assert a.main is not None
            assert a.main.windowTitle() == "Foxai Settings"
            a.quit()
```

- [ ] **Step 2: Run → FAIL**

- [ ] **Step 3: Modify `main.py`**

Değişiklikler:
1. `LoginPage` sınıfını **sil** (satır 72-243)
2. `App.__init__`: `self.login = LoginPage()` **kaldır**; doğrudan `self._open_main()` çağır
3. `_open_main`: `account_id` parametresi **kaldır**; `MainWindow()` parametresiz çağır
4. `MainWindow.__init__`: `account_id` parametresi **kaldır**; `self.account_id = 1` (sabit, geriye uyumluluk için) veya tamamen kaldır
5. `_load_default_profile`: `get_profiles()` çağır (account_id YOK)
6. `_create_page`: `account_id` geçirme **kaldır**
7. `_logout` metodu **sil**; `logout_requested` sinyali **sil**
8. Sidebar'dan "Çıkış yap" butonu **kaldır** (satır 397-401)
9. `nav_defs`: "Hesap & Profiller" → "Profiller"; icon `user-identity` → `preferences-desktop-user`
10. `AccountsPage` importu `pages.accounts` kalır ama sınıf adı `ProfilesPage` olabilir (aşağıda)

- [ ] **Step 4: Run → PASS**

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_main_startup.py
git commit -m "refactor(app): remove LoginPage, direct MainWindow startup, profiles only"
```

---

## Aşama 1: Apple Liquid Glass Tema Sistemi

### Task 1.1: `theme.py` — Tamamen Yeniden Yaz (Tokenlar, Light/Dark, get_tokens)

**Files:**
- Modify: `theme.py` (tamamen baştan)
- Test: `tests/test_theme.py` (yeni)

**Interfaces:**
- Produces: Token sabitleri (LIGHT/DARK çiftleri), `get_tokens(is_dark: bool) -> dict`, `STYLESHEET_BASE` (temel QSS), `FONT_UI`, `FONT_MONO`, `RADIUS_*`, `SP_*`, `TS_*`, `WEIGHT_*`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_theme.py
import theme

def test_get_tokens_structure():
    light = theme.get_tokens(False)
    dark = theme.get_tokens(True)
    # Her iki modda da aynı anahtarlar
    assert set(light.keys()) == set(dark.keys())
    required = {'bg', 'surface', 'stroke', 'text_primary', 'text_secondary',
                'accent', 'accent_hover', 'danger', 'success', 'warn',
                'radius_sm', 'radius_md', 'radius_lg', 'blur_radius', 'saturation'}
    assert required.issubset(set(light.keys()))

def test_light_dark_values_differ():
    light = theme.get_tokens(False)
    dark = theme.get_tokens(True)
    # En az bg, surface, text_primary farklı olmalı
    assert light['bg'] != dark['bg']
    assert light['surface'] != dark['surface']
    assert light['text_primary'] != dark['text_primary']

def test_accent_is_system_blue():
    light = theme.get_tokens(False)
    dark = theme.get_tokens(True)
    assert light['accent'] == '#007aff'
    assert dark['accent'] == '#0a84ff'

def test_fonts_defined():
    assert theme.FONT_UI.startswith('-apple-system')
    assert 'SF Pro' in theme.FONT_UI
    assert theme.FONT_MONO.startswith('ui-monospace')

def test_spacing_scale():
    assert theme.SP_1 == 4
    assert theme.SP_2 == 8
    assert theme.SP_4 == 16
    assert theme.SP_8 == 32
```

- [ ] **Step 2: Run → FAIL**

- [ ] **Step 3: Implement `theme.py`** (Spec'teki token tam liste)

```python
# theme.py — YENİ TAM İÇERİK (Spec §4.2 tokenları birebir)
"""FoxAI Settings — Apple Liquid Glass Tema Sistemi.

Light: #f5f5f7 ground, rgba(255,255,255,0.72) surface, blur(20) saturate(180%)
Dark:  #1d1d1f ground, rgba(28,28,30,0.72) surface, blur(20) saturate(180%)
Accent: System Blue (#007aff light / #0a84ff dark)
Font: SF Pro (system-ui), SF Mono
Radius: 8/12/16, Spacing: 4pt base
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Literal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QApplication

# ─── Semantic Colors ───
# LIGHT
BG_LIGHT = "#f5f5f7"
SURFACE_LIGHT = "rgba(255,255,255,0.72)"
STROKE_LIGHT = "rgba(0,0,0,0.08)"
TEXT_PRIMARY_LIGHT = "#1d1d1f"
TEXT_SECONDARY_LIGHT = "#6e6e73"
ACCENT_LIGHT = "#007aff"
ACCENT_HOVER_LIGHT = "#0056cc"
DANGER_LIGHT = "#ff3b30"
SUCCESS_LIGHT = "#34c759"
WARN_LIGHT = "#ff9f0a"

# DARK
BG_DARK = "#1d1d1f"
SURFACE_DARK = "rgba(28,28,30,0.72)"
STROKE_DARK = "rgba(255,255,255,0.12)"
TEXT_PRIMARY_DARK = "#f5f5f7"
TEXT_SECONDARY_DARK = "#98989d"
ACCENT_DARK = "#0a84ff"
ACCENT_HOVER_DARK = "#409cff"
DANGER_DARK = "#ff453a"
SUCCESS_DARK = "#32d74b"
WARN_DARK = "#ff9f0a"

# ─── Shared Geometry ───
RADIUS_SM = 8
RADIUS_MD = 12
RADIUS_LG = 16
BLUR_RADIUS = 20
SATURATION = 180

FONT_UI = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'SF Pro Display', 'Helvetica Neue', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, 'SF Mono', 'Liberation Mono', monospace"

# ─── Type Scale ───
TS_XS = 11
TS_SM = 13
TS_BASE = 15
TS_LG = 17
TS_XL = 21
TS_2XL = 28
TS_3XL = 34

WEIGHT_REGULAR = 400
WEIGHT_MEDIUM = 500
WEIGHT_SEMIBOLD = 600
WEIGHT_BOLD = 700

# ─── Spacing (4pt base) ───
SP_1 = 4
SP_2 = 8
SP_3 = 12
SP_4 = 16
SP_5 = 20
SP_6 = 24
SP_8 = 32
SP_10 = 40
SP_12 = 48

@dataclass(frozen=True)
class Tokens:
    bg: str
    surface: str
    stroke: str
    text_primary: str
    text_secondary: str
    accent: str
    accent_hover: str
    danger: str
    success: str
    warn: str
    radius_sm: int
    radius_md: int
    radius_lg: int
    blur_radius: int
    saturation: int

def get_tokens(is_dark: bool | None = None) -> Tokens:
    """Sistem tema moduna (veya override) göre token seti döndürür."""
    if is_dark is None:
        # Qt 6.5+ QStyleHints.colorScheme()
        hints = QApplication.styleHints()
        if hasattr(hints, 'colorScheme'):
            scheme = hints.colorScheme()
            is_dark = scheme == QApplication.styleHints().ColorScheme.Dark
        else:
            # Fallback: palette window color luminance
            pal = QApplication.palette()
            is_dark = pal.color(pal.ColorRole.Window).lightness() < 128
    if is_dark:
        return Tokens(
            bg=BG_DARK, surface=SURFACE_DARK, stroke=STROKE_DARK,
            text_primary=TEXT_PRIMARY_DARK, text_secondary=TEXT_SECONDARY_DARK,
            accent=ACCENT_DARK, accent_hover=ACCENT_HOVER_DARK,
            danger=DANGER_DARK, success=SUCCESS_DARK, warn=WARN_DARK,
            radius_sm=RADIUS_SM, radius_md=RADIUS_MD, radius_lg=RADIUS_LG,
            blur_radius=BLUR_RADIUS, saturation=SATURATION
        )
    else:
        return Tokens(
            bg=BG_LIGHT, surface=SURFACE_LIGHT, stroke=STROKE_LIGHT,
            text_primary=TEXT_PRIMARY_LIGHT, text_secondary=TEXT_SECONDARY_LIGHT,
            accent=ACCENT_LIGHT, accent_hover=ACCENT_HOVER_LIGHT,
            danger=DANGER_LIGHT, success=SUCCESS_LIGHT, warn=WARN_LIGHT,
            radius_sm=RADIUS_SM, radius_md=RADIUS_MD, radius_lg=RADIUS_LG,
            blur_radius=BLUR_RADIUS, saturation=SATURATION
        )

# ─── Base QSS (token interpolasyonu için şablon) ───
def _qss_for_tokens(t: Tokens) -> str:
    return f"""
/* ─── Liquid Glass Base ─── */
QWidget {{
    background: {t.bg};
    color: {t.text_primary};
    font-family: {FONT_UI};
    font-size: {TS_BASE}px;
}}
QLabel {{ color: {t.text_primary}; background: transparent; }}
QScrollBar:vertical {{
    background: transparent; width: 8px; margin: 0px;
}}
QScrollBar::handle:vertical {{
    background: {t.stroke}; min-height: 48px; border-radius: 4px;
}}
QScrollBar::handle:vertical:hover {{ background: {t.text_secondary}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}

/* ─── Glass Card ─── */
QFrame#glassCard {{
    background: {t.surface};
    border: 1px solid {t.stroke};
    border-radius: {t.radius_md}px;
}}
QFrame#glassCard:hover {{ background: {t.surface}; }}

/* ─── Sidebar ─── */
QFrame#glassSidebar {{
    background: {t.surface};
    border-right: 1px solid {t.stroke};
    min-width: 260px; max-width: 260px;
}}
QFrame#glassSidebarCollapsed {{ min-width: 72px; max-width: 72px; }}

/* ─── Nav Item ─── */
QPushButton#navItem {{
    background: transparent; border: none;
    border-left: 3px solid transparent; border-radius: 8px;
    text-align: left; padding: {SP_2}px {SP_4}px;
    font-size: {TS_BASE}px; font-weight: {WEIGHT_MEDIUM};
    color: {t.text_secondary}; margin: {SP_1}px {SP_3}px;
}}
QPushButton#navItem:hover {{ background: {t.stroke}; color: {t.text_primary}; }}
QPushButton#navItem:checked {{
    background: {t.surface}; color: {t.text_primary};
    border-left: 3px solid {t.accent}; font-weight: {WEIGHT_SEMIBOLD};
}}
QPushButton#navItem:focus {{ border-left: 3px solid {t.accent}; }}

/* ─── Buttons ─── */
QPushButton#primary {{
    background: {t.accent}; border: none; border-radius: {RADIUS_SM}px;
    color: {BG_LIGHT}; font-weight: {WEIGHT_SEMIBOLD};
    padding: {SP_2}px {SP_4}px; min-height: 36px;
}}
QPushButton#primary:hover {{ background: {t.accent_hover}; }}
QPushButton#primary:pressed {{ background: {t.accent_hover}; }}
QPushButton#primary:focus {{ border: 2px solid {t.text_primary}; }}

QPushButton#ghost {{
    background: transparent; border: 1px solid {t.stroke};
    border-radius: {RADIUS_SM}px; color: {t.text_primary};
    font-weight: {WEIGHT_MEDIUM}; padding: {SP_2}px {SP_4}px; min-height: 36px;
}}
QPushButton#ghost:hover {{ background: {t.stroke}; border-color: {t.accent}; }}
QPushButton#ghost:focus {{ border: 2px solid {t.accent}; }}

QPushButton#danger {{
    background: {t.danger}; border: none; border-radius: {RADIUS_SM}px;
    color: white; font-weight: {WEIGHT_SEMIBOLD};
    padding: {SP_2}px {SP_4}px; min-height: 36px;
}}
QPushButton#danger:hover {{ background: {t.danger}; opacity: 0.9; }}
QPushButton#danger:focus {{ border: 2px solid {t.text_primary}; }}

/* ─── Inputs ─── */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    background: {t.surface}; border: 1px solid {t.stroke};
    border-radius: {RADIUS_SM}px; padding: {SP_2}px {SP_3}px;
    color: {t.text_primary}; min-height: 36px;
    selection-background-color: {t.accent}; selection-color: {BG_LIGHT};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 2px solid {t.accent};
}}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox QAbstractItemView {{
    background: {t.surface}; border: 1px solid {t.stroke};
    border-radius: {RADIUS_SM}px; selection-background-color: {t.accent};
    selection-color: {BG_LIGHT}; color: {t.text_primary}; padding: {SP_1}px;
}}

/* ─── Slider ─── */
QSlider::groove:horizontal {{ border: none; height: 6px; background: {t.stroke}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: {t.accent}; width: 18px; height: 18px; margin: -6px 0; border-radius: 9px; }}
QSlider::handle:horizontal:hover {{ background: {t.accent_hover}; }}

/* ─── Switch (Toggle) ─── */
QCheckBox#glassSwitch::indicator {{
    width: 44px; height: 26px; border-radius: 13px;
    background: {t.stroke}; border: none;
}}
QCheckBox#glassSwitch::indicator:checked {{ background: {t.accent}; }}
QCheckBox#glassSwitch::indicator:unchecked:hover {{ background: {t.text_secondary}; }}
QCheckBox#glassSwitch::indicator:checked:hover {{ background: {t.accent_hover}; }}
QCheckBox#glassSwitch::indicator:focus {{ border: 2px solid {t.accent}; }}

/* ─── Divider ─── */
QFrame#divider {{ background: {t.stroke}; max-height: 1px; border: none; }}

/* ─── Section Label ─── */
QLabel#sectionLabel {{ color: {t.text_secondary}; font-size: {TS_XS}px; font-weight: {WEIGHT_SEMIBOLD}; letter-spacing: 0.5px; text-transform: uppercase; padding-top: {SP_2}px; }}

/* ─── Toast / Snackbar ─── */
QFrame#glassToast {{
    background: {t.surface}; border: 1px solid {t.stroke};
    border-radius: {RADIUS_MD}px; padding: {SP_3}px {SP_4}px;
}}
QLabel#toastTitle {{ color: {t.text_primary}; font-weight: {WEIGHT_SEMIBOLD}; font-size: {TS_BASE}px; }}
QLabel#toastDesc {{ color: {t.text_secondary}; font-size: {TS_SM}px; }}

/* ─── Dialog / Sheet ─── */
QFrame#glassDialog {{
    background: {t.surface}; border: 1px solid {t.stroke};
    border-radius: {RADIUS_LG}px;
}}
"""

# Global cache for current tokens + stylesheet
_CURRENT_TOKENS: Tokens | None = None
_CURRENT_STYLESHEET: str = ""

def refresh_stylesheet(app: QApplication | None = None, is_dark: bool | None = None) -> str:
    """Uygulama genelinde stylesheet'i yenile. `app` verilirse palette de güncellenir."""
    global _CURRENT_TOKENS, _CURRENT_STYLESHEET
    _CURRENT_TOKENS = get_tokens(is_dark)
    _CURRENT_STYLESHEET = _qss_for_tokens(_CURRENT_TOKENS)
    if app:
        app.setStyleSheet(_CURRENT_STYLESHEET)
    return _CURRENT_STYLESHEET

def current_tokens() -> Tokens:
    if _CURRENT_TOKENS is None:
        refresh_stylesheet()
    return _CURRENT_TOKENS

def current_stylesheet() -> str:
    if not _CURRENT_STYLESHEET:
        refresh_stylesheet()
    return _CURRENT_STYLESHEET
```

- [ ] **Step 4: Run tests → PASS**

- [ ] **Step 5: Commit**

```bash
git add theme.py tests/test_theme.py
git commit -m "feat(theme): Apple Liquid Glass token system, light/dark, semantic colors, SF Pro"
```

---

### Task 1.2: `widgets.py` — Glass Bileşen Kütüphanesi

**Files:**
- Create: `widgets.py` (yeni, tamamen)
- Test: `tests/test_widgets.py` (yeni)

**Interfaces:**
- Consumes: `theme.current_tokens()`, `theme.refresh_stylesheet()`
- Produces: `GlassCard`, `GlassSidebar`, `GlassButton`, `GlassInput`, `GlassComboBox`, `GlassSpinBox`, `GlassSlider`, `GlassSwitch`, `GlassTable`, `GlassTree`, `GlassToast`, `GlassDialog`, `GlassSheet`, `SpringAnimation`, `AsyncWorker`, `AsyncTask`

- [ ] **Step 1: Write failing tests** (örnek bir kaç tane)

```python
# tests/test_widgets.py
import sys
from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)
import theme
theme.refresh_stylesheet(app)

from widgets import GlassCard, GlassButton, GlassSwitch, SpringAnimation

def test_glass_card_has_object_name():
    card = GlassCard()
    assert card.objectName() == "glassCard"

def test_glass_button_types():
    btn = GlassButton("Primary", variant="primary")
    assert btn.objectName() == "primary"
    btn2 = GlassButton("Ghost", variant="ghost")
    assert btn2.objectName() == "ghost"
    btn3 = GlassButton("Danger", variant="danger")
    assert btn3.objectName() == "danger"

def test_glass_switch_toggle():
    sw = GlassSwitch("Test")
    assert sw.objectName() == "glassSwitch"
    assert not sw.isChecked()
    sw.setChecked(True)
    assert sw.isChecked()

def test_spring_animation_easing():
    anim = SpringAnimation(duration=100)
    # QEasingCurve spline ile spring benzeri
    assert anim.easingCurve().type() == anim.easingCurve().Type.Custom
```

- [ ] **Step 2: Run → FAIL**

- [ ] **Step 3: Implement `widgets.py`** (Büyük dosya — spec §7 bileşen listesi birebir)

> Not: Tam implementasyon çok uzun; burada imzalar ve kritik kısımlar. Gerçek implementasyonda her sınıf yazılır.

```python
# widgets.py — YENİ TAM İÇERİK (Özet: sınıf imzaları ve kritik metodlar)
"""Liquid Glass Bileşen Kütüphanesi."""
from __future__ import annotations
import sys
from typing import Callable, Any, Optional
from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, QRect, QPoint, QSize,
    QThread, pyqtSignal, QObject, QTimer, QParallelAnimationGroup,
    QSequentialAnimationGroup, QAbstractAnimation
)
from PyQt6.QtWidgets import (
    QWidget, QFrame, QPushButton, QLabel, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QSlider, QCheckBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QTreeWidget, QTreeWidgetItem,
    QScrollArea, QGraphicsBlurEffect, QGraphicsDropShadowEffect,
    QDialog, QMessageBox, QStyleOption, QStyle, QApplication
)
from PyQt6.QtGui import QPainter, QColor, QFont, QIcon, QPixmap, QPaintEvent

import theme

# ─── SpringAnimation ───
class SpringAnimation(QPropertyAnimation):
    """Spring benzeri interruptible animasyon (damping=0.85, response=0.35)."""
    def __init__(self, target: QObject, prop: bytes, duration: int = 350, parent=None):
        super().__init__(target, prop, parent)
        self.setDuration(duration)
        # Custom easing: cubic-bezier(0.33, 1.53, 0.68, 0.67) ≈ spring
        curve = QEasingCurve()
        # Qt'de spring için spline kullanmak gerekiyor; basit yaklaşım:
        curve.setType(QEasingCurve.Type.OutCubic)  # placeholder; gerçek spring için spline
        self.setEasingCurve(curve)

# ─── AsyncWorker / AsyncTask ───
class AsyncWorker(QObject):
    """Thread-safe sistem çağrısı worker'ı."""
    finished = pyqtSignal(object)  # result
    error = pyqtSignal(str)
    progress = pyqtSignal(int, str)  # percent, message

    def __init__(self, fn: Callable, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

class AsyncTask:
    """Yüksek seviye async task wrapper: thread + worker + progress dialog."""
    def __init__(self, parent: QWidget, fn: Callable, *args,
                 title: str = "İşlem", cancellable: bool = False, **kwargs):
        self.parent = parent
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.title = title
        self.cancellable = cancellable
        self.thread: QThread | None = None
        self.worker: AsyncWorker | None = None

    def start(self, on_finished: Callable[[Any], None] | None = None,
              on_error: Callable[[str], None] | None = None,
              on_progress: Callable[[int, str], None] | None = None):
        self.thread = QThread()
        self.worker = AsyncWorker(self.fn, *self.args, **self.kwargs)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(lambda r: self._finish(r, on_finished))
        self.worker.error.connect(lambda e: self._error(e, on_error))
        if on_progress:
            self.worker.progress.connect(on_progress)
        self.thread.start()

    def _finish(self, result, callback):
        if self.thread:
            self.thread.quit()
            self.thread.wait()
        if callback:
            callback(result)

    def _error(self, msg, callback):
        if self.thread:
            self.thread.quit()
            self.thread.wait()
        if callback:
            callback(msg)
        else:
            GlassToast.error(self.parent, msg)

    def cancel(self):
        if self.thread and self.thread.isRunning():
            self.thread.terminate()
            self.thread.wait()

# ─── GlassCard ───
class GlassCard(QFrame):
    """Blur surface kart — elevation seviyeli."""
    ELEVATION_NONE = 0
    ELEVATION_LOW = 1   # sadece blur
    ELEVATION_MED = 2   # blur + hafif shadow
    ELEVATION_HIGH = 3  # blur + shadow + border highlight

    def __init__(self, elevation: int = ELEVATION_LOW, parent=None):
        super().__init__(parent)
        self.setObjectName("glassCard")
        self._elevation = elevation
        self._setup_blur()

    def _setup_blur(self):
        # QGraphicsBlurEffect performans için dikkatli kullan
        if self._elevation > 0:
            blur = QGraphicsBlurEffect(self)
            blur.setBlurRadius(theme.current_tokens().blur_radius)
            self.setGraphicsEffect(blur)
        if self._elevation >= self.ELEVATION_MED:
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(24)
            shadow.setOffset(0, 4)
            shadow.setColor(QColor(0, 0, 0, 40))
            self.setGraphicsEffect(shadow)

# ─── GlassSidebar ───
class GlassSidebar(QFrame):
    """Collapsible sidebar — spring animate width."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("glassSidebar")
        self._collapsed = False
        self._anim = SpringAnimation(self, b"maximumWidth", 300)
        self._anim.finished.connect(self._on_anim_finished)

    def toggle(self):
        tokens = theme.current_tokens()
        target = 72 if not self._collapsed else 260
        self._anim.setStartValue(self.width())
        self._anim.setEndValue(target)
        self._anim.start()
        self._collapsed = not self._collapsed
        self.setObjectName("glassSidebarCollapsed" if self._collapsed else "glassSidebar")
        self.style().unpolish(self)
        self.style().polish(self)

    def _on_anim_finished(self):
        pass

# ─── GlassButton ───
class GlassButton(QPushButton):
    VARIANTS = ("primary", "ghost", "danger", "success")

    def __init__(self, text: str = "", variant: str = "primary",
                 icon: QIcon | None = None, parent=None):
        super().__init__(text, parent)
        assert variant in self.VARIANTS
        self.setObjectName(variant)
        self._variant = variant
        if icon:
            self.setIcon(icon)
            self.setIconSize(QSize(18, 18))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        # Press animasyonu
        self.pressed.connect(self._on_pressed)
        self.released.connect(self._on_released)

    def _on_pressed(self):
        anim = SpringAnimation(self, b"geometry", 100)
        rect = self.geometry()
        anim.setStartValue(rect)
        anim.setEndValue(rect.adjusted(1, 1, -1, -1))
        anim.start()

    def _on_released(self):
        anim = SpringAnimation(self, b"geometry", 150)
        rect = self.geometry()
        anim.setStartValue(rect)
        anim.setEndValue(rect.adjusted(-1, -1, 1, 1))
        anim.start()

# ─── GlassInput / GlassComboBox / GlassSpinBox / GlassSlider ───
class GlassInput(QLineEdit):
    def __init__(self, placeholder: str = "", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)

class GlassComboBox(QComboBox):
    def __init__(self, items: list[str] | None = None, parent=None):
        super().__init__(parent)
        if items:
            self.addItems(items)

class GlassSpinBox(QSpinBox):
    def __init__(self, minimum: int = 0, maximum: int = 100, parent=None):
        super().__init__(parent)
        self.setRange(minimum, maximum)

class GlassDoubleSpinBox(QDoubleSpinBox):
    def __init__(self, minimum: float = 0.0, maximum: float = 100.0, decimals: int = 1, parent=None):
        super().__init__(parent)
        self.setRange(minimum, maximum)
        self.setDecimals(decimals)

class GlassSlider(QSlider):
    def __init__(self, minimum: int = 0, maximum: int = 100, parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.setRange(minimum, maximum)

# ─── GlassSwitch ───
class GlassSwitch(QCheckBox):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setObjectName("glassSwitch")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

# ─── GlassTable ───
class GlassTable(QTableWidget):
    def __init__(self, headers: list[str], parent=None):
        super().__init__(parent)
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setAlternatingRowColors(False)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

# ─── GlassTree ───
class GlassTree(QTreeWidget):
    def __init__(self, headers: list[str], parent=None):
        super().__init__(parent)
        self.setHeaderLabels(headers)
        self.setRootIsDecorated(True)
        self.setAlternatingRowColors(False)

# ─── GlassToast ───
class GlassToast(QFrame):
    """Slide+fade toast — action butonlu."""
    @staticmethod
    def info(parent: QWidget, title: str, desc: str = "", action_text: str = "",
             action: Callable | None = None, duration: int = 4000):
        toast = GlassToast(parent, "info", title, desc, action_text, action)
        toast.show_animated(duration)

    @staticmethod
    def success(parent: QWidget, title: str, desc: str = "", **kw):
        return GlassToast.info(parent, title, desc, **kw)

    @staticmethod
    def warning(parent: QWidget, title: str, desc: str = "", **kw):
        return GlassToast.info(parent, title, desc, **kw)

    @staticmethod
    def error(parent: QWidget, title: str, desc: str = "", **kw):
        return GlassToast.info(parent, title, desc, **kw)

    def __init__(self, parent: QWidget, level: str, title: str, desc: str,
                 action_text: str, action: Callable | None):
        super().__init__(parent)
        self.setObjectName("glassToast")
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(12)
        content = QVBoxLayout()
        content.setSpacing(2)
        lbl_title = QLabel(title)
        lbl_title.setObjectName("toastTitle")
        content.addWidget(lbl_title)
        if desc:
            lbl_desc = QLabel(desc)
            lbl_desc.setObjectName("toastDesc")
            content.addWidget(lbl_desc)
        lay.addLayout(content, 1)
        if action_text and action:
            btn = GlassButton(action_text, variant="ghost")
            btn.clicked.connect(action)
            btn.clicked.connect(self.close)
            lay.addWidget(btn)

    def show_animated(self, duration: int):
        # Slide in from bottom + fade
        self.move(self.parent().width() - self.width() - 24,
                  self.parent().height() - self.height() - 24)
        self.show()
        anim = SpringAnimation(self, b"windowOpacity", 200)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.start()
        if duration > 0:
            QTimer.singleShot(duration, self.close_animated)

    def close_animated(self):
        anim = SpringAnimation(self, b"windowOpacity", 200)
        anim.setStartValue(1.0)
        anim.setEndValue(0.0)
        anim.finished.connect(self.deleteLater)
        anim.start()

# ─── GlassDialog / GlassSheet ───
class GlassDialog(QDialog):
    """Backdrop blur dialog — spring enter/exit."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("glassDialog")
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._blur = QGraphicsBlurEffect(self)
        self._blur.setBlurRadius(theme.current_tokens().blur_radius)
        self.setGraphicsEffect(self._blur)

class GlassSheet(QDialog):
    """Bottom sheet — slide up from bottom."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("glassDialog")
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

# ─── GlassPage Mixin (sayfalar için) ───
class GlassPageMixin:
    """Sayfa sınıflarına eklenecek mixin: token refresh, blur kart factory."""
    def glass_card(self, elevation: int = GlassCard.ELEVATION_LOW) -> GlassCard:
        return GlassCard(elevation, self)

    def glass_button(self, text: str, variant: str = "primary", **kw) -> GlassButton:
        return GlassButton(text, variant, **kw)

    def refresh_tokens(self):
        """Tema değiştiğinde çağrılır."""
        theme.refresh_stylesheet(self.window())
        self.update()
```

- [ ] **Step 4: Run tests → PASS**

- [ ] **Step 5: Commit**

```bash
git add widgets.py tests/test_widgets.py
git commit -m "feat(widgets): Glass* component library, SpringAnimation, AsyncWorker"
```

---

### Task 1.3: `pages/base_page.py` — Yeni BasePage + GlassPageMixin

**Files:**
- Modify: `pages/base_page.py` (tamamen yeniden)
- Test: `tests/test_base_page.py` (yeni)

**Interfaces:**
- Consumes: `widgets.GlassPageMixin`, `widgets.GlassCard`, `theme.current_tokens()`
- Produces: `BasePage` (abstract), `refresh_profiles()` sinyali

- [ ] **Step 1: Write failing test**

```python
# tests/test_base_page.py
import sys
from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)
import theme
theme.refresh_stylesheet(app)

from pages.base_page import BasePage

class DummyPage(BasePage):
    def build_ui(self):
        pass

def test_base_page_has_glass_mixin():
    page = DummyPage(profile_id=1)
    assert hasattr(page, 'glass_card')
    assert hasattr(page, 'glass_button')
    assert hasattr(page, 'refresh_tokens')
```

- [ ] **Step 2: Run → FAIL**

- [ ] **Step 3: Implement `pages/base_page.py`**

```python
# pages/base_page.py — YENİ
"""Base page sınıfı — Glass bileşen erişimi, profil değişim sinyali."""
from __future__ import annotations
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QScrollArea

import widgets

class BasePage(QWidget, widgets.GlassPageMixin):
    """Tüm ayar sayfalarının temel sınıfı."""
    refresh_profiles = pyqtSignal()

    def __init__(self, profile_id: int, parent=None):
        super().__init__(parent)
        self.profile_id = profile_id
        self.setObjectName("pageRoot")
        self._build_layout()

    def _build_layout(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Kaydırılabilir içerik alanı
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background: transparent; border: none;")
        self.content = QWidget()
        self.content.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(24, 24, 24, 24)
        self.content_layout.setSpacing(16)
        self.content_layout.addStretch()
        scroll.setWidget(self.content)
        root.addWidget(scroll, 1)

    def build_ui(self) -> None:
        """Alt sınıflar override eder — içerik buraya eklenir."""
        raise NotImplementedError

    def add_card(self, title: str, desc: str = "") -> widgets.GlassCard:
        """Yardımcı: başlıklı kart ekle."""
        card = self.glass_card()
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(8)
        if title:
            lbl = widgets.QLabel(title)
            lbl.setObjectName("cardTitle")
            lbl.setStyleSheet(f"font-size: {theme.TS_LG}px; font-weight: {theme.WEIGHT_SEMIBOLD};")
            lay.addWidget(lbl)
        if desc:
            lbl2 = widgets.QLabel(desc)
            lbl2.setObjectName("cardDesc")
            lbl2.setWordWrap(True)
            lbl2.setStyleSheet(f"color: {theme.current_tokens().text_secondary}; font-size: {theme.TS_BASE}px;")
            lay.addWidget(lbl2)
        self.content_layout.insertWidget(self.content_layout.count() - 1, card)
        return card

    def refresh_tokens(self):
        super().refresh_tokens()
        # Alt bileşenler de yenilensin
        for child in self.findChildren(widgets.GlassCard):
            child.style().unpolish(child)
            child.style().polish(child)
```

- [ ] **Step 4: Run → PASS**

- [ ] **Step 5: Commit**

```bash
git add pages/base_page.py tests/test_base_page.py
git commit -m "feat(pages): BasePage with GlassPageMixin, scroll area, card factory"
```

---

### Task 1.4: `main.py` — Yeni Tema Uygula, Sidebar Collapse, Sayfa Geçiş Animasyonu

**Files:**
- Modify: `main.py` (büyük değişiklik)
- Test: `tests/test_main_ui.py` (yeni)

**Interfaces:**
- Consumes: `theme.refresh_stylesheet()`, `theme.current_tokens()`, `widgets.GlassSidebar`, `widgets.SpringAnimation`, `pages.base_page.BasePage`
- Produces: `MainWindow` yeni temalı, sidebar collapsible, `QStackedWidget` cross-fade geçiş

- [ ] **Step 1: Write failing test**

```python
# tests/test_main_ui.py
import sys
from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)
import theme
theme.refresh_stylesheet(app)

from main import MainWindow

def test_mainwindow_has_glass_sidebar():
    win = MainWindow()
    # Sidebar GlassSidebar tipinde
    from widgets import GlassSidebar
    assert isinstance(win.sidebar, GlassSidebar)
    win.close()

def test_mainwindow_theme_applied():
    win = MainWindow()
    # Stylesheet theme'den gelmeli
    assert "glassCard" in win.styleSheet()
    win.close()
```

- [ ] **Step 2: Run → FAIL**

- [ ] **Step 3: Modify `main.py`** (Kritik değişiklikler)

```python
# main.py — İlgili kısımlar (tam dosya yeniden yazılır)
"""Foxai Settings — Ana uygulama (girişsiz, Liquid Glass)."""
from __future__ import annotations
import sys
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup
from PyQt6.QtGui import QColor, QIcon
from PyQt6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget, QScrollArea, QGraphicsBlurEffect
)

from database import init_db, get_profiles, create_profile, set_default_profile, delete_profile
from pages.panel import PanelPage
from pages.ai import AiPage
from pages.accounts import ProfilesPage  # YENİ AD
from pages.appearance import AppearancePage
from pages.display import DisplayPage
from pages.notifications import NotificationsPage
from pages.privacy import PrivacyPage
from pages.keyboard import KeyboardPage
from pages.mouse import MousePage
from pages.power import PowerPage
from pages.network import NetworkPage
from pages.bluetooth import BluetoothPage
from pages.audio import AudioPage
from pages.software import SoftwarePage
from pages.system_info import SystemInfoPage
from pages.boot import BootPage
from pages.users import UsersPage
from pages.firewall import FirewallPage
from pages.system_services import SystemServicesPage
from pages.flatpak import FlatpakPage      # YENİ
from pages.journal import JournalPage      # YENİ
from pages.kernel import KernelPage        # YENİ
from pages.storage import StoragePage      # YENİ
from pages.containers import ContainersPage # YENİ

import theme
import widgets

# NavItem → GlassButton tabanlı
class NavItem(widgets.GlassButton):
    def __init__(self, text: str, icon_name: str = "", page_index: int = 0, parent=None):
        super().__init__(text, variant="ghost", parent=parent)
        self.setCheckable(True)
        self.page_index = page_index
        self.setMinimumHeight(44)
        self.setText(text)
        if icon_name:
            icon = QIcon.fromTheme(icon_name)
            if not icon.isNull():
                self.setIcon(icon)
                self.setIconSize(QSize(20, 20))
        # Checked stilini QSS'te #navItem:checked ile hallettik

class MainWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.active_profile_id = self._load_default_profile()
        self.setWindowTitle("Foxai Settings")
        self.resize(1280, 840)
        self.setMinimumSize(1000, 700)
        theme.refresh_stylesheet(self.window())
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

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ─── Sidebar ───
        self.sidebar = widgets.GlassSidebar()
        sl = QVBoxLayout(self.sidebar)
        sl.setContentsMargins(0, 24, 0, 0)
        sl.setSpacing(0)

        # Logo + başlık
        header = QWidget()
        hl = QHBoxLayout(header)
        hl.setContentsMargins(16, 0, 16, 16)
        title = QLabel("foxai")
        title.setStyleSheet(f"color: {theme.current_tokens().accent}; font-size: 22px; font-weight: 700;")
        hl.addWidget(title)
        hl.addStretch()
        sl.addWidget(header)

        # Nav items
        nav_scroll = QScrollArea()
        nav_scroll.setWidgetResizable(True)
        nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        nav_scroll.setStyleSheet("background: transparent; border: none;")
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
            ("Profiller", "preferences-desktop-user", 2),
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
            ("Önyükleyici", "system-reboot", 15),
            ("Kullanıcılar", "system-users", 16),
            ("Güvenlik Duvarı", "firewall-config", 17),
            ("Sistem Servisleri", "services", 18),
            # Yeni modüller
            ("Flatpak", "package-x-generic", 19),
            ("Journal", "utilities-log-viewer", 20),
            ("Kernel Param.", "preferences-system", 21),
            ("Depolama", "drive-harddisk", 22),
            ("Konteynerler", "application-x-container", 23),
        ]
        for text, icon, idx in nav_defs:
            btn = NavItem(text, icon, idx)
            btn.clicked.connect(lambda _, i=idx: self._show_page(i))
            nl.addWidget(btn)
            self.nav_items.append(btn)
        nl.addStretch()

        # Profiller bölümü
        sl.addWidget(self._section_label("Profillerim"))
        self.profile_box = QVBoxLayout()
        self.profile_box.setContentsMargins(12, 0, 12, 0)
        self.profile_box.setSpacing(6)
        sl.addLayout(self.profile_box)

        btn_new_prof = widgets.GlassButton("+ Yeni profil", variant="ghost")
        btn_new_prof.clicked.connect(self._add_profile)
        sl.addWidget(btn_new_prof)
        sl.addSpacing(12)

        # Collapse toggle
        btn_collapse = widgets.GlassButton("", variant="ghost")
        btn_collapse.setIcon(QIcon.fromTheme("go-previous"))
        btn_collapse.setToolTip("Kenar çubuğunu daralt/genişlet")
        btn_collapse.clicked.connect(self.sidebar.toggle)
        sl.addWidget(btn_collapse)
        sl.addSpacing(16)

        root.addWidget(self.sidebar)

        # ─── Content ───
        content = QFrame()
        content.setObjectName("contentFrame")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)

        # Top bar
        top = QFrame()
        top.setFixedHeight(70)
        top.setStyleSheet("background: transparent;")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(30, 12, 30, 12)
        tl.setSpacing(14)
        self.avatar = QLabel("●")
        self.avatar.setFixedSize(32, 32)
        self.avatar.setStyleSheet(f"color: {theme.current_tokens().accent}; font-size: 20px;")
        self.lbl_profile_name = QLabel("Profil")
        self.lbl_profile_name.setStyleSheet(f"color: {theme.current_tokens().text_primary}; font-size: 16px; font-weight: 700;")
        self.lbl_profile_email = QLabel("Foxai Settings")
        self.lbl_profile_email.setStyleSheet(f"color: {theme.current_tokens().text_secondary}; font-size: 12px;")
        info = QVBoxLayout()
        info.setContentsMargins(0, 0, 0, 0)
        info.setSpacing(2)
        info.addWidget(self.lbl_profile_name)
        info.addWidget(self.lbl_profile_email)
        tl.addWidget(self.avatar)
        tl.addLayout(info, 1)
        tl.addStretch()
        cl.addWidget(top)

        # Page header
        self.page_title = QLabel("Panel")
        self.page_title.setObjectName("pageTitle")
        self.page_title.setStyleSheet(f"color: {theme.current_tokens().text_primary}; font-size: 28px; font-weight: 800;")
        self.page_desc = QLabel("Sistem durumuna hızlı bakış.")
        self.page_desc.setObjectName("pageDesc")
        self.page_desc.setStyleSheet(f"color: {theme.current_tokens().text_secondary}; font-size: 15px;")
        header_lay = QVBoxLayout()
        header_lay.setContentsMargins(30, 18, 30, 0)
        header_lay.setSpacing(4)
        header_lay.addWidget(self.page_title)
        header_lay.addWidget(self.page_desc)
        cl.addLayout(header_lay)

        # Stack with cross-fade
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: transparent;")
        cl.addWidget(self.stack, 1)

        root.addWidget(content, 1)

        self._refresh_profiles()
        self._update_top_bar()

    def _section_label(self, text: str) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(16, 10, 16, 4)
        lbl = QLabel(text)
        lbl.setObjectName("sectionLabel")
        l.addWidget(lbl)
        return w

    def _refresh_profiles(self):
        while self.profile_box.count():
            item = self.profile_box.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        profiles = get_profiles()
        for p in profiles:
            item = ProfileItem(
                p["id"], p["name"], p["avatar_color"],
                p["id"] == self.active_profile_id,
                on_click=self._switch_profile
            )
            self.profile_box.addWidget(item)
        self.profile_box.addStretch()

    def _update_top_bar(self):
        profiles = get_profiles()
        active = next((p for p in profiles if p["id"] == self.active_profile_id), None)
        if active:
            self.avatar.setStyleSheet(f"color: {active['avatar_color']}; font-size: 20px;")
            self.lbl_profile_name.setText(active["name"])
            self.lbl_profile_email.setText(f"Profil #{active['id']}")
        else:
            self.lbl_profile_name.setText("Profil yok")

    def _switch_profile(self, pid: int):
        self.active_profile_id = pid
        set_default_profile(pid)
        self._refresh_profiles()
        self._update_top_bar()
        self._reload_pages()

    def _add_profile(self):
        from PyQt6.QtWidgets import QInputDialog, QColorDialog
        from PyQt6.QtGui import QColor
        name, ok = QInputDialog.getText(self, "Yeni profil", "Profil adı:")
        if not ok or not name.strip():
            return
        color = QColorDialog.getColor(QColor(theme.current_tokens().accent), self, "Avatar rengi")
        if not color.isValid():
            return
        pid = create_profile(name.strip(), color.name())
        self.active_profile_id = pid
        set_default_profile(pid)
        self._refresh_profiles()
        self._update_top_bar()
        self._reload_pages()

    def _reload_pages(self):
        while self.stack.count():
            w = self.stack.widget(0)
            self.stack.removeWidget(w)
            w.deleteLater()
        self.pages = []
        self._show_page(0)

    def _show_page(self, index: int):
        for i, btn in enumerate(self.nav_items):
            btn.setChecked(i == index)

        while self.stack.count() <= index:
            self._create_page(self.stack.count())

        # Cross-fade transition
        old_widget = self.stack.currentWidget()
        new_widget = self.stack.widget(index)
        if old_widget and old_widget != new_widget:
            self._cross_fade(old_widget, new_widget, index)
        else:
            self.stack.setCurrentIndex(index)

        page = self.stack.widget(index)
        if hasattr(page, "refresh_profiles"):
            page.refresh_profiles.emit()

        titles = [
            "Panel", "AI Asistan", "Profiller", "Görünüm", "Ekran",
            "Bildirimler", "Gizlilik & Güvenlik", "Klavye", "Fare & Touchpad",
            "Güç & Pil", "Ağ & İnternet", "Bluetooth", "Ses & Aygıt",
            "Yazılım & Güncelleme", "Donanım & Sistem Bilgisi", "Önyükleyici",
            "Kullanıcılar", "Güvenlik Duvarı", "Sistem Servisleri",
            "Flatpak", "Journal", "Kernel Parametreleri", "Depolama", "Konteynerler"
        ]
        descs = [
            "Kaynaklar, güncellemeler ve güvenlik özeti.",
            "Yerel Ollama ile sohbet; sistem bağlamı ve komut uygulama.",
            "Profillerinizi yönetin; ayar setlerini izole edin.",
            "Tema, accent, font, scaling, duvar kağıdı.",
            "Çözünürlük, yenileme hızı, HDR, VRR, çoklu ekran.",
            "Uygulama bazlı izinler, Rahatsız Etmeyin, ses.",
            "Portal izinleri, telemetri, firewall, şifreleme.",
            "Dil, XKB seçenekleri, erişilebilirlik tuşları.",
            "Hassasiyet, doğal kaydırma, jesteler, touchpad.",
            "Güç profili, uyku, kapak davranışı, şarj limiti.",
            "Wi-Fi, Ethernet, VPN, DNS-over-TLS, MAC randomize.",
            "Cihaz eşleştirme, A2DP codec, Swift Pair.",
            "PipeWire cihazlar, per-uygulama ses, profil seçimi.",
            "DNF/Flatpak depoları, güncellemeler, izinler.",
            "CPU, RAM, disk, GPU, S.M.A.R.T., termal.",
            "GRUB varsayılan, parametreler, BLS, fwupd.",
            "Sistem kullanıcıları, sudoers, gruplar, oturum.",
            "firewall-cmd zones, portlar, rich rules, loglar.",
            "systemd units, boot grafiği, failed units, override.",
            "Flatpak remotes, uygulamalar, izinler, onarım.",
            "journalctl filtreleme, takip, renkli loglar.",
            "sysctl runtime, boot cmdline, /etc/sysctl.d.",
            "ZFS/Btrfs snapshot, scrub, quota, send/receive.",
            "Podman/Docker images, containers, compose, Quadlet.",
        ]
        self.page_title.setText(titles[index])
        self.page_desc.setText(descs[index])

    def _cross_fade(self, old: QWidget, new: QWidget, index: int):
        """Spring cross-fade + slide transition."""
        old.setGraphicsEffect(None)
        new.setGraphicsEffect(None)
        # Opacity animasyonu
        from PyQt6.QtWidgets import QGraphicsOpacityEffect
        old_eff = QGraphicsOpacityEffect(old)
        new_eff = QGraphicsOpacityEffect(new)
        old.setGraphicsEffect(old_eff)
        new.setGraphicsEffect(new_eff)
        new_eff.setOpacity(0.0)

        self.stack.setCurrentIndex(index)

        # Eski fade out, yeni fade in (paralel)
        anim_group = QParallelAnimationGroup(self)
        anim_out = QPropertyAnimation(old_eff, b"opacity")
        anim_out.setDuration(200)
        anim_out.setStartValue(1.0)
        anim_out.setEndValue(0.0)
        anim_out.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim_in = QPropertyAnimation(new_eff, b"opacity")
        anim_in.setDuration(200)
        anim_in.setStartValue(0.0)
        anim_in.setEndValue(1.0)
        anim_in.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim_group.addAnimation(anim_out)
        anim_group.addAnimation(anim_in)
        anim_group.finished.connect(lambda: self._cleanup_effects(old, new))
        anim_group.start()
        self._current_transition = anim_group

    def _cleanup_effects(self, old: QWidget, new: QWidget):
        old.setGraphicsEffect(None)
        new.setGraphicsEffect(None)

    def _create_page(self, index: int):
        pid = self.active_profile_id if self.active_profile_id != -1 else 0
        page_map = {
            0: lambda: PanelPage(pid),
            1: lambda: AiPage(pid),
            2: lambda: ProfilesPage(pid, self._switch_profile),
            3: lambda: AppearancePage(pid),
            4: lambda: DisplayPage(pid),
            5: lambda: NotificationsPage(pid),
            6: lambda: PrivacyPage(pid),
            7: lambda: KeyboardPage(pid),
            8: lambda: MousePage(pid),
            9: lambda: PowerPage(pid),
            10: lambda: NetworkPage(pid),
            11: lambda: BluetoothPage(pid),
            12: lambda: AudioPage(pid),
            13: lambda: SoftwarePage(pid),
            14: lambda: SystemInfoPage(pid),
            15: lambda: BootPage(pid),
            16: lambda: UsersPage(pid),
            17: lambda: FirewallPage(pid),
            18: lambda: SystemServicesPage(pid),
            19: lambda: FlatpakPage(pid),
            20: lambda: JournalPage(pid),
            21: lambda: KernelPage(pid),
            22: lambda: StoragePage(pid),
            23: lambda: ContainersPage(pid),
        }
        page = page_map.get(index, lambda: QWidget())()
        self.pages.append(page)
        self.stack.addWidget(page)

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
```

- [ ] **Step 4: Run tests → PASS**

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_main_ui.py
git commit -m "feat(main): Liquid Glass theme, collapsible sidebar, cross-fade pages, 24 modules"
```

---

## Aşama 2-4: Sayfa Gerçekleştirme (Batch'ler)

Her sayfa için **ayrı Task** — ama planında özetleyelim. Şablon:

### Task 2.N: `pages/<name>.py` — Gerçek Sayfa Implementasyonu

**Files:**
- Modify: `pages/<name>.py` (tamamen yeniden)
- Test: `tests/test_page_<name>.py` (en az 1 entegrasyon testi)

**Interfaces:**
- Consumes: `BasePage`, `widgets.GlassCard`, `widgets.GlassButton`, `widgets.GlassInput`, `widgets.GlassSwitch`, `widgets.GlassComboBox`, `widgets.GlassSlider`, `widgets.GlassTable`, `widgets.AsyncTask`, `theme.current_tokens()`
- Produces: Sayfa sınıfı `build_ui()` override, sistem çağrıları `AsyncTask` ile, profil değişiminde `refresh_profiles.emit()` bağlanır

**System Calls (Örnekler):**
- Panel: `psutil.cpu_percent()`, `psutil.virtual_memory()`, `psutil.disk_usage()`, `subprocess.run(["dnf", "check-update", "-q"])`
- Network: `nmcli -t -f NAME,TYPE,DEVICE,STATE con show`, `nmcli device wifi list`
- Firewall: `firewall-cmd --list-all-zones`, `firewall-cmd --add-port=...`
- Boot: `grubby --default-kernel`, `grubby --info=ALL`, `/etc/default/grub` parse
- Software: `dnf repolist`, `dnf updateinfo list`, `flatpak remote-list`, `flatpak list`
- AI: `httpx.AsyncClient` → `http://localhost:11434/api/tags`, `/api/chat`
- Journal: `journalctl -n 200 --output=json`
- Kernel: `sysctl -a`, `/proc/cmdline`, `grubby --args`
- Storage: `zfs list`, `btrfs subvolume list`, `lsblk -J`
- Containers: `podman ps -a --format json`, `podman images --format json`

**Common Pattern (her sayfa):**
```python
class XxxPage(BasePage):
    def __init__(self, profile_id: int, parent=None):
        super().__init__(profile_id, parent)
        self._worker: widgets.AsyncTask | None = None

    def build_ui(self):
        # 1. GlassCard'lar ile bölümler
        # 2. Her kontrole AsyncTask ile veri yükle
        # 3. Yazma kontrolleri (switch, button) → AsyncTask + pkexec
        pass

    def _refresh_data(self):
        # AsyncTask ile sistem verisi çek, UI güncelle
        pass

    def closeEvent(self, e):
        if self._worker:
            self._worker.cancel()
        super().closeEvent(e)
```

**Sayfa Listesi (24 adet):**

| # | Dosya | Sistem Entegrasyonu | Kritik Test |
|---|-------|---------------------|-------------|
| 1 | `panel.py` | psutil, dnf check-update, fwupdmgr | CPU/RAM kartları güncellenir |
| 2 | `ai.py` | Ollama HTTP, journalctl, lscpu | Model listesi yüklenir |
| 3 | `accounts.py` → `profiles.py` | DB profiller | Profil ekle/sil/renk değiştir |
| 4 | `appearance.py` | gsettings, kwriteconfig5, plasma-apply-colorscheme | Tema değiştirme çalışır |
| 5 | `display.py` | kscreen-doctor, wlr-randr, xrandr, ddcutil | Çözünürlük listesi gelir |
| 6 | `notifications.py` | gsettings, kwriteconfig5 | Rahatsız etmeyin toggle |
| 7 | `privacy.py` | flatpak permission, firewall-cmd, systemd-analyze | Kamera/mikrofon toggle |
| 8 | `keyboard.py` | localectl, gsettings, kwriteconfig5 | XKB seçenekleri listesi |
| 9 | `mouse.py` | gsettings, libinput | Hassasiyet slider çalışır |
| 10 | `power.py` | power-profiles-daemon, logind.conf | Güç profili değiştirme |
| 11 | `network.py` | nmcli, resolvectl | Wi-Fi listesi, VPN import |
| 12 | `bluetooth.py` | bluetoothctl, bluez D-Bus | Cihaz tarama, eşleştirme |
| 13 | `audio.py` | pactl/wpctl, alsa | Cihaz profili değiştirme |
| 14 | `software.py` | dnf/rpm-ostree, flatpak | Paket kur/güncelle |
| 15 | `system_info.py` | lscpu, lspci, lsblk, dmidecode, glxinfo | Donanım tablosu dolu |
| 16 | `boot.py` | grub2-editenv, grubby, /etc/default/grub | Kernel parametre düzenleme |
| 17 | `users.py` | getent, usermod, gpasswd, chage, polkit | Sudoers görüntüleme |
| 18 | `firewall.py` | firewall-cmd, nft | Zone/kural ekleme |
| 19 | `system_services.py` | systemctl, systemd-analyze | Unit başlat/durdur |
| 20 | `flatpak.py` | flatpak CLI | Remotes, izinler, onarım |
| 21 | `journal.py` | journalctl | Filtreleme, takip, renk |
| 22 | `kernel.py` | sysctl, /proc/cmdline, grubby | Parametre düzenleme |
| 23 | `storage.py` | zfs, btrfs, lsblk | Snapshot listeleme |
| 24 | `containers.py` | podman/docker, compose | Container logları |

> Her sayfa için **ayrı commit**: `git add pages/x.py tests/test_page_x.py && git commit -m "feat(page): implement XxxPage with real system integration"`

---

## Aşama 5: AI Asistan Güçlendirme

### Task 5.1: `pages/ai_context.py` — Sistem Bağlam Motoru

**Files:**
- Create: `pages/ai_context.py`
- Test: `tests/test_ai_context.py`

**Interfaces:**
- Produces: `build_system_context(profile_id: int) -> str`, `extract_commands(text: str) -> list[str]`

### Task 5.2: `pages/ai_model_manager.py` — Model Yönetim UI

**Files:**
- Create: `pages/ai_model_manager.py`
- Test: `tests/test_ai_model_manager.py`

**Interfaces:**
- Produces: `ModelManagerWidget` (GlassCard içinde), `pull_model(name: str) -> AsyncTask`, `remove_model(name: str) -> AsyncTask`

### Task 5.3: `pages/ai.py` — AiPage Güncelle (Context + Command Apply + Model Manager)

**Files:**
- Modify: `pages/ai.py` (zaten Task 2.2'de yazıldı, genişletilir)
- Test: `tests/test_ai_page.py`

**Interfaces:**
- Consumes: `ai_context.build_system_context`, `ai_model_manager.ModelManagerWidget`, `widgets.GlassToast` (komut onayı)
- Produces: Sohbet akışı + sistem prompt enjeksiyonu + `pkexec` komut uygulama

---

## Aşama 6: Paketleme ve Dağıtım

### Task 6.1: `requirements.txt` Güncelle

**Files:**
- Modify: `requirements.txt`

```text
PyQt6>=6.6.0
psutil>=5.9.0
httpx>=0.25.0
pydantic>=2.5.0
python-dotenv>=1.0.0
```

### Task 6.2: `packaging/linux/build.sh` Güncelle (v2.0.0)

**Files:**
- Modify: `packaging/linux/build.sh`

Değişiklikler:
- `VERSION="${VERSION:-2.0.0}"`
- PyInstaller `--hidden-import` listesi: `psutil`, `httpx`, `pydantic`, `pydantic_core`, `json`, `subprocess`, `pathlib`
- RPM/DEB `Requires`/`Depends`: `polkit`, `dnf5`/`dnf`, `firewalld`, `NetworkManager`, `bluez`, `pipewire`, `flatpak`, `podman`, `grub2-tools`, `fwupd`, `smartmontools`, `zfsutils-linux`, `btrfs-progs`, `systemd`, `util-linux`, `procps-ng`, `iproute`, `iptables-nft`, `lvm2`, `mdadm`, `cryptsetup`, `dmidecode`, `pciutils`, `usbutils`, `glxinfo`, `clinfo`

### Task 6.3: Paketleri Üret ve Doğrula

```bash
cd /home/ilkaycan/Belgeler/Varsayılan Proje/foxai-settings
./packaging/linux/build.sh all
# Doğrulama
rpm -qip dist/foxai-settings-2.0.0-1.fc45.noarch.rpm
dpkg-deb -I dist/foxai-settings_2.0.0_all.deb
file dist/FoxAI-Settings-2.0.0-x86_64.AppImage
```

---

## Aşama 7: Erişilebilirlik ve Polis

### Task 7.1: WCAG 2.2 AA Denetimi

- Tüm metin/arka plan kontrastı ≥ 4.5:1 (normal), ≥ 3:1 (large)
- Focus ring: 2px accent, `outline-offset: 2px` (QSS `*:focus`)
- Klavye navigasyonu: Tab sırası, `Esc` kapatır, `Enter`/`Space` tetikler

### Task 7.2: Reduced Motion Desteği

```python
# main.py veya theme.py'de
from PyQt6.QtGui import QGuiApplication
if QGuiApplication.styleHints().prefersReducedMotion():
    # Tüm SpringAnimation duration = 0
    # Cross-fade anında
```

### Task 7.3: High Contrast Modu

```python
# theme.get_tokens() içinde
if QGuiApplication.styleHints().prefersHighContrast():
    # stroke genişliği 2px, blur devre dışı, surface opak
```

### Task 7.4: Performans ve Bellek

- `QGraphicsBlurEffect` sadece kart/sidebar/değişken widget'larda; liste öğelerinde **yok**
- `AsyncTask` thread'leri `closeEvent`/`deleteLater` temizlenir
- Profil değişiminde sayfa `deleteLater` + yeniden oluştur (mevcut zaten)

---

## Toplam Task Sayısı ve Tahmini Süre

| Aşama | Task Sayısı | Tahmin |
|-------|-------------|--------|
| 0: Temizleme | 2 | 1-2 oturum |
| 1: Tema + Widgets | 4 | 2-3 oturum |
| 2-4: 24 Sayfa | 24 | 8-12 oturum |
| 5: AI Güçlendirme | 3 | 2 oturum |
| 6: Paketleme | 3 | 1 oturum |
| 7: A11y/Polis | 4 | 1-2 oturum |
| **TOPLAM** | **40** | **~15-22 oturum** |

---

## Onay ve Çalıştırma Yöntemi

Plan kaydedildi: `docs/superpowers/plans/2026-12-03-foxai-redesign.md`

**Önerilen yürütme:** **Subagent-driven** — Her task bağımsız, arayüzler (Interfaces) net tanımlı, 24 sayfa parallelizable batch'lerde. Hata maliyeti yüksek (UI regression), bu yüzden her task başına ayrı reviewer.

**Onay veriyor musunuz?** `subagent-driven` ile başlayayım mı?