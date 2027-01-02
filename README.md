# TuxStyle

**Your Linux, your style.** Icons, windows, menus, bar and window effects in the colors you choose. One button changes it all, another puts it back.

![A desktop that changes its look by itself: colorful, neon, tangerine, ruby, ocean, sakura and gold, each one with another window effect](docs/img/show.webp)

**[Try it in the page, before installing anything](https://ramosbiro.github.io/tuxstyle/)** · [Install](#install) · [Em português](README.pt-BR.md)

## Windows make an entrance

43 effects for when a window opens, closes, is minimized, maximized, dragged or resized, on KDE Plasma. Each with its own settings and two colors. Choose several for the same moment, and they play in turn or by chance.

![Twenty-four of the effects, among them fire, portal, shatter, code rain, ice, lightning, black hole, confetti, bubbles and warp](docs/img/effects.webp)

## One drawing for each thing, in any color

Around 170 drawings of our own behind almost 3,000 icon names. Programs keep their logo, in a frame of ours if you like.

![A wall of icons that turns from the original colors to purple, orange, teal, pink, red and gold](docs/img/icons.webp)

## Each look is a mode with a name

Colorful, dark, light, or yours. One color for everything, then change only what you want: background, title bar, buttons, borders, curve, opacity, start menu, bar and even the clock. A mode becomes a file and goes to another computer. On KDE Plasma you also choose, one by one, what shows beside the clock, what stays in the popup of the arrow and what does not show.

![Nine looks: Colorful, Neon, Tangerine, Ruby, Ocean, Sakura, Gold, Lime and Ink](docs/img/looks.webp)

## A start menu of its own

On KDE Plasma, TuxStyle brings its own start menu. Drag a program over another one and there is a group, which opens over the menu with the same border and curve. Programs from A to Z, a side column that can be full, only icons or hidden, the programs used last, buttons at the bottom chosen by the person, and the name and the icon of anything changed right there. Made for a finger as much as for a mouse, and one button gives back the menu of Plasma.

![The start menu of TuxStyle: favorites with groups, a group open, the options of a program and the list from A to Z](docs/img/start.webp)

## A task bar of its own

The programs of the bar, also on KDE Plasma: their windows live when the mouse is over them, options with the border and the curve of the theme, a line for each window, the number of notices on the icon and the progress of a copy under it. Hold a program to see its options, and keep holding to move it. One button gives back the one of Plasma.

![The task bar of TuxStyle: two windows of a program, live, and its options](docs/img/bar.webp)

## Context menus too

The menus of the programs made with Qt 6, of the desktop and of the bar take the border, the curve and the background of the mode, and get taller lines under a finger. On the task bar, each open program can be closed or, when it does not answer, ended.

## Writing, like in a word processor

Font, size, bold and italic. The color and the opacity of the letters, their shadow, glow and outline, each one with its color and strength. On KDE Plasma it goes for every window, title bar and menu.

## See through only what you want

From 0 to 100, each on its own: the whole window, only its background (icons and letters stay solid), the title bar, the borders, the icons and the menus.

## A preview that works

A small desktop with every icon. Tap the part you want to change, hold an icon to open the menu, drag the window, open the start menu. Everything stays in your home folder, and *Back to how it was* undoes it.

![The window of TuxStyle: a small desktop on the left and, beside it, the colors of the window in use](docs/img/window.webp)

## On each desktop

Photos of real sessions, each one with a mode of another color: GNOME, Cinnamon, Budgie, Xfce, MATE and LXQt.

![GNOME in purple, Cinnamon in orange, Budgie in pink, Xfce in blue, MATE in gold and LXQt in red](docs/img/desktops.webp)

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

## How it is made

- **Stack:** Python, GTK 3 and WebKitGTK for the window; JavaScript and WebGL for the preview; GLSL, QML and KWin scripts for KDE Plasma. No framework, and nothing to compile.
- **Central idea:** a mode is one checked description of the look. A class for each family of desktops translates it into the native settings, and first notes how everything was, for the way back.
- **Effects:** the preview and KWin run the same shader code.
- **Quality:** 46 automated tests, run on five Debian, Ubuntu and Fedora images. Updates are checked by SHA-256.

The decisions, numbers and limits are in [TECHNOLOGY.md](TECHNOLOGY.md).

## Support
This project is made by one person, in free time, and it is free, with no ads and no accounts. If it was useful to you, your support, of any amount, helps the work to go on. **[Support](https://ramosbiro.github.io/apoio/?lang=en)** (Pix, for Brazilian banks). A star or a report also helps.

## License

GPL-3.0-or-later. The symbols on the folders and the system icons come from [Tabler Icons](https://tabler.io/icons) (MIT).
