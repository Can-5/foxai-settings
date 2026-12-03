#!/usr/bin/env bash
# FoxAI Settings — AppImage, RPM ve DEB derleme betiği.
# Kullanım: VERSION=1.0.0 ./packaging/linux/build.sh [deb|rpm|appimage|all]
set -euo pipefail

VERSION="${VERSION:-1.0.0}"
RELEASE="${RELEASE:-1}"
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
PACKAGING_DIR="$ROOT_DIR/packaging"
DIST_DIR="${DIST_DIR:-$ROOT_DIR/dist}"
WORK_DIR="${WORK_DIR:-$(mktemp -d "${TMPDIR:-/tmp}/foxai-settings-build.XXXXXX")}"
KEEP_WORK="${KEEP_WORK:-0}"

log()  { printf '[foxai-settings] %s\n' "$*"; }
die()  { printf '[foxai-settings] HATA: %s\n' "$*" >&2; exit 1; }
cleanup() {
    if [ "$KEEP_WORK" = "1" ]; then
        log "Geçici dizin korundu: $WORK_DIR"
    else
        rm -rf "$WORK_DIR"
    fi
}
trap cleanup EXIT

# Hedef seçimi (argsız = hepsi).
TARGETS="deb rpm appimage"
if [ $# -gt 0 ]; then
    TARGETS=""
    for arg in "$@"; do
        case "$arg" in
            deb)      TARGETS="$TARGETS deb" ;;
            rpm)      TARGETS="$TARGETS rpm" ;;
            appimage) TARGETS="$TARGETS appimage" ;;
            all)      TARGETS="deb rpm appimage" ;;
            *)        die "bilinmeyen hedef: $arg (deb|rpm|appimage|all)" ;;
        esac
    done
fi
want() { case " $TARGETS " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }

mkdir -p "$DIST_DIR"
log "sürüm=$VERSION release=$RELEASE hedefler:$TARGETS"
log "çalışma dizini: $WORK_DIR"

# ---------------------------------------------------------------- kaynak
STAGE="$WORK_DIR/stage"
mkdir -p "$STAGE"
rsync -a \
    --exclude '.git' --exclude '.github' --exclude '.venv' --exclude 'dist' \
    --exclude '__pycache__' --exclude '*.pyc' --exclude '*.pyo' \
    --exclude '*.db' --exclude '*.sqlite' --exclude '*.sqlite3' \
    --exclude 'foxai-settings.desktop' \
    "$ROOT_DIR/" "$STAGE/"

DESKTOP="$WORK_DIR/foxai-settings.desktop"
sed 's/^Exec=.*/Exec=foxai-settings/' "$PACKAGING_DIR/foxai-settings.desktop.in" > "$DESKTOP"
if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$DESKTOP" || die "desktop dosyası doğrulanamadı"
fi

WRAPPER="$WORK_DIR/foxai-settings"
cat > "$WRAPPER" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /opt/foxai-settings/main.py "$@"
EOF
chmod 0755 "$WRAPPER"

# ------------------------------------------------------------------- deb
if want deb; then
    log "DEB hazırlanıyor..."
    DEB="$WORK_DIR/deb"
    mkdir -p "$DEB/DEBIAN" "$DEB/opt/foxai-settings" "$DEB/usr/bin" \
             "$DEB/usr/share/applications" "$DEB/usr/share/icons/hicolor/256x256/apps"
    cp -a "$STAGE/." "$DEB/opt/foxai-settings/"
    install -m 0755 "$WRAPPER" "$DEB/usr/bin/foxai-settings"
    install -m 0644 "$DESKTOP" "$DEB/usr/share/applications/foxai-settings.desktop"
    install -m 0644 "$PACKAGING_DIR/foxai-settings.png" \
        "$DEB/usr/share/icons/hicolor/256x256/apps/foxai-settings.png"

    SIZE_KB="$(du -sk "$DEB/opt" "$DEB/usr" | awk '{s += $1} END {print s}')"
    cat > "$DEB/DEBIAN/control" <<EOF
Package: foxai-settings
Version: $VERSION
Section: utils
Priority: optional
Architecture: all
Depends: python3, python3-pyqt6
Installed-Size: $SIZE_KB
Maintainer: Can-5 <kygszilkaycan@icloud.com>
Homepage: https://github.com/Can-5/foxai-settings
Description: Modern, gizlilik odaklı kapsamlı ayarlar uygulaması
 YaST benzeri arayüzle ağ, güvenlik duvarı, kullanıcı, hizmetler,
 görünüm ve donanım ayarlarını tek bir pencereden yönetir.
EOF
    DEB_OUT="$DIST_DIR/foxai-settings_${VERSION}_all.deb"
    dpkg-deb --build --root-owner-group "$DEB" "$DEB_OUT" >/dev/null
    log "DEB: $DEB_OUT"
fi

# ------------------------------------------------------------------- rpm
if want rpm; then
    log "RPM hazırlanıyor..."
    RPMBUILD="$WORK_DIR/rpmbuild"
    mkdir -p "$RPMBUILD/SPECS" "$RPMBUILD/SOURCES" "$RPMBUILD/BUILD" \
             "$RPMBUILD/RPMS" "$RPMBUILD/SRPMS"
    tar -czf "$RPMBUILD/SOURCES/foxai-settings-$VERSION.tar.gz" -C "$STAGE" .
    cp "$DESKTOP" "$RPMBUILD/SOURCES/foxai-settings.desktop"
    cp "$PACKAGING_DIR/foxai-settings.png" "$RPMBUILD/SOURCES/foxai-settings.png"

    cat > "$RPMBUILD/SPECS/foxai-settings.spec" <<EOF
%define debug_package %{nil}

Name:           foxai-settings
Version:        $VERSION
Release:        $RELEASE%{?dist}
Summary:        Modern, gizlilik odaklı kapsamlı ayarlar uygulaması
License:        MIT
URL:            https://github.com/Can-5/foxai-settings
Source0:        foxai-settings-%{version}.tar.gz
Source1:        foxai-settings.desktop
Source2:        foxai-settings.png
BuildArch:      noarch
Requires:       python3
Requires:       python3-pyqt6
Requires:       /usr/bin/bash

%description
YaST benzeri arayüzle ağ, güvenlik duvarı, kullanıcı, hizmetler,
görünüm ve donanım ayarlarını tek bir pencereden yöneten uygulama.

%prep
%setup -q -c -n foxai-settings

%build
# Saf Python uygulaması; derleme adımı yok.

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}/opt/foxai-settings
cp -a . %{buildroot}/opt/foxai-settings/
mkdir -p %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/foxai-settings <<'WRAPPER'
#!/bin/sh
exec /usr/bin/python3 /opt/foxai-settings/main.py "\$@"
WRAPPER
chmod 0755 %{buildroot}%{_bindir}/foxai-settings
install -D -m 0644 %{SOURCE1} %{buildroot}%{_datadir}/applications/foxai-settings.desktop
install -D -m 0644 %{SOURCE2} %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/foxai-settings.png

%files
%license LICENSE
%doc README.md DESIGN.md
/opt/foxai-settings
%{_bindir}/foxai-settings
%{_datadir}/applications/foxai-settings.desktop
%{_datadir}/icons/hicolor/256x256/apps/foxai-settings.png

%changelog
* Tue Nov 17 2026 Can-5 <kygszilkaycan@icloud.com> - $VERSION-$RELEASE
- Linux paketleri: AppImage, RPM ve DEB.
EOF

    rpmbuild --define "_topdir $RPMBUILD" -ba "$RPMBUILD/SPECS/foxai-settings.spec" >/dev/null
    RPM_OUT="$(find "$RPMBUILD/RPMS" -name '*.rpm' -type f | head -n1)"
    [ -n "$RPM_OUT" ] || die "RPM üretilemedi"
    cp "$RPM_OUT" "$DIST_DIR/$(basename "$RPM_OUT")"
    log "RPM: $DIST_DIR/$(basename "$RPM_OUT")"
fi

# -------------------------------------------------------------- AppImage
if want appimage; then
    log "AppImage hazırlanıyor..."
    VENV="$ROOT_DIR/.venv"
    if [ ! -x "$VENV/bin/pyinstaller" ]; then
        [ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
        "$VENV/bin/pip" install -q -r "$ROOT_DIR/requirements.txt" pyinstaller
    fi

    PYI="$WORK_DIR/pyinstaller"
    mkdir -p "$PYI/out" "$PYI/build" "$PYI/spec"
    (cd "$ROOT_DIR" && "$VENV/bin/pyinstaller" \
        --noconfirm --clean --onefile --windowed \
        --name foxai-settings \
        --distpath "$PYI/out" --workpath "$PYI/build" --specpath "$PYI/spec" \
        main.py) >/dev/null

    APPDIR="$WORK_DIR/AppDir"
    mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/applications" \
             "$APPDIR/usr/share/icons/hicolor/256x256/apps"
    install -m 0755 "$PYI/out/foxai-settings" "$APPDIR/usr/bin/foxai-settings"
    install -m 0644 "$DESKTOP" "$APPDIR/usr/share/applications/foxai-settings.desktop"
    cp "$DESKTOP" "$APPDIR/foxai-settings.desktop"
    install -m 0644 "$PACKAGING_DIR/foxai-settings.png" \
        "$APPDIR/usr/share/icons/hicolor/256x256/apps/foxai-settings.png"
    cp "$PACKAGING_DIR/foxai-settings.png" "$APPDIR/foxai-settings.png"
    ln -sf foxai-settings.png "$APPDIR/.DirIcon"
    cat > "$APPDIR/AppRun" <<'RUN'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/foxai-settings" "$@"
RUN
    chmod 0755 "$APPDIR/AppRun"

    TOOL="$WORK_DIR/appimagetool-x86_64.AppImage"
    if [ ! -x "$TOOL" ]; then
        curl -fsSL -o "$TOOL" \
            "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
        chmod 0755 "$TOOL"
    fi
    (cd "$WORK_DIR" && ARCH=x86_64 "$TOOL" --appimage-extract-and-run \
        "$APPDIR" "$DIST_DIR/FoxAI-Settings-${VERSION}-x86_64.AppImage") >/dev/null
    log "AppImage: $DIST_DIR/FoxAI-Settings-${VERSION}-x86_64.AppImage"
fi

log "tamamlandı. Çıktılar:"
ls -lh "$DIST_DIR" | sed 's/^/    /'
