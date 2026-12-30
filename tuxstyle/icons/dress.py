"""Dresses a finished drawing: colorful, light or dark, in the colour and with the outline the person chose."""
import colorsys, re

HEX = re.compile(r'#[0-9a-fA-F]{6}\b|#fff\b')


def hls(c):
    c = '#ffffff' if c == '#fff' else c
    return colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def cor(h, l, s): return '#%02x%02x%02x' % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, max(0, min(1, l)), max(0, min(1, s))))


def dominante(svg):
    """The colour that rules the drawing: the most vivid of the gradients, else of all."""
    for grupo in (re.findall(r'stop-color="(#\w+)"', svg), HEX.findall(svg)):
        vivas = [c for c in grupo if hls(c)[2] > .3 and .15 < hls(c)[1] < .85]
        if vivas:
            return max(vivas, key=lambda c: hls(c)[2] * (1 - abs(hls(c)[1] - .5)))
    return '#8a99a8'


def contorno(corpo, borda, largura):
    """A copy of the drawing behind it, all in the colour of the border and fatter: the line around the shape."""
    def f(m):
        t = re.sub(r' (?:fill|stroke)-opacity="[^"]*"', '', m[0])
        w = re.search(r'stroke-width="([\d.]+)"', t)
        so_traco = 'fill="none"' in t
        t = re.sub(r' (?:fill|stroke|stroke-width|stroke-linejoin)="[^"]*"', '', t)
        g = (float(w[1]) if w and 'stroke="' in m[0] else 0) + largura * 2
        return re.sub(r'\s*/>$', f' fill="{"none" if so_traco else borda}" stroke="{borda}" stroke-width="{g:g}" stroke-linejoin="round"/>', t)
    return re.sub(r'<(?:rect|circle|path|ellipse)\b[^>]*/>', f, corpo)


def faint(svg, part):
    """The whole drawing seen through. part: from 0 to 100, or None."""
    return svg if part is None or part >= 100 else re.sub(r'^(<svg[^>]*>)(.*)</svg>$', rf'\1<g opacity="{part / 100:g}">\2</g></svg>', svg, flags=re.S)


def dress(svg, modo='colorful', escolhida=None, borda=None, largura=1.7):
    """escolhida: tints everything with this colour. borda: the outline; "auto" takes the colour of the drawing; None is without."""
    base = escolhida or dominante(svg)
    H, _, S = hls(base)
    cinza = S < .16

    def troca(c, fundo):
        # "#fffffe" is a white surface, with drawing on it: it goes with the body
        fundo = fundo or (c == '#fffffe' and modo != 'colorful')
        h, l, s = hls(c)
        if escolhida and s > .2 and c != '#fff': h, s = H, (s + S) / 2
        if modo == 'light':
            if fundo: return cor(H, .97 - .13 * (1 - l), .75 if not cinza else .12)
            if l > .85: return cor(H, .46, min(S, .75))
            if s > .3 and l > .4: return cor(h, l, s)
            return cor(H, .62 + .25 * l, .5 if not cinza else .1)
        if modo == 'dark':
            if fundo: return cor(H, .075 + .10 * l, .32 if not cinza else .1)
            if l > .85: return cor(H, .70, max(S, .1))
            if s > .3 and l > .4: return cor(h, max(l, .55), s)
            return cor(H, .17 + .17 * l, .45 if not cinza else .1)
        return cor(h, l, s)

    ini, defs, corpo, _ = re.fullmatch(r'(<svg[^>]*>)(<defs>.*?</defs>)?(.*)(</svg>)', svg, re.S).groups()
    defs = re.sub(r'stop-color="(#\w+)"( stop-opacity)?', lambda m: m[0] if m[2] else f'stop-color="{troca(m[1], True)}"', defs or '')
    novo = HEX.sub(lambda m: troca(m[0], False), corpo)
    if borda:
        linha = cor(H, .5 if modo == 'light' else .62, max(S, .1)) if borda == 'auto' else borda
        novo = '<g transform="translate(1.9 1.9) scale(.94)">' + contorno(corpo, linha, largura) + novo + '</g>'
    return ini + defs + novo + '</svg>'
