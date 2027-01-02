Name:           tuxstyle
Version:        %{tux_version}
Release:        1
Summary:        Icons, colors and curves of the desktop, in your own modes
License:        GPL-3.0-or-later AND MIT
URL:            https://ramosbiro.github.io/tuxstyle/
Source0:        tuxstyle-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  make
Requires:       python3 >= 3.10
# openSUSE splits PyGObject and the typelibs, and names them differently
Requires:       python3-gobject
Requires:       (python3-gobject-Gdk if openSUSE-release)
Requires:       (typelib-1_0-Gtk-3_0 if openSUSE-release else gtk3)
Requires:       (typelib-1_0-WebKit2-4_1 if openSUSE-release else webkit2gtk4.1)
Recommends:     polkit
Recommends:     libnotify

%global __python %{nil}
# the style of the context menus is a small library, that only an x86_64 machine uses
%global _binaries_in_noarch_packages_terminate_build 0
%global debug_package %{nil}
%global __requires_exclude_from ^/usr/share/tuxstyle/.*$
%global __provides_exclude_from ^/usr/share/tuxstyle/.*$
%global __brp_python_bytecompile %{nil}

%description
TuxStyle redraws the icons of the whole desktop in the colors you choose, with
an outline if you like, and keeps each look as a mode with its own name. On KDE
Plasma it also changes the highlight, the curves and the opacity of the menus
and the bar. Everything stays in the home folder, and one button undoes it.

%prep
%setup -q

%install
make install DESTDIR=%{buildroot} PREFIX=/usr

%files
%license LICENSE
%doc README.md CHANGELOG.md
/usr/bin/tuxstyle
/usr/share/tuxstyle
/usr/share/applications/*.desktop
/usr/share/icons/hicolor/scalable/apps/*.svg
/usr/share/metainfo/*.xml
/usr/share/man/man1/tuxstyle.1*
/usr/share/polkit-1/actions/io.github.ramosbiro.TuxStyle.policy
