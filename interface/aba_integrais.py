"""Aba da Aula 4 — Integrais."""

from __future__ import annotations

import pandas as pd
import streamlit as st
import sympy as sp

from calculo import graficos
from calculo import integrais as I
from calculo.entrada import ler_funcao
from calculo.funcoes import formatar_numero

from .componentes import (
    campo_funcao,
    campo_numero,
    erros_amigaveis,
    latex_integrando,
    mostrar_figura,
    mostrar_passos,
    selo_verificacao,
    seletor,
)
from .estilo import passo

EXEMPLOS_RAPIDOS = {
    "Polinômio (potência + soma)": "3*x^2 - 2*x + 7",
    "Exponencial": "exp(x) + 2^x",
    "Trigonométrica": "sin(x) + cos(x)",
    "Substituição": "2*x*exp(x^2)",
    "Substituição linear": "cos(3*x + 1)",
    "Logaritmo (1/x)": "1/x",
}


def _titulo_passo(p) -> str:
    v = sp.latex(p.variavel)
    return r"\int " + latex_integrando(p.integrando) + rf"\,d{v} = " + sp.latex(p.resultado) + " + C"


def render() -> None:
    passo(2, "Informe os valores", "escolha o tipo de integral")
    modo = seletor(
        "Modo",
        ["Integral indefinida", "Integral definida e área", "Ver as regras, uma por uma"],
        "integrais_modo",
    )
    with erros_amigaveis():
        if modo == "Integral indefinida":
            _indefinida()
        elif modo == "Integral definida e área":
            _definida()
        else:
            _demonstracoes()


# --------------------------------------------------------------------------- #


def _indefinida() -> None:
    escolha = st.selectbox("Exemplo pronto", ["— digitar a minha —", *EXEMPLOS_RAPIDOS], key="integ_exemplo")
    padrao = EXEMPLOS_RAPIDOS.get(escolha, "3*x^2 - 2*x + 7")
    expr = campo_funcao("f(x)", padrao, f"integ_f_{escolha}")
    if expr is None:
        return
    passo(3, "Resultado")
    r = I.integrar_com_passos(expr)
    st.latex(r"\int " + latex_integrando(expr) + r"\,dx = " + sp.latex(r.primitiva) + " + C")
    selo_verificacao(
        r.verificada,
        "Conferido: derivando a primitiva obtemos de volta o integrando (F′(x) = f(x)).",
        "Não consegui confirmar F′(x) = f(x) — confira a expressão.",
    )
    st.markdown("**Regras usadas:** " + " · ".join(r.regras_usadas))
    if I.I_SYMPY in r.regras_usadas:
        st.caption(
            "ℹ️ Parte desta integral exige um método que este projeto não implementa (por exemplo, integração por "
            "partes); essa etapa foi resolvida pelo SymPy e está marcada no passo a passo."
        )
    with st.expander("Ver o passo a passo completo", expanded=True):
        mostrar_passos(r.passos, _titulo_passo)


def _definida() -> None:
    c1, c2, c3 = st.columns([3, 1, 1])
    with c1:
        expr = campo_funcao("f(x)", "x^2", "def_f")
    with c2:
        a = campo_numero("Limite inferior a", "0", "def_a")
    with c3:
        b = campo_numero("Limite superior b", "3", "def_b")
    if expr is None or a is None or b is None:
        return
    passo(3, "Resultado")
    r = I.integral_definida(expr, a, b)

    st.latex(rf"\int_{{{sp.latex(a)}}}^{{{sp.latex(b)}}} {latex_integrando(expr)}\,dx = " + (r"\text{diverge}" if r.tipo == "impropria_divergente" else sp.latex(r.valor)))
    for linha in r.explicacao:
        st.markdown("- " + linha)

    if r.tipo in ("propria", "nula") and r.valor_numerico is not None:
        c1, c2, c3 = st.columns(3)
        c1.metric("Valor exato (F(b) − F(a))", formatar_numero(r.valor, True))
        c2.metric("Valor numérico (scipy)", f"{r.valor_numerico:.8g}")
        c3.metric("Diferença", f"{r.erro_numerico:.2e}")
        if r.erro_numerico is not None and r.erro_numerico < 1e-6:
            st.success("✔ O valor exato coincide com a integração numérica independente.")
    if r.area_geometrica is not None:
        st.metric("Área geométrica total", f"{r.area_geometrica:.6g}")
    for frase in I.interpretar_definida(r):
        st.info(frase)

    af, bf = sorted([float(a), float(b)])
    if af != bf:
        mostrar_figura(graficos.grafico_integral(expr, af, bf))
    if r.riemann:
        st.subheader("Somas de Riemann: aproximando a área com retângulos")
        st.caption("Quanto mais retângulos, mais perto do valor exato — é a definição da integral.")
        tabela = pd.DataFrame(r.riemann).rename(
            columns={"n": "n retângulos", "esquerda": "Esquerda", "direita": "Direita", "ponto_medio": "Ponto médio", "trapezio": "Trapézios"}
        )
        st.dataframe(tabela, hide_index=True)
        c1, c2 = st.columns(2)
        n = c1.slider("Número de retângulos", 2, 60, 8, key="def_n")
        tipo = c2.selectbox("Tipo de soma", ["ponto_medio", "esquerda", "direita"], key="def_tipo", format_func=lambda t: "ponto médio" if t == "ponto_medio" else t)
        mostrar_figura(graficos.grafico_riemann(expr, af, bf, int(n), tipo))


def _demonstracoes() -> None:
    st.write(
        "Um exemplo executável para cada regra. Cada primitiva é calculada pelo integrador do projeto e "
        "conferida **derivando-a**."
    )
    linhas = []
    for demo in I.DEMONSTRACOES:
        r = I.integrar_com_passos(ler_funcao(demo["funcao"]))
        linhas.append(
            {
                "Regra": demo["regra"],
                "f(x)": demo["funcao"].replace("*", "·"),
                "∫ f(x) dx": sp.sstr(r.primitiva).replace("**", "^") + " + C",
                "F′ = f ?": "✔" if r.verificada else "✘",
            }
        )
    st.dataframe(pd.DataFrame(linhas), hide_index=True)
    st.markdown(f"**{len({d['regra'] for d in I.DEMONSTRACOES})} regras distintas demonstradas.**")
    for demo in I.DEMONSTRACOES:
        with st.expander(f"{demo['regra']} — f(x) = {demo['funcao']}"):
            st.latex(demo["formula"])
            r = I.integrar_com_passos(ler_funcao(demo["funcao"]))
            mostrar_passos(r.passos, _titulo_passo)
