"""What runs inside KWin: "air", that lets the wallpaper through the ground of the windows and keeps whole what is drawn on it, and
"touch", that makes the edges of a window wide enough for a finger. Where the effect of the round corners is, the first one goes in
the drawing of that effect, live(); elsewhere, and for the menus, it is an effect of its own."""
import hashlib
import json
import os
import re
import shutil

AIR, TOUCH = "tuxstyle-air", "tuxstyle-touch"

TOP = """%(head)s
uniform sampler2D sampler;
uniform int textureWidth;
uniform int textureHeight;
uniform float uOn;
uniform float uScale;
#define POINT (max(uScale, .5) / vec2(float(textureWidth), float(textureHeight)))
#define DOT (1. / vec2(float(textureWidth), float(textureHeight)))
"""
GLASS = """%(consts)s
float far(vec3 a, vec3 b) { vec3 d = abs(a - b); return max(max(d.r, d.g), d.b); }
// how much of a point is writing: from the colour of the ground to the one of the text. y: how far it is from being either
void line(vec3 u, vec3 k, vec3 f, inout vec2 best, inout vec3 ground, inout vec3 ink) {
  vec3 v = f - k;
  float t = clamp(dot(u - k, v) / max(dot(v, v), .001), 0., 1.), d = far(u, k + v * t);
  if (far(u, k) < .006) { t = 0.; d = -1.; }  // a ground itself, even when it is on the way of another one to its text
  if (d < best.y - .004) { best = vec2(t, d); ground = k; ink = f; }
}
vec2 read(vec4 c, out vec3 ground, out vec3 ink) {
  vec2 best = vec2(0., 9.);
  ground = vec3(0.); ink = vec3(1.);
  if (c.a < .03) return best;
  vec3 u = c.rgb / c.a;
  %(lines)s
  return best;
}
float written(vec2 p) { vec3 k, f; vec4 c = READ(sampler, p); vec2 b = read(c, k, f); return b.x * c.a * (1. - smoothstep(.02, .05, b.y)); }
vec4 over(vec4 a, vec4 b) { return a + b * (1. - a.a); }
// The points on the edge of a drawing or of a letter have some of the ground mixed in them: that part goes with the ground.
vec4 edged(vec4 c, vec3 k, vec3 f, float level, vec4 plain) {
  vec3 u = c.rgb / c.a, n = u, a, b, v = f - k;
  float most = 0., near = 0., strong = 0.;
  for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) {
    vec4 q = READ(sampler, texcoord0 + vec2(float(x), float(y)) * DOT);
    if (q.a < .03) continue;
    vec2 r = read(q, a, b);
    vec3 w = q.rgb / q.a;
    if (r.x < .02 && r.y < .012) { near = 1.; k = a; }
    float d = length(w - k);
    if (d > most) { most = d; n = w; }
    if (far(w, k + v * clamp(dot(w - k, v) / dot(v, v), 0., 1.)) < .3) strong = max(strong, dot(w - k, v) / dot(v, v));
  }
  if (near < .5) return plain;
  vec4 ground = vec4(k, 1.) * c.a * level;
  vec3 z = step(.2, abs(v)), m = (u - k) / (abs(v) + .001) * sign(v) * z, away = abs(u - k) * (1. - z);
  if (strong > .5 && min(m.r, min(m.g, m.b)) > -.05 && max(m.r, max(m.g, m.b)) < 1.05 && max(away.r, max(away.g, away.b)) < .08) {  // a letter smoothed in three colours
    float t = pow(clamp(dot(m, z) / max(dot(z, z), 1.), 0., 1.), .8);
    return vec4(f, 1.) * t * c.a * TEXT + ground * (1. - t);
  }
  vec3 w = n - k;
  float t = clamp(dot(u - k, w) / max(dot(w, w), .0001), 0., 1.);
  return far(u, k + w * t) < .07 ? vec4(n, 1.) * t * c.a + ground * (1. - t) : plain;
}
vec4 glassy(vec4 c) {
  if (c.a <= .03) return c;
  vec3 ground, ink;
  vec2 found = read(c, ground, ink);
  float level = c.a > .99 ? LEVEL : 1.;
  %(title)s
  vec2 one = POINT;
  vec4 made = vec4(ground, 1.) * c.a * (1. - found.x) * level;
  %(behind)s
  made = over(vec4(ink, 1.) * pow(found.x, mix(.7, 1., level)) * c.a * TEXT, made);
  vec4 whole = c;
  if (found.y > .012) whole = edged(c, ground, ink, level, whole);
  c = mix(made, whole, smoothstep(.012, .035, found.y));
  if (c.a > 9.) c *= one.x;  // so that every uniform is used
  return c;
}
"""
MAIN = """void main() {
  vec4 c = READ(sampler, texcoord0);
  if (uOn > .5) c = glassy(c);
  fragColor = %(out)s;
}
"""
SHADOW = """{ float s = 0.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) s += written(texcoord0 + one * (vec2(-SHIFT, SHIFT) + vec2(float(x), float(y)) * SOFT)) * (x == 0 && y == 0 ? 2. : 1.); s /= 10.; s = mix(s, min(1., s * 2.2), .7) * SHADOW_P; made = over(vec4(SHADOW, 1.) * s, made); }
    """
GLOW = """{ float s = 0.; for (int i = 0; i < 24; i++) { float a = float(i) * 2.39996, r = sqrt((float(i) + .5) / 24.); s += written(texcoord0 + one * GLOW_R * r * vec2(cos(a), sin(a))) * (1.15 - r); } s = min(1., s / 24. * 3.6) * GLOW_P; made = over(vec4(GLOW, 1.) * s, made); }
    """
EDGE = """{ float s = 0.; for (int i = 0; i < 12; i++) { float a = float(i) * .5236; vec2 v = vec2(cos(a), sin(a)); s = max(s, max(written(texcoord0 + one * EDGE_W * v), written(texcoord0 + one * EDGE_W * .5 * v))); } made = over(vec4(EDGE, 1.) * smoothstep(.15, .7, s) * EDGE_O, made); }
    """
HEADS = {True: ('#version 140\n#include "colormanagement.glsl"\nin vec2 texcoord0;\nout vec4 fragColor;\n#define READ texture', "nitsToDestinationEncoding(sourceEncodingToNitsInDestinationColorspace(c))"),
         False: ("varying vec2 texcoord0;\n#define READ texture2D\n#define fragColor gl_FragColor", "c")}
DRESS = """// Made by TuxStyle. SPDX-License-Identifier: GPL-3.0-or-later
"use strict";
const POPUPS = /*POPUPS*/false, shader = effect.addFragmentShader(Effect.MapTexture, "air.frag"), WINDOWS = /*WINDOWS*/true, small = POPUPS ? effect.addFragmentShader(Effect.MapTexture, "menu.frag") : 0;
const mine = w => /spectacle/i.test(w.windowClass) || /tuxstyle/i.test(w.windowClass) && !w.popupWindow;
const menu = w => POPUPS && (w.popupMenu || w.dropdownMenu || w.popupWindow || w.appletPopup || w.dock || w.tooltip) && !w.desktopWindow;
const wanted = w => !mine(w) && !w.fullScreen && (menu(w) || WINDOWS && w.managed && (w.normalWindow || w.dialog) && !/^plasmashell /.test(w.windowClass));
function off(w) { if (w.tuxAir) { cancel(w.tuxAir); delete w.tuxAir; } }
function dress(w) {
    if (!wanted(w))
        return off(w);
    if (w.tuxAir)
        return;
    const one = menu(w) ? small : shader;
    effect.setUniform(one, "uScale", w.screen && w.screen.devicePixelRatio || 1);
    w.tuxAir = set({ window: w, duration: 1, keepAlive: false, animations: [{ type: Effect.ShaderUniform, fragmentShader: one, uniform: "uOn", from: 1, to: 1, curve: QEasingCurve.Linear }] });
}
// KWin draws a window with a shader from a photo of it, taken when the shader was put: each time it changes, another one is needed.
// Taking it, the effect of the corners also draws the window, still without the shader, and keeps that: said again that the window
// changed, it draws it once more, now with the shader.
let busy = false;
function renew(w) {
    if (busy || !w.tuxAir)
        return;
    busy = true;
    off(w);
    dress(w);
    w.windowDamaged(w);
    busy = false;
}
// Never from the end of an animation: KWin is going through its list then, and another one put there closes it.
function watch(w) { dress(w); renew(w); w.windowFullScreenChanged.connect(dress); w.windowDamaged.connect(() => renew(w)); }
effects.windowAdded.connect(watch);
effects.windowClosed.connect(off);  // else it would stay on the screen for ever
effects.stackingOrder.forEach(watch);
// Asked just before it goes: a window that still had it when it goes would stay on the screen as it was, like a photo.
effect.configChanged.connect(() => effects.stackingOrder.forEach(effect.readConfig("Leaving", false) ? off : dress));
"""


def _rgb(colour): return [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def glass(level, grounds, title="", words=None):
    """The part that is the same in both. grounds: [(the colour that lets the light through, the one of what is written on it)]; title: the one that does not, when it
    has an opacity of its own. words: how the writing looks, {"text": opacity, "shadow": (colour, intensity, distance, softness),
    "glow": (colour, intensity, size), "edge": (colour, opacity, thickness)}, each one only when it is there."""
    words = words or {}
    vec = lambda colour: "vec3({:.5f}, {:.5f}, {:.5f})".format(*_rgb(colour))  # noqa: E731
    consts, behind = [f"const float LEVEL = {level / 100:.3f}, TEXT = {words.get('text', 100) / 100:.3f};"], ""
    if "shadow" in words:
        colour, part, far, soft = words["shadow"]
        consts.append(f"const vec3 SHADOW = {vec(colour)};\nconst float SHADOW_P = {part / 100:.3f}, SHIFT = {far:.2f}, SOFT = {max(.35, soft / 2):.2f};")
        behind += SHADOW
    if "glow" in words:
        colour, part, wide = words["glow"]
        consts.append(f"const vec3 GLOW = {vec(colour)};\nconst float GLOW_P = {part / 100:.3f}, GLOW_R = {wide:.2f};")
        behind += GLOW
    if "edge" in words:
        colour, part, wide = words["edge"]
        consts.append(f"const vec3 EDGE = {vec(colour)};\nconst float EDGE_O = {part / 100:.3f}, EDGE_W = {wide:.2f};")
        behind += EDGE
    if title:
        consts.append(f"const vec3 TITLE = {vec(title)};")
    return GLASS % {"consts": "\n".join(consts), "lines": "\n  ".join(f"line(u, {vec(k)}, {vec(f)}, best, ground, ink);" for k, f in grounds), "title": "if (far(ground, TITLE) < .003) level = 1.;" if title else "", "behind": behind}


def shader(level, grounds, core, title="", words=None):
    """The one of our own effect."""
    head, out = HEADS[core]
    return TOP % {"head": head} + glass(level, grounds, title, words) + MAIN % {"out": out}


CORNER_FILES = ("shapecorners.frag", "shapecorners_core.frag")
# What goes in the drawing of the round corners. The border is laid over what is there, so it is whole on a title nobody sees too.
LIVE = """
#define READ texture2D
#define DOT (1. / windowExpandedSize)
#define POINT (vec2(max(displayScale, .5), max(displayScale, .5) * sign(pixel_to_tex(vec2(0., 0.)).y - pixel_to_tex(vec2(0., 1.)).y)) / windowExpandedSize)
%s
bool near_(vec3 a, vec3 b) { return far(a, b) < .0025; }
vec4 dressed(vec2 at, vec4 tex) {
    // the window of TuxStyle has this colour in this place: there the colours are shown as they are
    vec4 sign_ = texture2D(sampler, pixel_to_tex(vec2(24., windowSize.y / displayScale - 7.) * displayScale));
    if (sign_.a > .99 && near_(sign_.rgb, vec3(1., 2., 4.) / 255.)) return tex;
    return glassy(tex);
}
bool whole_() { return texture2D(sampler, pixel_to_tex(vec2(windowSize.x * .5, windowSize.y - 5. * displayScale))).a > .3; }
"""
INKED = """vec4 inked(vec4 line_, vec4 tex) { return vec4(line_.rgb * line_.a + tex.rgb * (1. - line_.a), line_.a + tex.a * (1. - line_.a)); }

"""


def live(text, part):
    """The drawing of the round corners with ours in it, or "" when it is not one we know. A maximized window comes without a
    border, and that is how it is known: no corners there either."""
    text, first = re.subn(r"(?m)^vec4 shapeCorner\(", lambda _m: INKED + "vec4 shapeCorner(", text, count=1)
    text, lines = re.subn(r"vec4\(mix\(tex\.rgb, (\w+)\.rgb, \1\.a\), 1\.0\)", r"inked(\1, tex)", text)
    text, start = re.subn(r"(?m)^vec4 run\(", lambda _m: LIVE % part + "\nvec4 run(", text, count=1)
    text, middle = re.subn(r"if \(tex\.a == 0\.0\)\s*\{?\s*return tex;\s*\}?", """tex = dressed(coord0, tex);
    if (outlineColor1.a < .002) return tex;
    if (tex.a == 0.0 && !(is_within(coord0, vec2(0.0), windowSize) && whole_())) return tex;""", text, count=1)
    known = first and lines and start and middle and all(word in text for word in ("vec2 pixel_to_tex(", "outlineColor1", "displayScale", "windowExpandedSize"))
    return text + "\n// Changed by TuxStyle " + mark(text) + "\n" if known else ""


PLAIN = "float far(vec3 a, vec3 b) { vec3 d = abs(a - b); return max(max(d.r, d.g), d.b); }\nvec4 glassy(vec4 c) { return c; }"  # only the border


def mark(text): return hashlib.sha256(text.encode()).hexdigest()[:12]


def _save(folder, files):
    shutil.rmtree(folder, ignore_errors=True)
    for name, text in files.items():
        path = os.path.join(folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)


def _about(kind, name, title, main, api):
    return json.dumps({"KPackageStructure": "KWin/" + kind, "KPlugin": {"Id": name, "Name": "TuxStyle: " + title, "License": "GPL-3.0-or-later", "EnabledByDefault": False}, "X-Plasma-API": api, "X-Plasma-MainScript": main, "X-KDE-Ordering": 120})  # after the effect of the corners: that one paints the border on what comes out of here, and follows the window in use


SMOOTH = """<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<!-- Made by TuxStyle: letters smoothed in three colours cannot be told from the ground they are on -->
<fontconfig><match target="font"><edit name="rgba" mode="assign"><const>none</const></edit></match><match target="pattern"><edit name="rgba" mode="assign"><const>none</const></edit></match></fontconfig>
"""


def smooth(config, on):
    """Letters smoothed in grey, for the programs that open from now on."""
    path = os.path.join(config, "fontconfig", "conf.d", "99-tuxstyle.conf")
    if on:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(SMOOTH)
    elif os.path.exists(path):
        os.unlink(path)


LEAVING = """<?xml version="1.0" encoding="UTF-8"?>
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0"><kcfgfile name=""/><group name=""><entry name="Leaving" type="Bool"><default>false</default></entry></group></kcfg>
"""


def write_air(folder, level, grounds, title="", words=None, menus=(), windows=True):
    """menus: the same as grounds, for the menus and the bar, that only have their writing changed."""
    files = {"metadata.json": _about("Effect", AIR, "the ground and the writing of the windows", "code/main.js", "javascript"), "contents/config/main.xml": LEAVING, "contents/code/main.js": DRESS.replace("/*POPUPS*/false", "true" if words and menus else "false").replace("/*WINDOWS*/true", "true" if windows else "false")}
    for core in (True, False):
        end = "_core.frag" if core else ".frag"
        files["contents/shaders/air" + end] = shader(level, grounds, core, title, words)
        if words and menus:
            files["contents/shaders/menu" + end] = shader(100, menus, core, "", words)
    _save(folder, files)


FINGER = r"""// Made by TuxStyle: the edges of the window in use, wide enough for a finger. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Window
import org.kde.kwin as KWin

QtObject {
    id: root
    readonly property color colour: "/*COLOUR*/"
    readonly property int curve: /*CURVE*/
    readonly property int out: 20   // how far from the window a finger still takes it
    readonly property int into: 2   // and how much of the window itself
    property var win: null
    property rect g: Qt.rect(0, 0, 0, 0)
    property bool mouse: false      // with a mouse the edges are the ones of the system
    property string held: ""        // the edge under the finger
    property rect was: Qt.rect(0, 0, 0, 0)

    function fits(w) { return w && !w.deleted && !w.minimized && !w.fullScreen && w.maximizeMode === 0 && (w.appletPopup || w.normalWindow && w.resizeable || w.dialog && w.resizeable); }
    function look() {
        if (held) return;
        const w = KWin.Workspace.activeWindow;
        if (w !== win) { if (win) win.frameGeometryChanged.disconnect(follow); win = fits(w) ? w : null; if (win) win.frameGeometryChanged.connect(follow); }
        else if (!fits(w)) { if (win) win.frameGeometryChanged.disconnect(follow); win = null; }
        follow();
    }
    function follow() { if (win) g = Qt.rect(win.frameGeometry.x, win.frameGeometry.y, win.frameGeometry.width, win.frameGeometry.height); }
    function take(side) { if (!win) return; was = Qt.rect(g.x, g.y, g.width, g.height); held = side; }
    function pull(dx, dy) {
        if (!win || !held) return;
        const low = win.minSize || Qt.size(0, 0), least = Qt.size(Math.max(200, low.width), Math.max(120, low.height));
        let x = was.x, y = was.y, r = was.x + was.width, b = was.y + was.height;
        if (held.includes("l")) x = Math.min(r - least.width, x + dx);
        if (held.includes("r")) r = Math.max(x + least.width, r + dx);
        if (held.includes("t")) y = Math.min(b - least.height, y + dy);
        if (held.includes("b")) b = Math.max(y + least.height, b + dy);
        win.frameGeometry = Qt.rect(Math.round(x), Math.round(y), Math.round(r - x), Math.round(b - y));
    }
    function drop() { held = ""; look(); }
    Component.onCompleted: look()
    property Timer rest: Timer { interval: 4000; onTriggered: root.mouse = false }
    property Timer often: Timer { interval: 700; repeat: true; running: true; onTriggered: root.look() }  // maximized, minimized, gone
    property Connections all: Connections {
        target: KWin.Workspace
        function onWindowActivated() { root.look(); }
        function onCursorPosChanged() { if (!root.held) { root.mouse = true; root.rest.restart(); } }
    }

    component Edge: Window {
        required property string side
        readonly property int corner: 34
        readonly property bool diagonal: side.length === 2
        readonly property int o: root.out
        readonly property int n: root.into
        title: "TuxStyle"
        visible: root.win !== null && !root.mouse || root.held === side
        flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.WindowStaysOnTopHint
        color: "transparent"
        x: side.includes("l") ? root.g.x - o : side.includes("r") ? root.g.x + root.g.width - (diagonal ? corner - o : n) : root.g.x + corner - o
        // above, only from outside: inside are the title and its buttons
        y: side.includes("t") ? root.g.y - o : side.includes("b") ? root.g.y + root.g.height - (diagonal ? corner - o : n) : root.g.y
        width: diagonal ? corner : side === "l" || side === "r" ? o + n : Math.max(1, root.g.width - 2 * (corner - o))
        height: side.includes("t") ? o : diagonal ? corner : side === "b" ? o + n : Math.max(1, root.g.height - (corner - o))
        MouseArea {
            anchors.fill: parent
            preventStealing: true
            property point from: Qt.point(0, 0)
            onPressed: mouse => { const p = mapToGlobal(mouse.x, mouse.y); from = Qt.point(p.x, p.y); root.take(parent.Window.window.side); }
            onPositionChanged: mouse => { const p = mapToGlobal(mouse.x, mouse.y); root.pull(p.x - from.x, p.y - from.y); }
            onReleased: root.drop()
            onCanceled: root.drop()
        }
    }
    property list<QtObject> edges: [
        Edge { side: "l" }, Edge { side: "r" }, Edge { side: "t" }, Edge { side: "b" },
        Edge { side: "tl" }, Edge { side: "tr" }, Edge { side: "bl" }, Edge { side: "br" }
    ]

    // what is held is in evidence: the whole border softly, the edge or the corner strongly
    property Window glow: Window {
        id: glow
        readonly property int pad: 10
        title: "TuxStyle"
        visible: root.held !== ""
        flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus | Qt.WindowStaysOnTopHint
        color: "transparent"
        x: root.g.x - pad; y: root.g.y - pad; width: root.g.width + 2 * pad; height: root.g.height + 2 * pad
        Rectangle { anchors.fill: parent; anchors.margins: glow.pad - 2; radius: root.curve + 2; color: "transparent"; border.width: 2; border.color: root.colour; opacity: .55 }
        Canvas {
            anchors.fill: parent
            property string side: root.held
            onSideChanged: requestPaint()
            onWidthChanged: requestPaint()
            onHeightChanged: requestPaint()
            onPaint: {
                const c = getContext("2d"), p = glow.pad - 1, w = width - p, h = height - p, r = Math.max(6, root.curve), far = r + 26;
                c.reset(); c.strokeStyle = root.colour; c.lineWidth = 7; c.lineCap = "round"; c.beginPath();
                if (side === "l" || side === "r") { const x = side === "l" ? p : w, m = height / 2, s = Math.min(60, height / 4); c.moveTo(x, m - s); c.lineTo(x, m + s); }
                if (side === "t" || side === "b") { const y = side === "t" ? p : h, m = width / 2, s = Math.min(60, width / 4); c.moveTo(m - s, y); c.lineTo(m + s, y); }
                if (side.length === 2) { const x = side[1] === "l" ? p : w, y = side[0] === "t" ? p : h, a = side[1] === "l" ? 1 : -1, b = side[0] === "t" ? 1 : -1; c.moveTo(x, y + b * far); c.lineTo(x, y + b * r); c.quadraticCurveTo(x, y, x + a * r, y); c.lineTo(x + a * far, y); }
                c.stroke();
            }
        }
    }
}
"""


def write_touch(folder, colour, curve):
    _save(folder, {"metadata.json": _about("Script", TOUCH, "edges for the finger", "ui/main.qml", "declarativescript"),
                   "contents/ui/main.qml": FINGER.replace("/*COLOUR*/", colour).replace("/*CURVE*/", str(curve))})
