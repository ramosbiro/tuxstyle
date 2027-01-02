"use strict";
/* The page of the window: a small desktop that works, and on its side what can be changed in the part that was tapped. */
const $ = id => document.getElementById(id);
const S = { texts: {}, ready: {}, modes: [], mode: null, can: [], desktop: "", drawings: [], logos: [], glyphs: {}, fonts: [], colors: [], wide: "", said: "", update: {}, tab: "colors", part: {}, win: "open", app: "", start: false, on: 1, moment: "open", fx: "", shift: [0, 0] };
const t = (key, more = {}) => Object.entries(more).reduce((text, [k, v]) => text.replace(`{${k}}`, v), S.texts[key] || key);
const ask = window.tuxstyleDemo || (what => window.webkit.messageHandlers.tuxstyle.postMessage(JSON.stringify(what)));
const img = svg => "data:image/svg+xml," + encodeURIComponent(svg);
const make = (tag, set = {}, ...inside) => { const e = Object.assign(document.createElement(tag), set); e.append(...inside.filter(Boolean)); return e; };
/* Seven colours in sight; the others stay behind the arrow, after the ones the person made. */
const SWATCHES = ["#3daee9", "#a855f7", "#ec4899", "#ef4444", "#f97316", "#eab308", "#22c55e"], OTHERS = ["#ffffff", "#111827", "#14b8a6", "#3b82f6", "#6366f1", "#84cc16", "#f59e0b", "#94a3b8"];
/* the line icons of the theme itself: filled shapes, the second one is the detail in the colour of the mode */
const glyph = name => { const s = make("span", { className: "glyph" }); const [body, detail, full] = S.glyphs[name] || [""]; s.innerHTML = `<svg viewBox="0 0 24 24"${full ? ' class="full"' : ""}><path d="${body}"/>${detail ? `<path class="detail" d="${detail}"/>` : ""}</svg>`; return s; };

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
/* A list of choices, drawn by the page. The one of the system stays open over a page that changes below it, and the whole window stops answering. */
let dropped = null;
function drop(name, options, value, take, drawn = () => "") {
  const say = make("span"), b = make("button", { type: "button", className: "dropper", ariaLabel: name, onclick: e => { e.preventDefault(); dropped?.from === b ? dropped.close() : show(); } }, say, glyph("chevron-down"));
  const put = now => { value = now; const one = options.find(([key]) => key === now) || options[0]; say.textContent = one?.[1] ?? ""; say.style.cssText = one ? drawn(one[0]) : ""; };
  b.setAttribute("aria-haspopup", "listbox"); b.ariaExpanded = "false"; put(value);
  function show() {
    dropped?.close(); closePicker();
    const list = make("div", { className: "droplist" }, ...options.map(([key, text]) => { const one = make("button", { type: "button", onclick: e => { e.preventDefault(); const before = value; put(key); close(true); if (key !== before) take(key); } }, make("span", { textContent: text, style: drawn(key) }), ...(key === value ? [glyph("check")] : [])); one.setAttribute("role", "option"); one.ariaSelected = String(key === value); return one; }));
    list.setAttribute("role", "listbox"); list.ariaLabel = name;
    (b.closest("dialog") || document.body).append(list);
    const at = b.getBoundingClientRect(), wide = Math.min(Math.max(at.width, list.offsetWidth), innerWidth - 16), below = innerHeight - at.bottom - 14, above = at.top - 14, up = below < Math.min(list.scrollHeight, 260) && above > below;
    Object.assign(list.style, { width: wide + "px", left: Math.max(8, Math.min(at.right - wide, innerWidth - wide - 8)) + "px", maxHeight: Math.min(up ? above : below, 420) + "px", ...(up ? { bottom: innerHeight - at.top + 6 + "px" } : { top: at.bottom + 6 + "px" }) });
    list.onkeydown = e => { const all = [...list.children], i = all.indexOf(document.activeElement), to = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: all.length - 1 }[e.key]; if (to !== undefined) { e.preventDefault(); all[(to + all.length) % all.length].focus(); } else if (e.key === "Escape" || e.key === "Tab") { e.preventDefault(); e.stopPropagation(); close(true); } else if (e.key.length === 1 && e.key !== " ") all.find(one => one.textContent.toLowerCase().startsWith(e.key.toLowerCase()))?.focus(); };
    b.ariaExpanded = "true"; dropped = { from: b, list, close, later: false };
    (list.querySelector("[aria-selected=true]") || list.firstChild)?.focus({ preventScroll: true }); list.querySelector("[aria-selected=true]")?.scrollIntoView({ block: "nearest" });
  }
  function close(back) { const was = dropped; if (was?.from !== b) return; dropped = null; was.list.remove(); b.ariaExpanded = "false"; if (back && b.isConnected) b.focus({ preventScroll: true }); if (was.later) setTimeout(controls); }
  return b;
}
addEventListener("pointerdown", e => { if (dropped && !dropped.list.contains(e.target) && !dropped.from.contains(e.target)) dropped.close(); }, true);
addEventListener("resize", () => dropped?.close());
addEventListener("pointerdown", e => { if (picking && !$("picker").contains(e.target) && !picking.contains(e.target)) { closePicker(); addEventListener("pointerup", () => setTimeout(controls, 30), { once: true }); } });
addEventListener("keydown", e => { if (e.key === "Escape") closePicker(true); });

// ---- the mode --------------------------------------------------------------
const mainColour = m => m.tint || (m.border && m.border !== "auto" ? m.border : "") || m.folder;
const mix = (a, b, part) => { const x = rgb(a), y = rgb(b); return hex(x.map((v, i) => v + (y[i] - v) * part)); };
const lightNow = m => m.scheme ? m.scheme === "light" : m.base === "light" || (S.light && m.base === "colorful");
function edges(m, c) {
  const own = m.frame === "auto" ? c : m.frame, sys = lightNow(m) ? "#00000026" : "#ffffff36", clear = "transparent";
  const part = (colour, o) => o == null ? colour : `color-mix(in srgb, ${colour} ${o}%, transparent)`;
  return { frame: own === "none" ? clear : part(own || sys, m.frame_o), rest: m.rest === "none" || (!m.rest && own === "none") ? clear : m.rest || !own ? part(m.rest || sys, m.rest_o) : part(own, m.rest_o ?? 35) };
}
/* the colours of the windows, as modes.windows() makes them */
function panes(m) {
  const c = mainColour(m), light = m.scheme === "light" || (!m.scheme && m.base === "light"), soft = light ? mix("#ffffff", c, .13) : mix("#08090b", c, .16), plain = lightNow(m) ? "#fcfcfd" : "#0b0c0e";
  const paper = m.paper === "auto" ? soft : m.paper || plain;
  return { paper, title: m.title === "auto" ? c : m.title || (m.paper ? paper : lightNow(m) ? "#eceff2" : "#0b0c0e"), ...edges(m, c) };
}
/* A field may be one inside an effect: "open.speed". */
const val = field => { const [a, b] = field.split("."); return b ? S.mode.moves[a]?.[b] ?? S.effects.plain[b] : S.mode[a]; };
/* What was done can be undone: one step for each thing that changed, however long the finger stayed on it. */
const past = [], next = [];
function step() { const now = JSON.stringify(S.mode), at = Date.now(); if (past.at(-1) !== now && at - (step.at || 0) > 900) { past.push(now); if (past.length > 80) past.shift(); } step.at = at; next.length = 0; }
function travel(from, to) { if (!from.length) return; closePicker(); S.edit = null; to.push(JSON.stringify(S.mode)); S.mode = JSON.parse(from.pop()); step.at = 0; settle(); controls(); list(); }
/* The one in use is always one of the cards of its moment, as effects.cast() does. */
function cards(mode) {
  const found = {};
  for (const moment of S.effects.moments) {
    const now = mode.moves[moment], had = mode.cast?.[moment] || {}, all = (had.list || []).map(one => now && one.kind === now.kind ? { ...now } : one);
    if (now && now.kind !== "none" && !all.some(one => one.kind === now.kind)) { if (all.length >= S.effects.most) all.pop(); all.push({ ...now }); }
    if (all.length) found[moment] = { list: all, order: had.order || "one" };
  }
  return found;
}
function settle() {
  S.said = ""; look(); foot();
  clearTimeout(change.later);
  if (S.edit) return;  // an effect that is being changed is kept when it is saved
  change.later = setTimeout(() => { ask({ do: "keep", mode: S.mode }); if (S.live) apply(); }, 700);
}
function change(given, again = true) {
  step();
  const values = { ...given };
  for (const [field, value] of Object.entries(given)) if (field.includes(".")) { const [a, b] = field.split("."); delete values[field]; values.moves = { ...S.mode.moves, ...values.moves }; values.moves[a] = { ...S.effects.plain, ...values.moves[a], [b]: value }; }
  if ("tint" in values) values.moves = Object.fromEntries(Object.entries(S.mode.moves).map(([k, one]) => [k, { ...one, color: /^#/.test(one.color) ? "auto" : one.color, color2: /^#/.test(one.color2) ? "auto" : one.color2 }]));
  if (values.moves) { values.tuned = { ...S.mode.tuned }; for (const one of Object.values(values.moves)) if (S.effects.kinds[one.kind]) values.tuned[one.kind] = { ...one }; }  // each effect remembers how it was left
  if ("tint" in values) for (const [key, value] of [["border", "auto"], ["accent", "auto"], ["paper", "auto"], ["title", "auto"], ["frame", "auto"], ["rest", ""], ["lines", ""], ["skin", "auto"], ["hem", "auto"], ["strip", "auto"]]) if (/^#/.test(S.mode[key])) S.mode[key] = value;  // the main colour takes everything; what is chosen after it stays apart
  Object.assign(S.mode, values);
  if (values.moves || values.cast) S.mode.cast = cards(S.mode);
  settle();
  if (again) controls();
  if (S.tab === "menus" || S.tab === "begin") reveal();
  if (S.tab === "effects" && !S.fx && Object.keys(given).some(field => field.includes("."))) { clearTimeout(change.show); change.show = setTimeout(() => !S.fx && playMoment(S.moment, true), 250); }  // what changes in an effect is seen at once
}
const named = m => m.name || t({ colorful: "m_colorful", dark: "m_dark", light: "m_light" }[m.base]);
const apply = () => { finish(true); return ask({ do: "apply", mode: { ...S.mode, name: named(S.mode) } }); };

// ---- the controls ------------------------------------------------------------
const card = (title, ...inside) => make("div", { className: "card" }, title && make("h2", { textContent: title }), ...inside);
function limited(field, element) {
  field = field.includes(".") ? "moves" : field;
  if (field in S.mode && !["base", "tint", "border", "width", "folder", "lines", "programs", "plate", "plate_o", "plate_e", "plate_w", "plate_r", "plate_s", "icons_o", "icons_r", "lines_c", "lines_w"].includes(field) && !field.startsWith("b_m") && !["b_close", "b_sign"].includes(field) && !S.can.includes(field)) { element.classList.add("can-not"); element.inert = true; element.append(make("small", { textContent: t("cannot", { desktop: S.desktop }) })); }
  return element;
}
/* A row of colours: first the words (same colour, of the system...), then the colours, then any other. One tap changes it. */
function colours(field, title, words) {
  const now = val(field), row = make("div", { className: "swatches", role: "group", ariaLabel: title });
  for (const [value, text] of words) {
    const b = make("button", { className: "word", textContent: text, onclick: () => { closePicker(); change({ [field]: value }); } });
    if (value === "auto" && field !== "border") b.prepend(make("i", { style: `background:${mainColour(S.mode)}` }));
    if (value === "" && (field === "tint" || field.includes("."))) b.prepend(make("i", { className: "many" }));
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
function slider(field, title, low, high, step, plain, unit, none = "sys", bare) {
  const now = val(field), on = now !== null, out = make("output", { textContent: on ? now + unit : t(none === "reset" ? "standard" : none) });
  const input = make("input", { type: "range", min: low, max: high, step, value: on ? now : plain, ariaLabel: title, className: on ? "" : "rest" });
  const reset = field !== "width" && none && on && make("button", { className: "word", textContent: t(none), onclick: () => change({ [field]: null }) });
  input.oninput = () => { out.textContent = input.value + unit; input.className = ""; change({ [field]: +input.value }, false); };
  input.onchange = () => controls();
  const head = make("div", { className: "head" }, make("h2", { textContent: title }), out, reset);
  return bare ? make("div", {}, head, input) : limited(field, card("", head, input));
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
  w_start: screen('<circle class="hot" cx="8" cy="26" r="2.6"/><path d="M19 26h12M38 26h5" stroke="currentColor" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/>'), w_side: screen('<path d="M13 26h12M38 26h5" stroke="currentColor" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/><circle class="hot" cx="31" cy="26" r="2.6"/>'), w_end: screen('<path d="M15 26h12M40 26h3" stroke="currentColor" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/><circle class="hot" cx="35" cy="26" r="2.6"/>'),
  bottom: screen('<rect class="hot" x="5" y="24" width="38" height="4" rx="2"/>'), top: screen('<rect class="hot" x="5" y="4" width="38" height="4" rx="2"/>'),
  left: screen('<rect class="hot" x="4" y="5" width="4" height="22" rx="2"/>'), right: screen('<rect class="hot" x="40" y="5" width="4" height="22" rx="2"/>'),
  f_yes: screen('<rect class="hot" x="9" y="21" width="30" height="5" rx="2.500"/>'), f_no: screen('<rect class="hot" x="4" y="24" width="40" height="5"/>'),
  p_icon: screen('<rect x="15" y="9" width="18" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path class="hot" d="M19 24h10v2H19z"/>'), p_line: screen('<rect class="hot" x="23" y="8" width="2.4" height="16" rx="1.200"/>'), p_dot: screen('<circle class="hot" cx="24" cy="16" r="3.200"/>'), p_none: screen(''),
  h_on: screen('<rect class="hot" x="17" y="27" width="14" height="2" rx="1"/><path d="M24 22V11M19 16L24 11L29 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'), h_windows: screen('<rect x="11" y="7" width="26" height="18" rx="3" fill="none" stroke="currentColor" stroke-width="1.8"/><rect class="hot" x="17" y="27" width="14" height="2" rx="1"/>'),
  touch: screen('<path d="M30 25h6a6 6 0 0 0 6-6v-6" fill="none" stroke="var(--hot)" stroke-width="4" stroke-linecap="round"/>'),
  a_start: screen('<circle class="hot" cx="8" cy="26" r="2"/><circle class="hot" cx="14" cy="26" r="2"/><circle class="hot" cx="20" cy="26" r="2"/>'), a_center: screen('<circle class="hot" cx="18" cy="26" r="2"/><circle class="hot" cx="24" cy="26" r="2"/><circle class="hot" cx="30" cy="26" r="2"/>'),
  a_end: screen('<circle class="hot" cx="28" cy="26" r="2"/><circle class="hot" cx="34" cy="26" r="2"/><circle class="hot" cx="40" cy="26" r="2"/>'), s_end: screen('<rect class="hot" x="29" y="9" width="15" height="19" rx="3"/>'),
  s_start: screen('<rect class="hot" x="4" y="9" width="15" height="19" rx="3"/>'), s_center: screen('<rect class="hot" x="16" y="9" width="16" height="19" rx="3"/>') };
/* the signs of the buttons, the same of windows.py */
const SIGNS = { minimize: "M22 36H42", maximize: "M23 26.500A3.500 3.500 0 0 1 26.500 23H37.500A3.500 3.500 0 0 1 41 26.500V37.500A3.500 3.500 0 0 1 37.500 41H26.500A3.500 3.500 0 0 1 23 37.500Z", close: "M23 23L41 41M41 23L23 41" };
const STYLES = ["dots", "rings", "lines", "tiles", "solid", "pills", "squares", "gems", "hexes", "glass", "neon"];
const FULL_SHAPE = { pills: ['<rect x="4" y="18" width="56" height="28" rx="14" fill="%s"/>', .62], squares: ['<rect x="8" y="8" width="48" height="48" rx="3" fill="%s"/>', .85],
  gems: ['<path d="M32 7L57 32L32 57L7 32Z" fill="%s" stroke="%s" stroke-width="7" stroke-linejoin="round"/>', .72], hexes: ['<path d="M32 7L53.500 19.500V44.500L32 57L10.500 44.500V19.500Z" fill="%s" stroke="%s" stroke-width="5" stroke-linejoin="round"/>', .78] };
function winButton(kind, style, m) {
  const main = mainColour(m), own = v => v === "auto" ? main : v || "", mine = own(m[{ minimize: "b_min", maximize: "b_max", close: "b_close" }[kind]]), mark = own(m.b_sign), c = mine || main, text = bright(panes(m).title) ? "#101010" : "#ffffff", on = bright(c) ? "#101010" : "#ffffff";
  const sign = (colour, width, more = "") => `<path d="${SIGNS[kind]}" fill="none" stroke="${mark || colour}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"${more}/>`, less = ' transform="translate(4.8 4.8) scale(.85)"', near = k => ` transform="translate(${32 - 32 * k} ${32 - 32 * k}) scale(${k})"`;
  const inside = style === "dots" ? `<circle cx="32" cy="32" r="22" fill="${mine || (m.tint ? { close: main, minimize: Dress.shade(main, .78), maximize: Dress.shade(main, 1.22) }[kind] : { close: "#ff5f57", minimize: "#febc2e", maximize: "#28c840" }[kind])}"/>` + (mark ? sign("", 5) : "")
    : style === "tiles" ? `<rect x="8" y="8" width="48" height="48" rx="15" fill="${c}" fill-opacity=".13"/><rect x="8" y="8" width="48" height="48" rx="15" fill="none" stroke="${c}" stroke-width="3.4"/>` + sign(c, 4.6)
    : style === "rings" ? `<rect x="8" y="8" width="48" height="48" rx="24" fill="none" stroke="${c}" stroke-width="3.6"/>` + sign(c, 4.6, less)
    : FULL_SHAPE[style] ? FULL_SHAPE[style][0].replaceAll("%s", c) + sign(on, 5, near(FULL_SHAPE[style][1]))
    : style === "glass" ? `<circle cx="32" cy="32" r="25" fill="${c}" fill-opacity=".3" stroke="${mix(c, "#ffffff", .5)}" stroke-opacity=".7" stroke-width="2"/><path d="M13.500 25A20 20 0 0 1 50.500 25" fill="none" stroke="#ffffff" stroke-opacity=".5" stroke-width="2.600" stroke-linecap="round"/>` + sign(text, 4.6, near(.8))
    : style === "neon" ? [[14, .12], [9, .2], [6, .3]].map(([wide, part]) => `<rect x="10" y="10" width="44" height="44" rx="14" fill="none" stroke="${c}" stroke-opacity="${part}" stroke-width="${wide}"/>`).join("") + `<rect x="10" y="10" width="44" height="44" rx="14" fill="${c}" fill-opacity=".06" stroke="${mix(c, text, bright(text) ? .55 : .12)}" stroke-width="2.600"/>` + sign(c, 9, near(.8) + ' stroke-opacity=".35"') + sign(mix(c, text, bright(text) ? .55 : .12), 4.4, near(.8))
    : style === "solid" ? `<rect x="8" y="8" width="48" height="48" rx="15" fill="${c}"/>` + sign(on, 4.6, less)
    : style ? sign(mine || text, 3.6, near(1.6)) : sign(mix(text, panes(m).title, .3), 3.2);
  return `<svg viewBox="0 0 64 64"${style && (m.b_o ?? 100) < 100 ? ` opacity="${m.b_o / 100}"` : ""}>${inside}</svg>`;
}
const three = style => ["minimize", "maximize", "close"].map(kind => winButton(kind, style, { ...S.mode, title: "", paper: "", scheme: "dark" })).join("");
/* Another base changes the base alone: the borders, the windows, the menus and everything else stay as they are. */
const based = base => ({ base, scheme: base === "colorful" ? "" : base, border: /^#/.test(S.mode.border) || base !== "colorful" && S.mode.border ? S.mode.border : S.ready[base].border });
function styleCards() {
  const row = make("div", { className: "choices big" });
  for (const base of ["colorful", "dark", "light"]) {
    const m = { ...S.mode, ...based(base) }, b = make("button", { onclick: () => { change(based(base)); list(); } });
    b.append(make("img", { alt: "", src: img(Dress.icon(S.drawings[0][1], true, m)) }), make("span", { textContent: t("m_" + base) }));
    b.className = base === "light" ? "pale" : "";
    b.ariaPressed = S.mode.base === base;
    row.append(b);
  }
  return card(t("style"), row);
}
/* The effects: when, which one, and how it is. Each one is shown by what it does. */
const FULL = { fade: "k_fade", grow: "k_grow", slide: "k_slide", icon: "k_icon", lamp: "k_lamp", stretch: "k_stretch", bounce: "k_bounce", jelly: "k_jelly", lift: "k_lift", ghost: "k_ghost", hold_shine: "k_shine" };
const called = kind => t(FULL[kind] || "k_" + kind.replace("hold_", ""));
const WHEN = { open: "mo_open", close: "shut", minimize: "minimize", maximize: "maximize", move: "mo_move", resize: "mo_resize" };
function effectsTab() {
  const moment = S.moment, kinds = S.effects.kinds, now = val(moment + ".kind"), cast = S.mode.cast?.[moment] || { list: [], order: "one" }, top = () => { controls(); $("controls").scrollTop = 0; };
  const canvas = kind => { const c = make("canvas", { width: 300, height: 192 }); if (thumbs.kept[kind]) c.getContext("2d").drawImage(thumbs.kept[kind], 0, 0); return c; };
  const put = (moves, list, order = cast.order) => { const all = { ...S.mode.cast, [moment]: { list, order } }; if (!list.length) delete all[moment]; change({ moves, cast: all }); };
  /* the effect takes the place of a card, or makes a new one */
  const choose = (kind, instead) => {
    closePicker(); finish(true);
    const moves = { ...S.mode.moves }, was = cast.list.find(one => one.kind === kind);
    if (kind) moves[moment] = { ...S.effects.plain, ...S.mode.tuned?.[kind], ...was, kind }; else delete moves[moment];
    let list = cast.list;
    if (kinds[kind] && !was) list = instead ? list.map(one => one.kind === instead ? moves[moment] : one) : [...list, moves[moment]].slice(-S.effects.most);
    else if (instead && instead !== kind) list = list.filter(one => one.kind !== instead);
    S.fx = ""; put(moves, list); $("controls").scrollTop = 0;
    if (kinds[kind]) playMoment(moment, true);
  };
  requestAnimationFrame(thumbs);
  if (S.fx) {  // the whole library, to choose one
    const grid = make("div", { className: "choices kinds" }), instead = S.fx === "add" ? "" : S.fx;
    for (const [kind, one] of Object.entries(kinds)) if (one.moments.includes(moment)) { const b = make("button", { onclick: () => choose(kind, instead) }, canvas(kind), make("span", { textContent: called(kind) })); b.dataset.kind = kind; b.ariaPressed = cast.list.some(card => card.kind === kind); grid.append(b); }
    return [make("div", { className: "effect" }, make("button", { className: "word", title: t("close"), ariaLabel: t("close"), onclick: () => { S.fx = ""; top(); } }, glyph("chevron-left")), make("h2", { textContent: t("fx_add") }), make("small", { textContent: t(WHEN[moment]) })), limited("moves", card("", grid))];
  }
  const when = make("div", { className: "swatches when", role: "group", ariaLabel: t("when") }, ...S.effects.moments.map(one => {  // each moment says what happens in it, and an effect can be dropped on it
    const kind = S.mode.moves[one]?.kind, turns = S.mode.cast?.[one], more = turns && turns.order !== "one" && kind && kind !== "none" ? turns.list.length - 1 : 0;
    const b = make("button", { className: "word", onclick: () => { closePicker(); finish(true); S.moment = one; top(); } }, make("span", { textContent: t(WHEN[one]) }), make("small", { textContent: kind ? (kind === "none" ? t("none") : called(kind) + (more ? " +" + more : "")) : "–" }));
    b.dataset.moment = one; b.ariaPressed = one === moment; if (kind && kind !== "none") b.classList.add("has"); return b; }));
  const plain = make("div", { className: "swatches" }, ...[["", t("sys")], ["none", t("none")]].map(([kind, text]) => { const b = make("button", { className: "word", textContent: text, onclick: () => choose(kind) }); b.ariaPressed = now === (kind || undefined) || (!kind && !S.mode.moves[moment]); return b; }));
  const order = cast.list.length > 1 && now && now !== "none" && card(t("order"), make("div", { className: "swatches" }, ...["one", "next", "random"].map(one => { const b = make("button", { className: "word", onclick: () => { put({ ...S.mode.moves }, cast.list, one); if (one !== "one") playMoment(moment); } }, glyph({ one: "check", next: "repeat", random: "arrows-shuffle" }[one]), make("span", { textContent: t("o_" + one) })); b.ariaPressed = cast.order === one; return b; })));
  const add = make("button", { className: "add", onclick: () => { closePicker(); finish(true); S.fx = "add"; top(); } }, glyph("plus"), make("span", { textContent: t("fx_add") }));
  return [limited("moves", card(t("when"), when, S.can.includes("moves") && cast.list.length && make("small", { textContent: t("fx_drag") }), plain)), ...(S.can.includes("moves") ? [order, ...cast.list.map(one => effectCard(moment, one, one.kind === now, choose, put, cast, canvas)), cast.list.length < S.effects.most && add] : [])].filter(Boolean);
}
/* The card of one effect: closed, until its pencil is pressed. */
function effectCard(moment, one, inUse, choose, put, cast, canvas) {
  const k = S.effects.kinds[one.kind], open = inUse && S.edit?.moment === moment && S.edit.kind === one.kind, icon = (name, text, onclick) => make("button", { className: "round small", title: text, ariaLabel: text, onclick }, glyph(name));
  const head = make("button", { className: "fxhead", title: t("play"), ariaPressed: String(inUse), onclick: () => inUse ? playMoment(moment, true) : choose(one.kind) }, canvas(one.kind), make("span", { textContent: called(one.kind) }));
  head.dataset.kind = one.kind;
  carry(head, one.kind, k.moments, () => ({ ...(inUse ? S.mode.moves[moment] : one) }));
  const pencil = icon("edit", t("fx_edit"), () => { if (open) return finish(true, true); if (!inUse) choose(one.kind); edit(moment, one.kind); });
  pencil.setAttribute("aria-expanded", open);
  const row = make("div", { className: "fxtop" }, head, icon("player-play", t("play"), () => inUse ? playMoment(moment, true) : choose(one.kind)), pencil,
    icon("x", t("delete"), () => { closePicker(); S.edit = null; const list = cast.list.filter(card => card.kind !== one.kind), moves = { ...S.mode.moves }; if (inUse) { if (list[0]) moves[moment] = { ...list[0] }; else delete moves[moment]; } put(moves, list); }));
  return make("div", { className: "card fx-card" + (inUse ? " used" : "") + (open ? " open" : "") }, row, ...(open ? effectParts(moment, one, k) : []));
}
/* Everything that can be changed in an effect, and where it is used. */
function effectParts(moment, one, k) {
  const uses = k.uses, f = name => `${moment}.${name}`;
  const reset = make("button", { className: "word", onclick: () => { closePicker(); change({ moves: { ...S.mode.moves, [moment]: { ...S.effects.plain, kind: one.kind } } }); playMoment(moment, true); } }, glyph("arrow-back-up"), make("span", { textContent: t("reset") }));
  reset.disabled = Object.entries(S.effects.plain).every(([key, value]) => key === "kind" || S.mode.moves[moment][key] === value);
  const swap = make("button", { className: "word", onclick: () => { closePicker(); finish(true); S.fx = one.kind; controls(); $("controls").scrollTop = 0; } }, glyph("arrows-exchange"), make("span", { textContent: t("fx_swap") }));
  const bar = (key, low = 0, high = 100, plain = S.effects.plain[key], step = 1, unit = "%") => {
    const at = val(f(key)) ?? plain, out = make("output", { textContent: at + unit }), input = make("input", { type: "range", min: low, max: high, step, value: at, ariaLabel: t(key) });
    input.oninput = () => { out.textContent = input.value + unit; reset.disabled = false; change({ [f(key)]: +input.value }, false); };
    return make("label", {}, make("span", { textContent: t(key) }), input, out);
  };
  const inner = element => { element.classList.add("in"); return element; };
  const places = make("div", { className: "swatches when places" }, ...S.effects.moments.filter(other => k.moments.includes(other)).map(other => {
    const b = make("button", { className: "word", onclick: () => { const all = S.edit.places; if (all.has(other)) all.delete(other); else all.add(other); b.ariaPressed = all.has(other); b.querySelector(".glyph").style.display = all.has(other) ? "" : "none"; } }, glyph("check"), make("span", { textContent: t(WHEN[other]) }));
    b.ariaPressed = S.edit.places.has(other); b.disabled = other === moment; if (!S.edit.places.has(other)) b.querySelector(".glyph").style.display = "none"; return b; }));
  return [make("div", { className: "bars" }, ...[k.ms && bar("speed", 25, 300), ...["power", "grain", "many", "glow", "tail"].filter(key => uses.includes(key)).map(key => bar(key)), bar("opacity"), uses.includes("angle") && bar("angle", 0, 359, k.angle, 1, "°")].filter(Boolean)),
    uses.includes("color") && inner(colours(f("color"), t(uses.includes("color2") ? "color1" : "color"), [["", t("original_one")], ["auto", t("same")]])), uses.includes("color2") && inner(colours(f("color2"), t("color2"), [["", t("original_one")], ["auto", t("same")]])),
    k.moments.length > 1 && inner(card(t("fx_where"), places)), make("div", { className: "line acts" }, reset, swap),
    make("div", { className: "line ends-row" }, make("button", { textContent: t("cancel"), onclick: () => finish(false, true) }), make("button", { className: "main", textContent: t("save"), onclick: () => finish(true, true) }))].filter(Boolean);
}
/* Changing an effect begins, and ends saved or as it was. */
const twin = (a, b) => !!a && !!b && Object.keys(S.effects.plain).every(key => a[key] === b[key]) && a.kind === b.kind;
function edit(moment, kind) {
  closePicker(); finish(true); step(); step.at = 0;
  const now = S.mode.moves[moment], same = S.effects.moments.filter(other => twin(S.mode.moves[other], now));
  S.edit = { moment, kind, was: JSON.stringify(S.mode), had: same, places: new Set(same) };
  controls(); $("controls").querySelector(".fx-card.open")?.scrollIntoView({ block: "nearest", behavior: "smooth" });
}
function finish(save, show) {
  const e = S.edit;
  if (!e) return;
  S.edit = null; closePicker(); clearTimeout(change.show);
  if (save) {
    const one = S.mode.moves[e.moment];
    if (one?.kind === e.kind) { for (const other of e.places) if (other !== e.moment) give(other, one); for (const other of e.had) if (!e.places.has(other)) take(other, e.kind); }
  } else S.mode = JSON.parse(e.was);
  settle();
  if (show) controls();
}
/* An effect goes into a moment, or leaves it. */
function give(moment, one) {
  const all = S.mode.cast?.[moment] || { list: [], order: "one" }, there = all.list.some(card => card.kind === one.kind);
  S.mode.moves = { ...S.mode.moves, [moment]: { ...one } };
  S.mode.cast = cards({ ...S.mode, cast: { ...S.mode.cast, [moment]: { ...all, list: there ? all.list.map(card => card.kind === one.kind ? { ...one } : card) : [...all.list, { ...one }].slice(-S.effects.most) } } });
}
function take(moment, kind) {
  const all = S.mode.cast?.[moment] || { list: [], order: "one" }, list = all.list.filter(card => card.kind !== kind), moves = { ...S.mode.moves }, cast = { ...S.mode.cast, [moment]: { ...all, list } };
  if (moves[moment]?.kind === kind) { if (list[0]) moves[moment] = { ...list[0] }; else delete moves[moment]; }
  if (!list.length) delete cast[moment];
  S.mode.moves = moves; S.mode.cast = cards({ ...S.mode, cast });
}
/* An effect is held and dropped on the moment where it is wanted. With the finger, after holding it still: before that it scrolls. */
function carry(from, kind, fits, one) {
  from.addEventListener("pointerdown", e => {
    if (e.button) return;
    const x = e.clientX, y = e.clientY, touch = e.pointerType !== "mouse"; let ghost = null, over = null, wait = 0;
    const under = at => { const b = document.elementFromPoint(at.clientX, at.clientY)?.closest("[data-moment]"); return b && fits.includes(b.dataset.moment) ? b : null; };
    const start = at => {
      ghost = make("div", { className: "ghost" }, make("span", { textContent: called(kind) })); if (thumbs.kept[kind]) { const c = make("canvas", { width: 300, height: 192 }); c.getContext("2d").drawImage(thumbs.kept[kind], 0, 0); ghost.prepend(c); }
      document.body.append(ghost); document.body.classList.add("carrying"); $("controls").scrollTop = 0;
      for (const b of $("controls").querySelectorAll("[data-moment]")) b.classList.add(fits.includes(b.dataset.moment) ? "fits" : "not");
      navigator.vibrate?.(12); move(at);
    };
    const move = at => {
      if (!ghost) { if (Math.hypot(at.clientX - x, at.clientY - y) < 7) return; if (touch) return end(); return start(at); }
      at.preventDefault?.(); ghost.style.transform = `translate(${at.clientX}px, ${at.clientY}px) translate(-50%, -60%)`;
      const now = under(at); if (now !== over) { over?.classList.remove("over"); now?.classList.add("over"); over = now; }
    };
    const still = at => { if (ghost) at.preventDefault(); };
    const end = () => { clearTimeout(wait); removeEventListener("pointermove", move); removeEventListener("pointerup", drop); removeEventListener("pointercancel", end); from.removeEventListener("touchmove", still); ghost?.remove(); document.body.classList.remove("carrying"); $("controls").querySelectorAll(".fits, .not, .over").forEach(b => b.classList.remove("fits", "not", "over")); };
    const drop = () => {
      const was = ghost, to = over?.dataset.moment; end();
      if (!was) return;
      addEventListener("click", at => { at.stopPropagation(); at.preventDefault(); }, { capture: true, once: true }); setTimeout(() => dispatchEvent(new Event("click")), 0);  // the end of the dragging is not a click
      if (!to) return;
      const given = one(); finish(true); step(); step.at = 0; give(to, given); S.moment = to; settle(); controls(); playMoment(to, true);
    };
    if (touch) { from.addEventListener("touchmove", still, { passive: false }); wait = setTimeout(() => start(e), 280); }
    addEventListener("pointermove", move); addEventListener("pointerup", drop); addEventListener("pointercancel", end);
  });
}
/* the small pictures, one at a time so that the window never stops */
async function thumbs() {
  const mine = thumbs.turn = (thumbs.turn || 0) + 1, win = $("desk").querySelector(".win");
  if (!win || !Motion.on || Motion.playing) { if (win && Motion.on) setTimeout(() => mine === thumbs.turn && S.tab === "effects" && thumbs(), 500); return; }
  const look = JSON.stringify([panes(S.mode), mainColour(S.mode), S.mode.curve, S.mode.buttons]);
  if (thumbs.look !== look || !thumbs.shot) { if (S.win === "min" || S.win === "shut") return; thumbs.shot = await Motion.shot(win); thumbs.look = look; }
  for (const b of $("controls").querySelectorAll("[data-kind]")) {
    if (mine !== thumbs.turn || Motion.playing) return;
    const one = S.mode.moves[S.moment]?.kind === b.dataset.kind ? S.mode.moves[S.moment] : { ...S.effects.plain, ...S.mode.tuned?.[b.dataset.kind], kind: b.dataset.kind }, x = b.firstChild.getContext("2d");
    const picture = Motion.small(Motion.settled(one, mainColour(S.mode)), thumbs.shot);
    thumbs.kept[b.dataset.kind] = picture; x.clearRect(0, 0, 300, 192); x.drawImage(picture, 0, 0);
    await new Promise(requestAnimationFrame);
  }
}
thumbs.kept = {};
/* The cards take turns here as they do in the system. only: the one in use. */
const how = (moment, only) => { const all = S.mode.cast?.[moment], turns = !only && all && all.order !== "one" && all.list.length > 1 ? all.list.filter(card => !["lamp", "jelly"].includes(card.kind)) : []; let one = S.mode.moves[moment];
  if (one && one.kind !== "none" && turns.length > 1) { const was = how.at?.[moment] ?? -1, at = all.order === "random" ? (was + 1 + Math.floor(Math.random() * (turns.length - (was < 0 ? 0 : 1)))) % turns.length : (was + 1) % turns.length; how.at = { ...how.at, [moment]: at }; one = turns[at]; }
  return Motion.on && one && one.kind !== "none" && S.can.includes("moves") ? Motion.settled(one, mainColour(S.mode)) : null; };
/* The window does what it does in that moment, and goes back to how it was. */
async function playMoment(moment, only) {
  const h = how(moment, only), d = $("desk"), win = d.querySelector(".win"), to = (state, still) => { S.win = state; place(); }, mine = playMoment.turn = (playMoment.turn || 0) + 1, go = () => mine === playMoment.turn;
  if (!h) return;
  Motion.stop(win); S.start = false; S.away = false; d.querySelector(".menu").hidden = true; d.hint?.remove();
  if (S.win === "min" || S.win === "shut" || (moment === "maximize" && S.win === "max")) { win.classList.add("still"); to("open"); }
  await new Promise(requestAnimationFrame);
  if (moment === "open") await Motion.go(h, win, d, true);
  if (moment === "close" || moment === "minimize") { const was = S.win; if (await Motion.go(h, win, d, false, () => to(moment === "close" ? "shut" : "min")) && go()) { await Motion.pause(450); if (go()) { if (moment === "minimize") await Motion.go(h, win, d, true, () => to(was)); else to(was); } } }
  if (moment === "maximize") { if (await Motion.size(h, win, d, () => to("max")) && go()) { await Motion.pause(450); if (go()) await Motion.size(h, win, d, () => to("open")); } }
  if (moment === "move" || moment === "resize") {
    const held = await Motion.hold(h, win, d), from = performance.now(), wide = Math.min(110, d.clientWidth * .16);
    if (!held) return;
    await new Promise(done => { const step = now => { const k = (now - from) / 1700; if (!go() || k >= 1) return done(); const x = Math.sin(k * Math.PI * 2) * wide * (k < .5 ? -1 : -.5); if (moment === "move") held.at(x, Math.sin(k * Math.PI * 3) * wide * .3); else held.grow(-Math.abs(x) * 1.6, -Math.abs(x) * .7); requestAnimationFrame(step); }; requestAnimationFrame(step); });
    if (go()) { held.at(0, 0); held.grow(0, 0); await held.drop(); }
  }
}
/* The same when it is a button of the window that was pressed. */
function turn(state) {
  const d = $("desk"), win = d.querySelector(".win"), was = S.win, set = () => { S.win = state; S.away = state === "min" || state === "shut" ? S.app !== "" : false; desk(); }, gone = one => one === "min" || one === "shut";
  playMoment.turn = (playMoment.turn || 0) + 1; Motion.stop(win);
  const h = how(gone(state) ? (state === "min" ? "minimize" : "close") : gone(was) ? (was === "min" ? "minimize" : "open") : "maximize");
  if (state !== "open") S.shift = [0, 0];
  if (!h || state === was) return set();
  if (gone(state)) return Motion.go(h, win, d, false, set);
  if (gone(was)) return Motion.go(h, win, d, true, set);
  return Motion.size(h, win, d, set);
}
/* The window can be taken by its title. */
function drag(win, bar, d) {
  bar.style.touchAction = "none";
  bar.addEventListener("pointerdown", e => {
    if (e.button || e.target.closest(".buttons") || S.win !== "open") return;
    const from = [e.clientX, e.clientY], was = S.shift, r = win.getBoundingClientRect(), h = how("move"), room = d.getBoundingClientRect();
    let held = null, going = false;
    const at = one => [Math.max(room.left - r.left - r.width * .5, Math.min(room.right - r.left - 90, one.clientX - from[0])), Math.max(room.top - r.top, Math.min(room.bottom - r.top - 60, one.clientY - from[1]))];
    const move = one => {
      if (!going && Math.hypot(one.clientX - from[0], one.clientY - from[1]) < 6) return;
      if (!going) { going = true; playMoment.turn = (playMoment.turn || 0) + 1; bar.setPointerCapture(e.pointerId); if (h) held = Motion.hold(h, win, d, [(from[0] - r.left) / r.width, (from[1] - r.top) / r.height]); }
      const [x, y] = drag.last = at(one);
      if (held) held.then(one => one?.at(x, y)); else { S.shift = [was[0] + x, was[1] + y]; place(); }
    };
    const end = async () => { bar.removeEventListener("pointermove", move); if (!going) return; bar.addEventListener("click", one => { one.stopImmediatePropagation(); }, { once: true, capture: true }); const one = await held; if (one && await one.drop() !== false) { S.shift = [was[0] + drag.last[0], was[1] + drag.last[1]]; win.classList.add("still"); place(); win.offsetWidth; win.classList.remove("still"); } };
    bar.addEventListener("pointermove", move); bar.addEventListener("pointerup", end, { once: true }); bar.addEventListener("pointercancel", end, { once: true });
  });
}
/* Every tab has its parts, one in sight at a time: nothing gets lost in a long list. */
const pick2 = (...list) => list.filter(Boolean), menuSide = [["", "sys"], ["left", "e_left"], ["right", "e_right"]];
/* Left, centre and right, only the ones this desktop can do. */
const sides = kind => [["", t("sys"), SMALL[""]], ["start", t("e_left"), SMALL[kind + "start"]], ["center", t("a_center"), SMALL[kind + "center"]], ...(S.can.includes("align_end") ? [["end", t("e_right"), SMALL[kind + "end"]]] : [])];
/* What is beside the clock, one by one. It changes at once: it belongs to this computer, and not to a mode. */
const PLACE = { auto: "c_auto", bar: "c_bar", popup: "c_popup", off: "c_off" };
function corner() {
  if (!S.corner) { if (!S.cornering) { S.cornering = true; ask({ do: "corner" }); } return [card(t("corner"), make("small", { textContent: t("c_wait") }))]; }
  if (!S.corner.length) return [card(t("corner"), make("small", { textContent: t("c_none") }))];
  const list = make("div", { className: "beside" }, ...S.corner.map(one => {
    const [id, name, icon, state, can] = one, pick = drop(name, can.map(how => [how, t(PLACE[how])]), state, how => { one[3] = how; line.dataset.state = how; S.cornered = true; ask({ do: "corner", id, how }); });
    const line = make("label", {}, icon ? make("img", { src: icon, alt: "" }) : make("i"), make("span", { textContent: name }), pick);
    line.dataset.state = state;
    return line; }));
  return [card(t("corner"), make("small", { textContent: t("c_note") }), list, S.cornered && make("button", { type: "button", className: "wide", textContent: t("c_back"), onclick: () => { S.corner = null; S.cornering = true; controls(); ask({ do: "corner", back: true }); } }))];
}
/* One line for each subject: its name, what it is for, and a switch or a list at the end. */
const told = (title, note) => make("span", {}, make("b", { textContent: title }), note && make("small", { textContent: note }));
function onOff(title, note, on, take, off) { const check = make("input", { type: "checkbox", checked: on, disabled: !!off, ariaLabel: title, onchange: () => take(check.checked) }); check.setAttribute("role", "switch"); return make("label", { className: "switch" }, told(title, note), check); }
const oneOf = (title, note, options, now, take) => make("label", { className: "switch" }, told(title, note), drop(title, options, now, take));
function size(title, low, high, now, take) { const out = make("output", { textContent: now + " px" }), pull = make("input", { type: "range", min: low, max: high, step: 1, value: now, ariaLabel: title, oninput: () => { out.textContent = pull.value + " px"; }, onchange: () => take(+pull.value) }); return make("div", { className: "field" }, make("div", { className: "head" }, make("span", { textContent: title }), out), pull); }
/* Ours, or the one of the system: always the last line of its tab. */
const ours = (title, note, on, busy, take) => card("", onOff(title, [note, t("own_off")].filter(Boolean).join(" "), on, take, busy));
/* Our own start menu. It changes at once, as what is beside the clock. */
const setStart = now => { Object.assign(S.begin, now); ask({ do: "start", set: now }); controls(); reveal(); };
const startOn = () => !!S.begin?.on;
function ownStart() {
  if (!S.can.includes("own_start")) return null;
  if (!S.begin) { if (!S.beginning) { S.beginning = true; ask({ do: "start" }); } return null; }
  return S.begin.some ? ours(t("st_own"), t("st_own_note"), S.begin.on, S.beginning, on => { S.beginning = true; ask({ do: "start", on }); controls(); }) : null;
}
function startPages() {
  const b = S.begin, pages = ["liked", "programs", "places"], on = pages.filter(one => b[one]);
  return [card(t("st_pages"), make("small", { textContent: t("bs_pages_d") }), ...pages.map(one => onOff(t("st_" + one), t("bs_" + one + "_d"), b[one], now => setStart({ [one]: now, ...(!now && b.first === one ? { first: on.find(x => x !== one) } : {}) }), b[one] && on.length === 1))),
    on.length > 1 && card("", oneOf(t("st_first"), "", on.map(one => [one, t("st_" + one)]), on.includes(b.first) ? b.first : on[0], first => setStart({ first }))),
    b.liked && card(t("st_liked"), onOff(t("st_recent"), t("bs_recent_d"), b.recent, recent => setStart({ recent })))].filter(Boolean);
}
function startColumn() {
  const b = S.begin, now = !b.side ? "off" : b.narrow ? "icons" : "full";
  return [card(t("bs_column"), make("small", { textContent: t("bs_column_d") }), oneOf(t("bs_show"), "", ["full", "icons", "off"].map(one => [one, t("st_column_" + one)]), now, one => setStart(one === "off" ? { side: false } : { side: true, narrow: one === "icons" })),
    b.side && oneOf(t("s_place"), "", [["left", t("e_left")], ["right", t("e_right")]], b.column, column => setStart({ column })), now === "full" && size(t("bs_width"), 104, 420, b.across, across => setStart({ across })))];
}
function startButtons() {
  const b = S.begin;
  return [card(t("bs_rail"), make("small", { textContent: t("bs_rail_d") }), oneOf(t("s_place"), "", ["bottom", "left", "right"].map(one => [one, t("e_" + one)]), b.rail, rail => setStart({ rail })),
    b.rail !== "bottom" && onOff(t("bs_names"), "", b.named, named => setStart({ named })), onOff(t("st_show_power"), "", b.power, power => setStart({ power }))), card("", onOff(t("st_show_person"), t("bs_person_d"), b.person, person => setStart({ person })))];
}
const hem = () => pick2(colours("hem", t("s_edge"), [["", t("sys")], ["none", t("none")], ["auto", t("same")]]), S.mode.hem !== "none" && slider("hem_w", t("width"), 1, 6, 1, 1, " px"), S.mode.hem !== "none" && slider("hem_o", t("opacity"), 0, 100, 1, 100, "%", "reset"));
const startLook = () => pick2(startOn() && card("", oneOf(t("st_ground"), "", ["bar", "popup"].map(one => [one, t("st_ground_" + one)]), S.begin.ground, ground => setStart({ ground }))),
  !(startOn() && S.begin.ground === "bar") && slider("menus", t("opacity"), 0, 100, 1, 85, "%"), haze("gl_start", "menus", "start"), make("small", { className: "aside", textContent: t("bs_shared") }), colours("skin", t("color"), [["", t("sys")], ["auto", t("same")]]), ...hem(), slider("curve", t("curve"), 0, 28, 1, 16, " px"));
/* The programs of the bar, ours or the ones of Plasma. */
function ownTasks() {
  if (!S.can.includes("own_tasks")) return null;
  if (!S.row) { if (!S.rowing) { S.rowing = true; ask({ do: "tasks" }); } return null; }
  if (!S.row.some) return null;
  const parts = [], set = now => { Object.assign(S.row, now); ask({ do: "tasks", set: now }); };
  if (S.row.on) parts.push(card(t("bs_windows"), oneOf(t("tb_sign"), "", ["line", "dot", "none"].map(one => [one, t("tb_sign_" + one)]), S.row.sign, sign => set({ sign })), ...["together", "peek", "here", "screen", "wheel"].map(key => onOff(t("tb_set_" + key), "", S.row[key], on => set({ [key]: on })))));
  return [...parts, ours(t("tb_own"), t("tb_own_note"), S.row.on, S.rowing, on => { S.rowing = true; ask({ do: "tasks", on }); controls(); })];
}
/* The context menus of the programs, ours or as they were. */
function ownContexts() {
  if (!S.can.includes("own_contexts")) return null;
  if (!S.popups) { if (!S.popping) { S.popping = true; ask({ do: "contexts" }); } return null; }
  return ours(t("cm_own"), t("cm_own_note"), S.popups.on, S.popping, on => { S.popping = true; ask({ do: "contexts", on }); controls(); });
}
/* The weather may not be on the bar: then it is said that it will be put there. Where there is none, ours is installed with one press. */
function sky() {
  if (S.weather === "missing" && S.can.includes("weather")) {
    const box = make("div", { className: "field" }), go = make("button", { type: "button", className: "wide", textContent: t(S.sky === "wait" ? "w_wait" : "w_install"), disabled: S.sky === "wait" });
    go.onclick = () => { S.sky = "wait"; go.disabled = true; go.textContent = t("w_wait"); ask({ do: "forecast" }); };
    box.append(make("small", { textContent: t(S.sky === "failed" ? "w_failed" : "w_get") }), go);
    return card(t("weather"), box);
  }
  const off = S.weather === "off", box = choices("weather", t("weather"), [["", t(off || S.weather === "ours" ? "w_off" : "sys"), SMALL[""]], ["start", t("e_left"), SMALL.w_start], ["side", t("w_side"), SMALL.w_side], ["end", t("w_end"), SMALL.w_end]]);
  if (off) box.append(make("small", { textContent: t("w_add") }));
  return box;
}
/* The glass is only seen on what lets the light through: the first time, that comes along. */
function haze(field, through, name) {
  const box = slider(field, `${t("haze")}: ${t(name)}`, 0, 100, 1, 0, "%", "none"), input = box.querySelector("input"), was = input.oninput;
  input.oninput = () => { if (+input.value && (S.mode[through] ?? 100) === 100) S.mode[through] = 70; was(); };
  if (!S.can.includes(field) && S.desktop.startsWith("KDE")) box.querySelector("small").textContent = t("haze_missing");
  return box;
}
const TABS = {
  colors: ["palette", "t_colors", { mode: ["modes", () => [styleCards(), thisMode(), myModes()]], main: ["color", () => [colours("tint", t("color"), [["", t("original")]])]], accent: ["accent", () => [colours("accent", t("accent"), [["auto", t("same")], ["", t("sys")]])]] }],
  icons: ["folder", "icons", {
    folder: ["folder", () => pick2(S.mode.tint ? colours("tint", t("color"), [["", t("original")]]) : colours("folder", t("folder"), []), slider("size", t("size"), 16, 256, 1, 64, " px"), slider("icons_o", t("icons_o"), 0, 100, 1, 100, "%", "opaque"))],
    curve: ["curve", () => [slider("icons_r", t("icons_r"), 0, 200, 1, 100, "%", "reset")]],
    border: ["border", () => pick2(colours("border", t("border"), [["", t("none")], ["auto", t("own")]]), S.mode.border && slider("width", t("width"), .2, 5, .05, 1.7, ""))],
    lines: ["lines", () => [colours("lines_c", t("lines_c"), [["", t("sys")], ["auto", t("same")]]), colours("lines", t("lines_d"), [["", t("same")]]), slider("lines_w", t("width"), .1, 5, .1, 1.8, "", "reset")]],
    programs: ["programs", () => pick2(choices("programs", t("programs"), [["", t("p_own"), S.logos[0] ? `<img alt="" src="${S.logos[0]}">` : ""], ["frame", t("p_frame"), S.logos[0] ? `<img alt="" src="${img(Dress.framed(S.mode, S.logos[0]))}">` : ""]]),
      ...(S.mode.programs ? [colours("plate", t("ground"), [["", t("m_" + S.mode.base)], ["auto", t("same")], ["none", t("clear")]]), S.mode.plate !== "none" && slider("plate_o", t("opacity"), 0, 100, 1, 100, "%", "opaque"),
        colours("plate_e", t("s_edge"), [["", t("same_icons")], ["auto", t("same")], ["none", t("none")]]), S.mode.plate_e !== "none" && slider("plate_w", t("width"), .5, 10, .1, 2, "", "same_icons"), slider("plate_r", t("curve"), 0, 28, 1, 17, "", "reset"), slider("plate_s", t("plate_s"), 20, 100, 1, 64, "%", "reset")] : []))] }],
  windows: ["device-desktop", "t_windows", {
    ground: ["ground", () => [colours("paper", t("paper"), [["", t("sys")], ["auto", t("same")]]), slider("air", t("air"), 0, 100, 1, 100, "%", "opaque"), slider("glass", t("glass"), 0, 100, 1, 100, "%", "opaque"), haze("gl_folder", "air", "folder"), haze("gl_win", "air", "t_windows")]],
    title: ["title", () => [colours("title", t("title"), [["", t("sys")], ["auto", t("same")]]), slider("title_o", t("opacity"), 0, 100, 1, 100, "%", "reset")]],
    border: ["s_edge", () => pick2(colours("frame", t("frame"), [["", t("sys")], ["none", t("none")], ["auto", t("same")]]), !(S.mode.frame === "none" && ["", "none"].includes(S.mode.rest)) && slider("rim", t("width"), 1, 8, 1, 1, " px"), S.mode.frame !== "none" && slider("frame_o", t("opacity"), 0, 100, 1, 100, "%", "reset"),
      colours("rest", t("rest"), [["", t(S.mode.frame && S.mode.frame !== "none" ? "soft" : "sys")], ["none", t("none")]]), S.mode.rest !== "none" && slider("rest_o", t("opacity"), 0, 100, 1, 35, "%", "reset"))],
    curve: ["curve", () => [slider("curve", t("curve"), 0, 28, 1, 16, " px"), choices("touch", t("touch"), [["", t("sys"), SMALL[""]], ["on", t("touch_on"), SMALL.touch]])]],
    buttons: ["buttons", () => pick2(choices("buttons", t("buttons"), [["", t("sys"), three("")], ...STYLES.map(one => [one, t("b_" + one), three(one)])]),
      ...(S.mode.buttons ? [["b_close", "shut"], ["b_min", "minimize"], ["b_max", "maximize"], ["b_sign", "b_sign"]].map(([field, text]) => colours(field, t(text), [["", t("reset")], ["auto", t("same")]])) : []), S.mode.buttons && slider("b_size", t("b_size"), 10, 48, 1, 24, " px", "reset"), S.mode.buttons && slider("b_o", t("opacity"), 0, 100, 1, 100, "%", "reset"), choices("b_side", t("b_side"), menuSide.map(([v, text]) => [v, t(text), v ? SMALL[v] : SMALL[""]])))] }],
  begin: ["layout-grid", "start", {
    place: ["s_place", () => pick2(choices("start", t("s_place"), sides("s_")), S.mode.start !== "end" && slider("menu_w", t("bs_width"), 300, 1600, 1, 640, " px"), S.mode.start !== "end" && slider("menu_h", t("bs_height"), 260, 1200, 1, 560, " px"), S.can.includes("cols") && slider("cols", t("bs_cols"), 2, 12, 1, 5, "", "reset"), S.can.includes("rows") && slider("rows", t("bs_rows"), 2, 10, 1, 4, "", "reset"), slider("launch", t("bs_icons"), 8, 128, 1, 48, " px"),
      startOn() && card("", size(t("st_space"), 0, 24, S.begin.space, space => setStart({ space }))), ownStart())],
    pages: ["st_pages", startPages, startOn], column: ["st_column", startColumn, startOn], rail: ["bs_rail", startButtons, startOn], look: ["st_looks", startLook] }, "tab_start"],
  menus: ["menu-2", "t_context", {
    context: ["ground", () => pick2(slider("ctx_o", t("opacity"), 0, 100, 1, 100, "%", "opaque"), haze("gl_menu", "ctx_o", "context"), ownContexts())],
    border: ["s_edge", () => [make("small", { className: "aside", textContent: t("bs_shared2") }), ...hem()]],
    curve: ["curve", () => [make("small", { className: "aside", textContent: t("bs_shared2") }), slider("curve", t("curve"), 0, 28, 1, 16, " px")]] }, "t_menus"],
  bar: ["desktop-bar", "t_bar", {
    place: ["s_place", () => [slider("thick", t("thick"), 16, 128, 1, 44, " px"), slider("apps", t("apps"), 8, 120, 1, 32, " px"), slider("gap", t("gap"), 0, 60, 1, 10, " px"),
      choices("edge", t("edge"), [["", t("sys"), SMALL[""]], ...["bottom", "top", "left", "right"].map(e => [e, t("e_" + e), SMALL[e]])]), choices("float", t("float"), [["", t("sys"), SMALL[""]], ["yes", t("f_yes"), SMALL.f_yes], ["no", t("f_no"), SMALL.f_no]]), choices("align", t("align"), sides("a_")),
      choices("hide", t("hide"), [["", t("sys"), SMALL[""]], ["no", t("h_no"), SMALL.bottom], ["on", t("h_on"), SMALL.h_on], ["windows", t("h_windows"), SMALL.h_windows]]), choices("peek", t("peek"), [["", t("p_icon"), SMALL.p_icon], ["line", t("p_line"), SMALL.p_line], ["dot", t("p_dot"), SMALL.p_dot], ["none", t("none"), SMALL.p_none]]), sky()].filter(Boolean)],
    tasks: ["bs_apps", () => ownTasks() || [], () => { if (!S.can.includes("own_tasks")) return false; if (!S.row) ownTasks(); return !!S.row?.some; }],
    ground: ["ground", () => [slider("bar", t("bar"), 0, 100, 1, 85, "%"), haze("gl_bar", "bar", "t_bar"), colours("skin", t("skin"), [["", t("sys")], ["auto", t("same")]]), slider("menus", t("pop_o"), 0, 100, 1, 85, "%")]],
    corner: ["corner", corner],
    border: ["s_edge", () => pick2(colours("strip", t("strip"), [["", t("sys")], ["none", t("none")], ["auto", t("same")]]), S.mode.strip !== "none" && slider("strip_o", t("opacity"), 0, 100, 1, 100, "%", "reset"))] }],
  text: ["typography", "t_text", {
    font: ["font", () => [fonts(), slider("font_s", t("font_s"), 5, 32, .1, 10, " pt"), toggles("font_b", t("font_b")), toggles("font_i", t("font_i"))]],
    ink: ["color", () => [colours("tx", t("color"), [["", t("sys")], ["auto", t("same")]]), slider("tx_o", t("opacity"), 0, 100, 1, 100, "%", "opaque")]],
    shadow: ["t_shadow", () => pick2(colours("ts", t("t_shadow"), [["", t("none")], ["auto", t("same")]]), ...(S.mode.ts ? [slider("ts_p", t("power"), 0, 100, 1, 70, "%", "reset"), slider("ts_d", t("t_dist"), 0, 8, .1, 1.5, " px", "reset"), slider("ts_s", t("t_soft"), 0, 8, .1, 2, " px", "reset")] : []))],
    glow: ["glow", () => pick2(colours("tg", t("glow"), [["", t("none")], ["auto", t("same")]]), ...(S.mode.tg ? [slider("tg_p", t("power"), 0, 100, 1, 70, "%", "reset"), slider("tg_r", t("s_size"), 1, 14, .1, 5, " px", "reset")] : []))],
    edge: ["border", () => pick2(colours("te", t("border"), [["", t("none")], ["auto", t("same")]]), ...(S.mode.te ? [slider("te_w", t("width"), .2, 5, .05, 1, " px", "reset"), slider("te_o", t("opacity"), 0, 100, 1, 100, "%", "reset")] : []))] }],
  effects: ["sparkles", "t_effects", null] };
/* The fonts of this computer, each one written in itself. */
function fonts() {
  const names = [...new Set([S.mode.font, ...S.fonts])].filter(Boolean);
  const select = drop(t("font"), [["", t("sys")], ...names.map(name => [name, name])], S.mode.font || "", font => change({ font }), name => name ? `font-family:"${name}"` : "");
  return limited("font", card(t("font"), select));
}
function toggles(field, title) {
  return limited(field, card("", make("div", { className: "head" }, make("h2", { textContent: title }), make("span", { className: "swatches ends" }, ...[["", "sys"], ["on", "yes"], ["off", "no"]].map(([value, text]) => { const b = make("button", { className: "word", textContent: t(text), onclick: () => change({ [field]: value }) }); b.ariaPressed = S.mode[field] === value; return b; })))));
}
/* what is written, as overlays.shader() paints it */
function writing(m) {
  const main = mainColour(m), own = v => v === "auto" ? main : v, part = (c, o) => `color-mix(in srgb, ${own(c)} ${o}%, transparent)`, list = [];
  if (m.tg) for (let i = 0; i < 2; i++) list.push(`0 0 ${m.tg_r ?? 5}px ${part(m.tg, m.tg_p ?? 70)}`);
  if (m.ts) list.push(`${m.ts_d ?? 1.5}px ${m.ts_d ?? 1.5}px ${m.ts_s ?? 2}px ${part(m.ts, m.ts_p ?? 70)}`);
  return { shadow: list.join(", ") || "none", stroke: m.te ? `${(m.te_w ?? 1) * 2}px ${part(m.te, m.te_o ?? 100)}` : "0 transparent" };
}
/* Some parts are there only while ours is in use. */
const partsOf = tab => TABS[tab][2] && Object.fromEntries(Object.entries(TABS[tab][2]).filter(([, one]) => !one[2] || one[2]()));
const partOf = tab => { const parts = partsOf(tab); return parts && (parts[S.part[tab]] ? S.part[tab] : Object.keys(parts)[0]); };
/* The tabs are joined to the sheet below them: the line goes around the chosen one and everything that belongs to it. */
function tabs() {
  const all = Object.entries(TABS), box = $("tabs");
  if (box.children.length !== all.length || box.lang !== S.language) {
    box.lang = S.language;
    box.replaceChildren(...all.map(([key, [icon, text, , more]]) => { const b = make("button", { id: "tab-" + key, onclick: () => open(key) }, glyph(icon), make("span", { textContent: t(more || text) })); b.setAttribute("role", "tab"); b.setAttribute("aria-controls", "panel"); return b; }));
    box.onkeydown = e => { const way = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!way) return; e.preventDefault(); const at = all.findIndex(([key]) => key === S.tab), to = all[(at + (document.documentElement.dir === "rtl" ? -way : way) + all.length) % all.length][0]; open(to); $("tab-" + to).focus(); };
  }
  all.forEach(([key], i) => { const b = box.children[i], on = S.tab === key; b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; });
  const at = all.findIndex(([key]) => key === S.tab);
  $("panel").className = at === 0 ? "first" : at === all.length - 1 ? "last" : ""; $("panel").setAttribute("aria-labelledby", "tab-" + S.tab);
  $("which").replaceChildren(glyph(TABS[S.tab][0]), make("span", { textContent: t(TABS[S.tab][1]) }));
}
function controls() {
  if (dropped && !dropped.from.closest("dialog")) { dropped.later = true; return; }   // it waits for the list to be closed
  tabs();
  const at = $("controls").scrollTop, parts = partsOf(S.tab), part = partOf(S.tab);
  $("parts").hidden = !parts;
  $("parts").className = "swatches" + (parts && Object.values(parts).reduce((n, [text]) => n + t(text).length, 0) > 34 ? " rows" : "");
  if (parts) $("parts").replaceChildren(...Object.entries(parts).map(([key, [text]]) => { const b = make("button", { className: "word", textContent: t(text), onclick: () => open(S.tab, key) }); b.ariaPressed = part === key; return b; }));
  $("controls").replaceChildren(...(parts ? parts[part][1]() : effectsTab()));
  $("controls").scrollTop = at;
}
function open(tab, part) {
  if (S.tab === tab && (!part || partOf(tab) === part)) return reveal();
  closePicker(); dropped?.close();
  const order = Object.keys(TABS), way = Math.sign(order.indexOf(tab) - order.indexOf(S.tab));
  S.tab = tab; if (part) S.part[tab] = part;
  controls();
  $("controls").scrollTop = 0;
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) (way ? [$("which"), $("parts"), $("controls")] : [$("controls")]).forEach(e => e.animate([{ opacity: 0, transform: way ? `translateX(${way * 18}px)` : "translateY(6px)" }, { opacity: 1, transform: "none" }], { duration: 190, easing: "cubic-bezier(.2,.8,.3,1)" }));
  desk.hint?.remove();
  reveal();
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
  const task = make("div", { className: "task" }, apps, make("div", { className: "tray" }, glyph("wifi"), glyph("volume"), make("b"), make("i", { className: "peek" })));
  const line = make("i", { className: "line-of-bar" });
  const begin = make("div", { className: "begin", hidden: true }, make("div", { className: "rail" }, ...["bookmark", "layout-grid", "folder", "palette", "terminal-2", "activity"].map(name => glyph(name)), make("button", { title: t("settings"), ariaLabel: t("settings"), onclick: () => run("settings") }, glyph("settings")), make("button", { title: t("turn_off"), ariaLabel: t("turn_off"), onclick: () => night() }, glyph("power"))),
    make("p", {}, glyph("search"), make("span")), make("div", { className: "aisle" }, ...["layout-grid", "settings", "palette", "folder", "volume", "edit"].map(name => make("i", {}, glyph(name), make("b")))), make("div", { className: "all" }));
  const quick = make("div", { className: "quick" }, ...["cut", "copy", "clipboard", "edit", "trash"].map(name => glyph(name))), menu = make("div", { className: "menu", hidden: true }, quick, ...["folder-open", "external-link", "refresh", "info-circle"].map((name, i) => make("p", { className: i ? "" : "on" }, glyph(name), make("span"))));
  const signs = make("div", { className: "buttons" }, ...["minimize", "maximize", "close"].map(kind => { const b = make("button", { title: t({ close: "shut" }[kind] || kind), onclick: e => { e.stopPropagation(); if (kind === "maximize") S.large = !S.large; else { S.app = ""; S.away = false; } desk(); } }); b.ariaLabel = b.title; b.dataset.kind = kind; return b; }));
  const other = make("div", { className: "other" }, make("div", { className: "bar" }, make("img", { alt: "" }), make("span"), signs), make("div", { className: "sheet" }));
  d.replaceChildren(make("div", { className: "loose" }, ...["folder", "piece-texto", "trash"].map(name => make("img", { alt: "", onclick: e => { e.stopPropagation(); shut(); run(name); } }))), other, win, line, task, begin, menu);
  /* a program of the bar, of the desktop or of the start menu opens: folders in the first window, everything else in the other one */
  function run(name) {
    S.start = false;
    if (name === "folder" || name === "trash") { S.home = name; S.away = false; desk(); if (S.win === "min" || S.win === "shut") turn("open"); return; }
    S.app = name; S.away = true; desk();
  }
  function night() { S.start = false; place(); const dark = make("div", { className: "night" }, glyph("power")); d.append(dark); setTimeout(() => dark.remove(), 1500); }
  build.run = run;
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
  d.onclick = () => { if (S.start || !menu.hidden) return shut(); open("colors"); };
  grid.addEventListener("click", e => { e.stopPropagation(); shut(); if (e.target === grid) return open("windows"); mark(e.target); open("icons"); });
  // the window that is touched is the one in evidence
  const front = away => { if (!!S.away !== away) { S.away = away; desk(); } };
  win.addEventListener("pointerdown", () => front(false)); other.addEventListener("pointerdown", () => front(true));
  tap(other, "windows"); tap(bar, "windows"); bar.children[1].addEventListener("click", e => { e.stopPropagation(); shut(); open("text"); }); tap(task, "bar"); tap(menu, "menus"); begin.addEventListener("click", e => { e.stopPropagation(); if (e.target.closest(".all img")) { shut(); run(e.target.dataset.name); } else open("begin"); });
  tap(start, "begin", () => { S.start = !S.starting; place(); });
  start.addEventListener("pointerdown", () => { S.starting = S.start; });
  [...apps.querySelectorAll(":scope > img")].forEach((e, i) => e.addEventListener("click", event => { event.stopPropagation(); shut(); const name = BAR[i], up = S.win === "open" || S.win === "max"; if (name === "folder") { if (up && S.away) { S.away = false; desk(); } else turn(up ? "min" : "open"); } else if (S.app === name && S.away) { S.app = ""; S.away = false; desk(); } else run(name); }));
  winButtons.onclick = e => { const kind = e.target.closest("button")?.dataset.kind; if (!kind) return; e.stopPropagation(); if (S.tab !== "effects") open("windows", "buttons"); turn(kind === "maximize" ? (S.win === "max" ? "open" : "max") : kind === "minimize" ? "min" : "shut"); };
  bar.ondblclick = () => turn(S.win === "max" ? "open" : "max");
  drag(win, bar, d);
  menu.oncontextmenu = e => e.preventDefault();
}
const mark = e => { $("desk").querySelectorAll(".grid .on").forEach(one => one.classList.remove("on")); e.classList.add("on"); };
/* What is being changed is in sight: the menus open by themselves while they are the ones in hand. */
function reveal() {
  const d = $("desk"), menu = d.querySelector(".menu");
  if (!menu) return;
  const was = menu.hidden;
  S.start = S.tab === "begin"; menu.hidden = S.tab !== "menus"; place();
  if (menu.hidden || !was) return;
  const edge = S.can.includes("edge") && S.mode.edge, left = S.mode.start === "end" || edge === "right";
  menu.style.left = (left ? 14 : d.clientWidth - menu.offsetWidth - 14) + "px"; menu.style.top = (edge === "top" ? d.clientHeight - menu.offsetHeight - 14 : 14) + "px";
}
function shut() { S.start = false; $("desk").querySelector(".menu").hidden = true; place(); }
function showMenu(e) {
  const d = $("desk"), menu = d.querySelector(".menu"), r = d.getBoundingClientRect(), one = e.target.closest(".grid img");
  if (one) mark(one);
  S.start = false; place();
  menu.hidden = false;
  menu.style.left = Math.max(6, Math.min(r.width - menu.offsetWidth - 6, e.clientX - r.left + 4)) + "px";
  menu.style.top = Math.max(6, Math.min(r.height - menu.offsetHeight - 6, e.clientY - r.top + 4)) + "px";
  navigator.vibrate?.(12);
  open("menus", "context");
}
function paint(e) {
  const m = S.mode;
  if ("logo" in e) e.src = m.programs ? img(Dress.framed(m, S.logos[e.logo])) : S.logos[e.logo];
  else { const [, svg, main] = S.drawings[e.drawing]; e.src = img(Dress.icon(svg, main, m)); }
  e.stale = false;
}
/* Where things are: it does not touch the drawings. */
function place() {
  const m = S.mode, d = $("desk"), edge = S.can.includes("edge") && m.edge || "bottom", home = S.can.includes("align") && m.align || "center", centre = home === "center", side = edge === "left" || edge === "right";
  d.className = [`e-${edge}`, side ? "upright" : "", centre ? "centre" : home === "end" ? "at-end" : "", lightNow(m) ? "light" : "", S.app ? "" : "alone", S.large ? "large" : "", m.b_side === "left" && S.can.includes("b_side") ? "b-left" : "", `w-${S.win}`, m.start === "center" ? "begin-centre" : m.start === "start" ? "begin-corner" : m.start === "end" ? "begin-end" : "", S.start ? "starting" : "", S.away ? "away" : "", m.peek ? "peek-" + m.peek : "", m.float === "yes" && S.can.includes("float") ? "floats" : "", S.can.includes("hide") && (m.hide === "on" || m.hide === "windows" && (S.win === "max" || S.large && S.app)) ? "hides" : ""].join(" ");
  d.querySelector(".begin").hidden = !S.start;
  const own = startOn() ? S.begin : null, rail = own?.rail || "left", kinds = own?.side && S.tab === "begin" && partOf("begin") === "column" ? own.narrow ? "slim" : "full" : "";
  d.querySelector(".begin").className = `begin r-${rail}${own?.named && rail !== "bottom" ? " named" : ""}${kinds ? ` k-${kinds} k-${own.column}` : ""}`;
  d.querySelector(".win").style.translate = S.win === "open" ? S.shift.map(v => v + "px").join(" ") : "";
  const task = d.querySelector(".task"), start = d.querySelector(".start"), apps = d.querySelector(".apps");
  if (m.start === "end") task.append(start); else if (m.start === "start" && home !== "start" || m.start === "center" && home === "end") task.prepend(start); else apps.prepend(start);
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
  const p = panes(m), c = mainColour(m), accent = m.accent === "auto" ? c : m.accent || "#3daee9", written = m.tx === "auto" ? c : m.tx, ink = one => `color-mix(in srgb, ${written || (bright(one) ? "#14181d" : "#f3f6f9")} ${m.tx_o ?? 100}%, transparent)`, words = writing(m),
    skin = m.skin === "auto" ? panes({ ...m, paper: "auto" }).paper : m.skin || (lightNow(m) ? "#fafbfc" : "#0a0a0a"), line = v => v === "none" ? "transparent" : v === "auto" ? c : v || `color-mix(in srgb, ${ink(skin)} 20%, transparent)`;
  for (const [k, v] of [["--curve", m.curve ?? 12], ["--menus", (m.menus ?? 90) + "%"], ["--barry", (m.bar ?? 85) + "%"], ["--ctx", (m.ctx_o ?? m.menus ?? 90) + "%"], ...["folder", "win", "start", "menu", "bar"].map(one => ["--gl-" + one, m["gl_" + one] ? `blur(${(m["gl_" + one] * .2 + .6).toFixed(1)}px)` : "none"]), ["--thick", (m.thick ?? 44) + "px"], ["--size", (m.size ?? 64) + "px"], ["--glass", (m.glass ?? 100) + "%"], ["--words", words.shadow], ["--stroke", words.stroke], ["--font", m.font ? `"${m.font}"` : "inherit"], ["--fs", (m.font_s ?? 10) / 10], ["--fw", m.font_b === "on" ? 700 : 400], ["--fi", m.font_i === "on" ? "italic" : "normal"], ["--air", (m.air ?? 100) + "%"], ["--title-o", (m.title_o ?? m.air ?? 100) + "%"], ["--accent", accent], ["--mine", c], ["--detail", m.lines || c], ["--apps", m.apps ? `min(${m.apps}px, calc(var(--gap) - 6px))` : "calc(var(--gap) * .66)"], ["--lines", m.lines_c === "auto" ? c : m.lines_c || "currentColor"], ["--lines-w", (m.lines_w ?? 1.8) + "px"], ["--apps-s", m.apps || 0], ["--between", m.gap != null || m.apps ? `${m.gap ?? Math.max(4, Math.round((m.apps || 28) * .3))}px` : "calc(var(--gap) * .16)"],
    ["--paper", p.paper], ["--title", p.title], ["--frame", S.away ? p.rest : p.frame], ["--rest", S.away ? p.frame : p.rest], ["--rim", (m.rim ?? 1.5) + "px"], ["--ink", ink(p.paper)], ["--title-ink", ink(p.title)], ["--menu", skin], ["--menu-ink", ink(skin)], ["--tray", m.apps ? "var(--apps)" : "17px"], ["--clock", m.apps ? "calc(var(--apps) * .56)" : "13px"], ["--launch", m.launch ? Math.round(m.launch * .8) + "px" : "84%"], ["--hem", m.hem_o == null ? line(m.hem) : `color-mix(in srgb, ${line(m.hem)} ${m.hem_o}%, transparent)`], ["--hem-w", (m.hem_w ?? 1) + "px"], ["--strip", m.strip ? `color-mix(in srgb, ${line(m.strip)} ${m.strip_o ?? 100}%, transparent)` : "transparent"], ["--b", (m.b_size || 24) * 1.08 + "px"], ["--cell", m.launch ? Math.round(m.launch * .8) + 8 + "px" : "0px"], ["--mw", (m.menu_w || m.cols) ? Math.round((m.menu_w || Math.min(1200, Math.max(360, 230 + m.cols * Math.max(100, (m.launch || 48) + 52)))) * .6) + "px" : "360px"], ["--mh", (m.menu_h || m.rows) ? Math.round((m.menu_h || Math.min(1000, Math.max(320, 150 + m.rows * Math.max(100, (m.launch || 48) + 52)))) * .6) + "px" : "320px"]]) d.style.setProperty(k, v);
  const byName = name => { const one = S.drawings.find(([id]) => id === name || id.startsWith(name + "-")) || S.drawings[0]; return img(Dress.icon(one[1], one[2], m)); };
  const icons = d.querySelectorAll(".grid img");
  icons.forEach(e => { e.stale = true; });
  (seen.size ? seen : [...icons].slice(0, 40)).forEach(paint);
  clearTimeout(desk.rest);
  desk.rest = setTimeout(() => icons.forEach(e => e.stale && paint(e)), 260);
  d.querySelectorAll(".loose img").forEach((e, i) => e.src = byName(["folder-main", "piece-texto", "trash-False"][i]));
  d.querySelector(".win .bar img").src = byName(S.home === "trash" ? "trash-False" : "folder-main"); d.querySelector(".win .bar span").textContent = t(S.home === "trash" ? "trash" : "documents");
  if (S.app) {
    const picture = byName(S.app === "settings" ? "piece-engrenagem" : S.app), sheet = d.querySelector(".sheet"), name = S.app === "settings" || S.app === "piece-engrenagem" ? t("settings") : S.app === "piece-terminal" ? "Terminal" : "TuxStyle";
    d.querySelector(".other .bar img").src = picture; d.querySelector(".other .bar span").textContent = name;
    sheet.replaceChildren(make("img", { alt: "", src: picture }), make("p", { textContent: t("tagline"), onclick: e => { e.stopPropagation(); open("text"); } }), make("i"), make("i"));
  }
  d.querySelector(".start img").src = byName("piece-logo");
  d.querySelectorAll(".apps > img").forEach((e, i) => e.src = byName(BAR[i] === "folder" ? "folder-main" : BAR[i]));
  d.querySelectorAll(".buttons button").forEach(b => { b.innerHTML = winButton(b.dataset.kind, m.buttons, m); });
  d.querySelectorAll(".menu p span:last-child").forEach((e, i) => e.textContent = t(["open", "open_with", "rename", "properties"][i]));
  d.querySelector(".begin p span:last-child").textContent = t("search");
  const begin = d.querySelector(".begin .all"), list = S.drawings.filter(([id]) => id.startsWith("piece-")).slice(4, 24);
  begin.style.gridTemplateColumns = m.cols ? `repeat(${m.cols}, minmax(0, 1fr))` : ""; begin.style.gridAutoRows = m.rows ? `calc((100% - ${(m.rows - 1) * 8}px) / ${m.rows})` : ""; begin.classList.toggle("counted", !!(m.cols || m.rows));
  if (!begin.firstChild) begin.append(...list.map(([id]) => { const e = make("img", { alt: "" }); e.dataset.name = id; return e; }));
  [...begin.children].forEach((e, i) => e.src = img(Dress.icon(list[i][1], list[i][2], m)));
  d.querySelector(".tray b").textContent = new Date().toLocaleTimeString(document.documentElement.lang, { hour: "2-digit", minute: "2-digit" });
  $("logo").src = byName("piece-logo");
  const hot = accent === "#111827" ? "#94a3b8" : accent;
  document.documentElement.style.setProperty("--hot", hot); document.documentElement.style.setProperty("--on", bright(hot) ? "#000" : "#fff");
}

// ---- the modes ---------------------------------------------------------------------
const list = () => { foot(); if (S.tab === "colors" && partOf("colors") === "mode") controls(); };
const savedNow = () => S.modes.find(one => one.name === S.mode.name);
/* The ones the person made, and a place for one more. */
function myModes() {
  const row = make("div", { className: "choices big mine" }), one = card("", make("div", { className: "head" }, make("h2", { textContent: t("my_modes") }), make("button", { className: "word ends", onclick: () => leaving(() => ask({ do: "import" })) }, glyph("file-import"), make("span", { textContent: t("import") }))), row);
  for (const mode of S.modes) {
    const b = make("button", { className: mode.base === "light" ? "pale" : "", onclick: () => S.mode.name !== mode.name && leaving(() => use(mode)) }, make("img", { alt: "", src: img(Dress.icon(S.drawings[0][1], true, mode)) }), make("span", { textContent: mode.name }));
    b.ariaPressed = S.mode.name === mode.name;
    row.append(b);
  }
  row.append(make("button", { className: "fresh", onclick: () => naming() }, glyph("plus"), make("span", { textContent: t("new") })));
  return one;
}
/* The one in use: its name, and what can be done with it. */
function thisMode() {
  const kept = savedNow(), name = make("input", { type: "text", id: "mode-name", value: S.mode.name, maxLength: 40, placeholder: t("name"), ariaLabel: t("name") }), save = make("button", { className: "main", id: "save-now", onclick: () => name.value.trim() ? saveAs(name.value, kept?.name) : name.focus() }, glyph("device-floppy"), make("span", { textContent: t("save") }));
  name.oninput = foot; name.onkeydown = e => { if (e.key === "Enter") save.click(); };
  const act = (icon, text, onclick) => make("button", { className: "word", onclick }, glyph(icon), make("span", { textContent: t(text) }));
  return card(t("cur_mode"), make("div", { className: "keep" }, name, save), make("div", { className: "line acts" }, act("arrow-back-up", "reset", () => use(kept || { ...S.ready[S.mode.base], name: "" })), act("external-link", "export", () => ask({ do: "export", mode: { ...S.mode, name: name.value.trim() || named(S.mode) } })),
    kept && act("trash", "delete", () => { ask({ do: "delete", name: kept.name }); S.modes = S.modes.filter(one => one !== kept); S.mode.name = ""; S.came = canon(S.mode); list(); })));
}
function saveAs(text, old) {
  finish(true);
  S.mode.name = text.trim();
  ask({ do: "save", mode: S.mode, old });
  S.modes = [...S.modes.filter(one => one.name !== S.mode.name && one.name !== old), { ...S.mode }];
  S.came = canon(S.mode); list();
}
/* A mode in a form that can be compared. */
const canon = mode => { const sorted = v => v && typeof v === "object" && !Array.isArray(v) ? Object.fromEntries(Object.keys(v).sort().map(k => [k, sorted(v[k])])) : Array.isArray(v) ? v.map(sorted) : v; return JSON.stringify(sorted({ ...mode, cast: cards(mode) })); };
/* Whether something was changed and not saved: against the saved one, or, for one without a name, against how it came. */
const unsaved = () => { const kept = savedNow(); return canon(S.mode) !== (kept ? canon(kept) : S.came); };
/* Before leaving a mode with changes: save, leave them, or stay. */
function leaving(go) {
  closePicker(); finish(true);
  if (!unsaved()) return go();
  const d = $("naming"), kept = S.modes.find(one => one.name === S.mode.name), done = act => () => { d.close(); act?.(); };
  const save = () => { d.close(); if (!kept) return naming(go); ask({ do: "save", mode: S.mode }); S.modes = S.modes.map(one => one === kept ? { ...S.mode } : one); go(); };
  d.replaceChildren(make("div", { className: "asking" }, make("img", { alt: "", src: img(Dress.icon(S.drawings[0][1], true, S.mode)) }), make("div", {}, make("h2", { textContent: t("unsaved") }), make("small", { textContent: named(S.mode) }))),
    make("div", { className: "line answers" }, make("button", { textContent: t("cancel"), onclick: done() }), make("button", { textContent: t("discard"), onclick: done(() => { clearTimeout(change.later); ask({ do: "keep", mode: kept || JSON.parse(S.came) }); go(); }) }), make("button", { className: "main", textContent: t("save"), onclick: save })));
  d.showModal(); d.querySelector(".main").focus();
}
/* Another mode of the person. */
function use(mode) {
  closePicker(); S.edit = null; step(); step.at = 0;
  S.mode = { ...mode }; S.came = canon(S.mode);
  S.fx = ""; settle(); controls(); list();
}
/* A new mode begins as what is on the screen, with a name of its own. */
function naming(then) {
  const name = make("input", { type: "text", maxLength: 40, placeholder: t("name"), ariaLabel: t("name") }), d = $("naming");
  const save = () => { if (!name.value.trim()) return name.focus(); d.close(); saveAs(name.value); then?.(); };
  name.onkeydown = e => { if (e.key === "Enter") save(); };
  d.replaceChildren(make("div", { className: "asking" }, make("img", { alt: "", src: img(Dress.icon(S.drawings[0][1], true, S.mode)) }), make("h2", { textContent: t("new") })), name, make("div", { className: "line answers" }, make("button", { textContent: t("cancel"), onclick: () => d.close() }), make("button", { className: "main", textContent: t("save"), onclick: save })));
  if (!d.open) d.showModal(); name.focus();
}

/* Asked once, after some weeks of use. */
function invite() {
  const d = $("naming");
  d.replaceChildren(make("div", { className: "asking" }, make("img", { alt: "", src: $("logo").src }), make("div", {}, make("h2", { textContent: t("sup_ask") }), make("p", { textContent: t("sup_d") }))),
    make("div", { className: "line answers" }, make("button", { textContent: t("sup_no"), onclick: () => d.close() }), make("button", { className: "main", textContent: t("sup_yes"), onclick: () => { ask({ do: "link", to: "support" }); d.close(); } })));
  if (!d.open) d.showModal();
}

// ---- around it -----------------------------------------------------------------
function foot() {
  $("said").textContent = S.said ? t(S.said, { name: named(S.mode) }) : "";
  $("back").disabled = !S.changed || S.said === "applying";
  $("apply").disabled = S.said === "applying";
  if (S.mode && S.drawings.length) {
    const changed = unsaved(), name = $("mode-name"), save = $("save-now");
    $("now").replaceChildren(...pick2(make("span", { textContent: named(S.mode) }), changed && make("i"))); $("now").title = t(changed ? "not_saved" : "cur_mode"); $("now").setAttribute("aria-label", named(S.mode) + (changed ? ": " + t("not_saved") : ""));
    if (save) save.disabled = !changed && !!name.value.trim() && name.value.trim() === S.mode.name && !!savedNow();
  }
  $("undo").disabled = !past.length; $("redo").disabled = !next.length;
}
function words() {
  document.documentElement.lang = S.language.replace("_", "-");
  document.documentElement.dir = ["ar", "he", "fa", "ur"].includes(S.language) ? "rtl" : "ltr";
  document.querySelectorAll("[data-t]").forEach(e => e.textContent = t(e.dataset.t));
  document.querySelectorAll("[data-title]").forEach(e => { e.title = t(e.dataset.title); e.setAttribute("aria-label", e.title); });
}
function settings() {
  const u = S.update, select = drop(t("language"), [["", t("as_system")], ...Object.entries(S.languages)], S.chosen, language => { S.chosen = language; ask({ do: "language", language }); });
  const tile = (icon, title, ...inside) => make("section", { className: "tile" }, make("h3", {}, glyph(icon), make("span", { textContent: t(title) })), ...inside);
  const toggle = (on, text, more, act) => { const check = make("input", { type: "checkbox", checked: on, onchange: () => act(check.checked) }); check.setAttribute("role", "switch"); return make("label", { className: "switch" }, make("span", {}, make("b", { textContent: t(text) }), more && make("small", { textContent: t(more) })), check); };
  const link = (to, icon) => make("button", { className: "word", onclick: () => ask({ do: "link", to }) }, glyph(icon), make("span", { textContent: t(to) }));
  const key = (text, ...keys) => make("p", { className: "key" }, make("span", { textContent: t(text) }), make("span", {}, ...keys.map(k => make("kbd", { textContent: k }))));
  const fact = (text, value) => make("p", { className: "key" }, make("span", { textContent: t(text) }), make("b", { textContent: value }));
  $("settings").replaceChildren(make("div", { className: "top" }, glyph("settings"), make("h2", { textContent: t("settings") }), make("button", { className: "round small", title: t("close"), ariaLabel: t("close"), onclick: () => $("settings").close() }, glyph("x"))),
    make("div", { className: "tiles" },
      make("section", { className: "tile love" }, glyph("heart"), make("div", {}, make("h3", { textContent: t("sup") }), make("small", { textContent: t("sup_d") })), make("button", { textContent: t("sup_yes"), onclick: () => ask({ do: "link", to: "support" }) })),
      tile("language", "language", select),
      tile("activity", "behavior", toggle(S.live, "live", "live_d", on => { S.live = on; ask({ do: "live", on }); if (on) apply(); }),
        S.tray === undefined ? "" : toggle(S.tray, "tray", "tray_note", on => { S.tray = on; ask({ do: "tray", on }); }),
        S.gnome ? make("button", { className: "word", textContent: "GNOME: AppIndicator", onclick: () => ask({ do: "link", to: "appindicator" }) }) : ""),
      tile("refresh", "upd_title", make("div", { className: "version" }, make("strong", { textContent: S.version }), make("small", { className: u.state === "ready" ? "good" : "", textContent: u.state ? t("upd_" + u.state, { v: u.version }) : "" }), u.state === "ready" ? make("button", { className: "main", textContent: t("upd_install"), onclick: () => ask({ do: "install" }) }) : make("button", { className: "word", textContent: t("upd_look"), onclick: () => ask({ do: "look" }) })),
        toggle(S.updates, "updates", "", on => { S.updates = on; ask({ do: "updates", on }); })),
      tile("keyboard", "keys", key("undo", "Ctrl", "Z"), key("redo", "Ctrl", "Shift", "Z"), key("save_mode", "Ctrl", "S")),
      make("section", { className: "tile about" }, make("img", { alt: "", src: $("logo").src }), make("div", {}, make("h3", { textContent: "TuxStyle" }), make("small", { textContent: t("tagline") })), make("div", {}, fact("env", S.desktop), fact("license", "GPL-3.0")), make("div", { className: "line" }, link("website", "world"), link("code", "code"), link("whats_new", "history"), link("report", "bug")))));
}
function news() {
  $("news").replaceChildren(...(S.update.state === "ready" ? [make("button", { textContent: t("upd_ready", { v: S.update.version }), onclick: () => ask({ do: "install" }) })] : []));
  if ($("settings").open) settings();
}
$("love").onclick = () => ask({ do: "link", to: "support" });
$("gear").onclick = () => { settings(); $("settings").showModal(); };
$("undo").onclick = () => travel(past, next); $("redo").onclick = () => travel(next, past);
addEventListener("keydown", e => { if (!(e.ctrlKey || e.metaKey) || /^(text|number)$/.test(e.target.type)) return; const k = e.key.toLowerCase(); if (k === "s") { e.preventDefault(); if (!$("naming").open) { const kept = savedNow(); if (kept) saveAs(kept.name, kept.name); else naming(); } } if (k === "z" || k === "y") { e.preventDefault(); if (k === "y" || e.shiftKey) travel(next, past); else travel(past, next); } });
$("apply").onclick = apply;
$("now").onclick = () => open("colors", "mode");
$("back").onclick = () => ask({ do: "back" });

window.tuxstyle = { receive(what) {
  if (what.hello) {
    Object.assign(S, what.hello);
    if (!S.can.includes("corner")) delete TABS.bar[2].corner;
    Motion.start(S.effects);
    S.mode.cast = cards(S.mode); S.came = canon(S.mode); $("gear").replaceChildren(glyph("settings")); $("love").replaceChildren(glyph("heart")); $("undo").replaceChildren(glyph("arrow-back-up")); $("redo").replaceChildren(glyph("arrow-forward-up"));
    words(); controls(); list(); look(); foot();
    if (what.hello.invite) invite();
  }
  if (what.logos) { S.logos = what.logos.map(one => one.startsWith("data:") ? one : "data:image/png;base64," + one); $("desk").replaceChildren(); seen = new Set(); look(); if (S.tab === "icons") controls(); }
  if (what.texts) { S.texts = what.texts; S.language = what.language; S.languages = what.languages; words(); controls(); list(); $("desk").replaceChildren(); seen = new Set(); look(); foot(); if ($("settings").open) settings(); }
  if (what.modes) { S.modes = what.modes; controls(); list(); }
  if (what.open) use(what.open);
  if (what.page) { const [tab, part] = what.page.split("/"); const at = tab === "menus" && part === "start" ? "begin" : tab; if (TABS[at]) open(at, TABS[at][2]?.[part] ? part : undefined); }
  if (what.closing) { ask({ do: "asking" }); leaving(() => ask({ do: "quit" })); }
  if ("changed" in what) S.changed = what.changed;
  if (what.state) { S.said = what.state; }
  if ("start" in what) { S.begin = what.start; S.beginning = false; if (S.tab === "begin") { controls(); reveal(); } }
  if ("contexts" in what) { S.popups = what.contexts; S.popping = false; if (S.tab === "menus" && partOf("menus") === "context") controls(); }
  if ("tasks" in what) { S.row = what.tasks; S.rowing = false; if (S.tab === "bar") controls(); }
  if ("corner" in what) {
    if (what.corner && S.corner) { const at = S.corner.map(one => one[0]); what.corner.sort((a, b) => (at.indexOf(a[0]) + 1 || 999) - (at.indexOf(b[0]) + 1 || 999)); }  // nothing jumps under the finger
    S.corner = what.corner; S.cornered = what.cornered; S.cornering = false; if (S.tab === "bar" && partOf("bar") === "corner") controls(); }
  if (what.forecast) { S.sky = what.forecast; if (what.forecast === "ready" && !S.mode.weather) change({ weather: "end" }); if (S.tab === "bar") controls(); }
  if (what.weather && what.weather !== S.weather) { S.weather = what.weather; if (S.tab === "bar") controls(); }
  if (what.update) { S.update = what.update; news(); }
  foot();
} };
ask({ do: "hello" });
