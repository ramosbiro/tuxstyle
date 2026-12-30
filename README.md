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
| GNOME | yes | yes in the programs; the shell takes the nearest of its nine | yes | menus and windows of the programs; the shell and the top bar need the *User Themes* extension |
| Cinnamon | yes | yes | yes | yes |
| MATE, Budgie, Xfce | yes | yes | yes | yes (menus and windows drawn by GTK) |
| LXQt | yes | yes | yes | opacity of the bar |
| Pantheon, Unity | yes | yes | yes | menus and windows of the programs |
| COSMIC, Hyprland, Sway and other window managers | yes | GTK programs | no | menus and windows of the GTK programs |

Programs that were already open take the curves, the opacity and the highlight when they open again. On LXQt, in an account that never had icons of its own, sign out and in once for the icons to appear.

![The same green mode on GNOME, Budgie, Cinnamon, Xfce, MATE and LXQt](docs/img/desktops.png)

**Tested** in a full session, with photos of before, after and back: KDE Plasma 6, GNOME 48, Cinnamon, MATE, Xfce, LXQt and Budgie. **Installed and opened** in clean systems: Debian 13, Ubuntu 24.04, Fedora, Arch, openSUSE Tumbleweed, Linux Mint 22 and Alpine. Pantheon, Unity, COSMIC and the window managers were only checked by what the program writes. If you use one of them, [tell how it went](https://github.com/ramosbiro/tuxstyle/issues/new/choose).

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
