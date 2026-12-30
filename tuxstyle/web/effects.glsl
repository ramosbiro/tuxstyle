// The effects of the windows. The same text runs in KWin, over the real window, and in the page, over the one of the small desktop.
// Each effect is go(p, g): p is the place in the window, from 0 to 1 with y down; g goes from 0, the window is there, to 1, it is gone.
// The ones that stay while a window is dragged are hold(p, k): k goes from 0 to 1 when the dragging starts.
// Around them: look(p) is the window, premultiplied; SIZE in pixels; T in seconds; A and B the two colours; POWER from 0 to 1; DIR where it goes; BACK 1 when the window comes, 0 when it goes.
// GRAIN is the size of the pieces and TAIL a length, from a quarter to 4 times; MANY how much there is and GLOW the light, from 0 to 2. All of them are 1 when nobody touches them.

//# common
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hash2(vec2 p) { return vec2(hash(p), hash(p + 71.7)); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { return noise(p) * .57 + noise(p * 2.1 + 17.) * .29 + noise(p * 4.3 + 41.) * .14; }
float along(vec2 p) { return dot(p - .5, DIR) / (abs(DIR.x) + abs(DIR.y)) + .5; }
float front(vec2 p) { return mix(along(p), 1. - along(p), BACK); }  // the same way when the window goes and when it comes
float across(vec2 p) { return dot(p - .5, vec2(-DIR.y, DIR.x)) / (abs(DIR.x) + abs(DIR.y)) + .5; }
vec4 over(vec4 a, vec4 b) { return a + b * (1. - a.a); }
vec4 lit(vec4 c, vec3 colour, float k) { k = clamp(k, 0., 1.); return vec4(min(c.rgb + colour * k, vec3(max(c.a, k))), max(c.a, k)); }
float solid(vec2 p) { return smoothstep(.28, .36, look(p).a); }  // the window itself, without its shadow
float rim(vec2 p) { vec2 e = min(p, 1. - p); return smoothstep(0., .04, min(e.x, e.y)); }  // what is painted around the window ends softly
float luma(vec3 c) { return dot(c, vec3(.3, .59, .11)); }
vec3 shine(vec3 c) { return clamp(c * GLOW + max(GLOW - 1., 0.) * .25, 0., 1.); }
vec3 rainbow(float h) { return .5 + .5 * cos(6.28318 * (h + vec3(0., .33, .67))); }
mat2 turned(float a) { return mat2(cos(a), -sin(a), sin(a), cos(a)); }

//# fire
vec4 go(vec2 p, float g) {
  vec2 q = p * SIZE / (64. * GRAIN);
  float w = (.10 + .24 * POWER) * sqrt(TAIL), n = fbm(q * .8 - DIR * T * 1.4 + SEED * 9.), d = along(p) - mix(-w * 1.3, 1. + w * 1.6, g) + (n - .5) * w * 1.4;
  vec4 c = look(p) * smoothstep(0., .012, d);
  c.rgb *= mix(.12, 1., smoothstep(0., w * .55, d));
  float heat = smoothstep(-w * (.5 + n * 1.3), 0., d) * (1. - smoothstep(0., w * .3, d)) * (.35 + 1.15 * fbm(q * vec2(1.9) - DIR * T * 3.2 + SEED));
  vec3 flame = mix(mix(B, A, smoothstep(.18, .55, heat)), vec3(1., .96, .8), smoothstep(.72, 1.15, heat));
  float k = smoothstep(.1, .5, heat) * rim(p);
  float spark = step(1. - .012 * MANY, hash(floor(q * 14. - DIR * T * 22.))) * smoothstep(-w * 2.6, -w * .4, d) * step(d, 0.) * rim(p);
  return lit(over(vec4(shine(flame) * k, k), c), A, spark);
}

//# burn
vec4 go(vec2 p, float g) {
  vec2 q = p * SIZE / (80. * GRAIN), r = (p - START) * SIZE;
  float far = length(max(START, 1. - START) * SIZE), w = .05 + .12 * POWER, n = fbm(q + SEED * 9.);
  float d = length(r) / far - mix(-.25 - w, 1.25 + w, g) + (n - .5) * (.25 + .5 * POWER) * (1. - .5 * g);
  vec4 c = look(p + (n - .5) * .03 * (1. - smoothstep(0., w * 2., d))) * step(0., d);
  c.rgb *= mix(.08, 1., smoothstep(0., w * 1.3, d));
  float ember = solid(p) * (1. - smoothstep(0., w * .35, abs(d))) * (.55 + .8 * noise(q * 3. - T * 2.));
  float haze = smoothstep(-w * 5., -w * .3, d) * step(d, 0.) * fbm(q * 1.2 + vec2(0., T * .9)) * .55 * MANY * solid(p);
  haze = min(haze, .9);
  float ash = step(.985, hash(floor(p * SIZE / 3.) + floor(T * 9.))) * haze * 1.6;
  c = over(vec4(B * .22, 1.) * haze, c);
  return lit(lit(c, mix(B, A, clamp(ember, 0., 1.)), ember * GLOW), A, ash);
}

//# dust
vec4 go(vec2 p, float g) {
  float n = fbm(p * SIZE / 120. + SEED * 7.), life = clamp(g * 1.8 - along(p) * .65 - n * .15, 0., 1.);
  vec2 wind = DIR * .45 + (vec2(noise(p * SIZE / 46. + 3.), noise(p * SIZE / 46. + 29.)) - .5) * .7, s = p - wind * life * life * (.25 + POWER);
  float left = clamp(g * 1.8 - along(s) * .65 - n * .15, 0., 1.), grain = hash(floor(s * SIZE / max(1., 3. * GRAIN)));
  vec4 c = look(s) * step(left, grain * .999) * (1. - smoothstep(.75, 1., life));
  return vec4(mix(c.rgb, A * c.a, left * .6 * TINT), c.a);
}

//# pixels
vec4 go(vec2 p, float g) {
  float size = 1. + floor(59. * GRAIN * smoothstep(0., .65, g) / 3.) * 3.;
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
  vec2 s = p + side * sin(a * 16. / GRAIN - T * 13.) * swell + DIR * cos(a * 11. / GRAIN - T * 9.) * swell * .4;
  float crest = (.5 + .5 * sin(a * 16. / GRAIN - T * 13. + 1.2)) * g;
  vec4 c = look(s);
  c.rgb += c.a * mix(B, A, crest) * crest * .35 * GLOW * TINT;
  return c * (1. - smoothstep(.35, 1., g + (front(p) - .5) * .5 * g));
}

//# glitch
vec4 go(vec2 p, float g) {
  float tick = floor(T * 16.), row = floor(p.y * SIZE.y / ((6. + 26. * hash(vec2(floor(p.y * 9.), tick))) * GRAIN)), on = step(hash(vec2(row, tick)), g * 1.5 * MANY);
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
  float inside = smoothstep(wide * .5 + .02, wide * .5 - .02, abs(p.x - .5)), beam = exp(-abs(p.y - .5) * SIZE.y / (5. + 22. * POWER)) * GLOW * inside * smoothstep(.3, .55, g) * (1. - smoothstep(.88, 1., g));
  c.rgb *= 1. - .25 * smoothstep(0., .2, g) * step(.5, fract(s.y * SIZE.y / (6. * GRAIN)));
  return lit(c, A, beam);
}

//# portal
vec4 go(vec2 p, float g) {
  vec2 v = (p - .5) * SIZE / min(SIZE.x, SIZE.y);
  float most = length(SIZE / min(SIZE.x, SIZE.y)) * .5, r = length(v), hole = most * 1.15 * (1. - smoothstep(0., 1., g)), turn = g * g * (2. + 9. * POWER) * (1. - r / most);
  vec2 s = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * v / max(1. - g * .75, .05);
  float angle = atan(v.y, v.x), curl = noise(vec2(angle * 2.5 + r * 9. - T * 7., r * 5.) + SEED * 5.) * .5 + .5 * (.5 + .5 * sin(angle * 3. + r * 26. - T * 14.));
  vec4 c = look(s * min(SIZE.x, SIZE.y) / SIZE + .5) * smoothstep(hole, hole - .02, r);
  float ring = exp(-abs(r - hole) * 7. / TAIL) * GLOW * smoothstep(0., .2, g) * smoothstep(1., .8, g) * rim(p);
  return lit(c, mix(B, A, curl), ring * (.35 + .9 * curl) * smoothstep(.15, .5, ring + curl * .3));
}

//# hexagons
vec4 hexagon(vec2 u) { vec2 s = vec2(1., 1.7320508); vec4 c = floor(vec4(u, u - vec2(.5, 1.)) / s.xyxy) + .5, h = vec4(u - c.xy * s, u - (c.zw + .5) * s); return dot(h.xy, h.xy) < dot(h.zw, h.zw) ? vec4(h.xy, c.xy) : vec4(h.zw, c.zw + 9.73); }
vec4 go(vec2 p, float g) {
  float size = 74. * GRAIN;
  vec4 h = hexagon(p * SIZE / size);
  float life = clamp((g * (1.45 + .6 * POWER) - front(p) * .45 - hash(h.zw) * .6 * POWER), 0., 1.), edge = max(dot(abs(h.xy), vec2(.5, .8660254)), abs(h.x)), keep = .5 * (1. - smoothstep(.35, 1., life)) + .012;
  vec4 c = look(p) * step(edge, keep) * step(life, .999);
  float band = smoothstep(.09, 0., abs(edge - min(keep, .47))) * smoothstep(0., .18, life) * (1. - smoothstep(.7, 1., life)), there = solid(p);
  c.rgb = mix(c.rgb, B * c.a, smoothstep(.05, .5, life) * .55);
  return lit(c, A, band * there * GLOW);
}

//# hologram
vec4 go(vec2 p, float g) {
  float a = front(p), f = g * 1.75 - .1, beam = exp(-abs(a - f) * (60. - 35. * POWER)) * smoothstep(0., .06, g), done = smoothstep(a, a + .06, f), gone = smoothstep(a + .2, a + .62, f);
  float line = .55 + .45 * step(.45, fract(p.y * SIZE.y / (5. * GRAIN) + T * 3.)), blink = .8 + .2 * hash(vec2(floor(T * 24.), 1.));
  vec4 c = look(p + vec2((hash(vec2(floor(p.y * SIZE.y / 5.), floor(T * 20.))) - .5) * .03 * done * POWER, 0.));
  vec3 ghost = mix(B, A, luma(c.rgb) + .25) * (.35 + luma(c.rgb)) * line * blink * c.a;
  c = vec4(mix(c.rgb, ghost, done), c.a * mix(1., .72 * line, done)) * (1. - gone);
  return lit(c, A, beam * GLOW * solid(p));
}

//# wipe
vec4 go(vec2 p, float g) {
  float soft = .004 + .3 * POWER, d = front(p) - mix(-.02 - soft, 1.02, g);
  vec4 c = look(p);
  return lit(c * smoothstep(0., soft, d), A, exp(-abs(d) * 70.) * solid(p) * smoothstep(0., .05, g) * smoothstep(1., .95, g) * GLOW * TINT);
}

//# melt
vec4 go(vec2 p, float g) {
  float lane = across(p) * abs(dot(SIZE, abs(DIR.yx))), late = noise(vec2(floor(lane / (4. * GRAIN)) / (5. + 14. * POWER), SEED.x * 50.)) * .55 + hash(vec2(floor(lane / (4. * GRAIN)), 2.)) * .12;
  float fall = max(0., g * 1.7 - late);
  vec4 c = look(p - DIR * fall * fall * 1.9);
  c.rgb = mix(c.rgb, A * c.a, clamp(fall, 0., 1.) * .5 * TINT);
  return c * (1. - smoothstep(.85, 1., g));
}

//# shatter
vec3 shard(vec2 q) { vec2 i = floor(q), best = vec2(0.); float d = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(float(x), float(y)), o = c + .15 + .7 * hash2(c + floor(SEED * 40.)); float m = dot(q - o, q - o); if (m < d) { d = m; best = o; } } return vec3(best, sqrt(d)); }
vec4 go(vec2 p, float g) {
  float size = 101. * GRAIN;
  vec2 q = p * SIZE / size;
  vec3 s = shard(q);
  vec2 home = s.xy * size / SIZE;
  float life = clamp(g * 1.9 - length((home - START) * SIZE) / length(max(START, 1. - START) * SIZE) * .75 - hash(s.xy) * .12, 0., 1.), turn = life * life * (hash(s.xy + 5.) - .5) * 10. * POWER, big = 1. - life * life;
  vec2 v = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * (q - s.xy) / max(big, .02), at = s.xy + v;
  float same = step(length(shard(at).xy - s.xy), .001), crack = 0.;
  vec3 near = shard(at + normalize(v + .0001) * .07);
  crack = step(.001, length(near.xy - s.xy)) * smoothstep(0., .1, life);
  vec4 c = look(at * size / SIZE) * same * (1. - smoothstep(.7, 1., life));
  c.rgb += c.a * (hash(s.xy + 8.) - .4) * .3 * smoothstep(0., .3, life);
  return lit(clamp(c, 0., 1.), A, crack * smoothstep(.28, .36, c.a) * .8 * GLOW);
}

//# rain
float sign5(vec2 v, vec2 id) { vec2 b = floor(v * vec2(4., 6.)); return b.x < 3. && b.y < 5. ? step(.45, hash(b + id * 7.3)) : 0.; }
vec4 go(vec2 p, float g) {  // the letters always fall: behind them the window goes away, or comes
  vec2 cell = vec2(13., 20.) * GRAIN, q = p * SIZE / cell, id = floor(q);
  float t = mix(g, 1. - g, BACK), speed = .75 + .6 * hash(vec2(id.x, 4.) + SEED), head = t * 1.9 * speed - .05 * hash(vec2(id.x, 8.)), d = head - (id.y + .5) * cell.y / SIZE.y, passed = step(0., d), trail = clamp(1. - d / (.42 * TAIL), 0., 1.) * passed * smoothstep(0., .04, t) * (1. - smoothstep(.85, 1., t));
  vec4 under = look(p), c = under * mix(1. - passed, passed, BACK);
  c.rgb *= 1. - BACK * trail * .75 * (1. - .6 * POWER);
  c = over(c, vec4(under.rgb * .5 * (1. - POWER), under.a * (.2 + .8 * POWER)) * trail);
  float there = step(hash(vec2(id.x, 31.) + SEED), .4 + .35 * MANY), drop = sign5(fract(q), id + floor(T * 6. + hash(id) * 6.)) * trail * there * solid(p), halo = exp(-dot(fract(q) - .5, fract(q) - .5) * 9.) * trail * trail * there * solid(p) * .35 * GLOW;
  return lit(lit(c, A, halo), mix(mix(B, A, trail), vec3(1.), smoothstep(.93, 1., trail)), drop * min(1., .25 + .75 * GLOW));
}

//# ice
vec4 go(vec2 p, float g) {
  vec2 q = p * SIZE / (90. * GRAIN), e = min(p, 1. - p) * SIZE / min(SIZE.x, SIZE.y);
  float vein = 1. - abs(noise(q * 2.2 + SEED * 9.) * 2. - 1.), thin = 1. - abs(noise(q * 5.3 + 7.) * 2. - 1.), f = smoothstep(0., .3, g * 2.3 - min(e.x, e.y) * 2. - (1. - vein) * .45), gone = smoothstep(.6, 1., g);
  vec4 c = look(p + (vec2(noise(q * 7.), noise(q * 7. + 9.)) - .5) * .05 * f * POWER);
  c.rgb = mix(c.rgb, mix(B, A, .35 + .65 * vein) * c.a, f * (.35 + .5 * POWER));
  c = lit(c, vec3(1.), (pow(vein, 9.) * .8 + pow(thin, 12.) * .6) * f * GLOW * solid(p));
  float star = step(1. - .004 * MANY, hash(floor(p * SIZE / 2.) + floor(T * 8.))) * f * solid(p);
  return lit(c, vec3(1.), star) * step(gone * 1.02, hash(floor(q * 16.)) * .35 + noise(q * 2.7 + 3.) * .65);
}

//# lightning
vec4 go(vec2 p, float g) {
  float tick = floor(T * 15.), bolt = 0., near = 9.;
  for (int i = 0; i < 6; i++) {
    float n = float(i), on = step(n, .5 + 2.5 * MANY) * step(.35, hash(vec2(n, tick)));
    float way = hash(vec2(n * 3.7, floor(tick / 3.)) + SEED) + (noise(vec2(p.y * 5. / GRAIN, n * 9. + tick)) - .5) * .5 * POWER + (noise(vec2(p.y * 21. / GRAIN, n * 5. + tick)) - .5) * .12 * POWER;
    float d = abs(p.x - way) * SIZE.x;
    bolt += on * (1.6 * TAIL / (d + .6) + exp(-d / (16. * TAIL)) * .35);
    near = min(near, abs(p.x - way) + (1. - on));
  }
  float burnt = smoothstep(.25, 1., g) * 1.05, n = noise(p * SIZE / 26.) * .55 + hash(floor(p * SIZE / 4.)) * .2 + .25 * smoothstep(0., .3, near);
  vec4 c = look(p);
  c.rgb = mix(c.rgb, A * c.a, .35 * GLOW * step(.7, hash(vec2(tick, 3.))) * smoothstep(0., .1, g));
  c = lit(c * step(burnt, n), A, smoothstep(.09, 0., abs(n - burnt)) * solid(p) * step(.01, burnt));
  float k = bolt * GLOW * smoothstep(0., .06, g) * smoothstep(1., .85, g) * solid(p);
  return lit(c, mix(mix(B, A, clamp(k, 0., 1.)), vec3(1.), smoothstep(.9, 1.8, k)), k);
}

//# blackhole
vec4 go(vec2 p, float g) {
  float unit = min(SIZE.x, SIZE.y);
  vec2 v = (p - START) * SIZE / unit;
  float r = length(v), h = .13 * GRAIN * smoothstep(0., .35, g) * smoothstep(1., .72, g), pull = pow(max(1. - g, .02), 1.2), near = exp(-r * 2.4);
  vec2 s = turned((g * g * 9. + near * g * 5.) * POWER) * v * mix(1., 1. / pull, mix(g, 1., near));
  vec4 c = look(START + s * unit / SIZE) * (1. - smoothstep(.8, 1., g));
  float a = atan(v.y, v.x), disk = exp(-abs(r - h * 1.25) * 26. / TAIL) * (.45 + .8 * noise(vec2(a * 2. + r * 14. - T * 9., r * 9.))) * smoothstep(0., .2, g) * smoothstep(1., .85, g) * rim(p);
  c.rgb *= smoothstep(h * .6, h * 2.6 + .001, r);
  c = over(vec4(0., 0., 0., 1.) * smoothstep(h, h * .93, r) * step(.002, h), c);
  return lit(c, mix(B, A, clamp(disk * 1.2, 0., 1.)), disk * GLOW * smoothstep(h * .9, h * 1.05, r));
}

//# ink
float blots(vec2 q, float grown) { vec2 i = floor(q); float m = -9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(float(x), float(y)), o = c + .2 + .6 * hash2(c + SEED * 30.); m = max(m, grown * 1.9 - hash(c + 4.) * .5 - length(q - o)); } return m; }
vec4 go(vec2 p, float g) {
  vec2 q = p * SIZE / (150. * GRAIN);
  float wet = (fbm(q * 4. + SEED) - .5) * (.15 + .8 * POWER), in1 = smoothstep(0., .03, blots(q, g * 1.75) + wet - .1), out1 = smoothstep(0., .03, blots(q + 31., clamp(g * 1.9 - .85, 0., 1.)) + wet - .1);
  vec4 c = look(p);
  float t = fbm(q * 2.2 - T * .4), light = smoothstep(.62, .75, noise(q * 5. + 3.)) * .22 * GLOW;
  c = mix(c, vec4(min(mix(B, A, smoothstep(.3, .7, t)) + light, vec3(1.)), 1.) * smoothstep(.2, .4, c.a) * max(c.a, solid(p)), in1);
  return c * (1. - out1) * (1. - smoothstep(.94, 1., g));
}

//# blinds
vec4 go(vec2 p, float g) {
  float sum = abs(DIR.x) + abs(DIR.y), n = floor(dot(SIZE, abs(DIR)) / (62. * GRAIN)) + 1., a = along(p) * n, life = clamp(g * (1. + POWER * 1.4) - mix(floor(a) / n, 1. - (floor(a) + 1.) / n, BACK) * POWER * 1.4, 0., 1.), open = max(cos(life * 1.5708), .001), f = fract(a), s = (f - .5) / open + .5;
  vec4 c = s < 0. || s > 1. ? vec4(0.) : look(p + DIR * (s - f) / n * sum);
  c.rgb *= .35 + .65 * open;
  return lit(c, A, smoothstep(.25, 0., abs(life - .45)) * smoothstep(.12, 0., abs(s - .5)) * .5 * GLOW * TINT * smoothstep(.28, .36, c.a));
}

//# flip
vec4 go(vec2 p, float g) {
  float size = 78. * GRAIN;
  vec2 q = p * SIZE / size, id = floor(q), f = fract(q) - .5;
  float life = clamp(g * (1.7 + .5 * POWER) - front((id + .5) * size / SIZE) * .7 - hash(id + SEED) * .5 * POWER, 0., 1.), a = life * 3.14159, open = cos(a), big = 1. - smoothstep(.55, 1., life) * .98;
  vec2 s = vec2(f.x / max(abs(open), .02), f.y) / big;
  if (max(abs(s.x), abs(s.y)) > .5 || life >= 1.) return vec4(0.);
  vec4 c = look((id + .5 + vec2(open < 0. ? -s.x : s.x, s.y)) * size / SIZE), back = vec4(mix(B, A, .5 - s.y), 1.) * solid((id + .5) * size / SIZE);
  c = open < 0. ? back : c;
  c.rgb = min(c.rgb * (.55 + .45 * abs(open)) + c.a * pow(1. - abs(open), 3.) * .35 * GLOW, vec3(c.a));
  return c;
}

//# confetti
vec4 go(vec2 p, float g) {
  vec4 all = vec4(0.);
  float free = smoothstep(0., .12, g), size = 20. * GRAIN;
  for (int i = 0; i < 6; i++) {
    float n = float(i), t = max(0., g - .04 * n * POWER);
    vec2 off = vec2(sin(T * 5. + n * 2.) * .03 + (n - 2.5) * .10 * t, t * t * (1.1 + n * .22) - t * (.10 + .35 * POWER)), q = (p - off) * SIZE / size, id = floor(q);
    float mine = step(abs(floor(hash(id + 3.) * 5.999) - n), .1) * step(hash(id + 17.), mix(1., .3 + .45 * MANY, free));
    float a = (hash(id) - .5) * T * 14. * free, tilt = mix(1., .25 + .75 * abs(cos(T * 9. * (.5 + hash(id + 8.)) + hash(id) * 6.)), free);
    vec2 f = turned(a) * (fract(q) - .5) / vec2(1., tilt) / mix(1., .82, free);
    vec4 c = look((id + .5 + (fract(q) - .5) * (1. - free)) * size / SIZE);
    float h = hash(id + 5.);
    c.rgb = mix(c.rgb, (TINT > .5 ? mix(B, A, step(.5, h)) : rainbow(h)) * (.75 + .25 * tilt) * c.a, smoothstep(.05, .22, g));
    all = over(c * mine * step(max(abs(f.x), abs(f.y)), .5 + .02 * (1. - free)), all);
  }
  return all * (1. - smoothstep(.82, 1., g)) * mix(1., smoothstep(.2, .32, all.a), free);
}

//# bubbles
vec4 go(vec2 p, float g) {
  vec4 all = vec4(0.);
  float size = 58. * GRAIN, free = smoothstep(.02, .3, g);
  for (int i = 0; i < 5; i++) {
    float n = float(i), t = max(0., g - .05 * n);
    vec2 off = vec2(sin(T * 3. + n * 1.7) * .035 * free, -t * t * (.25 + .9 * POWER) * (1. + n * .2)), q = (p - off) * SIZE / size + n * .37, id = floor(q), f = fract(q) - .5;
    float h = hash(id + n * 11. + SEED), r = mix(.78, .16 + .32 * h, free) * step(h, mix(1., .35 + .4 * MANY, free)) * (1. - smoothstep(.55 + .4 * h, .62 + .4 * h, g)), d = length(f);
    vec4 c = look(((id + .5 - n * .37) + f * mix(1., .6 + d, free)) * size / SIZE) * smoothstep(r, r - .03, d);
    vec3 soap = TINT > .5 ? mix(B, A, f.y + .5) : rainbow(h + d * .7 + T * .2);
    c.rgb = mix(c.rgb, soap * c.a, free * (.25 + .5 * smoothstep(0., .5, d)));
    float skin = smoothstep(.10, 0., abs(d - r + .05)) * step(d, r) * free + smoothstep(.07, .02, length(f + r * .4)) * free * step(.01, r);
    all = over(lit(c, mix(soap, vec3(1.), .6), skin * GLOW * smoothstep(.28, .36, c.a)), all);
  }
  return all;
}

//# ripple
vec4 go(vec2 p, float g) {
  float unit = min(SIZE.x, SIZE.y);
  vec2 v = (p - START) * SIZE / unit;
  float r = length(v), most = length(max(START, 1. - START) * SIZE / unit), front = g * (most + .5) * 1.5, ring = sin(r * 34. / GRAIN - T * 26.) * smoothstep(front, front - .25, r) * smoothstep(0., .08, g), eaten = smoothstep(r - .12, r + .12, (g - .3) * (most + .25) * 1.45);
  vec4 c = look(p + normalize(v + .0001) * ring * (.008 + .045 * POWER) * unit / SIZE);
  c.rgb = c.rgb * (1. + ring * .16) + c.a * mix(B, A, .5 + .5 * ring) * max(ring, 0.) * .3 * GLOW * TINT;
  c = vec4(min(c.rgb, vec3(c.a)), c.a) * (1. - eaten);
  return lit(c, mix(vec3(1.), A, TINT), smoothstep(.5, 0., abs(eaten - .5)) * .7 * GLOW * solid(p));
}

//# smoke
vec4 go(vec2 p, float g) {
  vec2 q = p * SIZE / (130. * GRAIN), up = q - DIR * T * 1.1;
  float n = fbm(up * 1.6 + SEED * 5.), m = fbm(up * 1.6 + 40.), life = clamp(g * 1.9 - (1. - along(p)) * .35 - n * .45, 0., 1.);
  vec4 c = look(p - DIR * life * life * (.12 + .5 * POWER) * m - vec2(-DIR.y, DIR.x) * (n - .5) * life * (.1 + .6 * POWER));
  vec3 cloud = mix(B, A, smoothstep(.3, .7, fbm(up * 2.6 + n * 2.)));
  c.rgb = mix(c.rgb, cloud * c.a, smoothstep(.05, .45, life));
  return c * (1. - smoothstep(.3, 1., life)) * mix(1., smoothstep(.15, .6, n + .25 * MANY), smoothstep(.1, .6, life));
}

//# heart
float heart(vec2 p) { p.x = abs(p.x); if (p.y + p.x > 1.) return length(p - vec2(.25, .75)) - .35355; vec2 a = p - vec2(0., 1.), b = p - .5 * max(p.x + p.y, 0.); return sqrt(min(dot(a, a), dot(b, b))) * sign(p.x - p.y); }
vec4 go(vec2 p, float g) {
  float unit = min(SIZE.x, SIZE.y), beat = 1. + .12 * POWER * 2. * sin(T * 17.) * smoothstep(0., .3, g) * (1. - g), big = length(SIZE) / unit * 1.9 * pow(1. - g, 1.35) * beat + .0001;
  vec2 v = (p - .5) * SIZE / unit;
  float d = heart(vec2(v.x, -v.y) / big + vec2(0., .5)) * big, edge = .012 + .05 * TAIL * smoothstep(0., .25, g);
  vec4 c = look(p) * smoothstep(.004, -.004, d);
  float band = smoothstep(edge, 0., abs(d + edge * .5)) * smoothstep(0., .1, g), halo = exp(-max(d, 0.) * 16.) * step(0., d) * .7 * smoothstep(0., .15, g) * smoothstep(1., .9, g);
  return lit(lit(c, A, band * step(d, .004) * smoothstep(.28, .36, c.a + step(.7, g))), mix(A, B, clamp(d * 9., 0., 1.)), halo * GLOW * solid(p));
}

//# warp
vec4 go(vec2 p, float g) {
  vec2 v = p - .5;
  float push = g * g * (.4 + 1.1 * POWER) * TAIL, a = atan(v.y * SIZE.y, v.x * SIZE.x), r = length(v * SIZE) / length(SIZE), lane = floor(a * 40. / GRAIN), jump = hash(vec2(lane, 5.));
  vec4 c = vec4(0.);
  for (int i = 0; i < 14; i++) c += look(.5 + v * (1. - min(.97, push * (float(i) + hash(p * SIZE)) / 14. * (.5 + jump))));
  c = c / 14.;
  float streak = step(1. - .28 * MANY, hash(vec2(lane, 9.))) * smoothstep(.25, 0., abs(fract(r * 1.3 - T * (1. + jump) + jump) - .5)) * smoothstep(.05, .4, r) * smoothstep(.05, .4, g) * smoothstep(1., .8, g);
  float rim = smoothstep(0., .12, min(min(p.x, 1. - p.x), min(p.y, 1. - p.y)) + .12 * (1. - smoothstep(0., .1, g)));
  return lit(c * (1. - smoothstep(.45, 1., g)) * rim, mix(B, A, jump), streak * GLOW * .8 * solid(p) * rim);
}

//# hold_wave
vec4 hold(vec2 p, float k) {
  float a = along(p);
  vec4 c = look(p + vec2(-DIR.y, DIR.x) * sin(a * 14. / GRAIN - T * 8.) * (.003 + .018 * POWER) * k * smoothstep(0., .1, min(p.x, 1. - p.x)) * smoothstep(0., .1, min(p.y, 1. - p.y)));
  c.rgb += c.a * mix(B, A, .5 + .5 * sin(a * 14. - T * 8.)) * (.5 + .5 * sin(a * 14. - T * 8. + 1.)) * .3 * k * TINT;
  return clamp(c, 0., 1.);
}

//# hold_glitch
vec4 hold(vec2 p, float k) {
  float tick = floor(T * 12.), row = floor(p.y * SIZE.y / (22. * GRAIN)), on = step(hash(vec2(row, tick)), .10 * MANY + .25 * POWER) * k, split = (.002 + .012 * POWER) * k, jump = (hash(vec2(row, tick + 3.)) - .5) * .14 * POWER * on;
  vec4 l = look(p + vec2(jump - split, 0.)), m = look(p + vec2(jump, 0.)), r = look(p + vec2(jump + split, 0.));
  vec3 parted = m.rgb * .45 + A * luma(l.rgb) * .7 + B * luma(r.rgb) * .7;
  return vec4(min(mix(m.rgb, parted, k * (.35 + .65 * on)), vec3(m.a)), m.a);
}

//# hold_hologram
vec4 hold(vec2 p, float k) {
  vec4 c = look(p);
  float line = .6 + .4 * step(.45, fract(p.y * SIZE.y / (5. * GRAIN) + T * 3.)), sweep = exp(-abs(fract(along(p) - T * .45) - .5) * 30.), much = k * (.35 + .65 * POWER);
  vec3 ghost = mix(B, A, luma(c.rgb) + .2) * (.4 + luma(c.rgb)) * line;
  return vec4(min(mix(c.rgb, ghost * c.a, much) + A * sweep * .5 * GLOW * k * c.a, vec3(c.a)), c.a) * mix(1., .82, much);
}

//# hold_shine
vec4 hold(vec2 p, float k) {
  vec4 c = look(p);
  float at = fract(along(p) * .6 - T * .8 + .4), band = exp(-abs(at - .5) * (26. - 18. * POWER));
  return vec4(min(c.rgb + mix(B, A, smoothstep(.3, .7, at)) * band * k * .75 * GLOW * c.a, vec3(c.a)), c.a);
}

//# hold_fire
vec4 hold(vec2 p, float k) {
  vec2 q = p * SIZE / (60. * GRAIN);
  float high = (.12 + .5 * POWER) * k, d = along(p) / max(high, .001), n = fbm(q * 1.3 - DIR * T * 2.6), heat = clamp(1.25 - d - n * .7, 0., 1.) * (.5 + .9 * fbm(q * 2.4 - DIR * T * 4.));
  float spark = step(1. - .006 * MANY, hash(floor(q * 12. - DIR * T * 20.))) * smoothstep(2.4, .4, d) * k;
  vec3 flame = mix(mix(B, A, smoothstep(.15, .5, heat)), vec3(1., .96, .8), smoothstep(.7, 1.1, heat));
  float f = smoothstep(.08, .5, heat) * solid(p);
  return lit(over(vec4(shine(flame) * f, f), look(p)), A, spark * solid(p));
}

//# hold_rainbow
vec4 hold(vec2 p, float k) {
  vec4 c = look(p);
  vec2 w = (5. + 26. * POWER) / SIZE, v = p - .5;
  float in1 = min(min(solid(p + vec2(w.x, 0.)), solid(p - vec2(w.x, 0.))), min(solid(p + vec2(0., w.y)), solid(p - vec2(0., w.y)))), turn = atan(v.y, v.x) / 6.28318 / GRAIN + T * .45, there = solid(p) * k;
  vec3 colour = TINT > .5 ? mix(B, A, .5 + .5 * sin(turn * 12.5664)) : rainbow(turn);
  c.rgb = mix(c.rgb, colour * c.a, .10 * GLOW * there);
  return vec4(mix(c.rgb, shine(colour) * c.a, (1. - in1) * there), c.a);
}

//# hold_lightning
vec4 hold(vec2 p, float k) {
  float tick = floor(T * 14.), bolt = 0.;
  for (int i = 0; i < 5; i++) {
    float n = float(i), on = step(n, .5 + 2. * MANY) * step(.5, hash(vec2(n, tick)));
    float way = hash(vec2(n * 3.7, floor(tick / 4.))) + (noise(vec2(p.y * 6. / GRAIN, n * 9. + tick)) - .5) * .6 * POWER + (noise(vec2(p.y * 25. / GRAIN, n * 5. + tick)) - .5) * .12 * POWER, d = abs(p.x - way) * SIZE.x;
    bolt += on * (1.3 / (d + .6) + exp(-d / 14.) * .25);
  }
  float b = bolt * GLOW * k * solid(p);
  return lit(look(p), mix(mix(B, A, clamp(b, 0., 1.)), vec3(1.), smoothstep(.9, 1.8, b)), b);
}
