"""Gera assets/atividade.svg com os números e o gráfico de contribuições dos últimos 12 meses.
Roda todo dia pela Action. Uso: GITHUB_TOKEN=... python .github/perfil/atividade.py

Usa só o que a API pública mostra do perfil: contribuições privadas entram como
contagem anônima, e só se a opção de mostrar contribuições privadas estiver ligada."""
import json
import os
import urllib.request
from datetime import date, datetime

from kit import (APAGADO, BORDA, MARGEM, PAINEL, SUTIL, TEXTO, VERDE, VERDES, W, janela, largura, n, prompt, salvar,
                 texto)

LOGIN = "LuanMoreiraAlves"
DIAS = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
NIVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

CONSULTA = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount contributionLevel } }
      }
    }
  }
}"""


def buscar():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": CONSULTA, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"},
    )
    corpo = json.load(urllib.request.urlopen(req, timeout=30))
    if corpo.get("errors"):
        raise SystemExit(corpo["errors"])
    return corpo["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def numeros(cal, hoje):
    dias = [d for s in cal["weeks"] for d in s["contributionDays"]]
    dias = [d for d in dias if date.fromisoformat(d["date"]) <= hoje]
    ativos = sum(1 for d in dias if d["contributionCount"] > 0)

    maior = atual = 0
    for d in dias:
        atual = atual + 1 if d["contributionCount"] > 0 else 0
        maior = max(maior, atual)
    # sequência atual: conta para trás a partir de hoje (ou de ontem, se hoje ainda está zerado)
    seq = 0
    resto = list(dias)
    if resto and resto[-1]["contributionCount"] == 0:
        resto.pop()
    for d in reversed(resto):
        if d["contributionCount"] == 0:
            break
        seq += 1

    por_dia = [0] * 7
    for d in dias:
        por_dia[d["weekday"]] += d["contributionCount"]
    forte = DIAS[por_dia.index(max(por_dia))] if any(por_dia) else "—"
    return {"total": cal["totalContributions"], "ativos": ativos, "maior": maior, "atual": seq, "forte": forte}


def fmt(v):
    return "{:,}".format(v).replace(",", ".") if isinstance(v, int) else v


def bloco(x, y, w, valor, rotulo, destaque=False):
    h = 104
    return ('<rect x="%s" y="%d" width="%s" height="%d" rx="10" fill="%s" stroke="%s"/>' % (n(x), y, n(w), h, PAINEL, BORDA)
            + texto(fmt(valor), x + 22, y + 60, 42, VERDE if destaque else TEXTO, "negrito")
            + texto(rotulo, x + 22, y + 87, 15, APAGADO))


def grafico(cal, x0, y0, largura_total, hoje):
    semanas = cal["weeks"]
    passo = largura_total / len(semanas)
    cel = passo * 0.78
    out = []
    ultimo_mes, ultimo_col = None, -10
    for c, semana in enumerate(semanas):
        dias = semana["contributionDays"]
        mes = date.fromisoformat(dias[0]["date"]).month
        if mes != ultimo_mes:
            if c - ultimo_col >= 3 and c < len(semanas) - 1:
                out.append(texto(MESES[mes - 1], x0 + c * passo, y0 - 12, 14, APAGADO))
                ultimo_col = c
            ultimo_mes = mes
        for d in dias:
            if date.fromisoformat(d["date"]) > hoje:
                continue
            cor = VERDES[NIVEL.get(d["contributionLevel"], 0)]
            out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="3" fill="%s"/>'
                       % (n(x0 + c * passo), n(y0 + d["weekday"] * passo), n(cel), n(cel), cor))
    return "".join(out), 7 * passo


def gerar(cal, agora):
    hoje = agora.date()
    num = numeros(cal, hoje)
    corpo = []
    s, _ = prompt(MARGEM, 98, "atividade --ultimos-12-meses")
    corpo.append(s)

    util = W - 2 * MARGEM
    vao = 16
    wb = (util - 3 * vao) / 4
    itens = [(num["total"], "contribuições", True), (num["ativos"], "dias ativos", False),
             (num["maior"], "maior sequência (dias)", False), (num["forte"], "dia mais produtivo", False)]
    for i, (v, r, dest) in enumerate(itens):
        corpo.append(bloco(MARGEM + i * (wb + vao), 128, wb, v, r, dest))

    s, alt = grafico(cal, MARGEM, 290, util, hoje)
    corpo.append(s)

    yl = 290 + alt + 30
    corpo.append(texto("atualizado em %s" % agora.strftime("%d/%m/%Y"), MARGEM, yl, 14, SUTIL))
    # legenda: menos ■■■■■ mais
    x = W - MARGEM
    x -= largura("mais", 14)
    corpo.append(texto("mais", x, yl, 14, APAGADO))
    x -= 10
    for cor in reversed(VERDES):
        x -= 15
        corpo.append('<rect x="%s" y="%d" width="15" height="15" rx="3" fill="%s"/>' % (n(x), yl - 12, cor))
        x -= 4
    x -= 6
    corpo.append(texto("menos", x, yl, 14, APAGADO, ancora="end"))
    return janela(yl + 30, "~/atividade", "".join(corpo))


if __name__ == "__main__":
    try:
        from zoneinfo import ZoneInfo
        agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
    except Exception:
        agora = datetime.now()
    salvar("atividade.svg", gerar(buscar(), agora))
