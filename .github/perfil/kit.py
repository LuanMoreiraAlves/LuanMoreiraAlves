"""Kit visual do perfil: tema terminal.

Todo texto vira <path> desenhado com a Geist Mono, então os SVGs ficam
idênticos em qualquer navegador, sem depender de fonte instalada.
"""
import os
from functools import lru_cache

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(AQUI, "..", "..", "assets"))

W = 1200          # largura de todas as peças
MARGEM = 48       # respiro lateral dentro da janela
BARRA = 46        # altura da barra de título
HOST = "luan@dev"

# Paleta
FUNDO = "#0b0f14"
FUNDO_BARRA = "#111720"
PAINEL = "#121821"
BORDA = "#232b36"
TEXTO = "#e6edf3"
APAGADO = "#8b949e"
SUTIL = "#4b5563"
VERDE = "#3fb950"
CIANO = "#56d4dd"
ROXO = "#d2a8ff"
AMBAR = "#e3b341"
VERMELHO = "#ff7b72"
# Níveis do gráfico de contribuições (vazio -> mais forte)
VERDES = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]

ARQUIVOS = {
    "regular": "GeistMono-Regular.ttf",
    "medio": "GeistMono-Medium.ttf",
    "negrito": "GeistMono-Bold.ttf",
}


@lru_cache(maxsize=None)
def _fonte(peso):
    f = TTFont(os.path.join(AQUI, "fontes", ARQUIVOS[peso]))
    return f, f.getBestCmap(), f["hmtx"], f.getGlyphSet(), f["head"].unitsPerEm


def n(v):
    """Número curto para atributos SVG."""
    return ("%.2f" % v).rstrip("0").rstrip(".")


def _glifo(cmap, ch):
    g = cmap.get(ord(ch))
    if g is None:
        raise ValueError("glifo ausente na Geist Mono: %r" % ch)
    return g


def largura(s, tam, peso="regular"):
    _, cmap, hmtx, _, upm = _fonte(peso)
    return sum(hmtx[_glifo(cmap, ch)][0] for ch in s) * tam / upm


def texto(s, x, y, tam, cor=TEXTO, peso="regular", ancora="start", opacidade=None):
    """Texto como <path>. y é a linha de base."""
    _, cmap, hmtx, gs, upm = _fonte(peso)
    esc = tam / upm
    if ancora == "middle":
        x -= largura(s, tam, peso) / 2
    elif ancora == "end":
        x -= largura(s, tam, peso)
    pen = SVGPathPen(gs, ntos=n)
    for ch in s:
        g = _glifo(cmap, ch)
        gs[g].draw(TransformPen(pen, (esc, 0, 0, -esc, x, y)))
        x += hmtx[g][0] * esc
    d = pen.getCommands()
    if not d:
        return ""
    op = ' opacity="%s"' % opacidade if opacidade is not None else ""
    return '<path d="%s" fill="%s"%s/>' % (d, cor, op)


def trechos(x, y, tam, partes):
    """Linha com trechos de cores/pesos diferentes. partes = [(texto, cor[, peso]), ...].
    Devolve (svg, x_final)."""
    out = []
    for p in partes:
        s, cor = p[0], p[1]
        peso = p[2] if len(p) > 2 else "regular"
        out.append(texto(s, x, y, tam, cor, peso))
        x += largura(s, tam, peso)
    return "".join(out), x


def prompt(x, y, comando, tam=20):
    return trechos(x, y, tam, [(HOST, VERDE, "medio"), (" ", TEXTO), ("~", CIANO), (" $ ", APAGADO), (comando, TEXTO)])


def cursor(x, y, tam=20):
    """Bloco de cursor piscando, alinhado à linha de base y."""
    return ('<rect x="%s" y="%s" width="%s" height="%s" fill="%s">'
            '<animate attributeName="opacity" values="1;0" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/>'
            "</rect>") % (n(x + 2), n(y - tam * 0.86), n(tam * 0.58), n(tam * 1.08), VERDE)


def janela(h, titulo, corpo, w=W):
    """Janela de terminal com barra de título e os três botões."""
    botoes = "".join('<circle cx="%d" cy="%s" r="6.5" fill="%s"/>' % (26 + i * 22, n(BARRA / 2), c)
                     for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
    titulo_svg = texto(titulo, w / 2, BARRA / 2 + 5.5, 15, APAGADO, ancora="middle")
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">'
        '<defs><clipPath id="jan"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>'
        '<g clip-path="url(#jan)">'
        '<rect width="{w}" height="{h}" fill="{fundo}"/>'
        '<rect width="{w}" height="{barra}" fill="{fundo_barra}"/>'
        '<rect y="{barra}" width="{w}" height="1" fill="{borda}"/>'
        "{botoes}{titulo}{corpo}"
        "</g>"
        '<rect x=".5" y=".5" width="{w1}" height="{h1}" rx="13.5" stroke="{borda}"/>'
        "</svg>\n"
    ).format(w=w, h=h, w1=w - 1, h1=h - 1, fundo=FUNDO, barra=BARRA, fundo_barra=FUNDO_BARRA,
             borda=BORDA, botoes=botoes, titulo=titulo_svg, corpo=corpo)


def salvar(nome, svg):
    os.makedirs(ASSETS, exist_ok=True)
    caminho = os.path.join(ASSETS, nome)
    with open(caminho, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print("gerado %s (%.0f KB)" % (os.path.relpath(caminho), len(svg.encode()) / 1024))
