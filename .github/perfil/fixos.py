"""Gera as peças fixas do perfil: cabeçalho, projetos, stack e contato.
Uso: python .github/perfil/fixos.py"""
import random

from kit import (AMBAR, APAGADO, BORDA, CIANO, MARGEM, ROXO, SUTIL, TEXTO, VERDE, VERDES, VERMELHO, W, cursor,
                 janela, largura, n, prompt, salvar, texto, trechos)

LINKEDIN = "linkedin.com/in/luan-moreira-9656902a2"


# ---------------------------------------------------------------- cabeçalho
# "LM" desenhado como um gráfico de contribuições do GitHub.
LOGO = [a + ".." + b for a, b in zip(
    ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    ["#.....#", "##...##", "#.#.#.#", "#..#..#", "#.....#", "#.....#", "#.....#"],
)]


def logo(x0, y0, cel=21, vao=5):
    sorteio = random.Random(14)  # fixo: o logo sai sempre igual
    linhas = ["." * (len(LOGO[0]) + 2)] + ["." + l + "." for l in LOGO] + ["." * (len(LOGO[0]) + 2)]
    passo = cel + vao
    out = []
    for r, linha in enumerate(linhas):
        for c, ch in enumerate(linha):
            if ch == "#":
                cor = sorteio.choice((VERDES[4], VERDES[4], VERDES[3]))
            else:
                borda = r in (0, len(linhas) - 1) or c in (0, len(linha) - 1)
                cor = VERDES[1] if borda and sorteio.random() < 0.18 else VERDES[0]
            out.append('<rect x="%s" y="%s" width="%d" height="%d" rx="4" fill="%s"/>'
                       % (n(x0 + c * passo), n(y0 + r * passo), cel, cel, cor))
    return "".join(out), len(linhas[0]) * passo - vao, len(linhas) * passo - vao


def cabecalho():
    corpo = []
    s, _ = prompt(MARGEM, 98, "neofetch")
    corpo.append(s)

    x = 548
    corpo.append(texto("Luan Moreira Alves", x, 178, 44, TEXTO, "negrito"))
    corpo.append(texto("desenvolvedor full stack", x, 216, 22, VERDE, "medio"))
    corpo.append('<rect x="%d" y="238" width="%d" height="1" fill="%s"/>' % (x, W - MARGEM - x, BORDA))

    info = [
        ("empresa", "Clipei"),
        ("local", "Marília, SP"),
        ("formação", "Análise e Desenv. de Sistemas · Unimar"),
        ("foco", "web e mobile, do banco de dados à interface"),
        ("uptime", "programando desde 2023"),
    ]
    y = 278
    for chave, valor in info:
        s, _ = trechos(x, y, 18, [(chave.ljust(10), ROXO), (valor, TEXTO)])
        corpo.append(s)
        y += 33
    # paleta de cores, como no neofetch
    for i, cor in enumerate(("#30363d", VERMELHO, VERDE, AMBAR, "#58a6ff", ROXO, CIANO, TEXTO)):
        corpo.append('<rect x="%d" y="%d" width="30" height="18" fill="%s"/>' % (x + i * 30, y - 8, cor))

    s, lw, lh = logo(MARGEM, 0)
    topo = 150 + ((y + 10 - 150) - lh) / 2
    corpo.append('<g transform="translate(0 %s)">%s</g>' % (n(topo), s))

    yp = y + 50
    s, xf = prompt(MARGEM, yp, "")
    corpo.append(s + cursor(xf, yp))
    salvar("cabecalho.svg", janela(yp + 34, "luan@dev: ~ — zsh", "".join(corpo)))



# ---------------------------------------------------------------- projetos
PROJETOS = [
    ("arenly/", "privado",
     "App de agendamento de quadras esportivas, feito em parceria.",
     "CI a cada PR: testes de componente, ponta a ponta e contrato de API.",
     ["React Native", "Expo", "TypeScript", "Java", "Spring Boot"]),
    ("loja-streetwear/", "privado",
     "E-commerce de streetwear e sneakers construído do zero.",
     "Em desenvolvimento, com deploy na Cloudflare.",
     ["Nuxt 4", "Vue", "TypeScript", "Cloudflare", "GitHub Actions"]),
    ("controle_de_gastos/", "público",
     "App de finanças pessoais com gráfico de gastos por categoria.",
     "Dados salvos no próprio aparelho, em SQLite.",
     ["Flutter", "Dart", "SQLite"]),
]


def selo(x_dir, y, rotulo, cor):
    """Selo com contorno, alinhado à direita em x_dir; y é a linha de base do texto."""
    tam, pad = 15, 12
    w = largura(rotulo, tam) + 2 * pad
    x = x_dir - w
    return ('<rect x="%s" y="%s" width="%s" height="28" rx="14" fill="%s" fill-opacity=".1" stroke="%s" stroke-opacity=".7"/>'
            % (n(x), n(y - 19), n(w), cor, cor)) + texto(rotulo, x + pad, y, tam, cor)


def projetos():
    corpo = []
    s, _ = prompt(MARGEM, 98, "ls -l ~/projetos")
    corpo.append(s)
    xn = MARGEM + 128
    y = 158
    for i, (nome, vis, desc, detalhe, stack) in enumerate(PROJETOS):
        if i:
            corpo.append('<rect x="%d" y="%d" width="%d" height="1" fill="%s"/>' % (MARGEM, y - 44, W - 2 * MARGEM, BORDA))
        corpo.append(texto("drwxr-xr-x", MARGEM, y - 2, 15, SUTIL))
        corpo.append(texto(nome, xn, y, 23, CIANO, "negrito"))
        corpo.append(selo(W - MARGEM, y - 2, vis, VERDE if vis == "público" else AMBAR))
        corpo.append(texto(desc, xn, y + 36, 18, TEXTO))
        corpo.append(texto(detalhe, xn, y + 64, 17, APAGADO))
        corpo.append(texto("  ·  ".join(stack), xn, y + 96, 16, ROXO))
        y += 168
    salvar("projetos.svg", janela(y - 26, "~/projetos", "".join(corpo)))


# ---------------------------------------------------------------- stack
STACK = [
    ("back-end", ROXO, ["php", "laravel", "java", "spring boot", "node.js"]),
    ("front-end", CIANO, ["react", "vue", "nuxt", "typescript", "tailwind"]),
    ("mobile", AMBAR, ["react native", "expo", "flutter"]),
    ("dados-infra", VERDE, ["mysql", "postgresql", "docker", "github actions", "cloudflare"]),
]


def chip(x, y, rotulo, cor):
    """Etiqueta da tecnologia; y é a linha de base do texto. Devolve (svg, largura)."""
    tam, pad = 17, 14
    w = largura(rotulo, tam) + 2 * pad
    svg = ('<rect x="%s" y="%s" width="%s" height="36" rx="8" fill="%s" fill-opacity=".08" stroke="%s" stroke-opacity=".55"/>'
           % (n(x), n(y - 24), n(w), cor, cor)) + texto(rotulo, x + pad, y, tam, TEXTO)
    return svg, w


def stack():
    corpo = []
    s, _ = prompt(MARGEM, 98, "tree ~/stack")
    corpo.append(s)
    corpo.append(texto("~/stack", MARGEM, 146, 19, CIANO, "medio"))
    xl = MARGEM + 10            # linha vertical da árvore
    y0, passo = 204, 58
    ys = [y0 + i * passo for i in range(len(STACK))]
    corpo.append('<rect x="%d" y="158" width="1.5" height="%s" fill="%s"/>' % (xl, n(ys[-1] - 6 - 158), SUTIL))
    for (cat, cor, itens), y in zip(STACK, ys):
        corpo.append('<rect x="%d" y="%s" width="22" height="1.5" fill="%s"/>' % (xl, n(y - 6), SUTIL))
        corpo.append(texto(cat + "/", xl + 34, y, 19, cor, "medio"))
        x = MARGEM + 250
        for item in itens:
            s, w = chip(x, y, item, cor)
            corpo.append(s)
            x += w + 10
    salvar("stack.svg", janela(ys[-1] + 52, "~/stack", "".join(corpo)))


# ---------------------------------------------------------------- contato
def contato():
    corpo = []
    s, _ = prompt(MARGEM, 98, "contato")
    corpo.append(s)
    linhas = [("linkedin", LINKEDIN), ("github", "github.com/LuanMoreiraAlves")]
    y = 142
    for chave, valor in linhas:
        s, _ = trechos(MARGEM, y, 19, [(chave.ljust(10), ROXO), ("→  ", SUTIL), (valor, CIANO)])
        corpo.append(s)
        y += 34
    s, _ = prompt(MARGEM, y + 20, "exit")
    corpo.append(s)
    corpo.append(texto("[processo concluído]", MARGEM, y + 56, 17, APAGADO))
    salvar("contato.svg", janela(y + 88, "luan@dev: ~ — zsh", "".join(corpo)))


if __name__ == "__main__":
    cabecalho()
    projetos()
    stack()
    contato()
