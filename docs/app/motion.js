"use strict";
/* The effects of the windows, played in the small desktop with the same drawings that KWin runs (effects.glsl). */
function motion() {
  const COLS = 24, ROWS = 16, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mixed = (a, b, k) => a + (b - a) * k, out = k => 1 - (1 - k) ** 3, into = k => k ** 3;
  let gl = null, board = null, programs = {}, texture, places, D = null, playing = 0;
  const HEAD = "precision highp float;\nvarying vec2 v;\nuniform sampler2D s;\nuniform vec2 SIZE, SEED, START, DIR;\nuniform vec3 A, B;\nuniform float POWER, TINT, LEVEL, T, G, GRAIN, MANY, GLOW, TAIL, BACK;\nvec4 look(vec2 p) { return p.x < 0. || p.y < 0. || p.x > 1. || p.y > 1. ? vec4(0.) : texture2D(s, p); }\n";
  function start(data) {
    D = data; programs = {};
    board = document.createElement("canvas");
    gl = board.getContext("webgl", { premultipliedAlpha: true, alpha: true, preserveDrawingBuffer: true });
    if (!gl) return;
    texture = gl.createTexture(); places = gl.createBuffer();
    const order = []; for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) { const i = y * (COLS + 1) + x; order.push(i, i + 1, i + COLS + 1, i + 1, i + COLS + 2, i + COLS + 1); }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(order), gl.STATIC_DRAW);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }
  function program(kind) {
    if (programs[kind]) return programs[kind];
    const body = !D.glsl[kind] ? "gl_FragColor = look(v) * LEVEL;" : kind.startsWith("hold_") ? "gl_FragColor = hold(v, G) * mix(1., LEVEL, G);" : "gl_FragColor = G >= 1. ? vec4(0.) : G <= 0. ? look(v) : clamp(go(v, G), 0., 1.) * mix(1., LEVEL, smoothstep(0., .25, G));";
    const p = gl.createProgram(), add = (type, text) => { const one = gl.createShader(type); gl.shaderSource(one, text); gl.compileShader(one); if (!gl.getShaderParameter(one, gl.COMPILE_STATUS)) console.error(kind, gl.getShaderInfoLog(one)); gl.attachShader(p, one); };
    add(gl.VERTEX_SHADER, "attribute vec4 a; varying vec2 v; uniform vec2 room; void main() { v = a.zw; gl_Position = vec4(a.x / room.x * 2. - 1., 1. - a.y / room.y * 2., 0., 1.); }");
    add(gl.FRAGMENT_SHADER, HEAD + (D.glsl[kind] ? D.glsl.common + D.glsl[kind] : "") + `\nvoid main() { ${body} }`);
    gl.bindAttribLocation(p, 0, "a"); gl.linkProgram(p);
    return programs[kind] = { p, at: name => gl.getUniformLocation(p, name) };
  }
  const three = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16) / 255);
  /* a moment of the mode with its colours and its angle known, as effects.settled() makes it */
  function settled(one, colour) {
    const k = D.kinds[one.kind], a = one.color === "auto" ? colour : one.color || k.color, b = one.color2 === "auto" ? colour : one.color2 || k.color2;
    return { ...one, tint: !!(a || b), a: a || b || "#ffffff", b: b || a || "#ffffff", angle: (one.angle ?? k.angle) * Math.PI / 180, ms: (k.ms || 160) * 100 / one.speed };
  }
  function room(w, h, dpr) { const x = Math.round(w * dpr), y = Math.round(h * dpr); if (board.width !== x || board.height !== y) { board.width = x; board.height = y; } gl.viewport(0, 0, x, y); room.w = w; room.h = h; }
  function picture(canvas) { gl.bindTexture(gl.TEXTURE_2D, texture); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); }
  const flat = r => (u, w) => [r.x + r.w * u, r.y + r.h * w];
  /* one frame: how, a settled moment; g, how much of it is done; where, the place of each point of the window */
  function draw(how, { g = 0, time = 0, level = 1, back = 0, where, size, seed = [.3, .7], from = [.5, .5] }) {
    const drawn = D.glsl[how.kind] ? how.kind : "plain", { p, at } = program(drawn), points = new Float32Array((COLS + 1) * (ROWS + 1) * 4);
    for (let y = 0, i = 0; y <= ROWS; y++) for (let x = 0; x <= COLS; x++) { const u = x / COLS, w = y / ROWS, [px, py] = where(u, w); points.set([px, py, u, w], i); i += 4; }
    gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, places); gl.bufferData(gl.ARRAY_BUFFER, points, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0);
    gl.uniform2f(at("room"), room.w, room.h); gl.uniform2f(at("SIZE"), size[0] * 1.6, size[1] * 1.6); gl.uniform2f(at("SEED"), ...seed); gl.uniform2f(at("START"), ...from); gl.uniform2f(at("DIR"), Math.sin(how.angle), -Math.cos(how.angle));
    gl.uniform3f(at("A"), ...three(how.a)); gl.uniform3f(at("B"), ...three(how.b));
    for (const [name, value] of [["POWER", how.power / 100], ["TINT", how.tint ? 1 : 0], ["GRAIN", 4 ** (how.grain / 50 - 1)], ["MANY", how.many / 50], ["GLOW", how.glow / 50], ["TAIL", 4 ** (how.tail / 50 - 1)], ["LEVEL", drawn === "plain" ? level : how.opacity / 100], ["T", time], ["G", g], ["BACK", back ? 1 : 0]]) gl.uniform1f(at(name), value);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawElements(gl.TRIANGLES, COLS * ROWS * 6, gl.UNSIGNED_SHORT, 0);
  }
  const centred = (r, k) => ({ x: r.x + r.w * (1 - k) / 2, y: r.y + r.h * (1 - k) / 2, w: r.w * k, h: r.h * k }), between = (a, b, k) => ({ x: mixed(a.x, b.x, k), y: mixed(a.y, b.y, k), w: mixed(a.w, b.w, k), h: mixed(a.h, b.h, k) });
  const elastic = k => k <= 0 || k >= 1 ? clamp(k) : 2 ** (-10 * k) * Math.sin((k * 10 - .75) * 2.0944) + 1, spring = k => 1 + 2.7016 * (k - 1) ** 3 + 1.7016 * (k - 1) ** 2;
  /* where the window is, and how much of it is seen, when k of it (0 to 1) is gone */
  function gone(how, r, k, back, icon) {
    const e = back ? 1 - out(1 - k) : into(k), power = how.power / 100, level = 1 - e * (1 - (how.opacity < 100 ? how.opacity / 200 : 0));
    if (D.glsl[how.kind]) return { g: mixed(k, k * k * (3 - 2 * k), .5), where: flat(r) };
    if (how.kind === "grow") return { where: flat(centred(r, 1 - (.15 + .75 * power) * e)), level };
    if (how.kind === "slide") return { where: flat({ ...r, x: r.x + Math.sin(how.angle) * r.w * (.12 + .88 * power) * e, y: r.y - Math.cos(how.angle) * r.h * (.12 + .88 * power) * e }), level };
    if (how.kind === "icon") return { where: flat(between(r, icon, e)), level };
    if (how.kind === "lamp") return { level: 1, where: (u, w) => { const down = clamp(k * 2) , y = r.y + r.h * w, far = icon.y - r.y, pull = clamp(k * 2 - 1), at = mixed(y, icon.y, clamp(pull + (1 - w) * 0)) , part = clamp((at - r.y) / far), neck = part * part * (3 - 2 * part) * down; return [mixed(r.x + r.w * u, icon.x + icon.w * u, neck), at]; } };
    return { where: flat(r), level };
  }

  // ---- the window of the small desktop, as a picture --------------------------
  const box = (e, base) => { const r = e.getBoundingClientRect(); return { x: r.left - base.left, y: r.top - base.top, w: r.width, h: r.height }; };
  async function shot(win) {
    const base = win.getBoundingClientRect(), style = getComputedStyle(win), dpr = Math.min(2, devicePixelRatio || 1), c = document.createElement("canvas"), x = c.getContext("2d"), w = win.offsetWidth, h = win.offsetHeight, bar = win.querySelector(".bar"), rim = parseFloat(style.borderTopWidth) || 0;
    c.width = w * dpr; c.height = h * dpr; x.scale(dpr, dpr);
    const signs = await Promise.all([...win.querySelectorAll(".buttons svg")].map(async one => { const e = new Image(); e.src = "data:image/svg+xml," + encodeURIComponent(one.outerHTML.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" ')); await e.decode().catch(() => 0); return [e, box(one, base)]; }));
    x.beginPath(); x.roundRect(0, 0, w, h, Math.min(parseFloat(style.borderTopLeftRadius) || 0, h / 2)); x.save(); x.clip();
    x.globalAlpha = parseFloat(style.getPropertyValue("--glass")) / 100 || 1;
    x.fillStyle = `color-mix(in srgb, ${style.getPropertyValue("--paper")} ${style.getPropertyValue("--air") || "100%"}, transparent)`; x.fillRect(0, bar.offsetHeight + rim, w, h); x.fillStyle = getComputedStyle(bar).backgroundColor; x.fillRect(0, 0, w, bar.offsetHeight + rim);
    x.fillStyle = getComputedStyle(bar).color; const face = getComputedStyle(bar.querySelector("span")); x.font = `${face.fontStyle} ${face.fontWeight} ${face.fontSize} ${face.fontFamily}`; x.textBaseline = "middle"; const words = bar.querySelector("span"), at = box(words, base); x.fillText(words.textContent, at.x, at.y + at.h / 2);
    const all = [...win.querySelectorAll("img")].map(one => [one, box(one, base)]).filter(([one, r]) => one.complete && one.naturalWidth && r.y < h && r.y + r.h > 0), top = bar.offsetHeight + rim;
    for (const [one, r] of [...all, ...signs]) { x.save(); if (one.closest?.(".grid")) { x.beginPath(); x.rect(0, top, w, h); x.clip(); } const pad = one.closest?.(".grid") ? 4 : 0; try { x.drawImage(one, r.x + pad, r.y + pad, r.w - pad * 2, r.h - pad * 2); } catch { /* a drawing that did not load */ } x.restore(); }
    x.restore();
    if (rim) { x.strokeStyle = style.borderTopColor; x.lineWidth = rim; x.beginPath(); x.roundRect(rim / 2, rim / 2, w - rim, h - rim, Math.max(0, parseFloat(style.borderTopLeftRadius) - rim / 2 || 0)); x.stroke(); }
    return c;
  }

  // ---- playing it --------------------------------------------------------------
  const frames = (ms, each, mine) => new Promise(done => { const from = performance.now(), step = now => { if (mine !== playing) return done(false); const k = clamp((now - from) / ms); each(k, (now - from) / 1000); k < 1 ? requestAnimationFrame(step) : done(true); }; requestAnimationFrame(step); });
  const pause = ms => new Promise(done => setTimeout(done, ms));
  function stage(desk) { const d = desk.getBoundingClientRect(); board.className = "fx"; if (board.parentNode !== desk) desk.append(board); room(desk.clientWidth, desk.clientHeight, Math.min(2, devicePixelRatio || 1)); return d; }
  const inside = (win, desk) => { const d = desk.getBoundingClientRect(), r = win.getBoundingClientRect(); return { x: r.left - d.left - desk.clientLeft, y: r.top - d.top - desk.clientTop, w: r.width, h: r.height }; };
  const iconOf = desk => inside(desk.querySelector(".apps > img"), desk);
  function clear(win) { board?.remove(); win.style.visibility = ""; win.classList.remove("still"); }
  /* From the window to nothing, or back. set() puts the desktop as it has to be when it is done. */
  async function go(how, win, desk, back, set) {
    const mine = ++playing, seed = [Math.random(), Math.random()];
    win.classList.add("still");
    if (back) { set?.(); win.offsetWidth; }
    const r = inside(win, desk), icon = iconOf(desk), canvas = await shot(win);
    if (mine !== playing) return false;
    stage(desk); picture(canvas); win.style.visibility = "hidden";
    const done = await frames(how.ms, (k, s) => { const one = gone(how, r, back ? 1 - k : k, back, icon); draw(how, { ...one, back, time: k * how.ms / 1000, size: [r.w, r.h], seed }); }, mine);
    if (!done) return false;
    if (!back) { set?.(); win.offsetWidth; }
    clear(win);
    return true;
  }
  /* From one size to the other. */
  async function size(how, win, desk, set) {
    if (D.glsl[how.kind]) return go(how, win, desk, true, set);
    const mine = ++playing;
    win.classList.add("still");
    const a = inside(win, desk); set(); win.offsetWidth;
    const b = inside(win, desk), canvas = await shot(win);
    if (mine !== playing) return false;
    stage(desk); picture(canvas); win.style.visibility = "hidden";
    const curve = how.kind === "bounce" ? how.power > 60 ? elastic : spring : out;
    if (await frames(how.ms, k => draw(how, { where: flat(between(a, b, curve(k))), size: [b.w, b.h] }), mine)) { clear(win); return true; }
    return false;
  }
  /* Held: the page says where it is with at(x, y), or how large with grow(w, h), until drop(). */
  async function hold(how, win, desk, grab = [.5, .05]) {
    const mine = ++playing, canvas = await shot(win);
    if (mine !== playing) return null;
    const r = inside(win, desk), points = [], power = how.power / 100, jelly = how.kind === "jelly", plain = flat(r), now = { x: 0, y: 0, w: 0, h: 0 };
    let ended = 0, last = performance.now(), since = last, finish;
    const done = new Promise(ok => { finish = ok; });
    stage(desk); picture(canvas); win.style.visibility = "hidden";
    for (let y = 0; y <= ROWS; y++) for (let x = 0; x <= COLS; x++) { const [px, py] = plain(x / COLS, y / ROWS); points.push({ u: x / COLS, w: y / ROWS, x: px, y: py, vx: 0, vy: 0, far: Math.hypot((x / COLS - grab[0]) * r.w, (y / ROWS - grab[1]) * r.h) / Math.hypot(r.w, r.h) }); }
    const goal = (u, w) => [r.x + now.x + (r.w + now.w) * u, r.y + now.y + (r.h + now.h) * w];
    const step = t => {
      if (mine !== playing) return finish(false);
      const passed = Math.min(.05, (t - last) / 1000), k = ended ? 1 - clamp((t - ended) / 180) : clamp((t - since) / 180); last = t;
      let rest = 0;
      if (jelly) for (const q of points) { const [gx, gy] = goal(q.u, q.w), stiff = 900 / (1 + q.far * (3 + 22 * power)), drag = 2 * Math.sqrt(stiff) * (.62 - .38 * power); for (let i = 0; i < 4; i++) { const d = passed / 4; q.vx += ((gx - q.x) * stiff - q.vx * drag) * d; q.vy += ((gy - q.y) * stiff - q.vy * drag) * d; q.x += q.vx * d; q.y += q.vy * d; } rest = Math.max(rest, Math.abs(gx - q.x) + Math.abs(gy - q.y) + (Math.abs(q.vx) + Math.abs(q.vy)) * .05); }
      const lift = how.kind === "lift" ? 1 + (.015 + .07 * power) * k : 1, whole = centred({ x: r.x + now.x, y: r.y + now.y, w: r.w + now.w, h: r.h + now.h }, lift);
      draw(how, { g: k, time: (t - since) / 1000, level: mixed(1, how.opacity / 100, k), size: [r.w, r.h], where: jelly ? (u, w) => { const q = points[Math.round(w * ROWS) * (COLS + 1) + Math.round(u * COLS)]; return [q.x, q.y]; } : flat(whole) });
      if (ended && k <= 0 && rest < .6) { clear(win); return finish(true); }
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
    return { at(x, y) { now.x = x; now.y = y; }, grow(w, h) { now.w = w; now.h = h; }, drop() { ended ||= performance.now(); return done; } };
  }
  function stop(win) { playing++; if (win) clear(win); }

  /* Each effect half way, small, to choose it by what it looks like. */
  function small(how, canvas, moment) {
    const w = 150, h = 96, r = { x: 25, y: 14, w: 100, h: 66 }, c = document.createElement("canvas"), icon = { x: 68, y: 88, w: 14, h: 8 };
    c.width = w * 2; c.height = h * 2;
    room(w, h, 2); picture(canvas);
    const size = [canvas.width / 2.4, canvas.height / 2.4], hold = how.kind.startsWith("hold_");
    let one = hold ? { g: 1, where: flat(r) } : { ...gone(how, r, { fade: .7, grow: .75, slide: .72, icon: .8, lamp: .55, wave: .5, tv: .4, glitch: .42, hologram: .5, melt: .62, wipe: .5, dust: .5, ice: .55, lightning: .55, blackhole: .45, ink: .42, confetti: .42, bubbles: .45, smoke: .5, flip: .5, blinds: .5, heart: .6, warp: .5, ripple: .5 }[how.kind] || .5, false, icon) };
    if (how.kind === "jelly") one = { where: (u, v) => [r.x + r.w * u + Math.sin(v * 2.6) * 13 - 6, r.y + r.h * v + Math.sin(u * 3.1 + 2) * 8] };
    if (how.kind === "lift") one = { where: flat(centred(r, 1.14)) };
    if (how.kind === "ghost") one = { where: flat(r), level: .45 };
    if (how.kind === "stretch") one = { where: (u, v) => [mixed(r.x + 20, r.x + r.w + 12, u), mixed(r.y + 14, r.y + r.h + 6, v)] };
    if (how.kind === "bounce") one = { where: (u, v) => [r.x + r.w * u + Math.sin(v * Math.PI) * (u - .5) * 26, r.y + r.h * v + Math.sin(u * Math.PI) * (v - .5) * 24] };
    draw(how, { ...one, size, time: one.g ? .5 : 0, from: [.5, .5] });
    c.getContext("2d").drawImage(board, 0, 0);
    return c;
  }
  return { start, settled, go, size, hold, stop, shot, small, pause, get on() { return !!gl; }, get playing() { return !!board?.parentNode; }, raw: { draw, room, picture, flat, board: () => board } };
}
const Motion = motion();
