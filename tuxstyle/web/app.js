"use strict";
/* The page of the window: a small desktop that works, and on its side what can be changed in the part that was tapped. */
const $ = id => document.getElementById(id);
const S = { texts: {}, ready: {}, modes: [], mode: null, can: [], desktop: "", drawings: [], logos: [], glyphs: {}, colors: [], wide: "", said: "", update: {}, tab: "colors", win: "open", start: false, on: 1 };
const t = (key, more = {}) => Object.entries(more).reduce((text, [k, v]) => text.replace(`{${k}}`, v), S.texts[key] || key);
const ask = window.tuxstyleDemo || (what => window.webkit.messageHandlers.tuxstyle.postMessage(JSON.stringify(what)));
const img = svg => "data:image/svg+xml," + encodeURIComponent(svg);
const make = (tag, set = {}, ...inside) => { const e = Object.assign(document.createElement(tag), set); e.append(...inside.filter(Boolean)); return e; };
/* Seven colours in sight; the others stay behind the arrow, after the ones the person made. */
const SWATCHES = ["#3daee9", "#a855f7", "#ec4899", "#ef4444", "#f97316", "#eab308", "#22c55e"], OTHERS = ["#ffffff", "#111827", "#14b8a6", "#3b82f6", "#6366f1", "#84cc16", "#f59e0b", "#94a3b8"];
/* the line icons of the theme itself: filled shapes, the second one is the detail in the colour of the mode */
const glyph = name => { const s = make("span", { className: "glyph" }); const [body, detail] = S.glyphs[name] || [""]; s.innerHTML = `<svg viewBox="0 0 24 24"><path fill="currentColor" d="${body}"/>${detail ? `<path class="detail" d="${detail}"/>` : ""}</svg>`; return s; };

// ---- colours -------------------------------------------------------------
const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const hex = v => "#" + v.map(x => Math.max(0, Math.min(255, Math.round(x))).toString(16).padStart(2, "0")).join("");
const bright = c => { const [r, g, b] = rgb(c); return (.299 * r + .587 * g + .114 * b) > 140; };
function hsv([r, g, b]) { const v = Math.max(r, g, b), d = v - Math.min(r, g, b); const h = !d ? 0 : v === r ? ((g - b) / d + 6) % 6 : v === g ? (b - r) / d + 2 : (r - g) / d + 4; return [h * 60, v ? d / v : 0, v / 255]; }
function fromHsv(h, s, v) { return [5, 3, 1].map(n => { const k = (n + h / 60) % 6; return 255 * (v - v * s * Math.max(0, Math.min(k, 4 - k, 1))); }); }

let picking = null, picked = "";
function pick(button, colour, tell) {
  const box = $("picker");
  let [h, s, v] = hsv(rgb(colour));
  box.innerHTML = `<div id="field" tabindex="-1"><i></i></div><input id="hue" type="range" min="0" max="359" aria-label="Hue">
    <div class="rgb">${["R", "G", "B"].map(n => `<label>${n}<input type="number" min="0" max="255"></label>`).join("")}<label>Hex<input type="text" maxlength="7" spellcheck="false"></label></div><div class="ready"></div>`;
  const field = $("field"), hue = $("hue"), inputs = [...box.querySelectorAll(".rgb input")];
  const show = (skip, say = true) => {
    const now = hex(fromHsv(h, s, v));
    box.style.setProperty("--hue", hex(fromHsv(h, 1, 1)));
    field.firstChild.style.cssText = `left:${s * 100}%;top:${(1 - v) * 100}%;background:${now}`;
    hue.value = h;
    rgb(now).forEach((x, i) => { if (inputs[i] !== skip) inputs[i].value = x; });
    if (inputs[3] !== skip) inputs[3].value = now;
    if (say) tell(now);
  };
  const at = e => { const r = field.getBoundingClientRect(); s = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); v = 1 - Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)); show(); };
  field.onpointerdown = e => { field.setPointerCapture(e.pointerId); at(e); field.onpointermove = at; };
  field.onpointerup = field.onpointercancel = () => field.onpointermove = null;
  hue.oninput = () => { h = +hue.value; if (s < .05) s = .8; if (v < .1) v = .9; show(); };
  const set = (c, skip) => { const was = h; [h, s, v] = hsv(rgb(c)); if (!s) h = was; show(skip); };
  inputs.forEach((one, i) => one.oninput = () => i < 3 ? set(hex(inputs.slice(0, 3).map(x => +x.value || 0)), one) : /^#?[0-9a-f]{6}$/i.test(one.value) && set("#" + one.value.replace("#", "").toLowerCase(), one));
  box.querySelector(".ready").append(...[...new Set([...S.colors.slice(0, 8), ...SWATCHES, ...OTHERS])].slice(0, 16).map(c => make("button", { title: c, style: `background:${c}`, onclick: () => set(c) })));
  show(null, false);
  box.hidden = false;
  const r = button.getBoundingClientRect();
  box.style.left = Math.max(8, Math.min(innerWidth - 270, r.right + 10)) + "px";
  box.style.top = Math.max(8, Math.min(innerHeight - box.offsetHeight - 8, r.top - 30)) + "px";
  picking = button;
}
/* A colour that was made stays in the palette, for everything. */
function closePicker(again) {
  $("picker").hidden = true; picking = null;
  if (!picked) return;
  if (![...SWATCHES, ...OTHERS].includes(picked)) { S.colors = [picked, ...S.colors.filter(c => c !== picked)].slice(0, 64); ask({ do: "colors", colors: S.colors }); }
  picked = "";
  if (again) controls();
}
addEventListener("pointerdown", e => { if (picking && !$("picker").contains(e.target) && !picking.contains(e.target)) { closePicker(); addEventListener("pointerup", () => setTimeout(controls, 30), { once: true }); } });
addEventListener("keydown", e => { if (e.key === "Escape") closePicker(true); });

// ---- the mode --------------------------------------------------------------
const mainColour = m => m.tint || (m.border && m.border !== "auto" ? m.border : "") || m.folder;
const mix = (a, b, part) => { const x = rgb(a), y = rgb(b); return hex(x.map((v, i) => v + (y[i] - v) * part)); };
const lightNow = m => m.scheme ? m.scheme === "light" : m.base === "light" || (S.light && m.base === "colorful");
function edges(m, c) {
  const own = m.frame === "auto" ? c : m.frame, sys = lightNow(m) ? "#00000026" : "#ffffff36", clear = "transparent";
  return { frame: own === "none" ? clear : own || sys, rest: m.rest === "none" || (!m.rest && own === "none") ? clear : m.rest || (own ? own + "5a" : sys) };
}
/* the colours of the windows, as modes.windows() makes them */
function panes(m) {
  const c = mainColour(m), light = m.scheme === "light" || (!m.scheme && m.base === "light"), soft = light ? mix("#ffffff", c, .13) : mix("#08090b", c, .16), plain = lightNow(m) ? "#fcfcfd" : "#0b0c0e";
  const paper = m.paper === "auto" ? soft : m.paper || plain;
  return { paper, title: m.title === "auto" ? c : m.title || (m.paper ? paper : lightNow(m) ? "#eceff2" : "#0b0c0e"), ...edges(m, c) };
}
function change(values, again = true) {
  if ("tint" in values) for (const [key, value] of [["border", "auto"], ["accent", "auto"], ["paper", "auto"], ["title", "auto"], ["frame", "auto"], ["rest", ""], ["lines", ""], ["skin", "auto"], ["hem", "auto"], ["strip", "auto"]]) if (/^#/.test(S.mode[key])) S.mode[key] = value;  // the main colour takes everything; what is chosen after it stays apart
  Object.assign(S.mode, values);
  S.said = "";
  look(); foot();
  if (again) controls();
  clearTimeout(change.later);
  change.later = setTimeout(() => { ask({ do: "keep", mode: S.mode }); if (S.live) apply(); }, 700);
}
const named = m => m.name || t({ colorful: "m_colorful", dark: "m_dark", light: "m_light" }[m.base]);
const apply = () => ask({ do: "apply", mode: { ...S.mode, name: named(S.mode) } });

// ---- the controls ------------------------------------------------------------
const card = (title, ...inside) => make("div", { className: "card" }, title && make("h2", { textContent: title }), ...inside);
function limited(field, element) {
  if (field in S.mode && !["base", "tint", "border", "width", "folder", "lines", "programs"].includes(field) && !S.can.includes(field)) { element.classList.add("can-not"); element.inert = true; element.append(make("small", { textContent: t("cannot", { desktop: S.desktop }) })); }
  return element;
}
/* A row of colours: first the words (same colour, of the system...), then the colours, then any other. One tap changes it. */
function colours(field, title, words) {
  const now = S.mode[field], row = make("div", { className: "swatches", role: "group", ariaLabel: title });
  for (const [value, text] of words) {
    const b = make("button", { className: "word", textContent: text, onclick: () => { closePicker(); change({ [field]: value }); } });
    if (value === "auto") b.prepend(make("i", { style: `background:${mainColour(S.mode)}` }));
    if (value === "" && field === "tint") b.prepend(make("i", { className: "many" }));
    b.ariaPressed = now === value;
    row.append(b);
  }
  const colour = /^#/.test(now) ? now : "", all = [...new Set([...S.colors, ...OTHERS])].filter(c => !SWATCHES.includes(c)), wide = S.wide === field, grid = make("div", { className: "dots" });
  if (colour && !SWATCHES.includes(colour) && !all.includes(colour)) all.unshift(colour);
  let near = all.slice(0, 7);
  if (all.indexOf(colour) >= 7) near = [colour, ...near.slice(0, 6)];
  const dot = c => {
    const b = make("button", { className: "dot", title: c, ariaLabel: c, style: `background:${c}`, onclick: () => { closePicker(); change({ [field]: c }); } });
    b.ariaPressed = now === c;
    if (!wide || !S.colors.includes(c)) return b;
    return make("span", { className: "saved" }, b, make("button", { className: "drop", title: t("delete"), ariaLabel: `${t("delete")} ${c}`, onclick: () => { S.colors = S.colors.filter(one => one !== c); ask({ do: "colors", colors: S.colors }); controls(); } }, glyph("x")));
  };
  const more = make("button", { className: "dot more", title: t("custom"), ariaLabel: t("custom") });
  more.onclick = () => { if (picking === more) return closePicker(true); const before = colour || mainColour(S.mode); pick(more, before, c => { grid.querySelectorAll("[aria-pressed=true]").forEach(b => b.ariaPressed = false); row.querySelectorAll("[aria-pressed=true]").forEach(b => b.ariaPressed = false); picked = c; change({ [field]: c }, false); }); };
  const arrow = make("button", { className: "dot arrow", title: t("all_colors"), ariaLabel: t("all_colors"), onclick: () => { closePicker(); S.wide = wide ? "" : field; controls(); } }, glyph(wide ? "chevron-up" : "chevron-down"));
  arrow.ariaExpanded = wide;
  grid.append(...SWATCHES.map(dot), more, ...(wide ? all : near).map(dot), arrow);
  if (!words.length) row.remove();
  return limited(field, card(title, words.length && row, grid));
}
/* A slider that works at once. The word on its side gives it back to the system. */
function slider(field, title, low, high, step, plain, unit, none = "sys") {
  const on = S.mode[field] !== null, out = make("output", { textContent: on ? S.mode[field] + unit : t(none) });
  const input = make("input", { type: "range", min: low, max: high, step, value: on ? S.mode[field] : plain, ariaLabel: title, className: on ? "" : "rest" });
  const reset = field !== "width" && on && make("button", { className: "word", textContent: t(none), onclick: () => change({ [field]: null }) });
  input.oninput = () => { out.textContent = input.value + unit; input.className = ""; change({ [field]: +input.value }, false); };
  input.onchange = () => controls();
  return limited(field, card("", make("div", { className: "head" }, make("h2", { textContent: title }), out, reset), input));
}
/* Choices that are seen: each one with its small drawing. */
function choices(field, title, options) {
  const row = make("div", { className: "choices" });
  for (const [value, text, drawing] of options) {
    const b = make("button", { onclick: () => { if (field === "start") S.start = true; change({ [field]: value }); } });
    b.innerHTML = drawing || "";
    b.append(make("span", { textContent: text }));
    b.ariaPressed = S.mode[field] === value;
    row.append(b);
  }
  return limited(field, card(title, row));
}
const screen = inside => `<svg viewBox="0 0 48 32"><rect x="1" y="1" width="46" height="30" rx="5" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1.6"/>${inside}</svg>`;
const SMALL = {
  "": screen('<path d="M18 16h12M24 10v12" stroke="currentColor" stroke-opacity="0"/><circle cx="24" cy="16" r="4.500" fill="none" stroke="currentColor" stroke-width="1.8"/>'),
  small: screen('<circle class="hot" cx="16" cy="16" r="2.5"/><circle class="hot" cx="32" cy="16" r="2.5"/>'), large: screen('<circle class="hot" cx="16" cy="16" r="5.500"/><circle class="hot" cx="32" cy="16" r="5.500"/>'),
  bottom: screen('<rect class="hot" x="5" y="24" width="38" height="4" rx="2"/>'), top: screen('<rect class="hot" x="5" y="4" width="38" height="4" rx="2"/>'),
  left: screen('<rect class="hot" x="4" y="5" width="4" height="22" rx="2"/>'), right: screen('<rect class="hot" x="40" y="5" width="4" height="22" rx="2"/>'),
  a_start: screen('<circle class="hot" cx="8" cy="26" r="2"/><circle class="hot" cx="14" cy="26" r="2"/><circle class="hot" cx="20" cy="26" r="2"/>'), a_center: screen('<circle class="hot" cx="18" cy="26" r="2"/><circle class="hot" cx="24" cy="26" r="2"/><circle class="hot" cx="30" cy="26" r="2"/>'),
  s_start: screen('<rect class="hot" x="4" y="9" width="15" height="19" rx="3"/>'), s_center: screen('<rect class="hot" x="16" y="9" width="16" height="19" rx="3"/>') };
/* the signs of the buttons, the same of windows.py */
const SIGNS = { minimize: "M22 36H42", maximize: "M23 26.500A3.500 3.500 0 0 1 26.500 23H37.500A3.500 3.500 0 0 1 41 26.500V37.500A3.500 3.500 0 0 1 37.500 41H26.500A3.500 3.500 0 0 1 23 37.500Z", close: "M23 23L41 41M41 23L23 41" };
function winButton(kind, style, m) {
  const c = mainColour(m), text = bright(panes(m).title) ? "#101010" : "#ffffff", sign = (colour, width) => `<path d="${SIGNS[kind]}" fill="none" stroke="${colour}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const inside = style === "dots" ? `<circle cx="32" cy="32" r="22" fill="${m.tint ? { close: c, minimize: Dress.shade(c, .78), maximize: Dress.shade(c, 1.22) }[kind] : { close: "#ff5f57", minimize: "#febc2e", maximize: "#28c840" }[kind]}"/>`
    : style === "tiles" ? `<rect x="8" y="8" width="48" height="48" rx="15" fill="${c}" fill-opacity=".13"/><rect x="8" y="8" width="48" height="48" rx="15" fill="none" stroke="${c}" stroke-width="3.4"/>` + sign(c, 4.6)
    : sign(style ? text : mix(text, panes(m).title, .3), style ? 4.6 : 3.2);
  return `<svg viewBox="0 0 64 64">${inside}</svg>`;
}
const three = style => ["minimize", "maximize", "close"].map(kind => winButton(kind, style, { ...S.mode, title: "", paper: "", scheme: "dark" })).join("");
function styleCards() {
  const row = make("div", { className: "choices big" });
  for (const base of ["colorful", "dark", "light"]) {
    const m = { ...S.mode, ...S.ready[base], tint: S.mode.tint, folder: S.mode.folder, base }, b = make("button", { onclick: () => change({ base, border: S.mode.border && S.mode.border !== "auto" ? S.mode.border : S.ready[base].border, scheme: base === "colorful" ? "" : base }) });
    b.append(make("img", { alt: "", src: img(Dress.icon(S.drawings[0][1], true, m)) }), make("span", { textContent: t("m_" + base) }));
    b.className = base === "light" ? "pale" : "";
    b.ariaPressed = S.mode.base === base;
    row.append(b);
  }
  return card(t("style"), row);
}
const TABS = {
  colors: ["palette", "t_colors", () => [styleCards(), colours("tint", t("color"), [["", t("original")]]), colours("accent", t("accent"), [["auto", t("same")], ["", t("sys")]])]],
  icons: ["folder", "icons", () => [...(S.mode.tint ? [] : [colours("folder", t("folder"), [])]), colours("border", t("border"), [["", t("none")], ["auto", t("own")]]), ...(S.mode.border ? [slider("width", t("width"), .6, 3, .1, 1.7, "")] : []),
    slider("size", t("size"), 32, 128, 16, 64, " px"), colours("lines", t("lines"), [["", t("same")]]),
    choices("programs", t("programs"), [["", t("p_own"), S.logos[0] ? `<img alt="" src="${S.logos[0]}">` : ""], ["frame", t("p_frame"), S.logos[0] ? `<img alt="" src="${img(Dress.framed(S.mode, S.logos[0]))}">` : ""]])]],
  windows: ["device-desktop", "t_windows", () => [colours("paper", t("paper"), [["", t("sys")], ["auto", t("same")]]), colours("title", t("title"), [["", t("sys")], ["auto", t("same")]]), colours("frame", t("frame"), [["", t("sys")], ["none", t("none")], ["auto", t("same")]]), ...(S.mode.frame === "none" && ["", "none"].includes(S.mode.rest) ? [] : [slider("rim", t("width"), 1, 8, 1, 1, " px")]),
    colours("rest", t("rest"), [["", t(S.mode.frame && S.mode.frame !== "none" ? "soft" : "sys")], ["none", t("none")]]),
    choices("buttons", t("buttons"), [["", t("sys"), three("")], ["dots", t("b_dots"), three("dots")], ["lines", t("b_lines"), three("lines")], ["tiles", t("b_tiles"), three("tiles")]]),
    slider("glass", t("glass"), 40, 100, 1, 100, "%", "opaque"), slider("curve", t("curve"), 0, 28, 1, 16, " px")]],
  menus: ["menu-2", "t_menus", () => [colours("skin", t("skin"), [["", t("sys")], ["auto", t("same")]]), slider("menus", t("menus"), 20, 100, 1, 85, "%"), colours("hem", t("hem"), [["", t("sys")], ["none", t("none")], ["auto", t("same")]]), ...(S.mode.hem === "none" ? [] : [slider("hem_w", t("width"), 1, 6, 1, 1, " px")]), choices("start", t("start"), [["", t("sys"), SMALL[""]], ["start", t("s_start"), SMALL.s_start], ["center", t("s_center"), SMALL.s_center]]), choices("launch", t("launch"), [["", t("sys"), SMALL[""]], ["small", t("smaller"), SMALL.small], ["large", t("larger"), SMALL.large]]), slider("curve", t("curve"), 0, 28, 1, 16, " px")]],
  bar: ["layout-dashboard", "t_bar", () => [choices("edge", t("edge"), [["", t("sys"), SMALL[""]], ...["bottom", "top", "left", "right"].map(e => [e, t("e_" + e), SMALL[e]])]), choices("align", t("align"), [["", t("sys"), SMALL[""]], ["start", t("a_start"), SMALL.a_start], ["center", t("a_center"), SMALL.a_center]]),
    slider("bar", t("bar"), 0, 100, 1, 85, "%"), colours("strip", t("strip"), [["", t("sys")], ["none", t("none")], ["auto", t("same")]]), slider("thick", t("thick"), 24, 96, 2, 44, " px"), choices("tray", t("tray"), [["", t("sys"), SMALL[""]], ["small", t("smaller"), SMALL.small], ["large", t("larger"), SMALL.large]]), slider("clock", t("clock"), 6, 28, 1, 10, " pt")]] };
function controls() {
  $("tabs").replaceChildren(...Object.entries(TABS).map(([key, [icon, text]]) => { const b = make("button", { role: "tab", onclick: () => open(key) }, glyph(icon), make("span", { textContent: t(text) })); b.ariaSelected = S.tab === key; return b; }));
  const at = $("controls").scrollTop;
  $("controls").replaceChildren(...TABS[S.tab][2]());
  $("controls").scrollTop = at;
}
function open(tab) {
  if (S.tab === tab) return;
  closePicker();
  S.tab = tab; controls();
  $("controls").scrollTop = 0;
  desk.hint?.remove();
}

// ---- the small desktop -----------------------------------------------------------
const BAR = ["folder", "piece-terminal", "piece-loja", "piece-engrenagem", "piece-captura", "piece-calculadora"];
let seen = new Set(), eye = null;
function build() {
  const d = $("desk"), tap = (e, tab, act) => e.addEventListener("click", event => { event.stopPropagation(); shut(); open(tab); act?.(event); });
  const winButtons = make("div", { className: "buttons" }, ...["minimize", "maximize", "close"].map(kind => { const b = make("button", { title: t({ close: "shut" }[kind] || kind) }); b.ariaLabel = b.title; b.dataset.kind = kind; return b; }));
  const bar = make("div", { className: "bar" }, make("img", { alt: "" }), make("span"), winButtons), grid = make("div", { className: "grid" });
  const win = make("div", { className: "win" }, bar, grid);
  const start = make("button", { className: "start", ariaLabel: t("start") }, make("img", { alt: "" })), apps = make("div", { className: "apps" }, start, ...BAR.map(() => make("img", { alt: "" })));
  const task = make("div", { className: "task" }, apps, make("div", { className: "tray" }, glyph("wifi"), glyph("volume"), make("b")));
  const begin = make("div", { className: "begin", hidden: true }, make("p", {}, glyph("search"), make("span")), make("div"), make("p", { className: "end" }, glyph("settings"), glyph("power")));
  const quick = make("div", { className: "quick" }, ...["cut", "copy", "clipboard", "edit", "trash"].map(name => glyph(name))), menu = make("div", { className: "menu", hidden: true }, quick, ...["folder-open", "external-link", "refresh", "info-circle"].map((name, i) => make("p", { className: i ? "" : "on" }, glyph(name), make("span"))));
  const other = make("div", { className: "other" }, make("div", { className: "bar" }, make("span")));
  d.replaceChildren(make("div", { className: "loose" }, ...[0, 1, 2].map(() => make("img", { alt: "" }))), other, win, task, begin, menu);
  d.append(desk.hint = make("p", { className: "hint", textContent: t("hint") }));
  eye?.disconnect();
  eye = new IntersectionObserver(list => list.forEach(e => { seen[e.isIntersecting ? "add" : "delete"](e.target); if (e.isIntersecting && e.target.stale) paint(e.target); }), { root: grid, rootMargin: "80px" });
  S.drawings.forEach(([id], i) => { const e = make("img", { alt: id.replace(/^\w+-/, ""), draggable: false }); e.drawing = i; e.stale = true; grid.append(e); eye.observe(e); });
  S.logos.forEach((picture, i) => { const e = make("img", { alt: "", draggable: false }); e.logo = i; e.stale = true; grid.children[Math.min(grid.children.length - 1, 9 + i * 2)].before(e); eye.observe(e); });
  // a tap shows what can be changed there; holding, or the other button of the mouse, opens the menu
  let hold = 0, held = false, from = null;
  const stop = () => { clearTimeout(hold); hold = 0; };
  d.onpointerdown = e => { held = false; from = [e.clientX, e.clientY]; stop(); if (!e.target.closest(".menu, .begin, .task, .bar") && e.button === 0) hold = setTimeout(() => { held = true; showMenu(e); }, 480); };
  d.onpointermove = e => { if (from && Math.hypot(e.clientX - from[0], e.clientY - from[1]) > 9) stop(); };
  d.onpointerup = d.onpointercancel = stop;
  grid.onscroll = stop;
  d.oncontextmenu = e => { e.preventDefault(); stop(); if (!held && !e.target.closest(".task, .begin")) showMenu(e); };
  d.addEventListener("click", e => { if (held) { e.stopPropagation(); e.preventDefault(); held = false; } }, true);
  d.onclick = () => { shut(); open("colors"); };
  grid.addEventListener("click", e => { e.stopPropagation(); shut(); if (e.target === grid) return open("windows"); mark(e.target); open("icons"); });
  // the window that is touched is the one in evidence
  const front = away => { if (S.away !== away) { S.away = away; look(); } };
  win.addEventListener("pointerdown", () => front(false)); other.addEventListener("pointerdown", () => front(true));
  tap(other, "windows"); tap(bar, "windows"); tap(task, "bar"); tap(menu, "menus"); tap(begin, "menus", () => { S.start = true; place(); });
  tap(start, "menus", () => { S.start = !S.starting; place(); });
  start.addEventListener("pointerdown", () => { S.starting = S.start; });
  apps.children[1].addEventListener("click", e => { e.stopPropagation(); S.win = S.win === "open" || S.win === "max" ? "min" : "open"; place(); });
  winButtons.onclick = e => { const kind = e.target.closest("button")?.dataset.kind; if (!kind) return; e.stopPropagation(); S.win = kind === "maximize" ? (S.win === "max" ? "open" : "max") : kind === "minimize" ? "min" : "shut"; open("windows"); place(); };
  bar.ondblclick = () => { S.win = S.win === "max" ? "open" : "max"; place(); };
  menu.oncontextmenu = e => e.preventDefault();
}
const mark = e => { $("desk").querySelectorAll(".grid .on").forEach(one => one.classList.remove("on")); e.classList.add("on"); };
function shut() { S.start = false; $("desk").querySelector(".menu").hidden = true; place(); }
function showMenu(e) {
  const d = $("desk"), menu = d.querySelector(".menu"), r = d.getBoundingClientRect(), one = e.target.closest(".grid img");
  if (one) mark(one);
  S.start = false; place();
  menu.hidden = false;
  menu.style.left = Math.max(6, Math.min(r.width - menu.offsetWidth - 6, e.clientX - r.left + 4)) + "px";
  menu.style.top = Math.max(6, Math.min(r.height - menu.offsetHeight - 6, e.clientY - r.top + 4)) + "px";
  navigator.vibrate?.(12);
  open("menus");
}
function paint(e) {
  const m = S.mode;
  if ("logo" in e) e.src = m.programs ? img(Dress.framed(m, S.logos[e.logo])) : S.logos[e.logo];
  else { const [, svg, main] = S.drawings[e.drawing]; e.src = img(Dress.icon(svg, main, m)); }
  e.stale = false;
}
/* Where things are: it does not touch the drawings. */
function place() {
  const m = S.mode, d = $("desk"), edge = S.can.includes("edge") && m.edge || "bottom", centre = (S.can.includes("align") && m.align || "center") === "center", side = edge === "left" || edge === "right";
  d.className = [`e-${edge}`, side ? "upright" : "", centre ? "centre" : "", lightNow(m) ? "light" : "", `w-${S.win}`, m.start === "center" ? "begin-centre" : m.start === "start" ? "begin-corner" : "", S.start ? "starting" : "", S.away ? "away" : ""].join(" ");
  d.querySelector(".begin").hidden = !S.start;
  const task = d.querySelector(".task"), start = d.querySelector(".start"), apps = d.querySelector(".apps");
  if (m.start === "start" && centre) task.prepend(start); else apps.prepend(start);
}
function look() {
  if (look.waiting) return;
  look.waiting = requestAnimationFrame(() => { look.waiting = 0; desk(); });
}
function desk() {
  const m = S.mode, d = $("desk");
  if (!S.drawings.length) return;
  if (!d.firstChild) build();
  place();
  const p = panes(m), c = mainColour(m), accent = m.accent === "auto" ? c : m.accent || "#3daee9", ink = one => bright(one) ? "#14181d" : "#f3f6f9",
    skin = m.skin === "auto" ? panes({ ...m, paper: "auto" }).paper : m.skin || (lightNow(m) ? "#fafbfc" : "#0a0a0a"), line = v => v === "none" ? "transparent" : v === "auto" ? c : v || `color-mix(in srgb, ${ink(skin)} 20%, transparent)`;
  for (const [k, v] of [["--curve", m.curve ?? 12], ["--menus", (m.menus ?? 90) + "%"], ["--barry", (m.bar ?? 85) + "%"], ["--thick", (m.thick ?? 44) + "px"], ["--size", (m.size ?? 64) + "px"], ["--glass", (m.glass ?? 100) + "%"], ["--accent", accent], ["--mine", c], ["--detail", m.lines || c],
    ["--paper", p.paper], ["--title", p.title], ["--frame", S.away ? p.rest : p.frame], ["--rest", S.away ? p.frame : p.rest], ["--rim", (m.rim ?? 1.5) + "px"], ["--ink", ink(p.paper)], ["--title-ink", ink(p.title)], ["--menu", skin], ["--menu-ink", ink(skin)], ["--tray", { small: "14px", large: "calc(var(--gap) * .6)" }[m.tray] || "17px"], ["--clock", m.clock ? m.clock * 1.33 + "px" : "13px"], ["--launch", { small: "62%", large: "100%" }[m.launch] || "84%"], ["--hem", line(m.hem)], ["--hem-w", (m.hem_w ?? 1) + "px"], ["--strip", m.strip ? line(m.strip) : "transparent"]]) d.style.setProperty(k, v);
  const byName = name => { const one = S.drawings.find(([id]) => id === name || id.startsWith(name + "-")) || S.drawings[0]; return img(Dress.icon(one[1], one[2], m)); };
  const icons = d.querySelectorAll(".grid img");
  icons.forEach(e => { e.stale = true; });
  (seen.size ? seen : [...icons].slice(0, 40)).forEach(paint);
  clearTimeout(desk.rest);
  desk.rest = setTimeout(() => icons.forEach(e => e.stale && paint(e)), 260);
  d.querySelectorAll(".loose img").forEach((e, i) => e.src = byName(["folder-main", "piece-texto", "trash-False"][i]));
  d.querySelector(".win .bar img").src = byName("folder-main"); d.querySelector(".win .bar span").textContent = t("documents"); d.querySelector(".other span").textContent = t("search");
  d.querySelector(".start img").src = byName("piece-logo");
  d.querySelectorAll(".apps > img").forEach((e, i) => e.src = byName(BAR[i] === "folder" ? "folder-main" : BAR[i]));
  d.querySelectorAll(".buttons button").forEach(b => { b.innerHTML = winButton(b.dataset.kind, m.buttons, m); });
  d.querySelectorAll(".menu p span:last-child").forEach((e, i) => e.textContent = t(["open", "open_with", "rename", "properties"][i]));
  d.querySelector(".begin p span:last-child").textContent = t("search");
  const begin = d.querySelector(".begin div"), list = S.drawings.filter(([id]) => id.startsWith("piece-")).slice(4, 16);
  if (!begin.firstChild) begin.append(...list.map(() => make("img", { alt: "" })));
  [...begin.children].forEach((e, i) => e.src = img(Dress.icon(list[i][1], list[i][2], m)));
  d.querySelector(".tray b").textContent = new Date().toLocaleTimeString(document.documentElement.lang, { hour: "2-digit", minute: "2-digit" });
  $("logo").src = byName("piece-logo");
  const hot = accent === "#111827" ? "#94a3b8" : accent;
  document.documentElement.style.setProperty("--hot", hot); document.documentElement.style.setProperty("--on", bright(hot) ? "#000" : "#fff");
}

// ---- the modes ---------------------------------------------------------------------
const same = (a, b) => Object.keys(a).every(k => k === "name" || a[k] === b[k]);
function list() {
  const chip = (text, mode, own) => {
    const b = make("button", { className: "mode" + (mode.base === "light" ? " pale" : "") }, make("img", { alt: "", src: img(Dress.icon(S.drawings[0][1], true, mode)) }), make("span", { textContent: text }));
    b.ariaPressed = own ? S.mode.name === mode.name : !S.mode.name && same(mode, S.mode);
    b.onclick = () => own && S.mode.name === mode.name ? naming() : use(mode);
    return b;
  };
  $("modes").replaceChildren(...["colorful", "dark", "light"].filter(k => S.ready[k]).map(k => chip(t("m_" + k), S.ready[k])), ...S.modes.map(m => chip(m.name, m, true)),
    make("button", { className: "round", title: t("new"), ariaLabel: t("new"), onclick: () => naming(true) }, glyph("plus")), make("button", { className: "round", title: t("import"), ariaLabel: t("import"), onclick: () => ask({ do: "import" }) }, glyph("file-import")));
}
function use(mode) { closePicker(); S.mode = { ...mode }; change({}); list(); }
function naming(fresh) {
  const name = make("input", { type: "text", value: fresh ? "" : S.mode.name, maxLength: 40, placeholder: t("name"), ariaLabel: t("name") }), kept = !fresh && S.modes.find(one => one.name === S.mode.name), d = $("naming");
  const save = () => { if (!name.value.trim()) return name.focus(); const old = kept?.name; S.mode.name = name.value.trim(); ask({ do: "save", mode: S.mode, old }); d.close(); };
  name.onkeydown = e => { if (e.key === "Enter") save(); };
  d.replaceChildren(make("h2", { textContent: t("save_mode") }), name, make("div", { className: "line" }, make("button", { className: "main", textContent: t("save"), onclick: save }), make("button", { textContent: t("export"), onclick: () => { ask({ do: "export", mode: { ...S.mode, name: name.value.trim() || S.mode.name } }); d.close(); } }),
    kept && make("button", { textContent: t("delete"), onclick: () => { ask({ do: "delete", name: kept.name }); S.mode.name = ""; d.close(); } }), make("button", { textContent: t("close"), onclick: () => d.close() })));
  d.showModal(); name.focus();
}

// ---- around it -----------------------------------------------------------------
function foot() {
  $("said").textContent = S.said ? t(S.said, { name: named(S.mode) }) : "";
  $("back").disabled = !S.changed || S.said === "applying";
  $("apply").disabled = S.said === "applying";
}
function words() {
  document.documentElement.lang = S.language.replace("_", "-");
  document.documentElement.dir = ["ar", "he", "fa", "ur"].includes(S.language) ? "rtl" : "ltr";
  document.querySelectorAll("[data-t]").forEach(e => e.textContent = t(e.dataset.t));
  document.querySelectorAll("[data-title]").forEach(e => { e.title = t(e.dataset.title); e.setAttribute("aria-label", e.title); });
}
function settings() {
  const u = S.update, select = make("select", { onchange: () => ask({ do: "language", language: select.value }) }, make("option", { value: "", textContent: t("as_system") }), ...Object.entries(S.languages).map(([k, v]) => make("option", { value: k, textContent: v })));
  select.value = S.chosen; select.setAttribute("aria-label", t("language"));
  const check = make("input", { type: "checkbox", checked: S.updates, onchange: () => { S.updates = check.checked; ask({ do: "updates", on: check.checked }); } });
  const link = to => make("button", { textContent: t({ website: "website", code: "code", report: "report" }[to]), onclick: () => ask({ do: "link", to }) });
  $("settings").replaceChildren(make("h2", { textContent: t("settings") }), make("div", { className: "row" }, make("span", { className: "wide", textContent: t("language") }), make("div", { className: "wide" }, select)),
    make("label", { className: "check" }, check, make("span", { textContent: t("updates") })),
    make("div", { className: "row" }, make("span", { textContent: "TuxStyle " + S.version + (u.state ? " · " + t("upd_" + u.state, { v: u.version }) : "") }), u.state === "ready" ? make("button", { className: "main", textContent: t("upd_install"), onclick: () => ask({ do: "install" }) }) : make("button", { textContent: t("upd_look"), onclick: () => ask({ do: "look" }) })),
    make("div", { className: "line" }, link("website"), link("code"), link("report")), make("button", { textContent: t("close"), onclick: () => $("settings").close() }));
}
function news() {
  $("news").replaceChildren(...(S.update.state === "ready" ? [make("button", { textContent: t("upd_ready", { v: S.update.version }), onclick: () => ask({ do: "install" }) })] : []));
  if ($("settings").open) settings();
}
$("gear").onclick = () => { settings(); $("settings").showModal(); };
$("apply").onclick = apply;
$("keep").onclick = () => { const kept = S.modes.find(one => one.name === S.mode.name); if (kept) ask({ do: "save", mode: S.mode }); else naming(true); };
$("live").firstElementChild.onchange = e => { S.live = e.target.checked; ask({ do: "live", on: S.live }); if (S.live) apply(); };
$("back").onclick = () => ask({ do: "back" });

window.tuxstyle = { receive(what) {
  if (what.hello) {
    Object.assign(S, what.hello);
    $("gear").replaceChildren(glyph("settings")); $("live").firstElementChild.checked = S.live;
    words(); controls(); list(); look(); foot();
  }
  if (what.logos) { S.logos = what.logos.map(one => one.startsWith("data:") ? one : "data:image/png;base64," + one); $("desk").replaceChildren(); seen = new Set(); look(); if (S.tab === "icons") controls(); }
  if (what.texts) { S.texts = what.texts; S.language = what.language; S.languages = what.languages; words(); controls(); list(); $("desk").replaceChildren(); seen = new Set(); look(); foot(); if ($("settings").open) { S.chosen = $("settings").querySelector("select").value; settings(); } }
  if (what.modes) { S.modes = what.modes; controls(); list(); }
  if (what.open) use(what.open);
  if ("changed" in what) S.changed = what.changed;
  if (what.state) { S.said = what.state; }
  if (what.update) { S.update = what.update; news(); }
  foot();
} };
ask({ do: "hello" });
