// The effects of the windows. The same text runs in KWin, over the real window, and in the page, over the one of the small desktop.
// Each effect is go(p, g): p is the place in the window, from 0 to 1 with y down; g goes from 0, the window is there, to 1, it is gone.
// The ones that stay while a window is dragged are hold(p, k): k goes from 0 to 1 when the dragging starts.
// Around them: look(p) is the window, premultiplied; SIZE in pixels; T in seconds; A and B the two colours; POWER from 0 to 1; DIR where it goes.

//# common
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hash2(vec2 p) { return vec2(hash(p), hash(p + 71.7)); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { return noise(p) * .57 + noise(p * 2.1 + 17.) * .29 + noise(p * 4.3 + 41.) * .14; }
float along(vec2 p) { return dot(p - .5, DIR) / (abs(DIR.x) + abs(DIR.y)) + .5; }
float across(vec2 p) { return dot(p - .5, vec2(-DIR.y, DIR.x)) / (abs(DIR.x) + abs(DIR.y)) + .5; }
vec4 over(vec4 a, vec4 b) { return a + b * (1. - a.a); }
vec4 lit(vec4 c, vec3 colour, float k) { k = clamp(k, 0., 1.); return vec4(min(c.rgb + colour * k, vec3(max(c.a, k))), max(c.a, k)); }
float solid(vec2 p) { return smoothstep(.28, .36, look(p).a); }  // the window itself, without its shadow
float rim(vec2 p) { vec2 e = min(p, 1. - p); return smoothstep(0., .04, min(e.x, e.y)); }  // what is painted around the window ends softly
float luma(vec3 c) { return dot(c, vec3(.3, .59, .11)); }

//# fire
vec4 go(vec2 p, float g) {
  vec2 q = p * SIZE / 64.;
  float w = .10 + .24 * POWER, n = fbm(q * .8 - DIR * T * 1.4 + SEED * 9.), d = along(p) - mix(-w * 1.3, 1. + w * 1.6, g) + (n - .5) * w * 1.4;
  vec4 c = look(p) * smoothstep(0., .012, d);
  c.rgb *= mix(.12, 1., smoothstep(0., w * .55, d));
  float heat = smoothstep(-w * (.5 + n * 1.3), 0., d) * (1. - smoothstep(0., w * .3, d)) * (.35 + 1.15 * fbm(q * vec2(1.9) - DIR * T * 3.2 + SEED));
  vec3 flame = mix(mix(B, A, smoothstep(.18, .55, heat)), vec3(1., .96, .8), smoothstep(.72, 1.15, heat));
  float k = smoothstep(.1, .5, heat) * rim(p);
  float spark = step(.988, hash(floor(q * 14. - DIR * T * 22.))) * smoothstep(-w * 2.6, -w * .4, d) * step(d, 0.) * rim(p);
  return lit(over(vec4(flame * k, k), c), A, spark);
}

//# burn
vec4 go(vec2 p, float g) {
  vec2 q = p * SIZE / 80., r = (p - START) * SIZE;
  float far = length(max(START, 1. - START) * SIZE), w = .05 + .12 * POWER, n = fbm(q + SEED * 9.);
  float d = length(r) / far - mix(-.25 - w, 1.25 + w, g) + (n - .5) * (.25 + .5 * POWER) * (1. - .5 * g);
  vec4 c = look(p + (n - .5) * .03 * (1. - smoothstep(0., w * 2., d))) * step(0., d);
  c.rgb *= mix(.08, 1., smoothstep(0., w * 1.3, d));
  float ember = solid(p) * (1. - smoothstep(0., w * .35, abs(d))) * (.55 + .8 * noise(q * 3. - T * 2.));
  float haze = smoothstep(-w * 5., -w * .3, d) * step(d, 0.) * fbm(q * 1.2 + vec2(0., T * .9)) * .55 * solid(p);
  float ash = step(.985, hash(floor(p * SIZE / 3.) + floor(T * 9.))) * haze * 1.6;
  c = over(vec4(B * .22, 1.) * haze, c);
  return lit(lit(c, mix(B, A, clamp(ember, 0., 1.)), ember), A, ash);
}

//# dust
vec4 go(vec2 p, float g) {
  float n = fbm(p * SIZE / 120. + SEED * 7.), life = clamp(g * 1.8 - along(p) * .65 - n * .15, 0., 1.);
  vec2 wind = DIR * .45 + (vec2(noise(p * SIZE / 46. + 3.), noise(p * SIZE / 46. + 29.)) - .5) * .7, s = p - wind * life * life * (.25 + POWER);
  float left = clamp(g * 1.8 - along(s) * .65 - n * .15, 0., 1.), grain = hash(floor(s * SIZE / 3.));
  vec4 c = look(s) * step(left, grain * .999) * (1. - smoothstep(.75, 1., life));
  return vec4(mix(c.rgb, A * c.a, left * .6 * TINT), c.a);
}

//# pixels
vec4 go(vec2 p, float g) {
  float size = 1. + floor((14. + 90. * POWER) * smoothstep(0., .65, g) / 3.) * 3.;
  vec2 cell = floor(p * SIZE / size), middle = (cell + .5) * size / SIZE;
  vec4 c = size < 2. ? look(p) : look(clamp(middle, .001, .999));
  float h = hash(cell + floor(SEED * 90.)), gone = smoothstep(.3, .98, g);
  c = vec4(mix(c.rgb, A * c.a, smoothstep(gone - .25, gone, 1. - h) * TINT * step(.3, g) * .8), c.a);
  return c * step(gone, h * .985);
}

//# wave
vec4 go(vec2 p, float g) {
  vec2 side = vec2(-DIR.y, DIR.x);
  float a = along(p), swell = g * (.02 + .10 * POWER);
  vec2 s = p + side * sin(a * 16. - T * 13.) * swell + DIR * cos(a * 11. - T * 9.) * swell * .4;
  float crest = (.5 + .5 * sin(a * 16. - T * 13. + 1.2)) * g;
  vec4 c = look(s);
  c.rgb += c.a * mix(B, A, crest) * crest * .35 * TINT;
  return c * (1. - smoothstep(.35, 1., g + (a - .5) * .5 * g));
}

//# glitch
vec4 go(vec2 p, float g) {
  float tick = floor(T * 16.), row = floor(p.y * SIZE.y / (6. + 26. * hash(vec2(floor(p.y * 9.), tick)))), on = step(hash(vec2(row, tick)), g * 1.5);
  float jump = (hash(vec2(row + 9., tick)) - .5) * on * (.06 + .5 * POWER) * (.3 + g), split = (.004 + .022 * POWER) * smoothstep(0., .25, g);
  vec4 l = look(p + vec2(jump - split, 0.)), m = look(p + vec2(jump, 0.)), r = look(p + vec2(jump + split, 0.));
  vec4 c = vec4(m.rgb * .4 + A * luma(l.rgb) * .75 + B * luma(r.rgb) * .75, max(m.a, max(l.a, r.a) * .7));
  c = mix(m, c, smoothstep(0., .15, g));
  c.rgb = min(c.rgb, vec3(c.a));
  c = lit(c, mix(A, B, hash(vec2(row, 3.))), step(.965, hash(vec2(row, tick + 5.))) * smoothstep(.05, .3, g) * (1. - g) * m.a);
  return c * step(smoothstep(.45, 1., g) * 1.01, hash(vec2(floor(p.y * SIZE.y / 9.), floor(T * 9.))) * .99 + .005);
}

//# tv
vec4 go(vec2 p, float g) {
  float shut = smoothstep(0., .55, g), end = smoothstep(.55, 1., g), high = mix(1., 2.5 / SIZE.y, shut), wide = mix(1., 0., end);
  vec2 s = (p - .5) / vec2(max(wide, .0005), high) + .5;
  vec4 c = look(s);
  c.rgb = mix(c.rgb, A * c.a + (1. - A) * c.a * .85, smoothstep(.15, .5, g));
  float inside = smoothstep(wide * .5 + .02, wide * .5 - .02, abs(p.x - .5)), beam = exp(-abs(p.y - .5) * SIZE.y / (5. + 22. * POWER)) * inside * smoothstep(.3, .55, g) * (1. - smoothstep(.88, 1., g));
  c.rgb *= 1. - .25 * smoothstep(0., .2, g) * step(.5, fract(s.y * SIZE.y / 6.));
  return lit(c, A, beam);
}

//# portal
vec4 go(vec2 p, float g) {
  vec2 v = (p - .5) * SIZE / min(SIZE.x, SIZE.y);
  float most = length(SIZE / min(SIZE.x, SIZE.y)) * .5, r = length(v), hole = most * 1.15 * (1. - smoothstep(0., 1., g)), turn = g * g * (2. + 9. * POWER) * (1. - r / most);
  vec2 s = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * v / max(1. - g * .75, .05);
  float angle = atan(v.y, v.x), curl = noise(vec2(angle * 2.5 + r * 9. - T * 7., r * 5.) + SEED * 5.) * .5 + .5 * (.5 + .5 * sin(angle * 3. + r * 26. - T * 14.));
  vec4 c = look(s * min(SIZE.x, SIZE.y) / SIZE + .5) * smoothstep(hole, hole - .02, r);
  float ring = exp(-abs(r - hole) * (9. - 4. * POWER)) * smoothstep(0., .2, g) * smoothstep(1., .8, g) * rim(p);
  return lit(c, mix(B, A, curl), ring * (.35 + .9 * curl) * smoothstep(.15, .5, ring + curl * .3));
}

//# hexagons
vec4 hexagon(vec2 u) { vec2 s = vec2(1., 1.7320508); vec4 c = floor(vec4(u, u - vec2(.5, 1.)) / s.xyxy) + .5, h = vec4(u - c.xy * s, u - (c.zw + .5) * s); return dot(h.xy, h.xy) < dot(h.zw, h.zw) ? vec4(h.xy, c.xy) : vec4(h.zw, c.zw + 9.73); }
vec4 go(vec2 p, float g) {
  float size = 34. + 80. * POWER;
  vec4 h = hexagon(p * SIZE / size);
  float life = clamp((g * 1.75 - along(p) * .45 - hash(h.zw) * .3) , 0., 1.), edge = max(dot(abs(h.xy), vec2(.5, .8660254)), abs(h.x)), keep = .5 * (1. - smoothstep(.35, 1., life)) + .012;
  vec4 c = look(p) * step(edge, keep) * step(life, .999);
  float band = smoothstep(.09, 0., abs(edge - min(keep, .47))) * smoothstep(0., .18, life) * (1. - smoothstep(.7, 1., life)), there = solid(p);
  c.rgb = mix(c.rgb, B * c.a, smoothstep(.05, .5, life) * .55);
  return lit(c, A, band * there);
}

//# hologram
vec4 go(vec2 p, float g) {
  float a = along(p), f = g * 1.75 - .1, beam = exp(-abs(a - f) * (60. - 35. * POWER)) * smoothstep(0., .06, g), done = smoothstep(a, a + .06, f), gone = smoothstep(a + .2, a + .62, f);
  float line = .55 + .45 * step(.45, fract(p.y * SIZE.y / 5. + T * 3.)), blink = .8 + .2 * hash(vec2(floor(T * 24.), 1.));
  vec4 c = look(p + vec2((hash(vec2(floor(p.y * SIZE.y / 5.), floor(T * 20.))) - .5) * .03 * done * POWER, 0.));
  vec3 ghost = mix(B, A, luma(c.rgb) + .25) * (.35 + luma(c.rgb)) * line * blink * c.a;
  c = vec4(mix(c.rgb, ghost, done), c.a * mix(1., .72 * line, done)) * (1. - gone);
  return lit(c, A, beam * solid(p));
}

//# wipe
vec4 go(vec2 p, float g) {
  float soft = .004 + .3 * POWER, d = along(p) - mix(-.02 - soft, 1.02, g);
  vec4 c = look(p);
  return lit(c * smoothstep(0., soft, d), A, exp(-abs(d) * 70.) * solid(p) * smoothstep(0., .05, g) * smoothstep(1., .95, g) * TINT);
}

//# melt
vec4 go(vec2 p, float g) {
  float lane = across(p) * abs(dot(SIZE, abs(DIR.yx))), late = noise(vec2(floor(lane / 4.) / (5. + 14. * POWER), SEED.x * 50.)) * .55 + hash(vec2(floor(lane / 4.), 2.)) * .12;
  float fall = max(0., g * 1.7 - late);
  vec4 c = look(p - DIR * fall * fall * 1.9);
  c.rgb = mix(c.rgb, A * c.a, clamp(fall, 0., 1.) * .5 * TINT);
  return c * (1. - smoothstep(.85, 1., g));
}

//# shatter
vec3 shard(vec2 q) { vec2 i = floor(q), best = vec2(0.); float d = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(float(x), float(y)), o = c + .15 + .7 * hash2(c + floor(SEED * 40.)); float m = dot(q - o, q - o); if (m < d) { d = m; best = o; } } return vec3(best, sqrt(d)); }
vec4 go(vec2 p, float g) {
  float size = 46. + 110. * POWER;
  vec2 q = p * SIZE / size;
  vec3 s = shard(q);
  vec2 home = s.xy * size / SIZE;
  float life = clamp(g * 1.9 - length((home - START) * SIZE) / length(max(START, 1. - START) * SIZE) * .75 - hash(s.xy) * .12, 0., 1.), turn = life * life * (hash(s.xy + 5.) - .5) * 5., big = 1. - life * life;
  vec2 v = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * (q - s.xy) / max(big, .02), at = s.xy + v;
  float same = step(length(shard(at).xy - s.xy), .001), crack = 0.;
  vec3 near = shard(at + normalize(v + .0001) * .07);
  crack = step(.001, length(near.xy - s.xy)) * smoothstep(0., .1, life);
  vec4 c = look(at * size / SIZE) * same * (1. - smoothstep(.7, 1., life));
  c.rgb += c.a * (hash(s.xy + 8.) - .4) * .3 * smoothstep(0., .3, life);
  return lit(clamp(c, 0., 1.), A, crack * smoothstep(.28, .36, c.a) * .8);
}

//# rain
float sign5(vec2 v, vec2 id) { vec2 b = floor(v * vec2(4., 6.)); return b.x < 3. && b.y < 5. ? step(.45, hash(b + id * 7.3)) : 0.; }
vec4 go(vec2 p, float g) {
  vec2 cell = vec2(9., 14.) * (1. + POWER * .9), q = p * SIZE / cell, id = floor(q);
  float speed = .75 + .6 * hash(vec2(id.x, 4.) + SEED), head = g * 1.9 * speed - .05 * hash(vec2(id.x, 8.)), d = head - (id.y + .5) * cell.y / SIZE.y, trail = clamp(1. - d / .42, 0., 1.) * step(0., d) * smoothstep(0., .04, g);
  vec4 c = look(p) * step(d, 0.), under = look(p);
  c = over(c, vec4(under.rgb * .25, under.a * .6) * trail);
  float drop = sign5(fract(q), id + floor(T * 6. + hash(id) * 6.)) * trail * solid(p);
  return lit(c, mix(mix(B, A, trail), vec3(1.), smoothstep(.93, 1., trail)), drop * (1. - smoothstep(.92, 1., g)));
}

//# hold_wave
vec4 hold(vec2 p, float k) {
  float a = along(p);
  vec4 c = look(p + vec2(-DIR.y, DIR.x) * sin(a * 14. - T * 8.) * (.003 + .018 * POWER) * k * smoothstep(0., .1, min(p.x, 1. - p.x)) * smoothstep(0., .1, min(p.y, 1. - p.y)));
  c.rgb += c.a * mix(B, A, .5 + .5 * sin(a * 14. - T * 8.)) * (.5 + .5 * sin(a * 14. - T * 8. + 1.)) * .3 * k * TINT;
  return clamp(c, 0., 1.);
}

//# hold_glitch
vec4 hold(vec2 p, float k) {
  float tick = floor(T * 12.), row = floor(p.y * SIZE.y / 22.), on = step(hash(vec2(row, tick)), .10 + .25 * POWER) * k, split = (.002 + .012 * POWER) * k, jump = (hash(vec2(row, tick + 3.)) - .5) * .14 * POWER * on;
  vec4 l = look(p + vec2(jump - split, 0.)), m = look(p + vec2(jump, 0.)), r = look(p + vec2(jump + split, 0.));
  vec3 parted = m.rgb * .45 + A * luma(l.rgb) * .7 + B * luma(r.rgb) * .7;
  return vec4(min(mix(m.rgb, parted, k * (.35 + .65 * on)), vec3(m.a)), m.a);
}

//# hold_hologram
vec4 hold(vec2 p, float k) {
  vec4 c = look(p);
  float line = .6 + .4 * step(.45, fract(p.y * SIZE.y / 5. + T * 3.)), sweep = exp(-abs(fract(along(p) - T * .45) - .5) * 30.), much = k * (.35 + .65 * POWER);
  vec3 ghost = mix(B, A, luma(c.rgb) + .2) * (.4 + luma(c.rgb)) * line;
  return vec4(min(mix(c.rgb, ghost * c.a, much) + A * sweep * .5 * k * c.a, vec3(c.a)), c.a) * mix(1., .82, much);
}

//# hold_shine
vec4 hold(vec2 p, float k) {
  vec4 c = look(p);
  float at = fract(along(p) * .6 - T * .8 + .4), band = exp(-abs(at - .5) * (26. - 18. * POWER));
  return vec4(min(c.rgb + mix(B, A, smoothstep(.3, .7, at)) * band * k * .75 * c.a, vec3(c.a)), c.a);
}
