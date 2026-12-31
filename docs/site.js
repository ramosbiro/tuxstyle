"use strict";
const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
// ---- language: the one of the address, the one chosen before, or the one of the browser
let kept; try { kept = localStorage.lang; } catch { /* private window */ }
const asked = new URLSearchParams(location.search).get("lang") || kept || (navigator.language || "en").slice(0, 2);
let pt = asked.startsWith("pt"), tongue = asked;
all("[data-pt]").forEach(e => { e.dataset.en = e.innerHTML; });
all("[data-pt-title]").forEach(e => { e.dataset.enTitle = e.title; });
all("[data-pt-label]").forEach(e => { e.dataset.enLabel = e.getAttribute("aria-label"); });
function speak(first) {
  document.documentElement.lang = pt ? "pt-BR" : "en";
  all("[data-pt]").forEach(e => { e.innerHTML = pt ? e.dataset.pt : e.dataset.en; });
  all("[data-pt-title]").forEach(e => { e.title = pt ? e.dataset.ptTitle : e.dataset.enTitle; });
  all("[data-pt-label]").forEach(e => e.setAttribute("aria-label", pt ? e.dataset.ptLabel : e.dataset.enLabel));
  if ($(".lang")) { $(".lang").textContent = pt ? "EN" : "PT"; $(".lang").setAttribute("aria-label", pt ? "English" : "Português"); }
  if (first) $("#app").src = "app/index.html?lang=" + tongue;  // the demonstration speaks 18
  else if ($("#app").contentWindow.tuxstyleDemo) $("#app").contentWindow.tuxstyleDemo({ do: "language", language: { zh: "zh_CN" }[tongue] || tongue });
}
$(".lang").onclick = () => { pt = !pt; tongue = pt ? "pt" : "en"; try { localStorage.lang = pt ? "pt" : "en"; } catch { /* the same */ } speak(); };
// ---- the page wears a mode
const mix = Reel.mix, bright = Reel.bright, D = window.tuxstyleData, still = matchMedia("(prefers-reduced-motion: reduce)").matches;
function wear(mode) {
  const root = document.documentElement.style, m = mode;
  if (!m) { ["--paper", "--ink", "--dim", "--line", "--hot", "--on", "--curve", "--rim"].forEach(k => root.removeProperty(k)); root.colorScheme = ""; $("#mark").src = "icon.svg"; return; }
  const main = m.tint || (/^#/.test(m.border) ? m.border : "") || m.folder, light = m.scheme === "light" || (!m.scheme && m.base === "light"), soft = light ? mix("#ffffff", main, .1) : mix("#050608", main, .1);
  const paper = m.paper === "auto" ? soft : m.paper || (light ? "#fafbfc" : "#000000"), ink = bright(paper) ? "#12161b" : "#f3f6f9", frame = !m.frame || m.frame === "none" ? mix(paper, ink, .18) : m.frame === "auto" ? main : m.frame, hot = !bright(paper) && main === "#111827" ? "#94a3b8" : main;
  for (const [k, v] of [["--paper", paper], ["--ink", ink], ["--dim", mix(ink, paper, .3)], ["--line", frame], ["--hot", hot], ["--on", bright(hot) ? "#000" : "#fff"], ["--curve", (m.curve ?? 16) + "px"], ["--rim", (m.frame && m.frame !== "none" ? m.rim ?? 1 : 1) + "px"]]) root.setProperty(k, v);
  root.colorScheme = light ? "light" : "dark";
  const logo = D.drawings.find(([id]) => id === "piece-logo"); $("#mark").src = "data:image/svg+xml," + encodeURIComponent(Dress.icon(logo[1], logo[2], m));
}
window.wear = wear;
// ---- only what is on the screen is painted
const seen = new Set(), eye = new IntersectionObserver(list => list.forEach(e => seen[e.isIntersecting ? "add" : "delete"](e.target)), { rootMargin: "60px" });
const sharp = most => Math.min(most, devicePixelRatio || 1);
// ---- the desktop at the top
const hero = $("#hero"), stage = hero.querySelector("canvas"), reel = Reel.show(stage, { words: pt ? 1 : 0, still });
const dots = Reel.LOOKS.map((l, i) => { const b = Object.assign(document.createElement("button"), { type: "button", title: l.name[0], onclick: () => { clock = i * Reel.EACH + (still ? 1.4 : 0); draw(); } }); b.style.background = l.dot; b.setAttribute("aria-label", l.name[0]); return b; });
const pause = Object.assign(document.createElement("button"), { type: "button", className: "pause", onclick: () => { playing = !playing; sign(); } });
const sign = () => { pause.innerHTML = `<svg viewBox="0 0 18 18" fill="currentColor"><path d="${playing ? "M3 2h4v14H3zM11 2h4v14h-4z" : "M4 2l12 7-12 7z"}"/></svg>`; pause.setAttribute("aria-label", playing ? "Pause" : "Play"); };
let clock = .9, playing = !still, now = -1;
$(".looks").append(...dots, ...(still ? [] : [pause])); sign();
function spot(i) { const a = stage.getBoundingClientRect(), b = dots[i].getBoundingClientRect(); return [b.left - a.left + b.width / 2, b.top - a.top + b.height / 2]; }
function draw() {
  const i = reel.frame(clock, spot);
  if (i === now) return;
  now = i;
  const l = Reel.LOOKS[i], m = l.mode, light = m.scheme === "light", bar = light ? m.paper : mix(m.paper, "#000000", .35);
  for (const [k, v] of [["--hero", l.ink], ["--ground", bright(l.ink) ? l.wall[0] : "#ffffff"]]) hero.style.setProperty(k, v);
  const head = $("header").style; head.setProperty("--bar", bar); head.setProperty("--bar-ink", light ? "#14181d" : "#ffffff");
  hero.classList.toggle("shifted", l.bar === "left");
  dots.forEach((b, n) => { b.ariaPressed = n === i; });
}
// ---- the effects
const NAMES = { fire: ["Fire", "Fogo"], portal: ["Portal", "Portal"], shatter: ["Shatter", "Estilhaçar"], hexagons: ["Hexagons", "Hexágonos"], burn: ["Burn", "Incinerar"], hologram: ["Hologram", "Holograma"], glitch: ["Glitch", "Falha digital"], rain: ["Code rain", "Chuva de códigos"], pixels: ["Pixels", "Pixels"], dust: ["Dust", "Poeira"], melt: ["Melt", "Derreter"], tv: ["Old TV", "TV antiga"], ice: ["Ice", "Gelo"], lightning: ["Lightning", "Raio"], blackhole: ["Black hole", "Buraco negro"], ink: ["Ink", "Tinta"], confetti: ["Confetti", "Confete"], bubbles: ["Bubbles", "Bolhas"], smoke: ["Smoke", "Fumaça"], ripple: ["Ripple", "Ondulação"], flip: ["Flip", "Virar"], blinds: ["Blinds", "Persiana"], heart: ["Heart", "Coração"], warp: ["Warp", "Velocidade da luz"] };
const tricks = Reel.effects(), tile = (en, por) => { const s = document.createElement("span"); s.dataset.en = en; s.dataset.pt = por; s.textContent = pt ? por : en; return s; };
tricks.scale(sharp(1.5));
const inApp = code => { const a = $("#app"), run = () => a.contentWindow.eval(code); $("#try").scrollIntoView(); a.loading = "eager"; const wait = setInterval(() => { if (a.contentWindow.tuxstyle && a.contentDocument.querySelector(".win")) { clearInterval(wait); setTimeout(run, 500); } }, 100); };
const tiles = Reel.EFFECTS.map((kind, i) => { const b = Object.assign(document.createElement("button"), { type: "button" }), c = document.createElement("canvas"); c.width = tricks.W * sharp(1.5); c.height = tricks.H * sharp(1.5); b.append(c, tile(...NAMES[kind])); b.onclick = () => inApp(`S.moment="close";S.tab="effects";use({...S.mode,moves:{...S.mode.moves,close:{...S.effects.plain,kind:"${kind}"}}});setTimeout(()=>playMoment("close"),300)`); eye.observe(b); return { b, x: c.getContext("2d"), kind, i }; });
$("#tiles").append(...tiles.map(one => one.b));
// ---- the looks
const cards = Reel.LOOKS.map((l, i) => { const b = Object.assign(document.createElement("button"), { type: "button", onclick: () => { wear(l.mode); const f = $("#app").contentWindow; if (f.tuxstyle) f.eval(`use(${JSON.stringify({ ...l.mode, name: "" })})`); } }), c = document.createElement("canvas"); b.append(c, tile(...l.name)); return [b, c, i]; });
$("#cards").append(...cards.map(one => one[0]));
// ---- the wall
const wall = $("#wall"), icons = Reel.icons(wall);
eye.observe(wall); eye.observe(hero);
function fit() {
  reel.size(stage.clientWidth, stage.clientHeight, sharp(1.5)); icons.size(wall.clientWidth, wall.clientHeight, sharp(1.5), innerWidth < 780 ? 62 : 92);
  now = -1; draw(); icons.frame(.1); cards.forEach(([b, c, i]) => Reel.card(c, i, 480, 312, b.clientWidth > 500 ? 2 : 1.4));
}
document.fonts.load("800 40px Overpass").catch(() => 0).then(() => Promise.all([Reel.ready([...Reel.GRID, ...Reel.DOCK]), icons.ready()])).then(() => {
  fit();
  let wide = innerWidth; addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; clearTimeout(fit.later); fit.later = setTimeout(fit, 150); } });
  tiles.forEach(one => { one.x.setTransform(sharp(1.5), 0, 0, sharp(1.5), 0, 0); tricks.draw(one.x, one.kind, 1.1); });
  if (still) return;
  let last = performance.now(), slow = 0;
  const step = at => {
    const passed = Math.min(.1, (at - last) / 1000); last = at;
    if (playing) clock += passed;
    if (playing && seen.has(hero)) draw();
    if (slow++ % 2 && playing) { tiles.forEach(one => { if (seen.has(one.b)) tricks.draw(one.x, one.kind, at / 1000 + one.i * .73); }); if (seen.has(wall)) icons.frame(at / 1000); }
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
});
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
// the other languages, with the flags; without them the button above goes on
import("/idiomas/vida.js?v=2").then(m => m.page($(".lang"), new URL("textos.js?v=3", document.baseURI).href, (k, say) => { const before = tongue; pt = k === "pt"; tongue = k; if (before.slice(0, 2) !== k) speak(); if (k !== "pt") document.title = say("TuxStyle: change the whole look of your Linux desktop"); },
  { cards: ".top, .gift", leads: "#install > h2" })).catch(() => {});
