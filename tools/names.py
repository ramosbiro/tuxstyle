#!/usr/bin/env python3
"""Writes tuxstyle/icons/names.json and glyphs.json. Only for who develops: needs skia-pathops, the Breeze icons installed
(for the names, not the drawings) and ../tema-redondo with nomes.py and the Tabler outlines. The program itself needs none of it."""
import json, pathlib, re, sys
import pathops
HERE = pathlib.Path(__file__).resolve().parent.parent
OLD = HERE.parent / 'tema-redondo'
sys.path.insert(0, str(OLD))
import nomes as N
BREEZE = pathlib.Path('/usr/share/icons/breeze-dark')
BLUE, GREY, GREEN = 'main', '#6f7f90', '#2fa77a'

# other desktops: names Breeze does not have
MORE_APPS = N.le("""
folder org.gnome.Nautilus nautilus thunar Thunar org.xfce.thunar org.xfce.filemanager org.xfce.panel.directorymenu nemo caja pcmanfm pcmanfm-qt io.elementary.files com.system76.CosmicFiles
terminal org.gnome.Terminal org.gnome.Console org.gnome.Ptyxis gnome-terminal xfce4-terminal org.xfce.terminal org.xfce.terminalemulator mate-terminal tilix com.gexperts.Tilix lxterminal qterminal com.system76.CosmicTerm x-terminal-emulator
engrenagem org.gnome.Settings gnome-control-center org.xfce.settings.manager cinnamon-settings mate-control-center com.system76.CosmicSettings org.gnome.tweaks gnome-tweaks emblem-system
slides application-vnd.openxmlformats-officedocument.presentationml.presentation application-vnd.openxmlformats-officedocument.presentationml.slideshow
grafico org.gnome.SystemMonitor gnome-system-monitor org.xfce.taskmanager mate-system-monitor
calculadora org.gnome.Calculator gnome-calculator galculator mate-calc
editor org.gnome.TextEditor org.gnome.gedit gedit org.xfce.mousepad mousepad xed pluma featherpad com.system76.CosmicEdit
logo io.github.ramosbiro.TuxStyle
captura org.gnome.Screenshot org.xfce.screenshooter mate-screenshot com.system76.CosmicScreenshot
loja org.gnome.Software gnome-software mintinstall pamac-manager pamac system-software-install com.system76.CosmicStore
imagem org.gnome.Loupe org.gnome.eog eog xviewer org.gnome.gThumb org.gnome.Shotwell shotwell org.xfce.ristretto eom
livro org.gnome.Evince evince org.gnome.Papers xreader atril
relogio org.gnome.clocks gnome-clocks
tempo org.gnome.Weather gnome-weather
calendario org.gnome.Calendar gnome-calendar x-office-calendar org.kde.korganizer
contato org.gnome.Contacts gnome-contacts x-office-address-book
carta org.gnome.Geary evolution org.gnome.Evolution internet-mail org.xfce.mailreader
camera org.gnome.Snapshot org.gnome.Cheese cheese
disco org.gnome.DiskUtility gnome-disks
compactado org.gnome.FileRoller file-roller engrampa xarchiver org.gnome.ArchiveManager
video org.gnome.Totem totem org.gnome.Showtime celluloid
musica org.gnome.Rhythmbox3 rhythmbox org.gnome.Music org.kde.elisa elisa multimedia-audio-player
microfone org.gnome.SoundRecorder
ajuda org.gnome.Yelp yelp
diario org.gnome.Logs
rosto org.gnome.Characters
fonte org.gnome.font-viewer
lugar org.gnome.Maps org.kde.marble
pizza org.gnome.baobab baobab
scanner org.gnome.SimpleScan simple-scan
cadeado org.gnome.seahorse.Application seahorse
globo org.gnome.Epiphany web-browser org.xfce.webbrowser
menu_lista org.xfce.panel.applicationsmenu org.xfce.garcon org.xfce.panel.windowmenu
tela org.xfce.panel.showdesktop org.xfce.xfdesktop org.xfce.settings.display
lupa org.xfce.appfinder org.xfce.catfish catfish
engrenagem org.xfce.settings.editor org.xfce.settings.default-applications org.xfce.panel.launcher org.xfce.terminal-settings
janelas org.xfce.xfwm4 org.xfce.xfwm4-tweaks org.xfce.panel.tasklist org.xfce.panel
telas_virtuais org.xfce.workspaces org.xfce.panel.pager
paleta org.xfce.settings.appearance org.xfce.settings.color
teclado org.xfce.settings.keyboard
rato org.xfce.settings.mouse
pessoa org.xfce.settings.accessibility
relogio org.xfce.panel.clock
""")
MORE_LINES = N.le("""
menu-2 open-menu
dots-vertical view-more
dots view-more-horizontal
layout-sidebar sidebar-show
search edit-find system-search folder-saved-search
settings emblem-system applications-system
check object-select emblem-ok
x window-close
square window-maximize
line-dashed-no window-minimize
copy window-restore
chevron-down pan-down
chevron-up pan-up
chevron-left pan-start
chevron-right pan-end
wifi network-wireless-signal-excellent network-wireless
wifi-2 network-wireless-signal-good network-wireless-signal-ok
wifi-1 network-wireless-signal-weak
wifi-0 network-wireless-signal-none
battery-4 battery-level-100 battery-level-90 battery-level-80
battery-3 battery-level-70 battery-level-60
battery-2 battery-level-50 battery-level-40
battery-1 battery-level-30 battery-level-20 battery-level-10
battery battery-level-0
battery-charging battery-level-100-charged battery-level-90-charging battery-level-80-charging battery-level-70-charging battery-level-60-charging battery-level-50-charging battery-level-40-charging battery-level-30-charging battery-level-20-charging battery-level-10-charging battery-level-0-charging
sun display-brightness
bluetooth bluetooth-active
bluetooth-off bluetooth-disabled
bell-off notifications-disabled
bell preferences-system-notifications
eye view-reveal
eye-off view-conceal
music folder-music audio-x-generic
photo image-x-generic
movie video-x-generic
file-text text-x-generic x-office-document
package package-x-generic
star starred
star-off non-starred
folder folder user-bookmarks
""")


def aliases(*contexts):
    found = {}
    for context in contexts:
        for f in (BREEZE / context).glob('*/*.svg'):
            if f.is_symlink() and f.resolve().stem != f.stem:
                found.setdefault(f.resolve().stem, set()).add(f.stem)
    return found


names = {'apps': {}, 'files': {}, 'lines': {}}


def put(kind, name, what, also={}):
    for one in (name, *sorted(also.get(name, ()))):
        if one == name or one not in names[kind]:
            names[kind][one] = what


also = aliases('places')
for f in sorted((BREEZE / 'places/64').glob('*.svg')):
    if f.is_symlink() or not (f.stem.startswith('folder') or f.stem in ('user-home', 'user-desktop')):
        continue
    colour = re.search(r'fill:\s*(#[0-9a-fA-F]{6})', re.search(r'<path[^>]*>', f.read_text())[0])
    colour = colour[1].lower() if colour else BLUE
    put('files', f.stem, ['folder', BLUE if colour == '#3daee9' else colour, N.PASTAS.get(f.stem)], also)
put('files', 'user-desktop', ['piece', 'tela'], also); put('files', 'folder-music', ['folder', BLUE, 'music']); put('files', 'user-bookmarks', ['folder', BLUE, 'bookmark'])
put('files', 'folder-remote', ['folder', BLUE, 'server'])
put('files', 'user-trash', ['trash', False], also); put('files', 'user-trash-full', ['trash', True], also)
shell = ['piece', 'terminal']
for n in ('application-x-shellscript', 'text-x-shellscript', 'text-x-script'): put('apps', n, shell)
for f in sorted((BREEZE / 'mimetypes').glob('*/*.svg')):
    if f.stem in names['apps'] or f.stem in ('unknown', 'inode-directory') or f.stem.endswith('-symbolic'):
        continue
    for piece, starts in N.ARQUIVOS:
        if not starts or f.stem.startswith(tuple(starts.split())):
            put('apps', f.stem, ['piece', piece]); break
put('apps', 'text-x-generic', ['piece', 'nota']); put('files', 'unknown', ['piece', 'duvida'])
also = aliases('devices')
for n, piece in N.DISCOS.items(): put('files', n, ['piece', piece], also)
for n, c, s in (('drive-harddisk', GREY, None), ('drive-harddisk-root', BLUE, None), ('drive-harddisk-encrypted', GREY, 'lock'), ('drive-partition', GREY, None), ('drive-multidisk', GREY, 'stack-2'), ('drive-multipartition', GREY, 'layout-columns')):
    put('files', n, ['disk', c, s], also)
also = aliases('apps')
for n in ('folder', 'inode-directory', 'system-file-manager', 'org.kde.dolphin', 'io.github.ramosbiro.TuxFiles'): put('apps', n, ['folder', BLUE, None])
for table in (N.PROGRAMAS, MORE_APPS):
    for n, piece in table.items(): put('apps', n, ['folder', BLUE, None] if piece == 'folder' else ['piece', piece], also)
names['files'].pop('folder', None); names['files'].pop('inode-directory', None)
also = aliases('actions', 'status', 'places', 'devices', 'applets', 'categories', 'preferences', 'emblems')
for table in (N.LINHAS, MORE_LINES):
    for n, glyph in table.items():
        bare = n.removesuffix('-symbolic')
        put('lines', bare, glyph, also); put('lines', bare + '-symbolic', glyph, also)
for n in list(names['lines']):
    if n in names['apps'] or n.endswith(('-symbolic-symbolic', '-rtl')): del names['lines'][n]


def strokes(glyph):
    if glyph in N.PROPRIOS: return N.PROPRIOS[glyph]
    return re.findall(r'<path d="([^"]+)"', (OLD / 'base/tabler' / f'{glyph}.svg').read_text())


def filled(paths, width=1.8):
    """GTK only knows how to colour filled shapes: the strokes, already with their round ends, as an outline."""
    from fontTools.svgLib.path import parse_path
    whole = pathops.Path()
    for d in paths:
        one = pathops.Path(); parse_path(d, one.getPen()); one.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        one.convertConicsToQuads(.02); one.simplify(fix_winding=True); whole.addPath(one)
    whole.simplify(fix_winding=True)
    out = ''; n = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
    letters = {pathops.PathVerb.MOVE: 'M', pathops.PathVerb.LINE: 'L', pathops.PathVerb.QUAD: 'Q', pathops.PathVerb.CUBIC: 'C', pathops.PathVerb.CLOSE: 'Z'}
    for verb, points in whole:
        out += letters[verb] + ' '.join(n(v) for q in points for v in q)
    return out


used = set(names['lines'].values()); marks = {w[2] for k in ('files', 'apps') for w in names[k].values() if w[0] in ('folder', 'disk') and w[2]}
glyphs = {'marks': {g: strokes(g) for g in sorted(marks)}, 'lines': {}}
for g in sorted(used):
    parts = strokes(g); cut = max(1, (len(parts) + 1) // 2)
    glyphs['lines'][g] = [filled(parts[:cut])] + ([filled(parts[cut:])] if parts[cut:] else [])
for n, what in (('names', names), ('glyphs', glyphs)):
    (HERE / 'tuxstyle/icons' / f'{n}.json').write_text(json.dumps(what, separators=(',', ':'), ensure_ascii=False, sort_keys=True))
print({k: len(v) for k, v in names.items()}, len(glyphs['lines']), 'line drawings,', len(marks), 'marks')
