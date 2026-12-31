"use strict";
/* In the page of the project there is no system to change: "apply" dresses the page around it. */
window.tuxstyleDemo = (() => {
  const D = /*DATA*/null, KEY = "tuxstyle", tell = (what, wait = 0) => setTimeout(() => window.tuxstyle.receive(what), wait);
  const COLOUR = /^#[0-9a-f]{6}$/, outside = (name, ...more) => { try { parent !== window && parent[name]?.(...more); } catch { /* another site */ } };
  function clean(given) {
    const mode = { ...D.plain }, between = (v, low, high) => typeof v === "number" && isFinite(v) ? Math.min(high, Math.max(low, v)) : null;
    if (!given || typeof given !== "object") return mode;
    mode.name = String(given.name ?? "").replace(/[\p{C}\s]+/gu, " ").trim().slice(0, 40);
    if (["colorful", "light", "dark"].includes(given.base)) mode.base = given.base;
    for (const k of ["tint", "border", "folder", "lines", "lines_c", "accent", "paper", "title", "frame", "rest", "skin", "hem", "strip", ...D.own]) { const v = given[k]; if (typeof v === "string" && (COLOUR.test(v) || (v === "auto" && !["tint", "folder", "lines", "rest"].includes(k)) || (v === "none" && ["frame", "rest", "hem", "strip", "plate", "plate_e"].includes(k)) || (v === "" && k !== "folder"))) mode[k] = v; }
    if (["light", "dark"].includes(given.scheme)) mode.scheme = given.scheme;
    for (const [k, all] of Object.entries(D.places)) if (all.includes(given[k])) mode[k] = given[k];
    mode.width = between(given.width, .6, 3) ?? 1.7;
    for (const [k, low, high] of [["curve", 0, 28], ["bar", 0, 100], ["menus", 0, 100], ["thick", 24, 96], ["size", 32, 128], ["glass", 0, 100], ["rim", 1, 8], ["hem_w", 1, 6], ["clock", 6, 28], ...D.numbers]) mode[k] = between(given[k], low, high);
    const plain = D.effects.plain, colour = v => COLOUR.test(v) || v === "auto" ? v : "", known = (one, kind) => ({ ...plain, kind, ...Object.fromEntries(D.effects.ranges.map(([k, low, high]) => [k, between(one[k], low, high) ?? plain[k]])), color: colour(one.color), color2: colour(one.color2) });
    mode.tuned = Object.fromEntries(Object.keys(D.effects.kinds).filter(k => given.tuned?.[k] && Object.hasOwn(given.tuned, k)).map(k => [k, known(given.tuned[k], k)]));
    mode.moves = {};
    for (const when of D.effects.moments) {
      const one = given.moves?.[when];
      if (one && (one.kind === "none" || Object.hasOwn(D.effects.kinds, one.kind) && D.effects.kinds[one.kind].moments.includes(when))) mode.moves[when] = known(one, one.kind);
    }
    mode.cast = {};
    for (const when of D.effects.moments) { const one = given.cast?.[when], list = Array.isArray(one?.list) ? one.list.filter((c, i, all) => c && Object.hasOwn(D.effects.kinds, c.kind) && D.effects.kinds[c.kind].moments.includes(when) && all.findIndex(o => o?.kind === c.kind) === i).slice(0, D.effects.most).map(c => known(c, c.kind)) : []; if (list.length) mode.cast[when] = { list, order: ["next", "random"].includes(one.order) ? one.order : "one" }; }
    if (typeof given.font === "string") mode.font = given.font.replace(/[^\p{L}\p{N} \-.&+_]/gu, "").trim().slice(0, 60);
    return mode;
  }
  let kept = {}; try { kept = JSON.parse(localStorage[KEY] || "{}"); } catch { /* private window */ }
  const save = () => { try { localStorage[KEY] = JSON.stringify(kept); } catch { /* the same */ } };
  const mine = [{ name: "Pop", base: "colorful", folder: "#ec4899", accent: "#ec4899", scheme: "light", paper: "#fff7fb", title: "#ffd6e8", frame: "#ec4899", rim: 2, buttons: "dots", curve: 20, moves: { open: { kind: "portal" }, close: { kind: "fire" }, minimize: { kind: "lamp" }, maximize: { kind: "bounce" }, move: { kind: "jelly" }, resize: { kind: "jelly" } } },
    { name: "Aurora", base: "dark", tint: "#22c55e", border: "#4ade80", scheme: "dark", paper: "auto", frame: "auto", buttons: "tiles", curve: 16, glass: 92, moves: { open: { kind: "fire", color: "auto", color2: "#14532d" }, close: { kind: "burn", color: "auto" }, minimize: { kind: "lamp" }, maximize: { kind: "bounce" }, move: { kind: "jelly" }, resize: { kind: "jelly" } } },
    { name: "Neon", base: "dark", border: "auto", folder: "#a855f7", scheme: "dark", paper: "#140c26", title: "#24124a", frame: "auto", buttons: "dots", curve: 20, moves: { open: { kind: "portal" }, close: { kind: "glitch" }, minimize: { kind: "tv" }, maximize: { kind: "hexagons" }, move: { kind: "hold_hologram" } } },
    { name: "Café", base: "light", tint: "#b45309", border: "auto", scheme: "light", paper: "#fff7ed", title: "auto", buttons: "lines", curve: 12 }].map(clean);
  kept.modes = Array.isArray(kept.modes) ? kept.modes.map(clean).filter(m => m.name) : mine;
  const asked = new URLSearchParams(location.search).get("lang") || kept.language || "";
  const choose = tag => { for (const one of tag ? [tag] : navigator.languages || ["en"]) { const name = one.replace("-", "_"), found = [name, name.split("_")[0]].find(n => D.all[n]) || (name.startsWith("zh") ? "zh_CN" : ""); if (found) return found; } return "en"; };
  const does = {
    hello: () => tell({ hello: { version: D.version, texts: D.all[choose(asked)], language: choose(asked), languages: D.languages, chosen: asked && D.all[asked] ? asked : "", updates: true, ready: D.ready, modes: kept.modes, mode: clean(kept.mode || mine[0]), desktop: "KDE Plasma", can: D.can, weather: "on", changed: false, light: false, effects: D.effects, drawings: D.drawings, glyphs: D.glyphs, fonts: ["Arial", "Courier New", "Georgia", "Noto Sans", "Times New Roman", "Trebuchet MS", "Verdana"], live: false, colors: kept.colors || [] } }),
    keep: ({ mode }) => { kept.mode = mode; save(); },
    save: ({ mode, old }) => { kept.modes = [...kept.modes.filter(m => m.name !== mode.name && m.name !== old), clean(mode)]; kept.mode = mode; save(); tell({ modes: kept.modes }); },
    delete: ({ name }) => { kept.modes = kept.modes.filter(m => m.name !== name); save(); tell({ modes: kept.modes }); },
    apply: ({ mode }) => { outside("wear", mode); tell({ state: "applied", changed: true }, 120); },
    forecast: () => tell({ weather: "off", forecast: "ready" }, 900),
    back: () => { outside("wear", null); tell({ state: "went_back", changed: false }, 120); },
    export: ({ mode }) => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify({ tuxstyle: 1, ...clean(mode) }, null, 1)], { type: "application/json" })); a.download = (mode.name || "TuxStyle").replace(/[/\0]/g, "-") + ".tuxstyle"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); },
    import: () => { const input = document.createElement("input"); input.type = "file"; input.accept = ".tuxstyle"; input.onchange = async () => { try { const mode = clean(JSON.parse((await input.files[0].text()).slice(0, 65536))); mode.name ||= "TuxStyle"; does.save({ mode }); tell({ open: mode }); } catch { tell({ state: "failed" }); } }; input.click(); },
    colors: ({ colors }) => { kept.colors = colors; save(); },
    language: ({ language }) => { kept.language = language; save(); tell({ texts: D.all[choose(language)], language: choose(language), languages: D.languages }); },
    look: () => tell({ update: { state: "latest" } }, 300),
    link: ({ to }) => window.open({ support: "https://ramosbiro.github.io/apoio/", website: "https://ramosbiro.github.io/tuxstyle/", code: "https://github.com/ramosbiro/tuxstyle", report: "https://github.com/ramosbiro/tuxstyle/issues/new/choose", whats_new: "https://github.com/ramosbiro/tuxstyle/releases" }[to], "_blank", "noopener"),
  };
  window.tuxstyleData = D;
  return what => does[what.do]?.(what);
})();
