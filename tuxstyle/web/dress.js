"use strict";
/* The same painting of icons/dress.py, so that the preview changes with the finger, without asking the program. */
const Dress = (() => {
  const HEX = /#[0-9a-fA-F]{6}\b|#fff\b/g, clip = v => Math.max(0, Math.min(1, v)), two = v => Math.round(v * 255).toString(16).padStart(2, "0");
  function hls(c) {
    if (c === "#fff") c = "#ffffff";
    const [r, g, b] = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16) / 255), high = Math.max(r, g, b), low = Math.min(r, g, b), l = (high + low) / 2, d = high - low;
    if (!d) return [0, l, 0];
    const s = l <= .5 ? d / (high + low) : d / (2 - high - low), rc = (high - r) / d, gc = (high - g) / d, bc = (high - b) / d;
    return [(((r === high ? bc - gc : g === high ? 2 + rc - bc : 4 + gc - rc) / 6) % 1 + 1) % 1, l, s];
  }
  function colour(h, l, s) {
    l = clip(l); s = clip(s);
    if (!s) return "#" + two(l).repeat(3);
    const m2 = l <= .5 ? l * (1 + s) : l + s - l * s, m1 = 2 * l - m2;
    return "#" + [h + 1 / 3, h, h - 1 / 3].map(x => { x = (x % 1 + 1) % 1; return two(x < 1 / 6 ? m1 + (m2 - m1) * x * 6 : x < .5 ? m2 : x < 2 / 3 ? m1 + (m2 - m1) * (2 / 3 - x) * 6 : m1); }).join("");
  }
  const shade = (c, light) => { const [h, l, s] = hls(c); return colour(h, l * light, s); };
  function ruling(svg) {
    for (const group of [[...svg.matchAll(/stop-color="(#\w+)"/g)].map(m => m[1]), svg.match(HEX) || []]) {
      const vivid = group.map(c => [c, hls(c)]).filter(([, [, l, s]]) => s > .3 && l > .15 && l < .85);
      if (vivid.length) return vivid.reduce((a, b) => b[1][2] * (1 - Math.abs(b[1][1] - .5)) > a[1][2] * (1 - Math.abs(a[1][1] - .5)) ? b : a)[0];
    }
    return "#8a99a8";
  }
  const outline = (body, border, width) => body.replace(/<(?:rect|circle|path|ellipse)\b[^>]*\/>/g, piece => {
    let t = piece.replace(/ (?:fill|stroke)-opacity="[^"]*"/g, "");
    const w = t.match(/stroke-width="([\d.]+)"/), only = t.includes('fill="none"');
    t = t.replace(/ (?:fill|stroke|stroke-width|stroke-linejoin)="[^"]*"/g, "");
    const fat = (w && piece.includes('stroke="') ? +w[1] : 0) + width * 2;
    return t.replace(/\s*\/>$/, ` fill="${only ? "none" : border}" stroke="${border}" stroke-width="${+fat.toPrecision(6)}" stroke-linejoin="round"/>`);
  });
  function dress(svg, base, tint, border, width) {
    const [H, , S] = hls(tint || ruling(svg)), grey = S < .16;
    const change = (c, ground) => {
      ground = ground || (c === "#fffffe" && base !== "colorful");
      let [h, l, s] = hls(c);
      if (tint && s > .2 && c !== "#fff") { h = H; s = (s + S) / 2; }
      if (base === "light") {
        if (ground) return colour(H, .97 - .13 * (1 - l), grey ? .12 : .75);
        if (l > .85) return colour(H, .46, Math.min(S, .75));
        if (s > .3 && l > .4) return colour(h, l, s);
        return colour(H, .62 + .25 * l, grey ? .1 : .5);
      }
      if (base === "dark") {
        if (ground) return colour(H, .075 + .10 * l, grey ? .1 : .32);
        if (l > .85) return colour(H, .70, Math.max(S, .1));
        if (s > .3 && l > .4) return colour(h, Math.max(l, .55), s);
        return colour(H, .17 + .17 * l, grey ? .1 : .45);
      }
      return colour(h, l, s);
    };
    const [, open, defs = "", body] = svg.match(/^(<svg[^>]*>)(<defs>[^]*?<\/defs>)?([^]*)<\/svg>$/);
    let made = body.replace(HEX, c => change(c, false));
    if (border) made = '<g transform="translate(1.9 1.9) scale(.94)">' + outline(body, border === "auto" ? colour(H, base === "light" ? .5 : .62, Math.max(S, .1)) : border, width) + made + "</g>";
    return open + defs.replace(/stop-color="(#\w+)"( stop-opacity)?/g, (all, c, more) => more ? all : `stop-color="${change(c, true)}"`) + made + "</svg>";
  }
  /* How round the corners are, the same of icons/corners.py: only the curves between two straight lines change. */
  const SHINE = "M8 29A11.4 11.4 0 0 1 16 26H22.6C25.6 26 27.7 25 29.6 23L31 21.6C32.3 20.3 33.8 19.6 36 19.6H48A11.4 11.4 0 0 1 57 24.2", CAP = /^M([\d.]+) ([\d.]+)H([\d.]+)A([\d.]+) \4 0 0 1 ([\d.]+) ([\d.]+)V([\d.]+)H([\d.]+)V([\d.]+)A\4 \4 0 0 1 \1 \2Z$/;
  const n = v => +v.toFixed(2) + 0, far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), STEP = { L: 2, H: 1, V: 1, C: 6, A: 7 };
  function cap(found, k) {
    const [, , top, , r0, right, , low, left] = found.map(Number), r = Math.min(r0 * k, (right - left) / 2), high = Math.min(r, low - top), cut = r - Math.sqrt(Math.max(0, r * r - (r - high) ** 2));
    return `M${n(left + r)} ${n(top)}H${n(right - r)}A${n(r)} ${n(r)} 0 0 1 ${n(right - cut)} ${n(top + high)}V${n(low)}H${n(left + cut)}V${n(top + high)}A${n(r)} ${n(r)} 0 0 1 ${n(left + r)} ${n(top)}Z`;
  }
  function pieces(d) {
    const parts = []; let here = [0, 0], start = [0, 0];
    for (const [, kind, rest] of d.matchAll(/([A-Za-z])([^A-Za-z]*)/g)) {
      const v = (rest.match(/-?\d*\.?\d+/g) || []).map(Number), last = parts.at(-1);
      if (kind === "M" && v.length === 2) { here = start = v; parts.push({ row: [], closed: false }); }
      else if (!last) return null;
      else if (kind === "Z") { if (far(here, start) > .01) last.row.push(["L", here, start, []]); last.closed = true; here = start; }
      else if (STEP[kind] && v.length && v.length % STEP[kind] === 0) for (let i = 0; i < v.length; i += STEP[kind]) {
        const one = v.slice(i, i + STEP[kind]), to = kind === "H" ? [one[0], here[1]] : kind === "V" ? [here[0], one[0]] : one.slice(-2);
        last.row.push(["HV".includes(kind) ? "L" : kind, here, to, one]); here = to;
      } else return null;
    }
    return parts;
  }
  function corner([, a, b], one, [, c, d]) {
    const lu = far(a, b), lw = far(c, d);
    if (lu < .01 || lw < .01) return null;
    const u = [(b[0] - a[0]) / lu, (b[1] - a[1]) / lu], w = [(d[0] - c[0]) / lw, (d[1] - c[1]) / lw], cross = u[0] * w[1] - u[1] * w[0], turn = Math.acos(Math.max(-1, Math.min(1, u[0] * w[0] + u[1] * w[1])));
    if (!(turn > .2 && turn < 2.7)) return null;
    const t = ((c[0] - b[0]) * w[1] - (c[1] - b[1]) * w[0]) / cross, v = [b[0] + u[0] * t, b[1] + u[1] * t], s = (c[0] - v[0]) * w[0] + (c[1] - v[1]) * w[1];
    if (t < .05 || s < .05 || !(t / s > .5 && t / s < 2)) return null;
    if (one[0] === "A") { const part = one[3][0] / ((t + s) / 2 / Math.tan(turn / 2)); return part > .6 && part < 1.6 && (one[3][4] === 1) === (cross > 0) ? [v, t, s] : null; }
    const off = (x, y, p, way) => Math.abs((x - p[0]) * way[1] - (y - p[1]) * way[0]);
    return off(one[3][0], one[3][1], b, u) < .9 && off(one[3][2], one[3][3], c, w) < .9 ? [v, t, s] : null;
  }
  function path(d, k) {
    const parts = pieces(d);
    if (!parts) return d;
    let out = "", touched = false;
    for (const { row, closed } of parts) {
      const m = row.length, found = {}, factor = {}, turnTo = i => (i + m) % m;
      row.forEach((one, i) => { if ("CA".includes(one[0]) && (closed || i > 0 && i < m - 1) && m > 2 && row[turnTo(i - 1)][0] === "L" && row[turnTo(i + 1)][0] === "L") { const c = corner(row[turnTo(i - 1)], one, row[turnTo(i + 1)]); if (c) { found[i] = c; factor[i] = k; } } });
      if (k > 1) row.forEach((one, i) => {
        if (one[0] !== "L") return;
        const first = turnTo(i - 1), second = turnTo(i + 1), before = found[first]?.[2] || 0, after = found[second]?.[1] || 0;
        if (before + after) { const most = Math.max(1, (far(one[1], one[2]) + before + after) / (before + after)); for (const other of [first, second]) if (found[other]) factor[other] = Math.min(factor[other], most); }
      });
      const near = (i, p) => p.map((x, j) => found[i][0][j] + (x - found[i][0][j]) * factor[i]), ends = row.map((one, i) => found[i] ? [near(i, one[1]), near(i, one[2])] : [one[1], one[2]]);
      for (const i of Object.keys(found).map(Number)) { touched = true; ends[turnTo(i - 1)][1] = ends[i][0]; ends[turnTo(i + 1)][0] = ends[i][1]; }
      out += row.length ? `M${n(ends[0][0][0])} ${n(ends[0][0][1])}` : "";
      row.forEach((one, i) => {
        const [x, y] = ends[i][1], part = factor[i] ?? 1;
        if (one[0] === "L" || found[i] && factor[i] < .001) out += `L${n(x)} ${n(y)}`;
        else if (one[0] === "A") out += `A${n(one[3][0] * part)} ${n(one[3][1] * part)} ${n(one[3][2])} ${one[3][3]} ${one[3][4]} ${n(x)} ${n(y)}`;
        else out += "C" + [0, 2].map(j => found[i] ? near(i, one[3].slice(j, j + 2)) : one[3].slice(j, j + 2)).concat([[x, y]]).map(p => p.map(n).join(" ")).join(" ");
      });
      out += closed ? "Z" : "";
    }
    return touched ? out : d;
  }
  const rounds = new Map();
  function rounded(svg, part) {
    if (part == null || part === 100) return svg;
    const key = part + svg, k = Math.max(0, Math.min(200, part)) / 100;
    if (rounds.has(key)) return rounds.get(key);
    let made = svg.replace(/<rect\b[^>]*\/>/g, box => {
      const side = Object.fromEntries([...box.matchAll(/ (width|height|rx)="([\d.]+)"/g)].map(m => [m[1], +m[2]]));
      return Object.keys(side).length === 3 ? box.replace(/ rx="[\d.]+"/, ` rx="${n(Math.min(side.rx * k, side.width / 2, side.height / 2))}"`) : box;
    }).replace(/<path d="([^"]*)"[^>]*\/>/g, (all, d) => { if (all.includes('fill="none"') || !all.includes("fill=")) return all; const found = d.match(CAP); return all.replace(d, () => found ? cap(found, k) : path(d, k)); });
    made = made.replace(SHINE, () => path(`M${n(4 + 12 * Math.min(k, 1.27))} 26H22.6C25.6 26 27.7 25 29.6 23L31 21.6C32.3 20.3 33.8 19.6 36 19.6H${n(60 - 12 * Math.min(k, 1.5))}`, k));
    if (rounds.size > 800) rounds.clear();
    rounds.set(key, made);
    return made;
  }
  const FOLDER = "#3daee9", LIGHTS = [.62, 1.16, .93];
  /* main: the drawing has the colour of the folders, that the person may have changed */
  function icon(svg, main, m) {
    if (main && m.folder !== FOLDER) LIGHTS.forEach(light => { svg = svg.replaceAll(shade(FOLDER, light), shade(m.folder, light)); });
    return faint(dress(rounded(svg, m.icons_r), m.base, m.tint, m.border, m.width), m);
  }
  const frame = m => { const c = m.tint || (m.base === "colorful" ? "#dfe6ee" : m.folder); return dress(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${shade(c, 1.16)}"/><stop offset="1" stop-color="${shade(c, .93)}"/></linearGradient></defs><rect x="4" y="4" width="56" height="56" rx="${n(17 * Math.min(28 / 17, (m.icons_r ?? 100) / 100))}" fill="url(#f)"/></svg>`, m.base, m.tint, m.border, m.width); };
  const faint = (svg, m) => (m.icons_o ?? 100) >= 100 ? svg : svg.replace(/^(<svg[^>]*>)([^]*)<\/svg>$/, `$1<g opacity="${m.icons_o / 100}">$2</g></svg>`);
  const mine = m => m.tint || (m.border && m.border !== "auto" ? m.border : "") || m.folder;
  /* the frame of the programs as the person wants it, the same of icons.frame() */
  function plate(m) {
    if (!m.plate && !m.plate_e && m.plate_o == null && m.plate_w == null && m.plate_r == null) return frame(m);
    const own = mine(m), ground = { none: "none", auto: own, "": { dark: shade(own, .24), light: shade(own, 1.75) }[m.base] || m.tint || "#dfe6ee" }[m.plate || ""] || m.plate, edge = { none: "", auto: own, "": m.border === "auto" ? own : m.border || "" }[m.plate_e || ""] ?? m.plate_e, wide = edge ? m.plate_w || m.width : 0;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect x="${4 + wide / 2}" y="${4 + wide / 2}" width="${56 - wide}" height="${56 - wide}" rx="${Math.max(0, (m.plate_r ?? Math.min(28, 17 * (m.icons_r ?? 100) / 100)) - wide / 2)}" fill="${ground}" fill-opacity="${(m.plate_o ?? 100) / 100}"${edge ? ` stroke="${edge}" stroke-width="${wide}"` : ""}/></svg>`;
  }
  const framed = (m, picture, side = 56 * (m.plate_s ?? 64) / 100) => faint(plate(m).replace("<svg ", '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ').replace("</svg>", `<image x="${32 - side / 2}" y="${32 - side / 2}" width="${side}" height="${side}" xlink:href="${picture}"/></svg>`), m);
  return { icon, framed, shade, hls, dress, rounded };
})();
