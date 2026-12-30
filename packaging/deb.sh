#!/bin/sh
# Builds dist/tuxstyle_<version>_all.deb. Needs only dpkg-deb.
set -e
version=$1 root=build/deb
rm -rf "$root"; mkdir -p "$root/DEBIAN" dist
make -s install DESTDIR="$PWD/$root" PREFIX=/usr
gzip -9n "$root/usr/share/man/man1/tuxstyle.1"
install -Dm644 packaging/copyright "$root/usr/share/doc/tuxstyle/copyright"
gzip -9nc CHANGELOG.md > "$root/usr/share/doc/tuxstyle/NEWS.gz"
cat > "$root/DEBIAN/control" <<EOF
Package: tuxstyle
Version: $version
Architecture: all
Maintainer: Leandro Ramos <ramosbiro@users.noreply.github.com>
Installed-Size: $(du -sk "$root/usr" | cut -f1)
Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-3.0, gir1.2-webkit2-4.1 | gir1.2-webkit2-4.0
Recommends: pkexec | policykit-1, libnotify-bin
Section: utils
Priority: optional
Homepage: https://ramosbiro.github.io/tuxstyle/
Description: icons, colors and curves of the desktop, in your own modes
 TuxStyle redraws the icons of the whole desktop in the colors you choose, with
 an outline if you like, and keeps each look as a mode with its own name. On KDE
 Plasma it also changes the highlight, the curves and the opacity of the menus
 and the bar. Everything stays in the home folder, and one button undoes it.
EOF
dpkg-deb --root-owner-group -Zxz --build "$root" "dist/tuxstyle_${version}_all.deb"
