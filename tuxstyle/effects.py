"""What the windows do when they open, close, are minimized, maximized, dragged and resized. The drawings are in web/effects.glsl,
that the page uses too; here is what each one takes, and the effect of KWin that is made of them."""
import json
import math
import os
import re
import shutil

NAME = "tuxstyle-effects"
MOMENTS = ("open", "close", "minimize", "maximize", "move", "resize")
GOING, HOLDING = MOMENTS[:3], MOMENTS[4:]
_BOTH = ("open", "close", "minimize", "maximize")
#        name: (milliseconds, what can be changed in it, where it can be used, first colour, second colour, angle)
KINDS = {
    "fade": (260, "", _BOTH[:3], "", "", 0),
    "grow": (300, "power", GOING, "", "", 0),
    "slide": (380, "power angle", GOING, "", "", 180),
    "icon": (340, "", ("minimize",), "", "", 0),
    "lamp": (380, "", ("minimize",), "", "", 0),
    "stretch": (300, "", ("maximize",), "", "", 0),
    "bounce": (620, "power", ("maximize",), "", "", 0),
    "fire": (1000, "power color color2 angle", _BOTH, "#ff8a1f", "#c4200b", 0),
    "burn": (1200, "power color color2", _BOTH, "#ff9a2e", "#7a7068", 0),
    "dust": (1100, "power color angle", _BOTH, "", "", 45),
    "shatter": (900, "power color", _BOTH, "#dff3ff", "", 0),
    "pixels": (650, "power color", _BOTH, "", "", 0),
    "hexagons": (800, "power color color2 angle", _BOTH, "#5ad1ff", "#0b5cff", 90),
    "portal": (900, "power color color2", _BOTH, "#7dd3fc", "#7c3aed", 0),
    "hologram": (900, "power color color2 angle", _BOTH, "#67e8f9", "#1d4ed8", 0),
    "rain": (1200, "power color color2", _BOTH, "#4ade80", "#14803c", 0),
    "glitch": (550, "power color color2", _BOTH, "#ff2bd6", "#19e3ff", 0),
    "tv": (480, "power color", _BOTH, "#e8f4ff", "", 0),
    "melt": (900, "power color angle", _BOTH, "", "", 180),
    "wave": (700, "power color color2 angle", _BOTH, "", "", 90),
    "wipe": (450, "power color angle", _BOTH, "", "", 90),
    "jelly": (0, "power", HOLDING, "", "", 0),
    "lift": (160, "power", ("move",), "", "", 0),
    "ghost": (160, "", HOLDING, "", "", 0),
    "hold_hologram": (250, "power color color2 angle", HOLDING, "#67e8f9", "#1d4ed8", 90),
    "hold_shine": (250, "power color color2 angle", HOLDING, "#ffffff", "#7dd3fc", 90),
    "hold_wave": (250, "power color color2 angle", HOLDING, "", "", 90),
    "hold_glitch": (250, "power color color2", HOLDING, "#ff2bd6", "#19e3ff", 0),
}
PLAIN = {"kind": "", "speed": 100, "power": 50, "opacity": 100, "angle": None, "color": "", "color2": ""}  # colour: "" is the one of the effect, "auto" the one of the mode
COLOR = re.compile(r"#[0-9a-f]{6}")
GROUPS = {"open": "toplevel-open-close-animation", "close": "toplevel-open-close-animation", "minimize": "minimize", "maximize": "maximize"}


def clean(given):
    """Only the moments that have an effect, each one with everything known."""
    found = {}
    for moment in MOMENTS:
        one = given.get(moment) if isinstance(given, dict) else None
        kind = one.get("kind") if isinstance(one, dict) else None
        if not isinstance(kind, str) or kind != "none" and (kind not in KINDS or moment not in KINDS[kind][2]):
            continue
        made = {**PLAIN, "kind": kind}
        for key, low, high in (("speed", 25, 300), ("power", 0, 100), ("opacity", 10, 100), ("angle", 0, 359)):
            value = one.get(key)
            if type(value) in (int, float) and value == value:
                made[key] = int(min(high, max(low, value)))
        for key in ("color", "color2"):
            value = one.get(key)
            if isinstance(value, str) and (value == "auto" or COLOR.fullmatch(value.lower())):
                made[key] = value.lower()
        found[moment] = made
    return found


def parts():
    """{name: text} of web/effects.glsl."""
    with open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "web", "effects.glsl"), encoding="utf-8") as file:
        text = file.read()
    pieces = re.split(r"^//# (\w+)\n", text, flags=re.M)
    return dict(zip(pieces[1::2], pieces[2::2]))


def for_page():
    return {"glsl": parts(), "moments": MOMENTS, "plain": PLAIN, "kinds": {name: dict(zip(("ms", "uses", "moments", "color", "color2", "angle"), (ms, uses.split(), *rest))) for name, (ms, uses, *rest) in KINDS.items()}}


def _vector(colour): return "vec3(%.4f, %.4f, %.4f)" % tuple(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))


def settled(one, colour):
    """One moment with its colours and its angle known. Without a colour, the effect does not tint."""
    _ms, _uses, _where, first, second, angle = KINDS[one["kind"]]
    a, b = (colour if one[key] == "auto" else one[key] or plain for key, plain in (("color", first), ("color2", second)))
    return {**one, "tint": bool(a or b), "a": a or b or "#ffffff", "b": b or a or "#ffffff", "angle": angle if one["angle"] is None else one["angle"]}


WAIT = 90  # milliseconds that a window which opens stays unseen: programs draw themselves late, and the effect would start on an empty window


def shader(moment, one, core):
    """The whole fragment shader of a moment, with its choices written in it, so that two moments never touch each other."""
    glsl, angle, holding = parts(), math.radians(one["angle"]), one["kind"].startswith("hold_")
    ms = KINDS[one["kind"]][0] * 100 / one["speed"]
    wait = WAIT if moment == "open" else 0
    head = ('#version 140\n#include "colormanagement.glsl"\nin vec2 texcoord0;\nout vec4 fragColor;\n#define READ texture\n' if core else "varying vec2 texcoord0;\n#define READ texture2D\n#define fragColor gl_FragColor\n")
    head += f"""uniform sampler2D sampler;
uniform int textureWidth;
uniform int textureHeight;
uniform float uT;
uniform float uBack;
uniform float uK;
uniform vec2 uSeed;
uniform vec2 uStart;
#define SIZE vec2(float(textureWidth), float(textureHeight))
#define SEED uSeed
#define START uStart
const vec3 A = {_vector(one['a'])}, B = {_vector(one['b'])};
const vec2 DIR = vec2({math.sin(angle):.5f}, {-math.cos(angle):.5f});
const float POWER = {one['power'] / 100:.3f}, TINT = {1 if one['tint'] else 0}., LEVEL = {one['opacity'] / 100:.3f};
float T = 0.;
vec4 look(vec2 p) {{ return p.x < 0. || p.y < 0. || p.x > 1. || p.y > 1. ? vec4(0.) : READ(sampler, vec2(p.x, 1. - p.y)); }}
"""
    if holding:
        body = "T = uT;\n  vec4 c = hold(p, uK) * mix(1., LEVEL, uK);\n  if (c.a > 9.) c *= uBack * uSeed.x * uStart.x;"
    else:
        body = f"""float part = clamp((uT * {ms + wait:.1f} - {wait:.1f}) / {ms:.1f}, 0., 1.), g = uBack > .5 ? 1. - part : part;
  T = part * {ms / 1000:.3f};
  g = mix(g, g * g * (3. - 2. * g), .5);
  vec4 c = g >= 1. ? vec4(0.) : g <= 0. ? look(p) : clamp(go(p, g), 0., 1.) * mix(1., LEVEL, smoothstep(0., .25, g));
  if (c.a > 9.) c *= uSeed.x * uStart.x * uK;"""
    tail = "fragColor = nitsToDestinationEncoding(sourceEncodingToNitsInDestinationColorspace(c));" if core else "fragColor = c;"
    return f"{head}{glsl['common']}{glsl[one['kind']]}\nvoid main() {{\n  vec2 p = vec2(texcoord0.x, 1. - texcoord0.y);\n  {body}\n  {tail}\n}}\n"


SCRIPT = r"""// Made by TuxStyle. SPDX-License-Identifier: GPL-3.0-or-later
"use strict";
const HOW = /*HOW*/null, WAIT = /*WAIT*/0;
const NEVER = ["ksmserver ksmserver", "ksmserver-logout-greeter ksmserver-logout-greeter", "ksplashqml ksplashqml", "spectacle org.kde.spectacle"];
const curves = { out: QEasingCurve.OutCubic, in: QEasingCurve.InCubic, both: QEasingCurve.InOutCubic, line: QEasingCurve.Linear };
const shaders = {};
for (const moment in HOW)
    if (HOW[moment].shader)
        shaders[moment] = effect.addFragmentShader(Effect.MapTexture, moment + ".frag");

function wanted(w) {
    if (/^plasmashell /.test(w.windowClass))
        return w.hasDecoration;
    if (NEVER.indexOf(w.windowClass) !== -1 || w.lockScreen || w.outline || !w.hasDecoration && w.onAllDesktops)
        return false;
    return w.hasDecoration || !w.popupWindow && w.managed && (w.normalWindow || w.dialog);
}
const blur = (w, on) => { w.setData(Effect.WindowForceBlurRole, on || null); w.setData(Effect.WindowForceBackgroundContrastRole, on || null); };
const time = (moment, ms) => Math.max(1, animationTime(ms || HOW[moment].ms));
function stop(w, key) { if (w[key]) { cancel(w[key]); delete w[key]; } }

// the part of an effect that is drawn: from the window to nothing, or back
function drawn(w, moment, back) {
    const shader = shaders[moment], g = w.geometry, at = effects.cursorPos, part = (v, low, size) => Math.min(1, Math.max(0, (v - low) / size));
    effect.setUniform(shader, "uBack", back ? 1 : 0);
    effect.setUniform(shader, "uSeed", [Math.random(), Math.random()]);
    effect.setUniform(shader, "uStart", [part(at.x, g.x, g.width), part(at.y, g.y, g.height)]);
    return [{ type: Effect.ShaderUniform, fragmentShader: shader, uniform: "uT", from: 0, to: 1, curve: curves.line, duration: time(moment) + (moment === "open" ? WAIT : 0) }];
}
// the part that only moves; amount: how far it goes
function moved(w, moment, back, icon) {
    const how = HOW[moment], g = w.geometry, list = [], ms = time(moment), curve = back ? curves.out : curves.in;
    const add = (type, there, gone, c) => list.push({ type: type, from: back ? gone : there, to: back ? there : gone, curve: c || curve, duration: ms });
    if (how.kind === "grow")
        add(Effect.Scale, 1, 1 - .15 - .75 * how.power);
    if (how.kind === "slide") {
        const far = .12 + .88 * how.power;
        add(Effect.Translation, { value1: 0, value2: 0 }, { value1: how.x * g.width * far, value2: how.y * g.height * far });
    }
    if (how.kind === "icon") {
        const i = icon.width ? icon : { x: g.x + g.width / 2, y: g.y + g.height, width: 1, height: 1 };
        add(Effect.Size, { value1: g.width, value2: g.height }, { value1: i.width, value2: i.height });
        add(Effect.Translation, { value1: 0, value2: 0 }, { value1: i.x - g.x - (g.width - i.width) / 2, value2: i.y - g.y - (g.height - i.height) / 2 });
    }
    add(Effect.Opacity, 1, how.level < 1 ? how.level * .5 : 0, back ? curves.out : curves.in);
    return list;
}
function play(w, moment, back, key) {
    blur(w, true);
    return animate({ window: w, duration: time(moment), animations: HOW[moment].shader ? drawn(w, moment, back) : moved(w, moment, back, w.iconGeometry), keepAlive: moment === "close" });
}

const has = moment => HOW[moment] && HOW[moment].kind !== "none";
function opened(w) {
    if (!HOW.open || effects.hasActiveFullScreenEffect || !wanted(w) || !w.visible || !effect.grab(w, Effect.WindowAddedGrabRole))
        return;
    if (has("open"))
        w.tuxOpen = play(w, "open", true);
}
function closed(w) {
    if (!HOW.close || effects.hasActiveFullScreenEffect || !wanted(w) || !w.visible || w.skipsCloseAnimation || !effect.grab(w, Effect.WindowClosedGrabRole))
        return;
    ["tuxOpen", "tuxSize", "tuxHold", "tuxBack"].forEach(key => stop(w, key));
    if (has("close"))
        w.tuxClose = play(w, "close", false);
}
function minimized(w) {
    if (!has("minimize") || effects.hasActiveFullScreenEffect || !wanted(w))
        return;
    ["tuxMin", "tuxOpen", "tuxSize"].forEach(key => stop(w, key));
    w.tuxMin = play(w, "minimize", !w.minimized);
}

// from one size to the other
function before(w) {
    if (w.visible)
        w.tuxWas = { x: w.geometry.x, y: w.geometry.y, width: w.geometry.width, height: w.geometry.height };
    if (has("maximize") && !HOW.maximize.shader && w.visible) {
        stop(w, "tuxFade");
        w.tuxFade = animate({ window: w, duration: time("maximize"), animations: [{ type: Effect.CrossFadePrevious, from: 0, to: 1, curve: curves.out }] });
    }
}
function sized(w) {
    const a = w.tuxWas, b = w.geometry;
    if (!has("maximize") || !a || !w.visible || !wanted(w))
        return;
    delete w.tuxWas;
    stop(w, "tuxSize");
    if (HOW.maximize.shader) {
        w.tuxSize = play(w, "maximize", true);
        return;
    }
    blur(w, true);
    const curve = HOW.maximize.kind === "bounce" ? (HOW.maximize.power > .6 ? QEasingCurve.OutElastic : QEasingCurve.OutBack) : curves.out, ms = time("maximize");
    w.tuxSize = animate({ window: w, duration: ms, animations: [
        { type: Effect.Size, from: { value1: a.width, value2: a.height }, to: { value1: b.width, value2: b.height }, curve: curve },
        { type: Effect.Translation, from: { value1: a.x - b.x - (b.width - a.width) / 2, value2: a.y - b.y - (b.height - a.height) / 2 }, to: { value1: 0, value2: 0 }, curve: curve }] });
    if (w.tuxFade)
        retarget(w.tuxFade, 1, ms);
}

// while it is held
const LONG = 600;  // seconds
function held(w, on) {
    const moment = on ? (w.move ? "move" : "resize") : w.tuxMoment, how = HOW[moment];
    if (!how || !on && !w.tuxHold)
        return;
    const ms = time(moment, 180), list = [], since = on ? 0 : Math.min(LONG - 2, (Date.now() - w.tuxSince) / 1000);
    const add = (type, plain, much, more) => list.push(Object.assign({ type: type, from: on ? plain : much, to: on ? much : plain, duration: ms, curve: curves.out }, more));
    stop(w, "tuxBack");
    stop(w, "tuxHold");
    if (how.shader) {
        add(Effect.ShaderUniform, 0, 1, { fragmentShader: shaders[moment], uniform: "uK" });
        list.push({ type: Effect.ShaderUniform, fragmentShader: shaders[moment], uniform: "uT", from: since, to: on ? LONG : since + ms / 1000, duration: on ? LONG * 1000 : ms, curve: curves.line });
    } else {
        if (how.kind === "lift")
            add(Effect.Scale, 1, 1 + .015 + .07 * how.power);
        if (how.level < 1)
            add(Effect.Opacity, 1, how.level);
    }
    if (!list.length)
        return;
    if (on) {
        w.tuxMoment = moment;
        w.tuxSince = Date.now();
        w.tuxHold = set({ window: w, duration: ms, animations: list });
    } else
        w.tuxBack = animate({ window: w, duration: ms, animations: list });
}

function manage(w) {
    w.minimizedChanged.connect(() => minimized(w));
    w.windowMaximizedStateAboutToChange.connect(before);
    w.windowMaximizedStateChanged.connect(sized);
    w.windowStartUserMovedResized.connect(one => held(one, true));
    w.windowFinishUserMovedResized.connect(one => held(one, false));
}
effects.windowAdded.connect(w => { manage(w); opened(w); });
effects.windowClosed.connect(closed);
effects.stackingOrder.forEach(manage);
effect.animationEnded.connect(w => blur(w, false));
"""


def _how(one):
    ms, *_rest = KINDS[one["kind"]] if one["kind"] != "none" else (0,)
    if one["kind"] == "none":
        return {"kind": "none"}
    angle = math.radians(one["angle"])
    return {"kind": one["kind"], "ms": round(ms * 100 / one["speed"]), "power": one["power"] / 100, "level": one["opacity"] / 100, "x": round(math.sin(angle), 4), "y": round(-math.cos(angle), 4), "shader": one["kind"] in parts()}


def ours(moves):
    """The moments that need the effect of our own: the jelly and the lamp are the ones of KWin itself."""
    return {moment: one for moment, one in moves.items() if one["kind"] != "lamp" and (one["kind"] != "jelly" or one["opacity"] < 100)}


def write(folder, moves, colour):
    """The package of the effect. moves: what clean() gives; colour: the one of the mode."""
    shutil.rmtree(folder, ignore_errors=True)
    known = {moment: settled(one, colour) if one["kind"] != "none" else one for moment, one in moves.items()}
    files = {"metadata.json": json.dumps({"KPackageStructure": "KWin/Effect", "KPlugin": {"Id": NAME, "Name": "TuxStyle", "Description": "The effects of the windows chosen in TuxStyle", "Category": "Window Open/Close Animation", "License": "GPL-3.0-or-later", "EnabledByDefault": False},
                                          "X-Plasma-API": "javascript", "X-Plasma-MainScript": "code/main.js"}, indent=1),
             "contents/code/main.js": SCRIPT.replace("/*HOW*/null", json.dumps({moment: _how(one) for moment, one in known.items()})).replace("/*WAIT*/0", str(WAIT))}
    for moment, one in known.items():
        if one["kind"] in parts():
            for core in (True, False):
                files[f"contents/shaders/{moment}{'_core' if core else ''}.frag"] = shader(moment, one, core)
    for name, text in files.items():
        path = os.path.join(folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
