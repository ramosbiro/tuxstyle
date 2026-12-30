"use strict";
/* The page of the window. It draws the preview and asks the program for everything else. */
const $ = id => document.getElementById(id);
const S = { texts: {}, ready: {}, modes: [], mode: null, can: [], desktop: "", icons: {}, thumbs: {}, turn: 0, said: "", update: {} };
const t = (key, more = {}) => Object.entries(more).reduce((text, [k, v]) => text.replace(`{${k}}`, v), S.texts[key] || key);
const ask = window.tuxstyleDemo || (what => window.webkit.messageHandlers.tuxstyle.postMessage(JSON.stringify(what)));
const img = svg => "data:image/svg+xml," + encodeURIComponent(svg);
const make = (tag, set = {}, ...inside) => { const e = Object.assign(document.createElement(tag), set); e.append(...inside); return e; };
const SWATCHES = ["#3daee9", "#3b82f6", "#6366f1", "#a855f7", "#ec4899", "#ef4444", "#f97316", "#f59e0b", "#eab308", "#84cc16", "#22c55e", "#14b8a6", "#06b6d4", "#94a3b8", "#ffffff", "#111827"];

const LINES = {
  gear: "M10.325 4.317c.426 -1.756 2.924 -1.756 3.35 0a1.724 1.724 0 0 0 2.573 1.066c1.543 -.94 3.31 .826 2.37 2.37a1.724 1.724 0 0 0 1.065 2.572c1.756 .426 1.756 2.924 0 3.35a1.724 1.724 0 0 0 -1.066 2.573c.94 1.543 -.826 3.31 -2.37 2.37a1.724 1.724 0 0 0 -2.572 1.065c-.426 1.756 -2.924 1.756 -3.35 0a1.724 1.724 0 0 0 -2.573 -1.066c-1.543 .94 -3.31 -.826 -2.37 -2.37a1.724 1.724 0 0 0 -1.065 -2.572c-1.756 -.426 -1.756 -2.924 0 -3.35a1.724 1.724 0 0 0 1.066 -2.573c-.94 -1.543 .826 -3.31 2.37 -2.37c1 .608 2.296 .07 2.572 -1.065M9 12a3 3 0 1 0 6 0a3 3 0 0 0 -6 0",
  open: "M5 19l2.700-7.200a1 1 0 0 1 1-.8H21a1 1 0 0 1 1 1.200l-1.500 6a1 1 0 0 1-1 .8H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h4l3 3h5a2 2 0 0 1 2 2v2",
  copy: "M9 7h9a2.500 2.500 0 0 1 2.500 2.500v9A2.500 2.500 0 0 1 18 21H9.500A2.500 2.500 0 0 1 7 18.500v-9A2.500 2.500 0 0 1 9.500 7|M4 16.500V6a2.500 2.500 0 0 1 2.500-2.500H16",
  paste: "M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2|M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2",
  trash: "M4 7h16M5 7l1 12a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2l1-12M9 7V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v3|M10 11v6M14 11v6" };
const line = name => { const s = make("span"); s.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${LINES[name].split("|").map((d, i) => `<path ${i ? 'class="detail" ' : ""}d="${d}"/>`).join("")}</svg>`; return s.firstChild; };

// ---- colours -------------------------------------------------------------
const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const hex = v => "#" + v.map(x => Math.max(0, Math.min(255, Math.round(x))).toString(16).padStart(2, "0")).join("");
const bright = c => { const [r, g, b] = rgb(c); return (.299 * r + .587 * g + .114 * b) > 140; };
function hsv([r, g, b]) { const v = Math.max(r, g, b), d = v - Math.min(r, g, b); const h = !d ? 0 : v === r ? ((g - b) / d + 6) % 6 : v === g ? (b - r) / d + 2 : (r - g) / d + 4; return [h * 60, v ? d / v : 0, v / 255]; }
function fromHsv(h, s, v) { return [5, 3, 1].map(n => { const k = (n + h / 60) % 6; return 255 * (v - v * s * Math.max(0, Math.min(k, 4 - k, 1))); }); }

let picking = null;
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
  box.querySelector(".ready").append(...SWATCHES.map(c => make("button", { title: c, style: `background:${c}`, onclick: () => set(c) })));
  show(null, false);
  box.hidden = false;
  const r = button.getBoundingClientRect();
  box.style.left = Math.max(8, Math.min(innerWidth - 270, r.right + 10)) + "px";
  box.style.top = Math.max(8, Math.min(innerHeight - box.offsetHeight - 8, r.top - 30)) + "px";
  picking = button;
}
const closePicker = () => { $("picker").hidden = true; picking = null; };
addEventListener("pointerdown", e => { if (picking && !$("picker").contains(e.target) && !picking.contains(e.target)) closePicker(); });
addEventListener("keydown", e => { if (e.key === "Escape") closePicker(); });

// ---- the controls ----------------------------------------------------------
const mainColour = m => m.tint || (m.border && m.border !== "auto" ? m.border : "") || m.folder;
function change(values, again = false) {
  Object.assign(S.mode, values);
  S.said = "";
  look(); foot();
  if (again) controls();
  clearTimeout(change.later);
  change.later = setTimeout(() => ask({ do: "keep", mode: S.mode }), 700);
}
function segments(options, now, chosen) {
  return make("div", { className: "seg" }, ...options.map(([value, text]) => { const b = make("button", { textContent: text, onclick: () => chosen(value) }); b.setAttribute("aria-pressed", value === now); return b; }));
}
function dot(colour, tell) {
  const b = make("button", { className: "dot", title: colour, style: `background:${colour}` });
  b.onclick = () => picking === b ? closePicker() : pick(b, colour, c => { colour = c; b.style.background = c; b.title = c; tell(c); });
  return b;
}
function row(key, ...right) { return make("div", { className: "row" }, make("span", { textContent: t(key) }), ...right); }
function choice(key, field, options, colour) {
  const m = S.mode, own = m[field] && m[field] !== "auto";
  const where = row(key, own ? dot(m[field], c => change({ [field]: c })) : make("span"));
  const seg = segments([...options, ["pick", t("pick")]], own ? "pick" : m[field], v => { closePicker(); change({ [field]: v === "pick" ? (own ? m[field] : colour()) : v }, true); });
  seg.classList.add("wide"); where.append(seg);
  return where;
}
function slider(key, field, low, high, step, plain, unit) {
  const m = S.mode, on = m[field] !== null, can = field === "width" || S.can.includes(field);
  const out = make("output", { textContent: on ? m[field] + unit : "" });
  const where = row(key, field === "width" ? out : make("div", { className: "line" }, out, segments([[false, t("keep")], [true, t("pick_value")]], on, v => can && change({ [field]: v ? plain : null }, true))));
  if (!can) { where.classList.add("can-not"); where.append(make("small", { className: "wide", textContent: t("cannot", { desktop: S.desktop }) })); where.querySelectorAll("button").forEach(b => b.disabled = true); }
  else if (on) { const input = make("input", { type: "range", min: low, max: high, step, value: m[field], className: "wide" }); input.setAttribute("aria-label", t(key)); input.oninput = () => { out.textContent = input.value + unit; change({ [field]: +input.value }); }; where.append(input); }
  return where;
}
function limited(what, element) {
  if (!S.can.includes(what)) { element.classList.add("can-not"); element.querySelectorAll("button").forEach(b => b.disabled = true); element.append(make("small", { className: "wide", textContent: t("cannot", { desktop: S.desktop }) })); }
  return element;
}
function controls() {
  const m = S.mode, name = make("input", { type: "text", value: m.name, maxLength: 40, placeholder: t("name") });
  name.setAttribute("aria-label", t("name"));
  const kept = S.modes.find(one => one.name === m.name), save = make("button", { textContent: t("save"), disabled: !m.name });
  name.oninput = () => { S.mode.name = name.value; save.disabled = !name.value.trim(); };
  save.onclick = () => { S.mode.name = name.value.trim(); ask({ do: "save", mode: S.mode }); };
  const tools = make("div", { className: "line" }, save, make("button", { textContent: t("export"), onclick: () => ask({ do: "export", mode: S.mode }) }));
  if (kept) tools.append(make("button", { textContent: t("delete"), onclick: () => ask({ do: "delete", name: kept.name }) }));
  const scheme = row("scheme"), seg = segments([["", t("keep")], ["light", t("light")], ["dark", t("dark")]], m.scheme, v => change({ scheme: v }, true));
  scheme.append(seg);
  const bases = segments([["colorful", t("m_colorful")], ["dark", t("m_dark")], ["light", t("m_light")]], m.base, v => change({ base: v }, true));
  const base = row("base"); bases.classList.add("wide"); base.append(bases);
  const at = $("controls").scrollTop;
  $("controls").replaceChildren(
    make("div", { className: "card" }, name, tools),
    make("div", { className: "card" }, make("h2", { textContent: t("icons") }), base,
      choice("tint", "tint", [["", t("none")]], () => "#a855f7"),
      choice("border", "border", [["", t("none")], ["auto", t("own")]], () => m.tint || "#ffffff"),
      ...(m.border ? [slider("width", "width", .6, 3, .1, 1.7, "")] : []),
      choice("lines", "lines", [["", t("follow")]], () => mainColour(m)),
      ...(m.tint ? [] : [row("folder", dot(m.folder, c => change({ folder: c })))])),
    make("div", { className: "card" }, make("h2", { textContent: t("system") }),
      limited("accent", choice("accent", "accent", [["auto", t("follow")], ["", t("keep")]], () => mainColour(m))), limited("scheme", scheme),
      slider("curve", "curve", 0, 28, 1, 16, " px"), slider("menus", "menus", 20, 100, 1, 80, "%"), slider("bar", "bar", 0, 100, 1, 60, "%")));
  $("controls").scrollTop = at;
}

// ---- the preview -------------------------------------------------------------
function look() {
  if (look.waiting) return;
  look.waiting = requestAnimationFrame(() => { look.waiting = 0; ask({ do: "preview", mode: S.mode, turn: ++S.turn }); });
}
function desk() {
  const m = S.mode, all = Object.entries(S.icons).filter(([n]) => n !== "logo"), d = $("desk"), accent = m.accent === "auto" ? mainColour(m) : m.accent || "#3daee9";
  if (!all.length) return;
  if (!d.firstChild) {
    d.append(make("div", { className: "win" }, make("div", { className: "bar" }, make("img", { alt: "" }), make("span"), make("i"), make("i"), make("i")), make("div", { className: "grid" }, ...all.map(([n], i) => make("img", { alt: "", className: i === 1 ? "on" : "" })))),
      make("div", { className: "menu" }, ...["open", "copy", "paste", "trash"].map((k, i) => make("p", { className: i === 1 ? "on" : "" }, line(k), make("span")))),
      make("div", { className: "task" }, ...Array.from({ length: 7 }, () => make("img", { alt: "" }))));
  }
  d.classList.toggle("light", m.scheme ? m.scheme === "light" : m.base === "light");
  for (const [k, v] of [["--curve", m.curve ?? 10], ["--menus", (m.menus ?? 90) / 100], ["--bar", (m.bar ?? 85) / 100], ["--accent", accent], ["--mine", mainColour(m)], ["--detail", m.lines || mainColour(m)]]) d.style.setProperty(k, v);
  d.querySelectorAll(".grid img").forEach((e, i) => e.src = img(all[i][1]));
  d.querySelector(".bar img").src = img(S.icons.folder); d.querySelector(".bar span").textContent = t("documents");
  d.querySelectorAll(".menu span").forEach((e, i) => e.textContent = t(["open", "copy", "paste", "trash"][i]));
  const task = ["folder", "utilities-terminal", "plasmadiscover", "preferences-system", "spectacle", "accessories-calculator", "input-gamepad"];
  d.querySelectorAll(".task img").forEach((e, i) => e.src = img(S.icons[task[i]]));
}
const same = (a, b) => ["base", "tint", "border", "width", "folder", "lines", "accent", "scheme", "curve", "bar", "menus"].every(k => a[k] === b[k]);
function list() {
  const chip = (text, mode, own) => {
    const b = make("button", { className: "mode" + (mode.base === "light" ? " light" : "") }, make("img", { alt: "", src: S.thumbs[JSON.stringify(mode)] || "" }), make("span", { textContent: text }));
    b.setAttribute("aria-pressed", own ? S.mode.name === mode.name : !S.mode.name && same(S.mode, mode));
    b.onclick = () => use(mode);
    return b;
  };
  $("modes").replaceChildren(...["colorful", "dark", "light"].filter(k => S.ready[k]).map(k => chip(t("m_" + k), S.ready[k])), ...S.modes.map(m => chip(m.name, m, true)),
    make("button", { className: "mode", style: "padding-inline:16px", textContent: "+ " + t("new"), onclick: () => { S.mode = { ...S.mode, name: "" }; controls(); list(); $("controls").querySelector("input").focus(); } }),
    make("button", { className: "mode", style: "padding-inline:16px", textContent: t("import"), onclick: () => ask({ do: "import" }) }));
}
function thumbs() {
  for (const mode of [...Object.values(S.ready), ...S.modes]) if (!S.thumbs[JSON.stringify(mode)]) ask({ do: "preview", mode, turn: "thumb" });
}
function use(mode) { closePicker(); S.mode = { ...mode }; change({}, true); list(); }

// ---- around it -----------------------------------------------------------------
function foot() {
  $("said").textContent = S.said ? t(S.said, { name: S.mode.name || t({ colorful: "m_colorful", dark: "m_dark", light: "m_light" }[S.mode.base]) }) : "";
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
$("gear").append(line("gear"));
$("gear").onclick = () => { settings(); $("settings").showModal(); };
$("apply").onclick = () => ask({ do: "apply", mode: { ...S.mode, name: S.mode.name || t({ colorful: "m_colorful", dark: "m_dark", light: "m_light" }[S.mode.base]) } });
$("back").onclick = () => ask({ do: "back" });

window.tuxstyle = { receive(what) {
  if (what.hello) { Object.assign(S, what.hello); for (const one of ["curve", "bar", "menus"]) if (!S.can.includes(one)) S.mode[one] = null; words(); controls(); list(); thumbs(); look(); foot(); }
  if (what.texts) { S.texts = what.texts; S.language = what.language; S.languages = what.languages; words(); controls(); list(); desk(); foot(); if ($("settings").open) { S.chosen = $("settings").querySelector("select").value; settings(); } }
  if (what.preview) {
    if (what.preview.turn === "thumb") { S.thumbs[JSON.stringify(what.preview.mode)] = img(what.preview.icons.folder); clearTimeout(list.later); list.later = setTimeout(list, 30); }
    else if (what.preview.turn === S.turn) { S.icons = what.preview.icons; desk(); $("logo").innerHTML = S.icons.logo.replace(/<\/?svg[^>]*>/g, ""); const c = mainColour(S.mode); document.documentElement.style.setProperty("--hot", c); document.documentElement.style.setProperty("--on", bright(c) ? "#000" : "#fff"); }
  }
  if (what.modes) { S.modes = what.modes; thumbs(); controls(); list(); }
  if (what.open) use(what.open);
  if ("changed" in what) S.changed = what.changed;
  if (what.state) { S.said = what.state; }
  if (what.update) { S.update = what.update; news(); }
  foot();
} };
ask({ do: "hello" });
