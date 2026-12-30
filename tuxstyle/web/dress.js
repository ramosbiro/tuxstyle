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
  const FOLDER = "#3daee9", LIGHTS = [.62, 1.16, .93];
  /* main: the drawing has the colour of the folders, that the person may have changed */
  function icon(svg, main, m) {
    if (main && m.folder !== FOLDER) LIGHTS.forEach(light => { svg = svg.replaceAll(shade(FOLDER, light), shade(m.folder, light)); });
    return dress(svg, m.base, m.tint, m.border, m.width);
  }
  const frame = m => { const c = m.tint || (m.base === "colorful" ? "#dfe6ee" : m.folder); return dress(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${shade(c, 1.16)}"/><stop offset="1" stop-color="${shade(c, .93)}"/></linearGradient></defs><rect x="4" y="4" width="56" height="56" rx="17" fill="url(#f)"/></svg>`, m.base, m.tint, m.border, m.width); };
  const framed = (m, picture) => frame(m).replace("<svg ", '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ').replace("</svg>", `<image x="14" y="14" width="36" height="36" xlink:href="${picture}"/></svg>`);
  return { icon, framed, shade, hls, dress };
})();
