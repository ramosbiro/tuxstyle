"use strict";
const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
// ---- language: the one of the address, the one chosen before, or the one of the browser
let kept; try { kept = localStorage.lang; } catch { /* private window */ }
const asked = new URLSearchParams(location.search).get("lang") || kept || (navigator.language || "en").slice(0, 2);
let pt = asked.startsWith("pt");
all("[data-pt]").forEach(e => { e.dataset.en = e.innerHTML; });
all("[data-pt-title]").forEach(e => { e.dataset.enTitle = e.title; });
all("[data-pt-label]").forEach(e => { e.dataset.enLabel = e.getAttribute("aria-label"); });
function speak(first) {
  document.documentElement.lang = pt ? "pt-BR" : "en";
  all("[data-pt]").forEach(e => { e.innerHTML = pt ? e.dataset.pt : e.dataset.en; });
  all("[data-pt-title]").forEach(e => { e.title = pt ? e.dataset.ptTitle : e.dataset.enTitle; });
  all("[data-pt-label]").forEach(e => e.setAttribute("aria-label", pt ? e.dataset.ptLabel : e.dataset.enLabel));
  $(".lang").textContent = pt ? "EN" : "PT"; $(".lang").setAttribute("aria-label", pt ? "English" : "Português");
  const want = pt ? "pt" : asked.startsWith("pt") ? "en" : asked;  // the demonstration speaks 18
  if (first) $("#app").src = "app/index.html?lang=" + want; else $("#app").contentWindow.tuxstyleDemo?.({ do: "language", language: pt ? "pt" : "en" });
}
$(".lang").onclick = () => { pt = !pt; try { localStorage.lang = pt ? "pt" : "en"; } catch { /* the same */ } speak(); };
// ---- the page wears a mode
const img = svg => "data:image/svg+xml," + encodeURIComponent(svg), rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
const mix = (a, b, part) => { const x = rgb(a), y = rgb(b); return "#" + x.map((v, i) => Math.round(v + (y[i] - v) * part).toString(16).padStart(2, "0")).join(""); };
const bright = c => { const [r, g, b] = rgb(c); return .299 * r + .587 * g + .114 * b > 140; };
const START = { base: "dark", tint: "#22c55e", border: "#4ade80", width: 1.7, folder: "#3daee9", lines: "" };
let drawings = [];
function wear(mode) {
  const m = mode || START, root = document.documentElement.style, main = m.tint || (/^#/.test(m.border) ? m.border : "") || m.folder;
  const light = m.scheme === "light" || (!m.scheme && m.base === "light"), soft = light ? mix("#ffffff", main, .1) : mix("#050608", main, .1);
  const paper = !mode ? "#000000" : m.paper === "auto" ? soft : m.paper || (light ? "#fafbfc" : "#000000"), ink = bright(paper) ? "#12161b" : "#f3f6f9";
  const frame = !mode || !m.frame || m.frame === "none" ? mix(paper, ink, .18) : m.frame === "auto" ? main : m.frame, hot = !bright(paper) && main === "#111827" ? "#94a3b8" : main;
  for (const [k, v] of [["--paper", paper], ["--ink", ink], ["--dim", mix(ink, paper, .3)], ["--line", frame], ["--hot", hot], ["--on", bright(hot) ? "#000" : "#fff"], ["--curve", (m.curve ?? 16) + "px"], ["--rim", (m.frame && m.frame !== "none" ? m.rim ?? 1 : 1) + "px"]]) root.setProperty(k, v);
  root.colorScheme = bright(paper) ? "light" : "dark";
  if (drawings.length) all("#wall img").forEach((e, i) => { const [, svg, own] = drawings[i]; e.src = img(Dress.icon(svg, own, m)); });
  const logo = drawings.find(([id]) => id.startsWith("piece-logo"));
  $("#mark").src = mode && logo ? img(Dress.icon(logo[1], logo[2], m)) : "icon.svg";
}
window.wear = wear;
$("#app").onload = () => {
  const data = $("#app").contentWindow.tuxstyleData;
  if (!data || drawings.length) return;
  drawings = data.drawings.filter(([id]) => !id.startsWith("folder-#"));  // folders that differ only in color
  $("#many").textContent = drawings.length;
  $("#wall").replaceChildren(...drawings.map(() => Object.assign(new Image(), { alt: "", width: 64, height: 64 })));
  wear();
};
// ---- before and after
const DESKTOPS = [["gnome", "GNOME"], ["cinnamon", "Cinnamon"], ["budgie", "Budgie"], ["xfce", "Xfce"], ["mate", "MATE"]];
function show(name) {
  $("#before").src = `shots/${name}-0.webp`; $("#after").src = `shots/${name}-1.webp`;
  [...$(".tabs").children].forEach(b => { b.ariaPressed = b.value === name; });
}
$(".tabs").append(...DESKTOPS.map(([value, textContent]) => Object.assign(document.createElement("button"), { type: "button", value, textContent, onclick: () => show(value) })));
$(".compare input").oninput = e => $(".compare").style.setProperty("--at", e.target.value + "%");
show("gnome");
speak(true);
