"""The drawings: one shape for each thing, 64 x 64, two tones and round corners."""
import colorsys, math
AZUL, CEU, VERDE, ROXO, LARANJA, VERMELHO, CINZA, AMARELO, ROSA, CIANO, ESCURO, PAPEL = '#3b8fe8', '#3daee9', '#2fb56a', '#8b5cd6', '#f2803a', '#e5484d', '#7d8894', '#f0b429', '#e0559c', '#22a6b3', '#333c47', '#eef2f6'


def shade(cor, luz):
    h, l, s = colorsys.rgb_to_hls(*(int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    return '#%02x%02x%02x' % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, max(0, min(1, l * luz)), s))


class D:
    """~#cor: em degrade; #cor: lisa."""
    def __init__(s): s.defs, s.corpo = {}, ''
    def cor(s, c):
        if not c.startswith('~'): return c
        i = 'g' + c[2:]
        s.defs[i] = f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade(c[1:], 1.15)}"/><stop offset="1" stop-color="{shade(c[1:], .9)}"/></linearGradient>'
        return f'url(#{i})'
    def r(s, x, y, w, h, rx, c, extra=''): s.corpo += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{s.cor(c)}" {extra}/>'; return s
    def c(s, x, y, r, c, extra=''): s.corpo += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{s.cor(c)}" {extra}/>'; return s
    def p(s, d, c, extra=''): s.corpo += f'<path d="{d}" fill="{s.cor(c)}" {extra}/>'; return s
    def l(s, d, c, w=3, op=1): s.corpo += f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{op}"/>'; return s
    def x(s, t): s.corpo += t; return s
    def svg(s): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{"".join(s.defs.values())}</defs>{s.corpo}</svg>'


def papel(c=PAPEL):
    """Folha de canto dobrado."""
    return D().p('M10 14A10 10 0 0 1 20 4H37L54 21V50A10 10 0 0 1 44 60H20A10 10 0 0 1 10 50Z', '~' + c).p('M37 4L54 21H44A7 7 0 0 1 37 14Z', shade(c, .72))

def office(c, dentro, folha=PAPEL):
    """Familia Office: papel com o conteudo a mostra e a placa do tipo no canto de baixo."""
    d = papel(folha); dentro(d, c)
    return d.r(27, 33, 32, 27, 9, shade(c, .62)).r(27, 32, 32, 25, 9, '~' + c)
def texto():
    d = office(AZUL, lambda d, c: d.l('M18 15H30M18 22H34M18 29H40M18 36H23M18 43H23', '#a9c9ee', 3))
    return d.l('M35 40H51M35 45H51M35 50H44', '#fff', 3)
def planilha():
    d = office(VERDE, lambda d, c: d.r(17, 13, 16, 6, 2, '#8fdcb1').r(17, 22, 7, 6, 2, '#c3ecd4').r(26, 22, 20, 6, 2, '#c3ecd4').r(17, 31, 7, 6, 2, '#c3ecd4').r(17, 40, 7, 6, 2, '#c3ecd4'))
    return d.r(35, 38, 16, 13, 3, '#fffffe').l('M43 38V51M35 44.5H51', VERDE, 2)
def slides():
    d = office(LARANJA, lambda d, c: d.c(27, 24, 10, '#ffd2b5').p('M27 24V14A10 10 0 0 1 37 24Z', '#f59a63'))
    return d.l('M36 50V46M43 50V39M50 50V43', '#fff', 4)
def desenho_vetor():
    d = office(ROSA, lambda d, c: d.l('M18 28C18 14 38 14 38 28', '#f0a3cb', 3).r(15, 25, 6, 6, 2, c).r(35, 25, 6, 6, 2, c))
    return d.l('M36 50L48 38M45 37L50 42M36 50L41 49L37 45Z', '#fff', 3)
def banco():
    d = D().p('M10 16V48C10 55 20 59 32 59S54 55 54 48V16Z', '~' + ROXO)
    return d.l('M10 27C10 34 20 38 32 38S54 34 54 27M10 38C10 45 20 49 32 49S54 45 54 38', '#fff', 2.5, .55).x(f'<ellipse cx="32" cy="16" rx="22" ry="11" fill="{shade(ROXO, 1.35)}"/>')
def formula():
    d = office(ROXO, lambda d, c: d.l('M18 16H32M18 24H26M18 32H23', '#cbb5f0', 3)); return d.l('M37 40L48 50M48 40L37 50', '#fff', 3.4)
def pdf():
    d = papel(VERMELHO).l('M19 17H29M19 24H34', '#fff', 3, .6)
    return d.r(4, 33, 56, 20, 8, shade(VERMELHO, .55)).r(4, 32, 56, 19, 8, '#fffffe').l('M13 46.5V37H17A3 3 0 0 1 17 43H13M27 37V46.5H29.5A4 4 0 0 0 33.5 42.5V41A4 4 0 0 0 29.5 37ZM42 46.5V37H49M42 42H47.5', VERMELHO, 2.9)

def nota():  # texto simples: bloco com espiral
    d = D().r(10, 8, 44, 52, 10, shade('#f7f9fb', .72)).r(10, 8, 44, 49, 10, '~#f7f9fb').p('M20 8H44A10 10 0 0 1 54 18V21H10V18A10 10 0 0 1 20 8Z', '~' + CIANO)
    return d.l('M20 4V12M32 4V12M44 4V12', '#dfe6ec', 3.6).l('M18 31H46M18 39H46M18 47H34', '#9aa7b4', 3)
def musica():
    d = D().c(28, 34, 25, '#4a5562').c(28, 34, 19, 'none', 'stroke="#fff" stroke-opacity=".22" stroke-width="1.6"').c(28, 34, 14, 'none', 'stroke="#fff" stroke-opacity=".22" stroke-width="1.6"').c(28, 34, 9, '~' + ROSA).c(28, 34, 2.4, '#fff')
    return d.p('M38 9.5C38 7.4 39.4 6 41.4 5.6L56 3.2C58.4 2.8 60 4.2 60 6.4V37H54V14L44 15.8V44H38Z', '~' + ROSA).c(49.5, 37.5, 9, shade(ROSA, .8)).c(35.5, 45, 9, shade(ROSA, .8))
def video():
    d = D().r(5, 22, 54, 36, 10, '#1f242b').r(5, 22, 54, 33, 10, '~#3b4552')
    d.x('<g transform="rotate(-9 7 21)">').r(5, 9, 54, 12, 5, '#f4f7fa')
    for x in (12, 27, 42): d.p(f'M{x} 9H{x + 8}L{x + 3} 21H{x - 5}Z', VERMELHO)
    return d.x('</g>').p('M27 32.6C27 30.6 29 29.6 30.6 30.6L40 36.4C41.6 37.4 41.6 39.6 40 40.6L30.6 46.4C29 47.4 27 46.4 27 44.4Z', VERMELHO)
def imagem(ceu=CEU):
    d = D().r(4, 9, 56, 48, 12, '#dfe6ec').r(4, 8, 56, 46, 12, '#fffffe')
    # sem clip-path: o Qt nao recorta, entao as montanhas ja nascem dentro da moldura
    return d.r(9, 13, 46, 36, 8, '~' + ceu).c(43, 23, 5, '#ffd75e').p('M9 41V39.500L20 28.500C22 26.500 25 26.500 27 28.500L45 49H17A8 8 0 0 1 9 41Z', '~#2f8f6b').p('M30 49L40 37.500C41.600 35.600 44.400 35.600 46 37.500L54.200 44.500A8 8 0 0 1 47 49Z', '#1f6b52')
def compactado():
    d = D().r(8, 8, 48, 52, 12, shade(AMARELO, .62)).r(8, 5, 48, 51, 12, '~' + AMARELO).r(27, 5, 10, 26, 0, shade(AMARELO, .72))
    for i, y in enumerate(range(7, 30, 5)): d.r(27 if i % 2 else 32, y, 5, 3.4, 1, '#fff')
    return d.r(25, 31, 14, 18, 5, '#fff').r(29.5, 39, 5, 6, 2.2, shade(AMARELO, .62))
def pacote():
    return D().p('M6 20L32 32V60L10.6 50.3A8 8 0 0 1 6 43Z', '~#b9793f').p('M58 20L32 32V60L53.4 50.3A8 8 0 0 0 58 43Z', '~#d69a5b').p('M29 5.3A8 8 0 0 1 35 5.3L55.4 13.7C60 15.6 60 20.4 55.4 22.3L35 31A8 8 0 0 1 29 31L8.6 22.3C4 20.4 4 15.6 8.6 13.7Z', '~#eebb82').l('M20 11L45 22V33', '#fff', 4.6, .8)
def janela(c, barra):
    d = D().r(4, 9, 56, 49, 11, shade(c, .6)).r(4, 7, 56, 48, 11, '~' + c).p('M15 7H49A11 11 0 0 1 60 18V19H4V18A11 11 0 0 1 15 7Z', barra)
    return d.c(13, 13, 2.2, '#ff6b6b').c(20, 13, 2.2, '#ffcf5c').c(27, 13, 2.2, '#5fd38a')
def codigo(cor, traco): return janela(ESCURO, shade(ESCURO, 1.45)).l(traco, cor, 4)
def globo(c=CEU):
    return D().c(32, 33, 27, shade(c, .62)).c(32, 31, 27, '~' + c).l('M5.5 31H58.5M9.5 18H54.5M9.5 44H54.5M32 4.5C17 19 17 43 32 57.5M32 4.5C47 19 47 43 32 57.5', '#fff', 2.6, .85)
def pagina():
    d = janela('#f3f6f9', LARANJA); d.corpo = d.corpo.replace('#ff6b6b', '#fff').replace('#ffcf5c', '#fff').replace('#5fd38a', '#fff')
    return d.l('M22 29L13.5 37L22 45M42 29L50.5 37L42 45M35 27L29 47', LARANJA, 4)
def terminal(): return codigo('#5fd38a', 'M14 28L22 35.5L14 43').l('M29 44H42', '#fff', 4)
def fonte():
    return D().r(6, 8, 52, 52, 13, shade(CIANO, .6)).r(6, 5, 52, 52, 13, '~' + CIANO).l('M14 44L23 17L32 44M17.4 35H28.6', '#fff', 4.4).c(42, 37.5, 6.4, 'none', 'stroke="#fff" stroke-width="4.2"').l('M49 30.5V44', '#fff', 4.2)
def calendario():
    d = D().r(6, 11, 52, 49, 12, '#c6d0da').r(6, 9, 52, 48, 12, '~#f7f9fb').p('M18 9H46A12 12 0 0 1 58 21V24H6V21A12 12 0 0 1 18 9Z', '~' + VERMELHO).l('M19 4.5V13M45 4.5V13', '#dfe6ec', 4.4)
    for y in (32, 41, 50):
        for x in (17, 27, 37, 47): d.r(x - 2.7, y - 2.7, 5.4, 5.4, 1.8, VERMELHO if (x, y) == (37, 41) else '#aab6c2')
    return d
def contato():
    return D().r(5, 12, 54, 44, 12, shade(CIANO, .6)).r(5, 9, 54, 44, 12, '~' + CIANO).c(23, 25, 6.6, '#fff').p('M11.5 43C11.5 36.5 16 33.8 23 33.8S34.5 36.5 34.5 43C34.5 44.5 33.6 45 32.5 45H13.5C12.4 45 11.5 44.5 11.5 43Z', '#fff').l('M41 24H51M41 32H51M41 40H47', '#fff', 3.2, .85)
def carta():
    return D().r(4, 13, 56, 42, 12, shade(AZUL, .6)).r(4, 10, 56, 42, 12, '~' + AZUL).p('M4.6 19.5C5.8 14 10.4 10 16 10H48C53.6 10 58.2 14 59.4 19.5L37.6 35A9.6 9.6 0 0 1 26.4 35Z', shade(AZUL, 1.4)).l('M12 45L22 36.5M52 45L42 36.5', '#fff', 2.8, .5)
def cd(c='#9fb0c0'):
    return D().c(32, 33.5, 27, shade(c, .62)).c(32, 31, 27, '~' + c).p('M32 31L50 11A27 27 0 0 1 58.6 27Z', '#fff', 'fill-opacity=".5"').p('M32 31L14 51A27 27 0 0 1 5.4 35Z', '#fff', 'fill-opacity=".35"').c(32, 31, 10, '#eef2f6').c(32, 31, 4, '#4a5562')
def engrenagem(c=CINZA, miolo=CEU):
    d = D()
    for y, k in ((2.5, shade(c, .6)), (0, None)):
        for a in range(0, 360, 45): d.r(26, 3.5 + y, 12, 16, 4.5, k or shade(c, 1.02), f'transform="rotate({a} 32 {31 + y})"')
        d.c(32, 31 + y, 20.5, k or shade(c, 1.02))
    return d.c(32, 31, 11.5, '#fff').c(32, 31, 7.5, '~' + miolo)
def escudo(c=AZUL, traco='M22 31L29.5 38.5L43 24.5'):
    return D().p('M29 4.9A8 8 0 0 1 35 4.9L50.8 10.9A8 8 0 0 1 56 18.4V31C56 46 46 55.6 35 59.6A9 9 0 0 1 29 59.6C18 55.6 8 46 8 31V18.4A8 8 0 0 1 13.2 10.9Z', '~' + c).p('M32 4.4C33 4.4 34 4.5 35 4.9L50.8 10.9A8 8 0 0 1 56 18.4V31C56 46 46 55.6 35 59.6C34 60 33 60.1 32 60.1Z', shade(c, .74)).l(traco, '#fff', 5)
def cadeado():
    return D().l('M19 28V19A13 13 0 0 1 45 19V28', '#aab6c2', 6.5).r(9, 26, 46, 34, 11, shade(AMARELO, .62)).r(9, 25, 46, 32, 11, '~' + AMARELO).c(32, 38, 4.4, '#5b4300').l('M32 40V47', '#5b4300', 4.4)
def livro():
    return D().p('M8 14A10 10 0 0 1 18 4H48A8 8 0 0 1 56 12V52A8 8 0 0 1 48 60H18A10 10 0 0 1 8 50Z', shade(LARANJA, .58)).p('M13 50A5.5 5.5 0 0 1 18.5 44.5H56V52A5 5 0 0 1 51 56H18.5A5.5 5.5 0 0 1 13 50Z', '#fff').p('M8 14A10 10 0 0 1 18 4H48A8 8 0 0 1 56 12V45H18C12 45 8 47 8 51Z', '~' + LARANJA).l('M22 16H42M22 24H36', '#fff', 3.6, .9)
def baixar(c=VERDE): return D().c(32, 33.5, 27, shade(c, .6)).c(32, 31, 27, '~' + c).l('M32 17V42M21.5 32.5L32 43L42.5 32.5', '#fff', 5.4)
def cubo(c=LARANJA): return D().p('M6 20L32 33V60L10.4 49A8 8 0 0 1 6 42Z', shade(c, .8)).p('M58 20L32 33V60L53.6 49A8 8 0 0 0 58 42Z', shade(c, .58)).p('M28.6 4.8A8 8 0 0 1 35.4 4.8L55.6 14C60 16.2 60 20.8 55.6 23L35.4 32.2A8 8 0 0 1 28.6 32.2L8.4 23C4 20.8 4 16.2 8.4 14Z', shade(c, 1.2))
def duvida(): return papel('#c9d3dd').l('M24 30A8 8 0 1 1 33.5 37.8C32.4 38.2 32 39 32 41', '#5b6773', 4.6).c(32, 49, 2.9, '#5b6773')

def paleta():
    d = D().p('M32 7C15 7 4 18 4 32.5S15 58 30 58C35.5 58 37 54.5 35.8 51C34 46 37.5 42.5 42 42.5H49C56 42.5 60 38 60 31C60 17 47.5 7 32 7Z', shade('#caa27a', .7)).p('M32 5C15 5 4 16 4 30.5S15 56 30 56C35.5 56 37 52.5 35.8 49C34 44 37.5 40.5 42 40.5H49C56 40.5 60 36 60 29C60 15 47.5 5 32 5Z', '~#e8c49c')
    for x, y, c in ((17, 24, VERMELHO), (30, 15.5, AMARELO), (45, 19, VERDE), (16, 38, AZUL)): d.c(x, y, 5, c)
    return d
def camera():
    return D().r(23, 8, 18, 14, 5, shade(ESCURO, 1.5)).r(4, 17, 56, 40, 12, shade(ESCURO, .6)).r(4, 15, 56, 39, 12, '~#536172').c(32, 34.5, 14, '#eef2f6').c(32, 34.5, 10, '~' + AZUL).c(28.5, 31, 3, '#fff', 'fill-opacity=".8"').c(51, 23.5, 2.6, '#ffcf5c')
def calculadora():
    d = D().r(10, 6, 44, 54, 11, shade(ESCURO, .6)).r(10, 4, 44, 53, 11, '~#536172').r(17, 11, 30, 11, 4, '#bfe9d2')
    for j, y in enumerate((31, 40, 49)):
        for i, x in enumerate((21, 32, 43)): d.r(x - 4, y - 3.2, 8, 6.6, 2.4, LARANJA if i == 2 else '#eef2f6')
    return d
def relogio(): return D().c(32, 33.5, 27, shade(ESCURO, .7)).c(32, 31, 27, '~#536172').c(32, 31, 21.5, '#f7f9fb').l('M32 17V31L41 37', ESCURO, 4.2).l('M32 31L24 41', VERMELHO, 2.6).c(32, 31, 3, VERMELHO)
def tela(c=AZUL, dentro=''): return D().p('M25 46H39L41 56H23Z', '#94a1ae').r(18, 54, 28, 6, 3, '#b8c3cd').r(4, 6, 56, 42, 10, '#2a313a').r(8, 10, 48, 34, 6.5, '~' + c).p('M8 36L34 10H49.5A6.5 6.5 0 0 1 56 16.5V18L30 44H14.5A6.5 6.5 0 0 1 8 37.5Z', '#fff', 'fill-opacity=".13"').x(dentro)
def notebook(): return D().r(10, 10, 44, 34, 8, '#2a313a').r(14, 14, 36, 27, 4.5, '~' + AZUL).p('M4 45H60C60 50.5 56 54 50 54H14C8 54 4 50.5 4 45Z', '#94a1ae').r(4, 43, 56, 5, 2.5, '#c4ced7').r(26, 43, 12, 3.4, 1.7, '#94a1ae')
def celular(): return D().r(16, 4, 32, 57, 9, '#1c2127').r(16, 3, 32, 56, 9, '#3a444f').r(19.5, 7, 25, 48, 5.6, '~' + AZUL).r(27, 9.5, 10, 3, 1.5, '#1c2127').l('M28 51H36', '#fff', 2.2, .85)
def impressora(): return D().r(16, 4, 32, 22, 5, '#fff').r(4, 21, 56, 32, 10, '#3a444f').r(4, 19, 56, 30, 10, '~#66727f').r(14, 36, 36, 24, 5, '#fff').l('M21 44H43M21 51H36', '#9aa7b4', 3).c(51, 27, 2.4, '#5fd38a')
def teclado():
    d = D().r(3, 17, 58, 34, 10, '#3a444f').r(3, 14, 58, 34, 10, '~#66727f')
    for y in (21, 29):
        for x in range(9, 54, 8): d.r(x, y, 6, 5.4, 1.8, '#eef2f6')
    return d.r(17, 37, 30, 5.4, 2, '#eef2f6').r(9, 37, 6, 5.4, 1.8, CEU).r(49, 37, 6, 5.4, 1.8, CEU)
def rato(): return D().r(15, 6, 34, 54, 17, '#3a444f').r(15, 4, 34, 53, 17, '~#7a8794').p('M32 4C41.4 4 49 11.6 49 21V26H32Z', '#a7b3be').l('M32 5V25', '#3a444f', 1.8).r(29, 12, 6, 11, 3, CEU)
def fones(mic=False):
    d = D().l('M11 38V31A21 21 0 0 1 53 31V38', '#4a5562', 6.5).r(5, 33, 14, 22, 6.5, '~' + ROXO).r(45, 33, 14, 22, 6.5, '~' + ROXO).r(15, 35, 5, 18, 2.5, shade(ROXO, .6)).r(44, 35, 5, 18, 2.5, shade(ROXO, .6))
    return d.l('M52 54C52 59 46 60 38 60', '#4a5562', 3.6).c(36, 60, 3, ROXO) if mic else d
def microfone(): return D().l('M14 30A18 18 0 0 0 50 30M32 48V58M22 59H42', '#7d8894', 5).r(21, 4, 22, 38, 11, '~' + VERMELHO).l('M28 15H36M28 22H36M28 29H36', '#fff', 2.8, .75)
def caixa_som(): return D().r(13, 5, 38, 55, 11, '#1c2127').r(13, 3, 38, 55, 11, '~#4a5562').c(32, 17, 6, '#1c2127').c(32, 17, 2.8, '#94a1ae').c(32, 39, 12.5, '#1c2127').c(32, 39, 8.4, '~' + CIANO).c(32, 39, 3, '#eef2f6')
def controle(): return D().p('M18 17H46C55 17 59 27 61 41C62 50 58 54 53.6 54C48 54 46 45 41 45H23C18 45 16 54 10.4 54C6 54 2 50 3 41C5 27 9 17 18 17Z', shade(ROXO, .58)).p('M18 14H46C55 14 59 24 61 38C62 47 58 51 53.6 51C48 51 46 42 41 42H23C18 42 16 51 10.4 51C6 51 2 47 3 38C5 24 9 14 18 14Z', '~' + ROXO).l('M19 22V32M14 27H24', '#fff', 4).c(44, 23, 2.7, '#ffcf5c').c(50, 28, 2.7, '#5fd38a').c(43, 32, 2.7, '#ff8a8a')
def cartao(): return D().p('M12 14A10 10 0 0 1 22 4H40L54 18V50A10 10 0 0 1 44 60H22A10 10 0 0 1 12 50Z', '~#4a5562').l('M23 11V18M30 11V18M37 11V18', '#ffcf5c', 4).r(19, 28, 28, 23, 5, '#eef2f6').l('M25 36H41M25 43H35', '#9aa7b4', 3)
def pendrive(): return D().r(20, 3, 24, 20, 5, '#c4ced7').r(25.5, 9, 4.6, 6, 1.2, '#5b6773').r(34, 9, 4.6, 6, 1.2, '#5b6773').r(14, 20, 36, 41, 11, shade(VERDE, .58)).r(14, 19, 36, 40, 11, '~' + VERDE).l('M32 50V30M32 42L25 38V35M32 45L39 41V37', '#fff', 3).c(32, 50, 3.4, '#fff').c(25, 34, 2.4, '#fff').r(36.8, 32.6, 4.6, 4.6, 1, '#fff')
def processador():
    d = D()
    for i in (20, 28, 36, 44): d.l(f'M{i} 5V59M5 {i}H59', '#c9a94e', 3.6)
    return d.r(10, 10, 44, 44, 10, '~#3a444f').r(19, 19, 26, 26, 6, '~' + VERDE).c(25, 25, 2.2, '#fff')
def memoria():
    d = D().p('M4 24A7 7 0 0 1 11 17H53A7 7 0 0 1 60 24V46H4Z', '~#2f9a5b').r(4, 43, 56, 7, 2, '#c9a94e')
    for x in (10, 25, 40): d.r(x, 24, 14 if x < 40 else 14, 13, 3, '#20262d')
    return d
def rede(): return D().l('M32 34V46M12 54V46H52V54', '#94a1ae', 4).r(17, 5, 30, 28, 8, '~' + AZUL).l('M25 14H39M25 22H34', '#fff', 3.4).r(4, 47, 16, 14, 5, '~' + CIANO).r(24, 47, 16, 14, 5, '~' + CIANO).r(44, 47, 16, 14, 5, '~' + CIANO)
def pilha(): return D().r(22, 3, 20, 10, 4, '#94a1ae').r(13, 9, 38, 52, 10, '#2a313a').r(18, 14, 28, 42, 6, '#465260').r(18, 28, 28, 28, 6, '~' + VERDE).p('M34.6 21L25 38H31L29.4 50L39 33H33Z', '#fff')
def tv(): return D().l('M24 5L32 13L40 5', '#94a1ae', 4).r(4, 13, 56, 42, 11, '#2a313a').r(9, 18, 38, 32, 7, '~' + ROXO).c(53.5, 26, 2.4, '#ffcf5c').c(53.5, 34, 2.4, '#94a1ae').l('M18 59H22M42 59H46', '#94a1ae', 4)
def filmadora(): return D().p('M44 28L55 20.6C57.6 19 60 20.4 60 23.4V41C60 44 57.6 45.4 55 43.8L44 36.4Z', '#4a5562').r(4, 15, 43, 37, 11, '#2a313a').r(4, 13, 43, 36, 11, '~#66727f').c(21, 31, 9, '#eef2f6').c(21, 31, 5.4, VERMELHO)
def scanner(): return D().p('M8 34L48 8A4 4 0 0 1 53 14L16 38Z', '#94a1ae').r(4, 33, 56, 24, 9, '#3a444f').r(4, 31, 56, 23, 9, '~#66727f').r(11, 36, 34, 7, 3, '#7fe3f5').c(52, 44, 2.6, '#5fd38a')
def controle_remoto(): return D().r(19, 4, 26, 57, 11, '#1c2127').r(19, 3, 26, 56, 11, '~#4a5562').c(32, 14, 4, VERMELHO).c(32, 29, 7.6, '#eef2f6').c(32, 29, 3, '#4a5562').c(26.5, 43, 2.5, '#eef2f6').c(37.5, 43, 2.5, '#eef2f6').c(26.5, 51, 2.5, '#eef2f6').c(37.5, 51, 2.5, '#eef2f6')

def pessoas(): return D().c(45, 20, 8.6, shade(AZUL, .7)).p('M30 52C30 39 36 33 45 33S60 39 60 50C60 53 58 54 56 54H32Z', shade(AZUL, .7)).c(24, 18, 11, '~' + CEU).p('M4 55C4 41 12 34 24 34S44 41 44 55C44 58 42 60 39 60H9C6 60 4 58 4 55Z', '~' + CEU)
def pessoa(): return D().c(32, 19, 14.5, '~' + CEU).p('M6 56C6 44 16 37.5 32 37.5S58 44 58 56C58 59 56 60.5 53 60.5H11C8 60.5 6 59 6 56Z', '~' + CEU)
def lugar(): return D().p('M32 3A23 23 0 0 1 55 26C55 40 42 48 35 58.6A3.6 3.6 0 0 1 29 58.6C22 48 9 40 9 26A23 23 0 0 1 32 3Z', '~' + VERMELHO).p('M32 3A23 23 0 0 1 55 26C55 40 42 48 35 58.6C34.3 59.7 33.2 60.2 32 60.2Z', shade(VERMELHO, .78)).c(32, 26, 9, '#fff')
def tempo(): return D().c(25, 25, 17, '~' + AMARELO).p('M22 58A12 12 0 0 1 20.6 34.2A15 15 0 0 1 49 33A12.6 12.6 0 0 1 48 58Z', '~#dfe9f2')
def nuvem(): return D().p('M17 52A14 14 0 0 1 14.6 24.4A19 19 0 0 1 50.4 25.6A13.4 13.4 0 0 1 48 52Z', '~' + CEU).p('M17 52A14 14 0 0 1 14 24.4C22 25 27 30 28 37C35 34 42 40 42 52Z', '#fff', 'fill-opacity=".24"')
def loja(): return D().l('M21 24V17A11 11 0 0 1 43 17V24', '#94a1ae', 5).p('M12 20H52A4 4 0 0 1 56 23.7L58.6 49A10 10 0 0 1 48.6 60H15.4A10 10 0 0 1 5.4 49L8 23.7A4 4 0 0 1 12 20Z', '~' + AZUL).r(20.5, 30, 10, 10, 3.4, '#ff8a8a').r(33.5, 30, 10, 10, 3.4, '#5fd38a').r(20.5, 43, 10, 10, 3.4, '#ffcf5c').r(33.5, 43, 10, 10, 3.4, '#fff')
def lupa(): return D().l('M43 43L55.5 55.5', '#7a8794', 9.5).c(26.5, 26.5, 21, 'none', f'stroke="{CEU}" stroke-width="6"').c(26.5, 26.5, 18, '#cfeafa', 'fill-opacity=".55"').l('M16.5 25A10.5 10.5 0 0 1 25 16.5', '#fff', 3.6)
def grafico(): return janela(ESCURO, shade(ESCURO, 1.45)).l('M11 40H19L25 28L34 48L41 34L45 40H53', '#5fd38a', 3.8)
def pizza(): return D().c(30, 34, 26, shade(ROXO, .6)).c(30, 32, 26, '~' + ROXO).p('M30 32V6A26 26 0 0 1 52.5 45Z', '~' + AMARELO).p('M36 26V4C48 4 58 14 58 26Z', '~' + ROSA)
def captura(): return D().l('M6 18V14A8 8 0 0 1 14 6H18M46 6H50A8 8 0 0 1 58 14V18M58 46V50A8 8 0 0 1 50 58H46M18 58H14A8 8 0 0 1 6 50V46', CEU, 5).r(14, 20, 36, 27, 8, '~#536172').r(25, 15, 14, 9, 3.4, '#536172').c(32, 33, 8.4, '#eef2f6').c(32, 33, 5, VERMELHO)
def editor(c=CIANO): return D().r(6, 8, 46, 52, 11, shade('#f7f9fb', .72)).r(6, 5, 46, 52, 11, '~#f7f9fb').l('M15 18H36M15 27H31M15 36H25', '#9aa7b4', 3.2).p('M51.4 16.4A5.4 5.4 0 0 1 59 24L36.6 46.6L25.4 50.6A1.6 1.6 0 0 1 23.4 48.6L28.2 38.4Z', '~' + c).p('M51.4 16.4A5.4 5.4 0 0 1 59 24L55.6 27.4L47.8 20Z', VERMELHO)
def tocador(): return D().c(32, 33.5, 27, shade(VERMELHO, .6)).c(32, 31, 27, '~' + VERMELHO).p('M25 20.4C25 18 27.4 16.6 29.4 17.9L45 28.2C47 29.5 47 32.5 45 33.8L29.4 44.1C27.4 45.4 25 44 25 41.6Z', '#fff')
def onda(): return D().r(5, 8, 54, 52, 15, shade(ROSA, .58)).r(5, 5, 54, 52, 15, '~' + ROSA).l('M16 27V35M24 20V42M32 14V48M40 22V40M48 27V35', '#fff', 5)
def azulzinho(c, traco, w=4.4): return D().r(5, 8, 54, 52, 15, shade(c, .58)).r(5, 5, 54, 52, 15, '~' + c).l(traco, '#fff', w)
def ajuda(): return D().c(32, 33.5, 27, shade(AZUL, .6)).c(32, 31, 27, '~' + AZUL).l('M23.5 24A8.6 8.6 0 1 1 34 32.6C32.6 33 32 34 32 36', '#fff', 5).c(32, 44.5, 3.3, '#fff')
def ferramentas(): return engrenagem(LARANJA, '#ffffff')
def diploma(): return papel('#f3ead6').l('M19 18H31M19 26H40M19 34H33', '#b9a77f', 3).p('M37 48L34 61L41.5 57L49 61L46 48Z', shade(VERMELHO, .75)).c(41.5, 44, 9, '~' + VERMELHO).c(41.5, 44, 3.8, '#fff')
def disquete(): return D().p('M14 5H44L59 20V48A10 10 0 0 1 49 58H15A10 10 0 0 1 5 48V14A9 9 0 0 1 14 5Z', '~' + AZUL).r(17, 5, 24, 17, 4, '#eef2f6').r(32, 8, 5, 10, 2, AZUL).r(14, 32, 36, 26, 6, '#fff').l('M21 41H43M21 48H36', '#9aa7b4', 3)

def estilo(): return janela('#f3f6f9', AZUL).l('M25 27L21 47M37 27L33 47M17 33H42M15 41H40', AZUL, 3.6)
def chaves(): return codigo('#ffcf5c', 'M24 26C18 26 22 36 15 37C22 38 18 48 24 48M40 26C46 26 42 36 49 37C42 38 46 48 40 48').c(32, 37, 2.6, '#fff')
def fonte_codigo(): return codigo('#7cc4ff', 'M21 29L12.5 37L21 45M43 29L51.5 37L43 45M35 27L29 47')
def php(): return codigo('#b79bf0', 'M14 48V33H18A4.5 4.5 0 0 1 18 42H14M28 27V42M28 36A4 4 0 0 1 36 36V42M42 48V33H46A4.5 4.5 0 0 1 46 42H42')
def python(): return D().p('M31 4C21 4 18 8 18 14V21H33V24H12C6 24 4 29 4 35S7 46 12 46H17V38C17 33 21 30 26 30H38C43 30 46 27 46 22V14C46 8 41 4 31 4Z', '~' + AZUL).p('M33 60C43 60 46 56 46 50V43H31V40H52C58 40 60 35 60 29S57 18 52 18H50V24C50 30 46 34 40 34H27C22 34 18 37 18 42V50C18 56 23 60 33 60Z', '~' + AMARELO).c(26, 12.5, 2.8, '#fff').c(38, 51.5, 2.8, '#fff')
def markdown(): return D().r(4, 14, 56, 40, 11, shade(ESCURO, .6)).r(4, 11, 56, 40, 11, '~#536172').l('M13 40V23L21 32L29 23V40M44 23V39M37.5 33L44 39.6L50.5 33', '#fff', 4)
def programa(): return D().r(4, 9, 56, 49, 11, '#8a97a5').r(4, 7, 56, 48, 11, '~#eef2f6').p('M15 7H49A11 11 0 0 1 60 18V19H4V18A11 11 0 0 1 15 7Z', '~' + AZUL).l('M12 13H26', '#fff', 3).r(14, 26, 16, 21, 5, '~' + AZUL).l('M37 29H51M37 37H51M37 45H46', '#9aa7b4', 3.4)
def lixo(): return papel('#d5dce3').l('M23 32L41 50M41 32L23 50', '#7d8894', 5)
def fones_mic(): return fones(True)
def disco(): return D().r(9, 3, 46, 59, 11, '#3a444f').r(9, 3, 46, 57, 11, '~#7a8794').c(32, 25, 17, '#dfe6ec').c(32, 25, 17, 'none', 'stroke="#fff" stroke-width="1.6"').c(32, 25, 5, '#5b6773').l('M46 49L34 30', '#3a444f', 5).c(47, 50, 4.4, '#3a444f').c(18, 52, 2.8, '#5fd38a')
def carteira(): return D().p('M12 12H46A8 8 0 0 1 54 20V26H8V16A4 4 0 0 1 12 12Z', shade('#a9693a', .6)).r(14, 7, 34, 20, 5, '#8fdcb1').r(5, 18, 54, 41, 11, shade('#a9693a', .6)).r(5, 17, 54, 39, 11, '~#a9693a').r(39, 29, 22, 15, 7, '#ffcf5c').c(47, 36.5, 3, '#6b4a00')
def celular_troca(): return D().r(4, 8, 42, 34, 9, '#2a313a').r(8, 12, 34, 26, 5.5, '~' + AZUL).r(18, 45, 15, 5, 2.5, '#94a1ae').r(33, 19, 27, 42, 8.5, '#1c2127').r(36.5, 23, 20, 34, 5, '~' + VERDE).l('M41.5 40L45.5 44L52 36', '#fff', 3.6)
def diario(): return editor(LARANJA)
def menu_lista():
    d = D().r(8, 7, 48, 52, 13, '#8a97a5').r(8, 5, 48, 51, 13, '~#eef2f6')
    for y, c in ((17, VERMELHO), (30, VERDE), (43, AZUL)): d.r(16, y - 4, 8, 8, 3, c).l(f'M31 {y}H47', '#9aa7b4', 4)
    return d
def defeito(): return D().l('M14 24L5 18M13 37H3M15 48L6 55M50 24L59 18M51 37H61M49 48L58 55M25 12L20 4M39 12L44 4', '#4a5562', 4).c(32, 15, 9, '#4a5562').p('M32 18C44 18 51 26 51 38S43 61 32 61S13 50 13 38S20 18 32 18Z', '~' + VERMELHO).l('M32 19V60', shade(VERMELHO, .55), 3).c(23, 34, 3.6, shade(VERMELHO, .55)).c(41, 34, 3.6, shade(VERMELHO, .55)).c(25, 47, 3.2, shade(VERMELHO, .55)).c(39, 47, 3.2, shade(VERMELHO, .55))
def rosto(): return D().c(32, 33.5, 27, shade(AMARELO, .62)).c(32, 31, 27, '~' + AMARELO).r(20, 20, 6, 11, 3, '#5b4300').r(38, 20, 6, 11, 3, '#5b4300').p('M17 37H47A15 15 0 0 1 17 37Z', '#5b4300').p('M23 45.4A12 12 0 0 1 41 45.4A15 15 0 0 1 23 45.4Z', '#ff8a8a')
def sino(): return D().c(32, 54, 6.5, shade(AMARELO, .6)).p('M32 4A17 17 0 0 1 49 21V32C49 38 56 40 56 46C56 49 54 50.5 51 50.5H13C10 50.5 8 49 8 46C8 40 15 38 15 32V21A17 17 0 0 1 32 4Z', '~' + AMARELO).l('M23 21A9.5 9.5 0 0 1 29 12.6', '#fff', 3.6, .8)
def toque(): return D().r(4, 11, 56, 44, 11, '#3a444f').r(4, 9, 56, 43, 11, '~#7a8794').r(10, 15, 44, 22, 6, '#c4ced7').r(10, 40, 21, 7, 3, '#eef2f6').r(33, 40, 21, 7, 3, '#eef2f6').c(37, 25, 5, CEU).c(37, 25, 9, 'none', f'stroke="{CEU}" stroke-width="2" stroke-opacity=".6"')
def bt(): return azulzinho(AZUL, 'M20 21L43 41L32 50V12L43 21L20 41')
def janelas(): return D().r(17, 5, 43, 36, 9, shade(ROXO, .6)).r(4, 19, 47, 40, 10, '#8a97a5').r(4, 17, 47, 40, 10, '#eef2f6').p('M14 17H41A10 10 0 0 1 51 27V29H4V27A10 10 0 0 1 14 17Z', '~' + ROXO).c(12, 23, 2.2, '#fff').c(19, 23, 2.2, '#fff').l('M13 38H41M13 47H31', '#b8c3cd', 3.6)
def estrela(): return D().p('M32 5C33 20 44 31 59 32C44 33 33 44 32 59C31 44 20 33 5 32C20 31 31 20 32 5Z', '~' + ROXO, f'stroke="{ROXO}" stroke-width="4" stroke-linejoin="round"').p('M52 5C52.5 10 54 11.500 59 12C54 12.500 52.500 14 52 19C51.500 14 50 12.500 45 12C50 11.500 51.500 10 52 5Z', AMARELO, f'stroke="{AMARELO}" stroke-width="2.6" stroke-linejoin="round"').p('M13 45C13.500 50 15 51.500 20 52C15 52.500 13.500 54 13 59C12.500 54 11 52.500 6 52C11 51.500 12.500 50 13 45Z', ROSA, f'stroke="{ROSA}" stroke-width="2.6" stroke-linejoin="round"')
def globo_lingua(): return globo(VERDE).r(30, 32, 31, 27, 9, '#8a97a5').r(30, 32, 31, 25, 9, '#fff').l('M38.500 52L45.500 37L52.500 52M41 47H50', VERDE, 3.4)
def tela_remota(): return tela(VERDE, '<path d="M24 20V37L28.5 33L31.500 39.500L35 38L32 31.700H38Z" fill="#fff" stroke="#fff" stroke-width="1.600" stroke-linejoin="round"/>')
def telas_virtuais(): return D().r(19, 5, 41, 31, 8, '#2a313a').r(23, 9, 33, 23, 5, '~' + CIANO).r(4, 21, 43, 32, 9, '#1c2127').r(8, 25, 35, 24, 5.5, '~' + AZUL).r(15, 56, 21, 5, 2.5, '#94a1ae').l('M20 32V42L30 37Z', '#fff', 3)

def logo():
    """The one of the program: Tux, dressed up."""
    d = D().r(4, 6, 56, 56, 17, shade('#8b5cf6', .6)).r(4, 3, 56, 56, 17, '~#8b5cf6').p('M4 42.4A12 12 0 0 1 14 38H22.600C25.400 38 27.400 37.100 29.200 35.200L30.600 33.800C32 32.400 33.600 31.600 36 31.600H52A12 12 0 0 1 60 35V42A17 17 0 0 1 43 59H21A17 17 0 0 1 4 42Z', '#3daee9')
    d.p('M32 9C41 9 46.500 15.500 46.500 25V35C46.500 38 51 43 51 49C51 54.500 45 56 32 56S13 54.500 13 49C13 43 17.500 38 17.500 35V25C17.500 15.500 23 9 32 9Z', '#14181d')
    d.p('M32 23C34 18.500 43 18.500 43 27C43 31 41 33.500 41 37C41 41 45 44 45 48.500C45 52 40 53 32 53S19 52 19 48.500C19 44 23 41 23 37C23 33.500 21 31 21 27C21 18.500 30 18.500 32 23Z', '#ffffff')
    d.c(27, 25.500, 2.500, '#14181d').c(37, 25.500, 2.500, '#14181d').p('M27.500 30.500C29 28.600 35 28.600 36.500 30.500C35.500 33.500 33.500 34.500 32 34.500S28.500 33.500 27.500 30.500Z', '#ffb020')
    return d.p('M32 41L22.500 36.500A2 2 0 0 0 19.700 38.300V46.200A2 2 0 0 0 22.500 48L32 43.500L41.500 48A2 2 0 0 0 44.300 46.200V38.300A2 2 0 0 0 41.500 36.500Z', '#ff4d8d').c(32, 42.200, 3.600, '#d61f69')
