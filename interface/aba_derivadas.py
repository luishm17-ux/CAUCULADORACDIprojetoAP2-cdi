"""Aba da Aula 3 — Derivadas."""

from __future__ import annotations

import pandas as pd
import streamlit as st
import sympy as sp

from calculo import derivadas as D
from calculo import graficos
from calculo.entrada import ler_funcao
from calculo.funcoes import formatar_numero

from .componentes import (
    campo_funcao,
    campo_numero,
    erros_amigaveis,
    mostrar_figura,
    mostrar_passos,
    selo_verificacao,
)

EXEMPLOS_RAPIDOS = {
    "Polinômio (potência + soma)": "x^3 - 3*x + 2",
    "Produto": "x^2*sin(x)",
    "Quociente": "(x^2 + 1)/(x - 3)",
    "Cadeia": "(3*x^2 + 1)^4",
    "Exponencial e logaritmo": "x*exp(-x) + ln(x^2 + 1)",
}


def render() -> None:
    st.header("Aula 3 — Derivadas")
    st.write(
        "O programa aplica **as regras de derivação uma a uma** (e mostra o passo a passo), "
        "depois confere o resultado com o SymPy."
    )
    abas = st.tabs(["Calculadora", "As regras, uma por uma"])
    with abas[0]:
        with erros_amigaveis():
            _calculadora()
    with abas[1]:
        with erros_amigaveis():
            _demonstracoes()


# --------------------------------------------------------------------------- #


def _calculadora() -> None:
    escolha = st.selectbox("Exemplo pronto", ["— digitar a minha —", *EXEMPLOS_RAPIDOS], key="deriv_exemplo")
    padrao = EXEMPLOS_RAPIDOS.get(escolha, "x^3 - 3*x + 2")
    c1, c2 = st.columns([4, 1])
    with c1:
        expr = campo_funcao("f(x)", padrao, f"deriv_f_{escolha}")
    with c2:
        ordem = st.number_input("Ordem", min_value=1, max_value=4, value=1, step=1, key="deriv_ordem")
    if expr is None:
        return

    resultado = D.derivar_com_passos(expr)
    st.latex(r"f(x) = " + sp.latex(expr))
    if ordem == 1:
        st.latex(r"f'(x) = " + sp.latex(resultado.derivada))
    else:
        derivada_n = D.derivar(expr, int(ordem))
        st.latex(r"f'(x) = " + sp.latex(resultado.derivada))
        st.latex(rf"f^{{({int(ordem)})}}(x) = " + sp.latex(derivada_n))
    selo_verificacao(
        resultado.verificada,
        "Conferido: o resultado das regras coincide com sympy.diff.",
        "O resultado das regras difere do SymPy — confira a expressão.",
    )
    st.markdown("**Regras usadas:** " + " · ".join(resultado.regras_usadas))
    with st.expander("Ver o passo a passo completo", expanded=True):
        mostrar_passos(
            resultado.passos,
            lambda p: r"\frac{d}{dx}\left[" + sp.latex(p.expressao) + r"\right] = " + sp.latex(p.resultado),
        )

    st.subheader("Derivada em um ponto e reta tangente")
    a = campo_numero("Ponto x = a", "1", "deriv_ponto")
    janela = st.slider("Largura da janela do gráfico", 1.0, 12.0, 6.0, 0.5, key="deriv_janela")
    tangente = None
    if a is not None:
        try:
            ponto = D.derivada_no_ponto(expr, a)
            c1, c2, c3 = st.columns(3)
            c1.metric(f"f({formatar_numero(a)})", formatar_numero(round(float(ponto.valor_funcao), 6)))
            c2.metric(f"f′({formatar_numero(a)})  — inclinação", formatar_numero(round(float(ponto.inclinacao), 6)))
            c3.metric("Reta tangente", "y = " + sp.sstr(sp.expand(ponto.reta_tangente)).replace("**", "^"))
            tangente = ponto.reta_tangente
            sinal = float(ponto.inclinacao)
            comportamento = "crescente" if sinal > 0 else "decrescente" if sinal < 0 else "com tangente horizontal (possível máximo, mínimo ou ponto de sela)"
            st.info(
                f"**Interpretação.** f′(a) é a *taxa de variação instantânea*: perto de x = {formatar_numero(a)}, "
                f"a função está {comportamento}. Em um problema real, f′ é a velocidade (se f é posição), o custo "
                "marginal (se f é custo), etc."
            )
        except Exception as erro:  # noqa: BLE001 - mostra a mensagem amigável e segue com o gráfico
            st.warning(str(erro))
    centro = float(a) if a is not None and a.is_real else 0.0
    mostrar_figura(
        graficos.grafico_derivada(
            expr,
            resultado.derivada,
            centro - janela / 2,
            centro + janela / 2,
            ponto=a if tangente is not None else None,
            tangente=tangente,
        )
    )

    st.subheader("Análise de variação (crescimento, extremos e concavidade)")
    analise = D.analisar_variacao(expr)
    c1, c2 = st.columns(2)
    c1.markdown(f"**Crescente (f′ > 0):** {analise.crescente}")
    c1.markdown(f"**Decrescente (f′ < 0):** {analise.decrescente}")
    c2.markdown(f"**Concavidade para cima (f″ > 0):** {analise.concavidade_cima}")
    c2.markdown(f"**Concavidade para baixo (f″ < 0):** {analise.concavidade_baixo}")
    if analise.pontos_criticos:
        st.dataframe(
            pd.DataFrame(
                {
                    "x": [formatar_numero(p[0]) for p in analise.pontos_criticos],
                    "f(x)": [formatar_numero(p[1]) for p in analise.pontos_criticos],
                    "Classificação": [p[2] for p in analise.pontos_criticos],
                }
            ),
            hide_index=True,
        )
    else:
        st.caption("Sem pontos críticos reais (f′ nunca se anula) ou não foi possível determiná-los.")


def _demonstracoes() -> None:
    st.write(
        "Um exemplo executável para cada regra. Cada linha é calculada na hora pelo derivador do projeto "
        "e conferida contra `sympy.diff`."
    )
    linhas = []
    for demo in D.DEMONSTRACOES:
        expr = ler_funcao(demo["funcao"])
        r = D.derivar_com_passos(expr)
        linhas.append(
            {
                "Regra": demo["regra"],
                "f(x)": demo["funcao"].replace("*", "·"),
                "f′(x)": sp.sstr(r.derivada).replace("**", "^"),
                "Conferido com SymPy": "✔" if r.verificada else "✘",
            }
        )
    st.dataframe(pd.DataFrame(linhas), hide_index=True)
    st.markdown(f"**{len({d['regra'] for d in D.DEMONSTRACOES})} regras distintas demonstradas.**")
    for demo in D.DEMONSTRACOES:
        with st.expander(f"{demo['regra']} — f(x) = {demo['funcao']}"):
            st.latex(demo["formula"])
            r = D.derivar_com_passos(ler_funcao(demo["funcao"]))
            mostrar_passos(
                r.passos,
                lambda p: r"\frac{d}{dx}\left[" + sp.latex(p.expressao) + r"\right] = " + sp.latex(p.resultado),
            )
            st.latex(r"f'(x) = " + sp.latex(r.derivada))

