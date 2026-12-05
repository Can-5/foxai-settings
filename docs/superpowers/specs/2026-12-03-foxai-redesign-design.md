# FoxAI Settings — Yeniden Tasarım ve Gerçekleştirme Spec

**Tarih:** 2026-12-03  
**Sürüm:** 2.0.0 (breaking)  
**Durum:** Taslak — onay bekleniyor

---

## 1. Neden ve Hedefler

Mevcut v1.0.0: 19 modül iskeleti, giriş/hesap sistemi, "atölye enstrümanı" koyu tema. Çoğu sayfa stub/placeholder.

**İstenenler:**
- Giriş ekranı yok; profiller kalsın ama otomatik seçimsiz giriş.
- **Apple Liquid Glass / macOS Tahoe** görsel dili (frosted glass, semantic colors, SF Pro, spring motion).
- **Tüm 19 modül** gerçek sistem entegrasyonuyla çalışır hale.
- **Yeni modüller**: Flatpak, Systemd Journal, Kernel Params, ZFS/Btrfs, Konteyner.
- **AI Asistan** güçlendirme: bağlam enjeksiyonu, komut önerisi+uygula, model yönetimi.

**Başarı kriterleri:**
- Uygulama açılır açılmaz ana pencere gelir (login yok).
- Her sayfa en az bir gerçek sistem işlemi yapar (okuma/yazma).
- Tema tokenları `theme.py`'de merkezi; sayfalarda hardcode hex yok.
- WCAG 2.2 AA kontrast, klavye navigasyonu, odak halkası.
- Paketleme (AppImage/DEB/RPM) hâlâ çalışır.

---

## 2. Yaklaşımlar ve Seçim

| Parça | Alternatifler | Seçim | Gerekçe |
|-------|--------------|-------|---------|
| **Giriş/Profiller** | A) Tamamen kaldır, tek kullanıcı B) Profiller kalsın, auto-login | **B** | Kullanıcı "profiller kalsın, giriş yok" dedi. Çoklu ayar setleri (ev/ofis/oyun) değerli. |
| **Tema** | A) Mevcut atölye enstrümanı derinleştir B) Apple Liquid Glass C) Yeni minimal flat | **B** | Kullanıcı açıkça "Apple Liquid Glass / macOS Tahoe" istedi. |
| **Sayfa Gerçekleştirme** | A) Sadece stub'ları doldur B) Stub + yeni modüller C) Hepsi + AI güçlendirme | **C** | Kullanıcı "hepsi" dedi. En yüksek değer tek seferde. |
| **Yapım Sırası** | A) Tema → Sayfalar → Paketleme B) Sayfalar → Tema → Paketleme C) Paralel | **A** | Tema tokenları sayfaların bağımlılığı; önce tema bitmeli. |

---

## 3. Mimarî Değişiklikler

### 3.1 Giriş Sistemi Kaldırma
- `main.py`: `LoginPage` sınıfı **silinir**.
- `App._open_main` doğrudan `MainWindow` oluşturur; `account_id` sabit `1` (veya ilk profili temsil eden tek bir "varsayılan hesap" kavramı).
- `database.py`: `accounts` tablosu **kaldırılır**. `profiles` tablosunda `account_id` FK'si kaldırılır; profil artık kök varlık olur. `settings` tablosu `profile_id` FK'sini korur.
- `init_db()`: İlk çalışmada `profiles` boşsa "Varsayılan" profili (`avatar_color=ACCENT`, `is_default=1`) otomatik oluşturulur.
- `MainWindow.__init__`: `account_id` parametresi kaldırılır; `_load_default_profile()` ilk profili veya yeni oluşturulanı yükler.
- `AccountsPage`: "Hesap & Profiller" sayfası **yalnızca profil yönetimi** olur (ekle/sil/rename/renk/değiştir). Giriş/çıkış/şifre UI'si kaldırılır.

### 3.2 Profil Modeli (Basitleştirilmiş)
```sql
-- YENİ ŞEMA
CREATE TABLE profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    avatar_color TEXT NOT NULL DEFAULT '#d6a13e',
    is_default INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(profile_id, key)
);
```

### 3.3 Sayfa Oluşturma ve Navigasyon
- `MainWindow._create_page(index)` `profile_id` alır (artık `account_id` yok).
- `nav_defs` listesi aynı kalır; "Hesap & Profiller" etiketi "Profiller" olabilir.
- Çıkış butonu (`_logout`) **kaldırılır**; profil değiştirme yeterli.

---

## 4. Apple Liquid Glass Tema Sistemi

### 4.1 Tasarım Prensipleri (macOS 26 / Tahoe referansı)
- **Ground**: Çok açık gri-beyaz (`#f5f5f7` light / `#1d1d1f` dark) — "liquid" hissi için yüksek parlaklık aralığı.
- **Surface**: `rgba(255,255,255,0.72)` light / `rgba(28,28,30,0.72)` dark + `backdrop-filter: blur(20px) saturate(180%)`.
- **Stroke**: `rgba(0,0,0,0.08)` light / `rgba(255,255,255,0.12)` dark — 1px hairline.
- **Accent**: Sistem mavi (`#007aff`) — **tek vurgu rengi**; pirinç (`#d6a13e`) **kaldırılır**.
- **Typography**: SF Pro (system-ui) / SF Mono. Cantarell/Liberation Mono **kaldırılır**.
- **Radius**: 12px (card), 8px (button/input), 16px (sheet/popover).
- **Motion**: Spring (damping: 0.85, response: 0.35) — interruptible, `prefers-reduced-motion` saygılı.
- **Elevation**: 3 seviye (base, raised, overlay) — gölge yerine blur + opacity.

### 4.2 Token Mimarisi (`theme.py`)
```python
# theme.py — YENİ (Liquid Glass)
from PyQt6.QtGui import QColor

# -- Semantic Colors (Light / Dark) --
# Light
BG_LIGHT = "#f5f5f7"
SURFACE_LIGHT = "rgba(255,255,255,0.72)"
STROKE_LIGHT = "rgba(0,0,0,0.08)"
TEXT_PRIMARY_LIGHT = "#1d1d1f"
TEXT_SECONDARY_LIGHT = "#6e6e73"
ACCENT_LIGHT = "#007aff"
ACCENT_HOVER_LIGHT = "#0056cc"
DANGER_LIGHT = "#ff3b30"
SUCCESS_LIGHT = "#34c759"

# Dark
BG_DARK = "#1d1d1f"
SURFACE_DARK = "rgba(28,28,30,0.72)"
STROKE_DARK = "rgba(255,255,255,0.12)"
TEXT_PRIMARY_DARK = "#f5f5f7"
TEXT_SECONDARY_DARK = "#98989d"
ACCENT_DARK = "#0a84ff"
ACCENT_HOVER_DARK = "#409cff"
DANGER_DARK = "#ff453a"
SUCCESS_DARK = "#32d74b"

# -- Shared --
RADIUS_SM = 8
RADIUS_MD = 12
RADIUS_LG = 16
BLUR_RADIUS = 20
SATURATION = 180

FONT_UI = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'SF Pro Display', 'Helvetica Neue', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, 'SF Mono', 'Liberation Mono', monospace"

# -- Type Scale --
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

# -- Spacing (4pt base) --
SP_1 = 4
SP_2 = 8
SP_3 = 12
SP_4 = 16
SP_5 = 20
SP_6 = 24
SP_8 = 32
SP_10 = 40
SP_12 = 48
```

### 4.3 QSS + Blur Uygulaması
PyQt6'da native `backdrop-filter` yok. Yöntem:
1. **QSS** ile `background: rgba(...)` + `border: 1px solid ...` + `border-radius`.
2. **`QGraphicsBlurEffect`** widget'a uygulanır (sadece container/frame'ler için, performans).
3. **`QWidget.setAttribute(Qt.WA_TranslucentBackground)`** + `QWidget.setWindowFlag(Qt.FramelessWindowHint)` ana pencere için (opsiyonel, native titlebar korunsa da).
4. **Sidebar/Content kartları** ayrı `QFrame` subclass'ları (`GlassCard`, `GlassSidebar`, `GlassHeader`) — `widgets.py`'de.

### 4.4 Karanlık/Aydınlık Mod
- `QApplication.palette()` + `QStyleHints.colorScheme()` (Qt 6.5+) ile sistem temasını takip.
- `theme.py`'de `get_tokens(is_dark: bool)` fonksiyonu; `MainWindow` başlangıçta ve sistem değişikliğinde yeniler.

### 4.5 Motion (Animasyon) Sistemi
- `widgets.py`'de `SpringAnimation` yardımcı sınıfı (`QPropertyAnimation` + custom easing via `QEasingCurve` spline).
- Kullanım alanları: sidebar collapse/expand, sayfa geçişi (cross-fade + slide), kart hover/pressed, toast/bildirim girip çıkışı.
- `prefers-reduced-motion` → animasyon süresi 0, anında geçiş.

---

## 5. Sayfa Gerçekleştirme — 19 Modül + Yeni Modüller

Her sayfa `BasePage` subclass'ı; `refresh_profiles()` sinyaliyle profil değişiminde yenilenir. Sistem çağrıları **async/threaded** (UI donmaması için) — `QThread` + `Worker` pattern.

| Sayfa | Sistem Entegrasyonu (Örnek) | Yeni Özellik |
|-------|----------------------------|--------------|
| **Panel** | `psutil` (CPU/RAM/Disk/Net), `dnf check-update` sayısı, `fwupdmgr get-updates` | Özet kartları tıklanabilir → ilgili sayfaya gider |
| **AI Asistan** | Ollama HTTP API (`/api/chat`, `/api/tags`), `journalctl -n 100`, `lscpu`, `lsblk` | **Bağlam enjeksiyonu** (donanım+loglar), **Komut önerisi+Uygula butonu**, **Model indirme/yönetim UI** |
| **Profiller** | (Yerel DB) | Profil kopyalama, dışa/İçe aktar (JSON) |
| **Görünüm** | `gsettings` (GTK tema), `kwriteconfig5` (KDE), `plasma-apply-colorscheme`, fontconfig | Tema modu (light/dark/system), accent renk seçici (sistem accent'ını override etme), scaling |
| **Ekran** | `kscreen-doctor` (KDE), `wlr-randr` (wlroots), `xrandr` (X11), `ddcutil` (parlaklık) | Çoklu ekran düzeni kaydet/yükle, HDR toggle, VRR |
| **Bildirimler** | `gsettings org.freedesktop.Notifications`, `kwriteconfig5 plasmashell` | Uygulama bazlı izin matrisi, "Rahatsız etmeyin" zamanlama |
| **Gizlilik** | `flatpak permission-*`, `firewall-cmd`, `systemd-analyze` | Portal izinleri (kamera/mikrofon/konum), telemetri kapatma (gnome/kde) |
| **Klavye** | `localectl`, `gsettings org.gnome.desktop.input-sources`, `kwriteconfig5 kcm_inputrc` | XKB seçenekleri (caps->esc, compose key), erişilebilirlik (sticky/slow/bounce keys) |
| **Fare** | `gsettings org.gnome.desktop.peripherals.mouse`, `libinput` config | Hassasiyet eğrisi editörü, doğal kaydırma, multi-touch jestleri |
| **Güç** | `power-profiles-daemon` (performance/balanced/power-saver), `logind.conf` (HandleLidSwitch), `gnome-session-inhibit` | Pil şarj limiti (ASUS/ThinkPad), uyku öncesi script hook |
| **Ağ** | `nmcli` (connection list, up/down, modify), `resolvectl`, `systemd-resolved` | VPN import (.ovpn), MAC randomize, DNS-over-TLS |
| **Bluetooth** | `bluetoothctl` (scan, pair, connect, trust, remove), `bluez` D-Bus | A2DP codec seçimi (LDAC/aptX), Swift Pair |
| **Ses** | `pactl` / `wpctl` (PipeWire/WirePlumber), `alsa-utils` | Cihaz profili (Pro Audio/HiFi), per-uygulama ses, ekran kaydı sesi |
| **Yazılım** | `dnf` / `rpm-ostree` (update, install, remove, repo enable/disable), `flatpak` | **Flatpak yönetimi** (remotes, install, update, permissions), veri/yedek stratejisi |
| **Donanım** | `lscpu`, `lspci`, `lsblk`, `lsusb`, `dmidecode`, `glxinfo`, `clinfo` | S.M.A.R.T. (smartctl), termal bölgeler, GPU compute modu |
| **Önyükleyici** | `grub2-editenv`, `grubby`, `/etc/default/grub`, `fwupdmgr` | Çekirdek parametre editörü (preset: nvidia, amdgpu, mitigations), BLS entry yönetimi |
| **Kullanıcılar** | `getent passwd/group`, `usermod`, `gpasswd`, `chage`, `polkit` | Sudoers görsel editörü (visudo güvenli), oturum türü (wayland/x11) |
| **Güvenlik Duvarı** | `firewall-cmd` (zone, service, port, rich-rule), `nft list ruleset` | Şirket/ev/profil önceden ayarları, log görüntüleyici |
| **Sistem Servisleri** | `systemctl` (list, start/stop/enable/disable, status), `systemd-analyze blame` | Boot grafiği, failed units uyarısı, override editor |

### Yeni Modüller (Ek Sayfalar)
| Yeni Sayfa | Sistem Entegrasyonu |
|------------|-------------------|
| **Flatpak Yönetimi** | `flatpak` CLI (remotes, list, install, update, uninstall, permission-show/set, repair) |
| **Systemd Journal** | `journalctl` (follow, filter unit/priority/boot, export), renkli log görüntüleyici |
| **Kernel Parametreleri** | `/proc/sys`, `sysctl -a`, `/etc/sysctl.d/`, boot cmdline (`grubby`) |
| **ZFS / Btrfs** | `zfs` / `btrfs` CLI (snapshot, rollback, send/receive, scrub, quota) — varsa göster |
| **Konteynerler** | `podman` / `docker` (ps, images, logs, exec, compose up/down), Quadlet entegrasyonu |

> **Not:** Yeni modüller sidebar'a eklenir (nav_defs genişletilir). Toplam ~24-25 sayfa.

---

## 6. AI Asistan (AiPage) — Detaylı Güçlendirme

### 6.1 Bağlam Motoru
```python
# pages/ai_context.py (yeni)
def build_system_context(profile_id: int) -> str:
    parts = []
    parts.append(f"=== SISTEM ===\n{lscpu()}\n{lsblk()}\n{free -h}\n{ip a}")
    parts.append(f"=== SON BOOT LOG ===\n{journalctl -b -1 -n 50 --no-pager}")
    parts.append(f"=== FAILED UNITS ===\n{systemctl --failed --no-pager}")
    parts.append(f"=== DNF YÜKLENECEK ===\n{dnf check-update -q}")
    return "\n\n".join(parts)
```
Bu metin her sohbet başında **system prompt** olarak enjekte edilir.

### 6.2 Komut Önerisi + Uygula
- Model cevabında `` `bash\ncmd` `` bloğu varsa → parse et → kullanıcıya "Bu komutu çalıştırmak ister misiniz?" toast'u + "Uygula" butonu.
- `polkit` ile yetkilendirme (pkexec / sudo -A) — komut `sudo` gerektiriyorsa parola sor.
- Çıktıyı sohbete ekle.

### 6.3 Model Yönetimi UI
- `ollama list` → tablo (isim, boyut, güncelleme tarihi).
- `ollama pull <model>` → ilerleme çubuğu (stream).
- `ollama rm <model>` → onay dialog.
- Varsayılan model seçimi (profil ayarında saklanır).

---

## 7. Widgets / Bileşen Kütüphanesi (`widgets.py` — Yeniden)

Yeni bileşenler (Liquid Glass stilli):
- `GlassCard` — blur surface, stroke, radius, elevation seviyesi.
- `GlassSidebar` — collapsible (spring), icon-only mode.
- `GlassButton` — primary/ghost/danger/success, loading spinner, spring press.
- `GlassInput` / `GlassComboBox` / `GlassSpinBox` / `GlassSlider` — focus ring, label floating.
- `GlassSwitch` (toggle) — animated thumb, color transition.
- `GlassTable` / `GlassTree` — sticky header, row hover blur, selection.
- `GlassToast` / `GlassSnackbar` — slide+fade, action butonu.
- `GlassDialog` / `GlassSheet` — backdrop blur, spring enter/exit.
- `SpringAnimation` — reusable spring helper.
- `AsyncWorker` / `AsyncTask` — threaded system calls with progress/cancel.

Tüm bileşenler `theme.get_tokens()` kullanır; hardcode renk **yok**.

---

## 8. Paketleme ve Dağıtım

- `packaging/linux/build.sh` **güncellenir**: yeni bağımlılıklar (`psutil`, `ollama` Python client, `pydantic` vb.) `requirements.txt`'e eklenir.
- AppImage: PyInstaller `--hidden-import` listesi genişletilir.
- RPM/DEB: `Requires`/`Depends` sistem paketlerine `polkit`, `dnf`, `firewalld`, `NetworkManager`, `bluez`, `pipewire`, `flatpak`, `podman`, `grub2-tools`, `fwupd`, `smartmontools`, `zfsutils`, `btrfs-progs` eklenir (opsiyonel: `Recommends`).

---

## 9. Erişilebilirlik ve Kalite

- **WCAG 2.2 AA**: Kontrast ≥ 4.5:1 (normal), ≥ 3:1 (large). Focus ring 2px accent, `outline-offset: 2px`.
- **Klavye**: Tab sırası mantıklı, `Esc` kapatır, `Enter`/`Space` tetikler, ok tuşları navigasyon.
- **Reduced Motion**: `QGuiApplication.styleHints().prefersReducedMotion()` kontrolü; animasyonlar anında.
- **High Contrast**: Sistem high-contrast modunda border genişliği 2px, blur devre dışı.
- **Test**: Her sayfa için en az bir entegrasyon testi (mock sistem çağrısıyla).

---

## 10. İş Bölümü ve Sıralama

| Aşama | İşler | Tahmini Boyut |
|-------|-------|---------------|
| **0. Temizleme** | LoginPage sil, DB şeması basitleştir, MainWindow girişsiz açılış | Küçük |
| **1. Tema Sistemi** | `theme.py` baştan (tokenlar, light/dark, get_tokens), `widgets.py` Glass bileşenleri, SpringAnimation | Orta-Büyük |
| **2. İskelet Uygulama** | MainWindow yeni temayı uygula, sidebar collapse, sayfa geçiş animasyonu, profil sistemi | Orta |
| **3. Sayfa Gerçekleştirme (Batch 1: Temel)** | Panel, Profiller, Görünüm, Ekran, Bildirimler, Gizlilik, Klavye, Fare, Güç | Büyük |
| **4. Sayfa Gerçekleştirme (Batch 2: Ağ/Donanım)** | Ağ, Bluetooth, Ses, Yazılım+Flatpak, Donanım, Önyükleyici, Kullanıcılar, Güvenlik Duvarı, Sistem Servisleri | Büyük |
| **5. Yeni Modüller** | Flatpak, Journal, Kernel, ZFS/Btrfs, Konteyner sayfaları | Orta |
| **6. AI Asistan** | Context engine, komut önerisi+uygula, model yönetimi UI | Orta |
| **7. Paketleme & Doğrulama** | build.sh güncelle, AppImage/DEB/RPM üret, test | Küçük-Orta |
| **8. Erişilebilirlik & Polis** | WCAG denetim, reduced motion, high contrast, klavye navigasyon, performans | Küçük |

**Toplam:** Büyük proje (birden fazla oturum). Her aşama ayrı commit/PR ile.

---

## 11. Kullanım Dışı / Anti-Hedefler

- Electron/WebView geçişi yok — native PyQt6 kalır.
- Sunucu/bulut senkronizasyonu yok — yerel-first prensibi korur.
- Hesap/bulut girişi yok.
- Gnome/KDE özel ayarları sadece o DE aktifse göster (feature detection).
- `sudo` şifresi UI'da asla saklanmaz; her yazma işleminde `pkexec`/`sudo -A` ile istenir.

---

## 12. Açık Kararlar (Onay Bekleyen)

1. **Sidebar daraltma**: Varsayılan açık mı, kapalı mı? (Öneri: açık, kullanıcı kapatabilir)
2. **Accent rengi**: Sistem mavi (`#007aff`/`#0a84ff`) mi, yoksa kullanıcı değiştirebilsin mi? (Öneri: sistem accent'ı kullan, override seçeneği Görünüm sayfasında)
3. **Ollama bağımlılığı**: Varsayılan kurulu mu varsayılır, yoksa sayfa içinde "Ollama kurulu değil — kurulum rehberi" mı? (Öneri: ikinci)
4. **Flatpak/Journald/Kernel sayfaları** sidebar'da ayrı grup mu ("Gelişmiş") yoksa düz liste mi? (Öneri: "Sistem" grubu altına)

---

## 13. Onay

Bu spec onaylandığında:
1. `superpowers:writing-plans` çağrılarak detaylı adım adım plan üretilir.
2. Aşama 0-1 (temizleme + tema) başlanır.
3. Her aşama commit + push ile takip edilir.

**Onay:** ☐ Onaylıyorum / ☐ Değişiklik istiyorum (detay belirtin)