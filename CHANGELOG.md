# Changelog

## 0.18.1 (2027-01-01)

- The start menu and the task bar of TuxStyle keep their options when they are turned off and on again.
- The small desktop of the window shows the column and the button bar of the start menu where they were put.
- With the task bar of Plasma and no spacer, the buttons beside the clock stay together at the end.

## 0.18.0 (2027-01-01)

- **The start menu has a tab of its own**, with everything that belongs to it: Position, Pages, Column, Button bar and Appearance. The context menus have theirs. Each line says what it is for.
- The category column can be on the left or on the right, and its width is set in the window too.
- **The button bar of the start menu** (the pages, the shortcuts and the power button) can be at the bottom, on the left or on the right, with or without names.
- Bar: the options of the open windows are in Apps.
- Ours or the one of the system is a switch, at the end of each page.
- `tuxstyle --page begin/column` opens one of the new pages.

## 0.17.2 (2027-01-01)

- The lists of choices are drawn by the page. The ones of the system closed by themselves, or stayed in the way, when the page changed below them.
- A window that no longer answers closes with its button, after three seconds.
- Buttons of the bar: the choices are Visible, Hidden icons and Disabled.

## 0.17.1 (2027-01-01)

- With the task bar of TuxStyle, holding the bar with the finger no longer opens the panel editing of Plasma. An empty place of the bar, held or with the right button, offers Bar settings and Buttons of the bar.
- When the bar of TuxStyle is turned off or removed, the gesture of Plasma is back.

## 0.17.0 (2027-01-01)

With the task bar of TuxStyle on KDE Plasma:

- **Drag a button of the bar to the arrow beside the clock and it goes behind it**: sound, network, battery, Bluetooth, and every widget that is loose on the bar. The arrow lights up while something is dragged. What cannot be beside the clock is hidden.
- **Hold a button, or use the right button of the mouse, and its options open**: the ones it already had, and Hide. Before, holding a loose button with the finger was the same as touching it.
- Behind the arrow, the same gesture offers Show on the bar.
- The icons that programs put beside the clock keep their own menu; they can be dragged too.
- `tuxstyle --button NAME on|off` does the same without the window.

## 0.16.1 (2027-01-01)

- **The buttons of the windows are easier to hit.** Minimize, maximize and close answer in the whole height of the title and up to the next button, not only where they are drawn. In a maximized window, close reaches the corner of the screen.
- With Resize by touch on, the buttons are farther apart and the title is a little higher, and the edges for the finger no longer cover the corner of the close button.

## 0.16.0 (2027-01-01)

- **Context menus of our own, on KDE Plasma.** Turn them on in Menus, Context menu: the menus of every program made with Qt 6, and the ones of the desktop and the bar, have the border, the curve and the background of the mode. Lines get taller when a finger opens them. Everything else in the programs stays as it was, and one button gives the ones of the system back.
- **End task**, in the options of an open program on our task bar: it ends the program with all its windows, also when it does not answer.
- The options of a program on our task bar are shorter: what the program offers, a new window, keeping it on the bar, closing it and ending it. How the bar works is in one place, Bar settings, that opens TuxStyle.
- The page Notification area is now **Bar buttons**: each button that is loose on the bar can be kept there, behind the arrow beside the clock, or hidden.
- `tuxstyle --contexts on|off` and `--end PID` do the same without the window.

## 0.15.1 (2027-01-01)

- Fixed: with a size chosen for the icons of the bar, the programs of our task bar could be missing after Plasma started again.

## 0.15.0 (2027-01-01)

- **A task bar of our own, on KDE Plasma.** Turn it on in Bar, Position: the programs of the bar are drawn by TuxStyle, with the ones that were fixed there, and one button gives the ones of Plasma back.
  - **The windows of each program, live**, when the mouse is over it. A program with many windows shows all of them with a touch, and what is playing has its buttons there too.
  - **Options in the style of the theme**, with the same border, curve and background as the bar: what the program itself offers, its recent files, the window, the desktop. Hold to open them, and keep holding to move the program.
  - **A line for each window**, longer in the one in use; it can be a dot, or nothing.
  - **The number of notices** since the program was last in use, on its icon, and how far a copy or a download is, under it.
  - A file dragged to a program opens in it, and a program dragged from the start menu of Plasma or the desktop stays on the bar.
- With a size chosen for the icons of the bar, what is beside the clock stays at its end, also on a bar without spacers.
- Fixed: changing the mode, or going back, could mix up the order of the bar when something on it had been replaced in the meantime.
- Long words no longer go over one another in the buttons of the page of the start menu.
- `tuxstyle --tasks on|off` does the same without the window.

## 0.14.0 (2027-01-01)

- **The start menu has the same background as the bar**: the same color and the same opacity, so the two look like one piece. It can also follow the other menus, as before.
- **Recently used**: the programs opened last, at the bottom of the favorites, without the ones that are already there. It can be turned off.
- The page in use has the same line as the program in use on the bar, and a page comes in with a short movement.
- The lists have a thin line to show where they are, which gets stronger only while they move.
- Background, recently used and the picture of the person are together in *Appearance*, in the settings of the menu.

## 0.13.0 (2027-01-01)

- **The buttons at the bottom of the start menu are chosen in a list**: programs and also lock, sign out, restart and the like. Hold one to move it, change its icon or take it out. Keyboard, settings, files, terminal and system monitor come first.
- **The button of power has its own options**, and restarts to the settings of the firmware where there are some.
- **The column has three shapes: full, icons only and hidden.** Pull its edge to change the width, and touch it twice to change between the names and only the icons. It goes along with the programs; the favorites have the whole menu for themselves.
- **The settings of the menu are short**: each line says how it is now and opens its own options. *Open in TuxStyle* goes right to the page of the menu, and `tuxstyle --page menus/start` does the same.
- The menu no longer calls the keyboard of the screen when it opens. What is typed still goes to the search.
- The menu is closer to the bar, and the distance can be changed.
- The tab of the bar has a drawing of a bar.

## 0.12.1 (2027-01-01)

- Fixed: turning on the start menu of TuxStyle could leave the bar empty. The bar does not start again for it any more, and when an update needs that, TuxStyle waits until every widget is in its place. If the bar is still empty, sign out and in, or run `systemctl --user restart plasma-plasmashell`.

## 0.12.0 (2027-01-01)

- **A start menu of our own, on KDE Plasma.** Turn it on in Menus, Start menu: it takes the place of the one of Plasma, keeps its icon and its favorites, and one button gives the old one back, as it was.
  - **Groups**: drag a program over another one, or hold it and choose *New group* or *Add to group*. A group opens over the menu, with the same border and curve, shows a small picture of what it has inside, and can have a name, an icon and a color.
  - **Favorites, Programs and Places** in the bottom bar. The programs go from A to Z, and a touch on a letter jumps to another one. The side column, with the categories, stays hidden until it is turned on.
  - **Made for touch**: hold to see the options, keep holding to take it along, and every list follows the finger, also the one of the icons.
  - **Name and icon of each program** are changed in the menu, and the bottom bar takes any program as a shortcut.
  - Each part turns on and off, in TuxStyle or in the button beside the search.
- `tuxstyle --start on|off` does the same without the window.

## 0.11.0 (2027-01-01)

- **What shows beside the clock, one by one, on KDE Plasma.** Bar, Notification area: each icon stays on the bar, stays only in the popup of the arrow, or does not show. It also works for the widgets that are loose on the bar, where the setting of Plasma has no effect, and for the clock and the weather. It changes at once, and "Restore how it was" undoes it.
- **All popups keep their four round corners, on KDE Plasma**, and touch the edge with no space: the one of the arrow, the clock, the weather, the start menu. Before, with a window filling the screen, the corners beside the edge were square. Who updated from before 0.9.6 had the corners of the start menu square too: now the update turns this on.
- Fixed: Plasma could close and open again when a widget was added to the bar. The size of each icon is now read from its file, and not from a picture of the bar.

## 0.10.0 (2027-01-01)

- **Icon in the notification area**, beside the clock: a touch opens TuxStyle, and the right button changes the mode, one of yours or a ready one, or puts the system back. Turn it on in the settings, Behavior. It is a small process of its own, so the window does not stay in memory.
- The icon follows the colors of the panel, in KDE Plasma and in the other desktops that show these icons. GNOME needs the AppIndicator extension, and the settings have the link there.

## 0.9.7 (2026-12-31)

- In the border of the icons, "Color of each icon" is only words: the square beside it showed one colour, and each icon has its own.

## 0.9.6 (2026-12-31)

- TuxVolt has its own mark back, the bolt inside the ring, in the line of the theme. Since 0.9.5 it was showing a battery.
- **Start menu, on KDE Plasma.** The four corners stay round also when a window fills the screen and the bar goes back to the edge.
- In "All applications" each letter is as high as its own programs, and the space follows the size of the icons. Before, each one could take the whole page.
- With a size chosen, the icons keep it when the menu is small: the grid scrolls.
- The search field, and the others where something is written, follow the curve.

## 0.9.5 (2026-12-31)

- **System icons, all with the same line.** "Line icons" are now called **System icons**, and their thickness goes from 0.1 to 5, in steps of 0.1. Before, 1.8 was the thinnest.
- About 160 more icons follow the theme, and its thickness: the battery with its energy profile, the loud volume, and the icons of TuxKeys, TuxGrip and TuxVolt on the bar.
- A heart at the top opens the page to support the project, for whoever wishes to.

## 0.9.4 (2026-12-31)

- On LXQt the bar can hide only when a window covers it, as on the others; before, that choice hid it always.
- Hiding the bar was tried on Xfce, MATE, Cinnamon, LXQt and Budgie. On Budgie the bar itself only hides when there is a window over it.

## 0.9.3 (2026-12-31)

- The clock and the temperature follow the size of the icons of the bar, also on screens with many pixels, on KDE Plasma.
- Fixed: an icon measured while it changed its colours could stay larger than the others.

## 0.9.2 (2026-12-31)

- Fixed: `tuxstyle --apply` and `--update` from ssh, tmux or cron left the icons, the colours and the theme as they were, and said that it had worked. They find the desktop that is open now, and say so when there is none.

## 0.9.1 (2026-12-31)

- An icon with a dark plate, on a dark bar, has the size of the others too: what blends with the bar does not count, on KDE Plasma.

## 0.9.0 (2026-12-31)

- A weather forecast of our own, for KDE Plasma systems that come without one: one press installs it, without a password. It begins with the city of the clock of the system, another one can be searched in it, and it shows now and the next five days. The forecast is from Open-Meteo, without an account.
- What is seen of each icon on the bar has the same size now, also when its picture has room around it, on KDE Plasma.
- Updates do everything by themselves, in one go: what is in use is drawn again by the new version, and nothing changes its place. An open window that nobody is using opens again with the new version, and keeps what was being changed.
- The signs of the window buttons in the style "lines" are larger.
- New line icons for the weather: storm, snow, fog, sun or moon with clouds.

## 0.8.0 (2026-12-31)

- One slider for the size of everything on the bar, on KDE Plasma: programs, start menu, icons next to the clock, weather, clock and widgets grow and shrink together. Another one for the space between them. Both are with the thickness, in Bar, Position.
- Hide the bar, always or only under windows: a thin line stays at its edge, and the mouse, or a finger from the edge to the middle, calls it back, on any side. The line is of KDE Plasma; hiding also works on GNOME with Dash to Dock, Cinnamon, MATE, Budgie, Xfce and LXQt.
- The bar floats or is attached to the edge, on any side, on KDE Plasma.
- What shows the desktop, beside the clock, is an icon, a line, a dot or nothing, on KDE Plasma.
- The preview shows the menus and the bar while they are changed, with their opacity, background and border.
- Sliders move freely, without steps, and go lower.
- Fixed: on KDE Plasma, icons, lines and clock stopped changing after a few times "Apply" was used.
- Fixed: line icons became coloured ones when they were large.
- An update shows at once on the bar, without logging in again.
- The weather forecast is not offered where it is not installed.

## 0.7.1 (2026-12-31)

- Fixed: with the icons in the middle of a full bar, on KDE Plasma, the programs were tiny while there was still room beside them. They use that room first, and give it back when something else needs it. After an update, it shows the next time you log in.

## 0.7.0 (2026-12-31)

- Curvature of the icons, on a slider: from sharp corners to almost round ones. Drawings with a shape of their own keep it.
- The start menu and the icons of the bar also go to the right side, on KDE Plasma, Cinnamon, Budgie and Xfce.
- Columns and rows of the start menu, on KDE Plasma.
- Glass, on KDE Plasma: what is behind is softly blurred, each one with its own strength: folders, windows, start menu, context menu and bar. The windows need the TuxGlass effect.
- The context menu has an opacity of its own.
- The weather forecast is put on the bar when it is not there, and it is said when it is not installed.
- Effects: each action shows its effect, the cards stay closed until the pencil is pressed, and an effect can be dragged onto the action where it is wanted.
- The effect of a window that closes or is minimized is drawn over the other windows, never behind them.
- The tabs are joined to what belongs to them. The modes, and the button to save them, are in Colors.
- New settings, with the updates, the shortcuts and what the program is.
- TuxFiles, the file manager of the family, follows the mode in use, and its icon is the folder of the mode.
- Clearer names all over, in the 18 languages.

## 0.6.1 (2026-12-30)

- Any size, on a slider, for the icons of the start menu, the ones next to the clock and the programs of the bar, on KDE Plasma.
- Window buttons in eleven shapes: pills, squares, diamonds, hexagons, glass and neon are new. They have an opacity of their own.
- Line icons with two colors, one for the outline and one for the details, and with their thickness and size.
- The weather forecast of KDE goes to the corner, next to the icons or next to the clock.
- Leaving a mode, or closing the program, with changes that were not saved: it asks whether to save them.
- Switches in place of the check boxes.
- Icons of the programs that stayed tiny in the bar after the computer started are worked out again.

## 0.5.1 (2026-12-30)

- Fixed: KDE Plasma could close while a mode with a translucent background was in use.
- Fixed: a window that was resized or maximized showed a stretched picture for a moment. The background is now drawn live, together with the round corners.
- Fixed: the border disappeared on a title bar with a low opacity. It now goes all the way around, whatever the opacity.
- A maximized window has no border and no round corners. They come back when it gets smaller.
- After an update, the windows are drawn again by themselves: no need to apply the mode once more.

## 0.5.0 (2026-12-30)

- Text, a new tab: font, size, bold, italic, color, opacity, shadow, glow and outline of what is written in the system.
- 43 window effects, 15 of them new: ice, lightning, black hole, ink, confetti, bubbles, smoke, heart, warp and more. Each one shows only the settings it has, such as the size of the letters of the code rain, that now always falls.
- Several effects for the same moment: only the chosen one, one after the other, or by chance.
- Opacity from 0 to 100, each on its own: whole window, only its background, title bar, borders, icons, menus and bar.
- Window buttons in five shapes, with the color of each one, the sign, the size and the side.
- The frame of the programs: background or none, opacity, border, thickness, curve and size.
- A border that is easy to hold with the finger to resize a window, on KDE Plasma.
- The start menu of KDE with its four corners round, and its width and height.
- Colorful, Dark and Light change only the style: borders, windows, menus and bar stay as they were. Undo and redo.
- The preview is closer to the real thing: the search types, the icons of the desktop open, the start menu has its sidebar, settings and power.
- Each tab is divided into parts, to scroll less.
- Fixed: after applying, icons of open programs and of the desktop kept the color of before.
- Fixed: a maximized window in use had no border, and only the ones behind showed one.

## 0.4.0 (2026-12-30)

- Window effects, on KDE Plasma: what a window does when it opens, closes, is minimized, maximized, dragged and resized. 28 of them, among them fire, burn, dust, shatter, portal, hologram, code rain, jelly and the magic lamp.
- Each effect with its own speed, strength, direction, opacity and two colors: of the effect, of the mode, or any other.
- The effects play in the preview, with the same drawings that run on the desktop. Each one is shown by what it does.
- The window of the preview can be dragged by its title.
- "Back to how it was" also brings back the effects that were on before.

## 0.3.0 (2026-12-30)

- A new window: a small desktop that works. Scroll through every icon, hold one to open the menu, minimize, maximize and close the window, open the start menu. Tap a part and its settings appear beside it.
- Windows: background, title bar, how much is seen through them, and buttons in three styles of our own.
- The window in use can have a border: with or without it, in any color, from 1 to 8 pixels, and another one for the windows behind.
- Start menu and menus: their own color, border (or none), thickness and opacity. The bar can have a border too.
- The bar on any side of the screen, its size, its icons on the side or centered, and the start menu in the corner or in the middle.
- Sizes: icons of the desktop and of the file manager, icons beside the clock, icons of the start menu, and the clock.
- Colors you make stay in the palette, for everything. Seven are in sight, the others behind the arrow.
- Programs with an icon of their own can be put in a frame of ours, so that they match.
- "Change the system right away", for who wants to see it live.
- Changing from one mode to another first undoes what only the first one had changed.
- What each desktop allows is different: what it does not is shown dimmed. KDE Plasma allows everything.

## 0.2.1 (2026-12-29)

- The desktop is recognized even when the program is opened from somewhere that does not know the session. Before, it changed almost nothing and said that it was done.
- The window never opens larger than the screen.
- The hourly update also turns on by itself where /home is a link (Bazzite, Aurora, Silverblue).

## 0.2.0 (2026-12-29)

- GNOME, Cinnamon, MATE, Budgie, Xfce and LXQt now change whole: highlight, light or dark, curves, and the opacity of menus and bar, not only the icons.
- Files of Microsoft Office, old LibreOffice, WPS, disc images, games, certificates, subtitles and many others have their own drawing; they were falling on the notepad.
- Icons for the panel and the settings of Xfce.
- "Back to how it was" leaves without a value what had none.

## 0.1.0 (2026-12-29)

- First version: icons for the whole desktop in three bases (colorful, dark, light), with one color for all and an outline if you like.
- Modes with your own name, that can be saved to a file and opened on another computer.
- KDE Plasma: highlight color, light or dark windows, curves, opacity of menus and bar. GNOME, Cinnamon, MATE, Budgie, Xfce, LXQt, COSMIC and window managers: icons, and what else each one allows.
- One button puts everything back to how it was.
- 18 languages, following the system or chosen in the settings.
- Updates itself, checking every hour.
