"use strict";
/* The show of the page: a desktop that changes its look by itself, and the effects of the windows, painted with the same drawings
   of the program. Every frame is a function of the time, so that the pictures of the README are made of it too (tools/promo.py). */
const Reel = (() => {
  const D = window.tuxstyleData, TAU = Math.PI * 2, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mixed = (a, b, k) => a + (b - a) * k, soft = k => { k = clamp(k); return k * k * (3 - 2 * k); };
  const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), mix = (a, b, k) => { const x = rgb(a), y = rgb(b); return "#" + x.map((v, i) => Math.round(v + (y[i] - v) * k).toString(16).padStart(2, "0")).join(""); };
  const bright = c => { const [r, g, b] = rgb(c); return .299 * r + .587 * g + .114 * b > 150; };
  /* The looks: a mode of the program, and the picture behind it. dot: its colour in the row that chooses. */
  const LOOKS = [
    { name: ["Colorful", "Colorido"], dot: "conic-gradient(#ef4444,#f59e0b,#22c55e,#3b82f6,#a855f7,#ef4444)", wall: ["#1296f0", "#0b6fd0", "#ffd23f", "#ff6b57", "#ffffff"], shape: "hills", bar: "bottom", into: "grow", away: "shatter",
      mode: { base: "colorful", tint: "", border: "", folder: "#3daee9", scheme: "light", paper: "#ffffff", title: "#eaf4fd", frame: "", curve: 14, buttons: "dots" } },
    { name: ["Neon", "Neon"], dot: "#d946ef", wall: ["#1a0836", "#3b0f78", "#c026d3", "#6d28d9", "#22d3ee"], shape: "rings", bar: "bottom", into: "portal", away: "glitch",
      mode: { base: "dark", tint: "#d946ef", border: "#e879f9", scheme: "dark", paper: "#170a26", title: "#2a1047", frame: "#22d3ee", rim: 3, curve: 22, buttons: "dots" } },
    { name: ["Tangerine", "Tangerina"], dot: "#f97316", wall: ["#ff8a1f", "#f4600c", "#ffd9a0", "#fff3e0", "#4a1a03"], shape: "arcs", bar: "top", into: "hexagons", away: "burn",
      mode: { base: "light", tint: "#ea580c", border: "auto", scheme: "light", paper: "#fff8f0", title: "#ea580c", frame: "#ea580c", rim: 2, curve: 12, buttons: "lines" } },
    { name: ["Ruby", "Rubi"], dot: "#ef4444", wall: ["#4a0410", "#7f0d1f", "#ef233c", "#b80d2a", "#ffb3a7"], shape: "rays", bar: "left", into: "tv", away: "fire",
      mode: { base: "dark", tint: "#ef4444", border: "#ff7b72", scheme: "dark", paper: "#1a0508", title: "#ef4444", frame: "#ef4444", rim: 2, curve: 16, buttons: "tiles" } },
    { name: ["Ocean", "Oceano"], dot: "#14b8a6", wall: ["#03363d", "#065a60", "#14b8a6", "#0b7f86", "#c7fff0"], shape: "waves", bar: "bottom", into: "hologram", away: "wave",
      mode: { base: "dark", tint: "#14b8a6", border: "#5eead4", scheme: "dark", paper: "#04191c", title: "#0a3338", frame: "#5eead4", rim: 2, curve: 26, buttons: "dots" } },
    { name: ["Sakura", "Sakura"], dot: "#f472b6", wall: ["#ffc9de", "#ff9dc2", "#ffffff", "#f2588f", "#7a1f45"], shape: "petals", bar: "bottom", into: "pixels", away: "dust",
      mode: { base: "light", tint: "#e0508c", border: "auto", scheme: "light", paper: "#fff5f9", title: "#ffd9e7", frame: "#e0508c", rim: 2, curve: 24, buttons: "dots" } },
    { name: ["Gold", "Ouro"], dot: "#eab308", wall: ["#0b0a07", "#1d1808", "#eab308", "#8a6a05", "#fff1b8"], shape: "tiles", bar: "bottom", into: "rain", away: "melt",
      mode: { base: "dark", tint: "#eab308", border: "#facc15", scheme: "dark", paper: "#100e08", title: "#eab308", frame: "#eab308", rim: 3, curve: 0, buttons: "tiles" } },
    { name: ["Lime", "Limão"], dot: "#a3e635", wall: ["#17330a", "#2f6310", "#a3e635", "#5fa31c", "#f3ffd6"], shape: "steps", bar: "bottom", into: "shatter", away: "portal",
      mode: { base: "dark", tint: "#84cc16", border: "#bef264", scheme: "dark", paper: "#0f1a07", title: "#1d3410", frame: "#bef264", rim: 2, curve: 20, buttons: "dots" } },
    { name: ["Ink", "Tinta"], dot: "#ffffff", wall: ["#f2f3f5", "#ff3b30", "#111418", "#c9ced6", "#111418"], shape: "dots", bar: "bottom", into: "tv", away: "hexagons",
      mode: { base: "light", tint: "#1f2937", border: "#111418", scheme: "light", paper: "#ffffff", title: "#111418", frame: "#111418", rim: 3, curve: 8, buttons: "lines" } },
  ];
  LOOKS.forEach(l => { l.mode = { ...D.plain, width: 1.7, folder: "#3daee9", ...l.mode }; l.main = l.mode.tint || l.mode.folder; l.ink = bright(l.wall[0]) ? l.wall[4] : "#ffffff"; });
  LOOKS[0].ink = "#ffffff";

  // ---- pictures: each drawing in each look, once
  const names = Object.fromEntries(D.drawings.map(one => [one[0], one])), loaded = new Map();
  function picture(name, look) {
    const key = name + "|" + look;
    if (!loaded.has(key)) { const e = new Image(), [, svg, own] = names[name] || D.drawings[0]; e.src = "data:image/svg+xml," + encodeURIComponent(Dress.icon(svg, own, LOOKS[look].mode).replace("<svg ", '<svg width="128" height="128" ')); loaded.set(key, e); }
    return loaded.get(key);
  }
  const GRID = ["folder-main", "folder-main-photo", "folder-main-music", "piece-musica", "piece-imagem", "piece-video", "piece-pdf", "piece-planilha", "piece-loja", "piece-engrenagem", "piece-terminal", "piece-controle", "piece-camera", "piece-paleta", "piece-carta", "piece-globo", "piece-calendario", "piece-relogio", "piece-fones", "piece-cubo"];
  const DOCK = ["piece-logo", "folder-main", "piece-globo", "piece-loja", "piece-musica", "piece-engrenagem", "piece-terminal"], SIDE = ["folder-main-home", "piece-texto", "trash-True"];
  const ready = (list, looks = LOOKS.map((_l, i) => i)) => Promise.all(looks.flatMap(l => list.map(n => picture(n, l).decode().catch(() => 0))));
  function sheet(w, h, k) { const c = document.createElement("canvas"); c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k)); const x = c.getContext("2d"); x.scale(k, k); return [c, x]; }

  // ---- what is behind
  const WALLS = {
    hills(x, w, h, [, b, c, d, e]) { const u = Math.min(w, h * 1.7); x.fillStyle = c; x.beginPath(); x.arc(w * .8, h * (w > h ? .22 : .43), u * .13, 0, TAU); x.fill(); const hill = (y, a, f, p, colour) => { x.fillStyle = colour; x.beginPath(); x.moveTo(0, h); for (let i = 0; i <= 60; i++) x.lineTo(w * i / 60, h * y + Math.sin(i / 60 * f + p) * h * a); x.lineTo(w, h); x.fill(); }; hill(.62, .1, 5, .4, b); hill(.76, .08, 6, 2.2, d); hill(.88, .05, 7, 4.4, "#ffb627"); x.fillStyle = e; for (const [cx, cy, r] of w > h ? [[.47, .1, .04], [.51, .08, .055], [.55, .105, .036]] : []) { x.beginPath(); x.arc(w * cx, h * cy, u * r, 0, TAU); x.fill(); } },
    rings(x, w, h, [, b, c, d, e]) { const u = Math.max(w, h * 1.5); [[.62, b], [.5, d], [.39, c], [.28, b], [.17, e], [.1, "#1a0836"]].forEach(([r, colour]) => { x.fillStyle = colour; x.beginPath(); x.arc(w * .74, h * .52, u * r, 0, TAU); x.fill(); }); },
    arcs(x, w, h, [, b, c, d]) { const u = Math.max(w, h * 1.5); [[.76, b], [.65, c], [.54, "#ff8a1f"], [.43, d], [.32, b], [.2, c]].forEach(([r, colour]) => { x.fillStyle = colour; x.beginPath(); x.arc(w, h * 1.05, u * r, 0, TAU); x.fill(); }); },
    rays(x, w, h, [, b, c, d]) { const cx = w * .72, cy = h * .56, far = w + h; for (let i = 0; i < 24; i++) { x.fillStyle = i % 2 ? b : d; x.beginPath(); x.moveTo(cx, cy); x.arc(cx, cy, far, i / 24 * TAU, (i + 1) / 24 * TAU); x.fill(); } x.fillStyle = c; x.beginPath(); x.arc(cx, cy, Math.max(w, h * 1.5) * .25, 0, TAU); x.fill(); },
    waves(x, w, h, [, b, c, d, e]) { [[.2, b], [.36, d], [.54, c], [.7, d], [.84, b]].forEach(([y, colour], n) => { x.fillStyle = colour; x.beginPath(); x.moveTo(0, h); for (let i = 0; i <= 90; i++) x.lineTo(w * i / 90, h * y + Math.sin(i / 90 * 13 + n * 1.9) * h * .045); x.lineTo(w, h); x.fill(); }); x.fillStyle = e; x.beginPath(); x.arc(w * .86, h * .13, h * .06, 0, TAU); x.fill(); },
    petals(x, w, h, [, b, c, d]) { const flower = (cx, cy, r, colour, middle) => { x.fillStyle = colour; for (let i = 0; i < 5; i++) { x.beginPath(); x.ellipse(cx + Math.cos(i / 5 * TAU) * r * .56, cy + Math.sin(i / 5 * TAU) * r * .56, r * .56, r * .4, i / 5 * TAU, 0, TAU); x.fill(); } x.fillStyle = middle; x.beginPath(); x.arc(cx, cy, r * .22, 0, TAU); x.fill(); }, u = Math.max(w, h * 1.4); flower(w * .82, h * .4, u * .3, b, d); flower(w * .2, h * .95, u * .22, c, d); flower(w * .5, h * .06, u * .11, c, d); flower(w * .97, h * .97, u * .15, d, c); },
    tiles(x, w, h, [, b, c, d, e]) { const s = Math.max(w, h * 1.5) / 9; for (let i = 0; i < 10; i++) for (let j = 0; j < 7; j++) { const n = (i * 7 + j * 13 + i * j) % 9; if (n > 5) continue; x.fillStyle = [b, d, c, b, d, e][n]; x.beginPath(); const px = i * s, py = j * s; if ((i + j) % 2) { x.moveTo(px, py); x.arc(px, py, s, 0, TAU / 4); } else { x.moveTo(px + s, py + s); x.arc(px + s, py + s, s, TAU / 2, TAU * .75); } x.fill(); } x.fillStyle = "#0b0a07"; x.globalAlpha = .45; w > h ? x.fillRect(0, 0, w * .52, h) : x.fillRect(0, 0, w, h * .47); x.globalAlpha = 1; },
    steps(x, w, h, [, b, c, d, e]) { const n = 9, s = w / n; for (let i = 0; i < n; i++) { [[.95, b], [.66, d], [.38, c], [.16, e]].forEach(([up, colour], j) => { const y = h * (1 - up * (.25 + .75 * i / (n - 1))); x.fillStyle = colour; x.beginPath(); x.roundRect(i * s, y, s + 1, h - y, j ? [s * .5, s * .5, 0, 0] : [s * .5, s * .5, 0, 0]); x.fill(); }); } },
    dots(x, w, h, [, b, c]) { const s = Math.max(26, w / 34); for (let j = 0; j * s < h + s; j++) for (let i = 0; i * s < w + s; i++) { const k = clamp((i * s / w - .3) * 1.1 + (j * s / h - .5) * .35); if (k <= .02) continue; x.fillStyle = (i * 5 + j * 11) % 23 ? c : b; x.beginPath(); x.arc(i * s + (j % 2) * s / 2, j * s, s * .5 * k, 0, TAU); x.fill(); } },
  };
  function wall(look, w, h, k) { const l = LOOKS[look], [c, x] = sheet(w, h, k); x.fillStyle = l.wall[0]; x.fillRect(0, 0, w, h); WALLS[l.shape](x, w, h, l.wall); if (h > w) { const g = x.createLinearGradient(0, h * .36, 0, h * .5); g.addColorStop(0, l.wall[0]); g.addColorStop(1, l.wall[0] + "00"); x.fillStyle = g; x.fillRect(0, 0, w, h * .5); } return c; }  /* a tall screen has the words on top: nothing behind them */

  // ---- the desktop and its window
  function dock(x, look, w, h, size, bar = LOOKS[look].bar) {
    const l = { ...LOOKS[look], bar }, m = l.mode, side = l.bar === "left", n = Math.min(DOCK.length, Math.floor((side ? h : w - 90) / size)), long = n * size, light = m.scheme === "light", ink = light ? "#1a1d22" : "#f3f6f9";
    x.save(); x.fillStyle = light ? m.paper : mix(m.paper, "#000000", .35); x.globalAlpha = .94;
    if (side) x.fillRect(0, 0, size, h); else x.fillRect(0, l.bar === "top" ? 0 : h - size, w, size);
    x.globalAlpha = 1;
    for (let i = 0; i < n; i++) { const p = size * .7, at = (side ? h : w) / 2 - long / 2 + i * size + size * .15, off = l.bar === "bottom" ? h - size + size * .15 : size * .15; x.drawImage(picture(DOCK[i], look), side ? off : at, side ? at : off, p, p); if (i === 1) { x.fillStyle = l.main; x.beginPath(); if (side) x.roundRect(2, at + p * .25, 4, p * .5, 2); else x.roundRect(at + p * .25, l.bar === "top" ? size - 6 : h - 6, p * .5, 4, 2); x.fill(); } }
    if (!side && w > 420) { x.fillStyle = ink; x.font = `600 ${size * .3}px Overpass, sans-serif`; x.textAlign = "right"; x.textBaseline = "middle"; x.fillText("09:41", w - size * .4, (l.bar === "top" ? 0 : h - size) + size * .53); }
    x.restore();
  }
  const SIGN = { minimize: "M22 36H42", maximize: "M24 24H40V40H24Z", close: "M23 23L41 41M41 23L23 41" };
  /* the window, in its own picture, with a margin of 0 */
  function pane(look, w, h, k, words = "Documents") {
    const l = LOOKS[look], m = l.mode, [c, x] = sheet(w, h, k), head = Math.round(h * .115), rim = m.rim || 1.5, ink = bright(m.paper) ? "#14181d" : "#f3f6f9", over = bright(m.title) ? "#14181d" : "#ffffff";
    x.beginPath(); x.roundRect(0, 0, w, h, m.curve * w / 620); x.save(); x.clip(); x.fillStyle = m.paper; x.fillRect(0, 0, w, h); x.fillStyle = m.title; x.fillRect(0, 0, w, head);
    x.drawImage(picture("folder-main", look), head * .32, head * .2, head * .6, head * .6);
    x.fillStyle = over; x.font = `700 ${head * .38}px Overpass, sans-serif`; x.textBaseline = "middle"; x.fillText(words, head * 1.12, head * .54);
    ["minimize", "maximize", "close"].forEach((kind, i) => { x.save(); const s = head * .62; x.translate(w - head * .3 - (3 - i) * s * 1.12, (head - s) / 2); x.scale(s / 64, s / 64); if (m.buttons === "dots") { x.fillStyle = m.tint ? [Dress.shade(l.main, .78), Dress.shade(l.main, 1.22), l.mode.frame && l.mode.frame !== l.main ? l.mode.frame : l.main][i] : ["#febc2e", "#28c840", "#ff5f57"][i]; x.beginPath(); x.arc(32, 32, 22, 0, TAU); x.fill(); } else { x.strokeStyle = over; x.lineWidth = 4.6; x.lineCap = x.lineJoin = "round"; if (m.buttons === "tiles") { x.lineWidth = 3.4; x.beginPath(); x.roundRect(8, 8, 48, 48, m.curve ? 15 : 0); x.stroke(); x.lineWidth = 4.6; } x.stroke(new Path2D(SIGN[kind])); } x.restore(); });
    const cols = 5, rows = 4, pad = w * .035, cw = (w - pad * 2) / cols, ch = (h - head - pad * 1.4) / rows, size = Math.min(cw, ch) * .8;
    for (let i = 0; i < cols * rows; i++) { const px = pad + (i % cols + .5) * cw, py = head + pad * .7 + (Math.floor(i / cols) + .5) * ch; if (i === 7) { x.fillStyle = l.main; x.globalAlpha = .2; x.beginPath(); x.roundRect(px - cw * .46, py - ch * .47, cw * .92, ch * .94, Math.min(12, m.curve)); x.fill(); x.globalAlpha = 1; } x.drawImage(picture(GRID[i], look), px - size / 2, py - size / 2, size, size); }
    x.restore();
    x.strokeStyle = m.frame || mix(m.paper, ink, .22); x.lineWidth = rim; x.beginPath(); x.roundRect(rim / 2, rim / 2, w - rim, h - rim, Math.max(0, m.curve * w / 620 - rim / 2)); x.stroke();
    return c;
  }
  const shadow = (x, r, much, curve) => { if (much <= 0) return; x.save(); const z = x.getTransform().a, far = 9000; x.shadowColor = `rgba(0,0,0,${.45 * much})`; x.shadowBlur = r.w * .07 * z; x.shadowOffsetX = far * z; x.shadowOffsetY = r.w * .03 * z; x.beginPath(); x.roundRect(r.x + 8 - far, r.y + 8, r.w - 16, r.h - 16, curve);  /* only the shadow falls on the picture */ x.fill(); x.restore(); };

  // ---- the show: 3.6 seconds for each look
  const EACH = 3.6, WAVE = .75;
  function show(canvas, { words = 0, still = false, looks = LOOKS.length } = {}) {
    const player = motion(), x = canvas.getContext("2d"), P = player.raw; let w = 0, h = 0, k = 1, room = null, backs = [], panes = [], up = -1;
    player.start(D.effects);
    function size(nw, nh, nk) {
      w = nw; h = nh; k = nk; canvas.width = Math.round(w * k); canvas.height = Math.round(h * k); backs = []; panes = []; up = -1;
      const wide = w > 860, ww = wide ? Math.min(w * .5, (h - 150) * 1.42, 860) : Math.min(w - 36, 620), hh = ww * .7;
      room = { wide, bar: wide ? 58 : 46, win: { x: wide ? w - ww - w * .045 : (w - ww) / 2, y: wide ? (h - hh) / 2 + 4 : h - hh - 78, w: ww, h: hh } };
    }
    const back = i => backs[i] ||= (() => { const c = wall(i, w, h, k), c2 = c.getContext("2d"); dock(c2, i, w, h, room.bar, room.wide ? undefined : "bottom"); return c; })(), win = i => panes[i] ||= pane(i, room.win.w, room.win.h, k, words ? "Documentos" : "Documents");
    const how = (kind, l) => player.settled({ ...D.effects.plain, kind, color: ["fire", "burn"].includes(kind) && l.main !== "#d946ef" ? "" : "auto", color2: "" }, l.mode.frame || l.main);
    /* from: where the wave starts, as a place on the canvas */
    function frame(t, from) {
      const turn = Math.floor(t / EACH), i = ((turn % looks) + looks) % looks, was = (i + looks - 1) % looks, s = t - turn * EACH, l = LOOKS[i], r = room.win, W = canvas.width, H = canvas.height;
      const [ox, oy] = from?.(i) || [w * .3, h]; x.setTransform(1, 0, 0, 1, 0, 0);
      const spread = still ? 1 : soft(s / WAVE);
      if (spread < 1) { x.drawImage(back(was), 0, 0); x.save(); x.beginPath(); x.arc(ox * k, oy * k, Math.hypot(W, H) * spread, 0, TAU); x.clip(); x.drawImage(back(i), 0, 0); x.restore(); } else x.drawImage(back(i), 0, 0);
      // the window: it comes, it is dragged, it goes
      const into = how(l.into, l), away = how(l.away, l), a = clamp((s - .35) / .95), b = clamp((s - 2.6) / .95), here = a >= 1 && b <= 0;
      if ((a <= 0 || b >= 1) && !still) return i;
      if (up !== i) { P.room(w, h, k); P.picture(win(i)); up = i; }
      const pull = at => { const q = clamp((at - 1.35) / 1.15); return Math.sin(q * TAU) * (1 - q * .3) * r.w * .055 * soft(q * 6) * soft((1 - q) * 6); };
      const jelly = (u, v) => { const late = Math.hypot(u - .5, v - .05) * .17; return [r.x + r.w * u + pull(s - late), r.y + r.h * v - Math.abs(pull(s - late)) * .35]; };
      const plain = still || here, step = still ? 0 : b > 0 ? b : 1 - a, one = b > 0 ? away : into;
      x.setTransform(k, 0, 0, k, 0, 0);
      shadow(x, { ...r, x: r.x + (plain && !still ? pull(s) : 0) }, still ? 1 : here ? 1 : soft(1 - step * 2.2), l.mode.curve * r.w / 620);
      if (still) player.raw.draw(player.settled({ ...D.effects.plain, kind: "fade" }, l.main), { where: P.flat(r), size: [r.w, r.h] });
      else if (here) P.draw(player.settled({ ...D.effects.plain, kind: "jelly" }, l.main), { where: jelly, size: [r.w, r.h] });
      else if (D.effects.glsl[one.kind]) P.draw(one, { back: b > 0, g: mixed(step, step * step * (3 - 2 * step), .5), time: (b > 0 ? b : a) * 1.05, where: P.flat(r), size: [r.w, r.h], seed: [.31, .74], from: [.5, .45] });
      else { const e = 1 - (1 - step) ** 3, z = 1 - .5 * step * step; void e; P.draw(one, { where: P.flat({ x: r.x + r.w * (1 - z) / 2, y: r.y + r.h * (1 - z) / 2, w: r.w * z, h: r.h * z }), size: [r.w, r.h], level: 1 - step }); }
      x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(P.board(), 0, 0);
      return i;
    }
    return { size, frame, get room() { return room; }, ready: () => ready([...GRID, ...DOCK]) };
  }

  /* one look, whole and still */
  function card(canvas, look, w, h, k) {
    canvas.width = Math.round(w * k); canvas.height = Math.round(h * k);
    const x = canvas.getContext("2d"), l = LOOKS[look], bar = h * .115, left = l.bar === "left" ? bar : 0, top = l.bar === "top" ? bar : 0, ww = w * .66, r = { x: left + (w - left - ww) / 2, y: top + (h - bar - ww * .66) / 2 - (left ? -bar / 2 : 0), w: ww, h: ww * .66 };
    x.drawImage(wall(look, w, h, k), 0, 0); x.scale(k, k); dock(x, look, w, h, bar); shadow(x, r, 1, l.mode.curve * .6); x.drawImage(pane(look, r.w * 2, r.h * 2, k, ""), r.x, r.y, r.w, r.h);
  }

  /* one window, cut into the looks */
  function slices(canvas, w, h, k, r, looks, from) {
    canvas.width = Math.round(w * k); canvas.height = Math.round(h * k);
    const x = canvas.getContext("2d"), lean = h * .12, step = (w + lean - from) / looks.length;
    looks.forEach((look, i) => { const a = i ? from + i * step : -lean * 2, b = from + (i + 1) * step + 1; x.save(); x.scale(k, k); x.beginPath(); x.moveTo(a + lean, 0); x.lineTo(b + lean, 0); x.lineTo(b - lean, h); x.lineTo(a - lean, h); x.clip(); x.drawImage(wall(look, w, h, k), 0, 0, w, h); shadow(x, r, 1, 16); x.drawImage(pane(look, r.w, r.h, k, "TuxStyle"), r.x, r.y, r.w, r.h); x.restore(); });
  }

  // ---- the effects, one beside the other, each one over the window of a look
  const EFFECTS = ["fire", "portal", "shatter", "hexagons", "burn", "hologram", "glitch", "rain", "pixels", "dust", "melt", "tv", "ice", "lightning", "blackhole", "ink", "confetti", "bubbles", "smoke", "ripple", "flip", "blinds", "heart", "warp"], WEAR = { ice: 4, lightning: 1, blackhole: 6, ink: 5, confetti: 0, bubbles: 0, smoke: 8, ripple: 4, flip: 2, blinds: 7, heart: 5, warp: 1, fire: 3, portal: 1, shatter: 0, hexagons: 4, burn: 2, hologram: 4, glitch: 1, rain: 6, pixels: 5, dust: 5, melt: 2, tv: 0, wave: 4, wipe: 3 };
  function effects() {
    const player = motion(), P = player.raw, plates = {}, W = 300, H = 210, r = { x: 42, y: 30, w: 216, h: 151 }; let k = 1;
    player.start(D.effects);
    return { W, H, scale(n) { k = n; for (const one in plates) delete plates[one]; },
      /* paints one on x, at the place that x already has, W by H */
      draw(x, kind, t, more) {
        const look = WEAR[kind] ?? 0, l = LOOKS[look], p = plates[kind] ||= { wall: wall(look, W, H, k), win: pane(look, r.w * 2, r.h * 2, k, "") };
        const s = ((t % 3.2) + 3.2) % 3.2, g = s < .5 ? 0 : s < 1.6 ? (s - .5) / 1.1 : s < 1.9 ? 1 : s < 3 ? 1 - (s - 1.9) / 1.1 : 0, how = player.settled({ ...D.effects.plain, kind, color: ["dust", "shatter", "pixels", "hexagons", "rain", "tv", "melt", "wave", "wipe", "blinds"].includes(kind) ? "auto" : "", ...more }, l.mode.frame || l.main);
        x.drawImage(p.wall, 0, 0, W, H); shadow(x, r, soft(1 - g * 2.2), 6);
        if (g >= 1) return;
        P.room(W, H, k); P.picture(p.win); P.draw(how, { back: s >= 1.8, g: mixed(g, g * g * (3 - 2 * g), .5), time: (s < 1.8 ? g : 1 - g) * 1.1, where: P.flat(r), size: [r.w * 1.35, r.h * 1.35], seed: [.42, .63], from: [.5, .5] });
        x.drawImage(P.board(), 0, 0, W, H);
      } };
  }

  // ---- the wall of icons: a wave of colour passes and each one turns to the next look
  const ICONS = D.drawings.map(one => one[0]).filter(id => !id.startsWith("folder-#") && !id.startsWith("disk-#6f7f90-"));
  ICONS.sort((a, b) => (a.length * 7 + a.charCodeAt(a.length - 1) * 13) % 31 - (b.length * 7 + b.charCodeAt(b.length - 1) * 13) % 31);
  const TURN = 2.6;
  function icons(canvas, looks = [0, 1, 2, 4, 5, 3, 6, 8, 7]) {
    const x = canvas.getContext("2d"); let w = 0, h = 0, k = 1, cell = 80, cols = 1, rows = 1;
    return { looks, size(nw, nh, nk, wanted = 84) { w = nw; h = nh; k = nk; canvas.width = Math.round(w * k); canvas.height = Math.round(h * k); cols = Math.round(w / wanted); cell = w / cols; rows = Math.ceil(h / cell); }, ready: () => ready(ICONS.slice(0, 120), looks),
      frame(t) {
        const n = Math.floor(t / TURN), at = i => looks[((i % looks.length) + looks.length) % looks.length], s = t - n * TURN, far = Math.hypot(w, h), ground = i => LOOKS[at(i)].mode.paper, front = clamp((s - .7) / 1.3) * (far + cell * 4) - cell;
        x.setTransform(k, 0, 0, k, 0, 0); x.fillStyle = ground(n); x.fillRect(0, 0, w, h);
        if (s > .7) { x.fillStyle = ground(n + 1); x.beginPath(); x.arc(0, h, Math.max(0, front), 0, TAU); x.fill(); }
        for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const cx = (i + .5) * cell, cy = (j + .5) * cell, turn = clamp((front - Math.hypot(cx, h - cy)) / (cell * 2.6) + .5), next = turn > .5, z = Math.abs(Math.cos(turn * Math.PI)), up = 1 + Math.sin(turn * Math.PI) * .25, p = cell * .76 * up, img = picture(ICONS[(j * cols + i) % Math.min(120, ICONS.length)], at(next ? n + 1 : n)); if (z > .02) x.drawImage(img, cx - p * z / 2, cy - p / 2, p * z, p); }
      } };
  }
  return { LOOKS, EFFECTS, card, slices, WEAR, EACH, TURN, show, effects, icons, wall, pane, dock, ready, GRID, DOCK, bright, mix };
})();
