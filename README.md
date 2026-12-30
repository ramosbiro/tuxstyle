# TuxStyle

**Your desktop, in your style.** TuxStyle redraws the icons of your whole Linux desktop in the colors you choose and keeps each look as a *mode*, with the name you give it.

[Em português](README.pt-BR.md)

- **Icons of its own.** Around a hundred drawings, one shape for each thing, behind almost 3,000 icon names. Brands keep their own icons.
- **Colorful, dark, light, or yours.** One color for everything, an outline in the color you pick, and how thick it is. The preview changes as you move the color.
- **The rest of the desktop too.** Highlight color, light or dark windows, curves, opacity of the menus and of the bar, where the desktop allows it.
- **Modes travel.** Save one to a file and open it on another computer.
- **Nothing to fear.** Everything stays in your home folder, and *Back to how it was* undoes it.

| | Icons | Highlight | Light/dark | Curves and opacity |
|---|---|---|---|---|
| KDE Plasma | yes | yes | yes | yes (window corners need the *Rounded Corners* effect) |
| GNOME, Budgie, Pantheon | yes | nearest of the nine of GNOME | yes | no |
| Cinnamon, MATE, Xfce, LXQt, COSMIC, others | yes | no | no | no |

So far it was tested on KDE Plasma 6 (Fedora); on Debian 13, Ubuntu 24.04 and Arch the program opens and writes its icons, but it was not yet tried inside a whole GNOME or Xfce session. If you use another desktop, [tell how it went](https://github.com/ramosbiro/tuxstyle/issues/new/choose).

## Install

Get the package of the [latest release](https://github.com/ramosbiro/tuxstyle/releases/latest):

- Fedora, openSUSE: `sudo dnf install ./tuxstyle-*.noarch.rpm`
- Debian, Ubuntu, Mint: `sudo apt install ./tuxstyle_*_all.deb`
- Arch: `makepkg -si` with [packaging/PKGBUILD](packaging/PKGBUILD)
- Any other, or without root: `make install-user` (needs Python 3.10, PyGObject, GTK 3 and WebKitGTK)

It checks for a new version every hour. A copy in the home folder updates by itself; a package asks for your password.

## From the terminal

`tuxstyle --list`, `tuxstyle --apply dark`, `tuxstyle --back`

## License

GPL-3.0-or-later. The symbols on the folders and the line icons come from [Tabler Icons](https://tabler.io/icons) (MIT).
