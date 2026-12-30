# TuxStyle

**Your desktop, in your style.** TuxStyle redraws the icons of your whole Linux desktop in the colors you choose and keeps each look as a *mode*, with the name you give it.

[Em português](README.pt-BR.md)

**[Try it in the page](https://ramosbiro.github.io/tuxstyle/)**, before installing anything.

![The window of TuxStyle: a small desktop on the left and, beside it, the colors of the window in use](docs/img/window.png)

- **Icons of its own.** Around 170 drawings, one shape for each thing, behind almost 3,000 icon names. Programs keep their logo, in a frame of ours if you like.
- **Colorful, dark, light, or yours.** One color for everything, then change only what you want. The colors you make stay in the palette.
- **Windows.** Background, title bar, buttons, how much is seen through them, and the border of the window in use: with or without it, its color and its thickness.
- **Window effects (KDE Plasma).** Fire, burn, dust, shatter, portal, hologram, code rain, jelly, magic lamp and others, when a window opens, closes, is minimized, maximized, dragged or resized. Each with its speed, strength, direction, opacity and two colors.
- **Start menu, menus and bar.** Color, border, opacity, curve, place on the screen and size, down to the clock.
- **A preview that works.** A small desktop with every icon: hold one to open the menu, minimize the window, open the start menu.
- **Modes travel.** Save one to a file and open it on another computer.
- **Nothing to fear.** Everything stays in your home folder, and *Back to how it was* undoes it.

| | Icons, highlight | Light/dark | Menus | Bar | Windows |
|---|---|---|---|---|---|
| KDE Plasma | yes | yes | yes | yes | yes, with the effects (corners, and a border without changing the title bar, need the *Rounded Corners* effect) |
| GNOME | yes; the shell takes the nearest of its nine colors | yes | yes; the ones of the shell need the *User Themes* extension | the top bar needs *User Themes*; place and size need *Dash to Dock* | the ones that draw their own title bar |
| Cinnamon | yes | yes | yes | yes | background |
| Budgie | yes | yes | yes | yes | the ones that draw their own title bar |
| MATE, Xfce | yes | yes | yes | yes, except centered icons on MATE | background |
| LXQt | yes | yes | GTK programs | color, opacity, place and size | GTK programs |
| Pantheon, Unity | yes | yes | in the programs | no | the ones that draw their own title bar |
| COSMIC, Hyprland, Sway and other window managers | icons; highlight in GTK programs | no | GTK programs | no | GTK programs |

Programs that were already open take the new look when they open again. On LXQt, in an account that never had icons of its own, sign out and in once for the icons to appear.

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
