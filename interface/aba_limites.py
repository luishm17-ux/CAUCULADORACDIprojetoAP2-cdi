"""Aba da Aula 2 — Limites."""

from __future__ import annotations

import pandas as pd
import streamlit as st
import sympy as sp

from calculo import graficos
from calculo.entrada import x
from calculo.funcoes import formatar_numero
from calculo.limites import (
    EXEMPLOS,
    ResultadoLimite,
    calcular_limite,
    calcular_limite_por_partes,
    verificar_propriedades,
)

from .componentes import (
    campo_funcao,
    campo_numero,
    erros_amigaveis,
    mostrar_figura,
    selecionar_exemplo,
)


def render() -> None:
    st.header("Aula 2 — Limites")
    st.write(
        "Calcule limites **pelos dois lados** e no infinito, descubra quando o limite **não existe** e "
        "classifique a continuidade."
    )
    modo = st.radio(
        "O que você quer fazer?",
        ["Limite de uma função", "Função definida por partes", "Propriedades dos limites"],
        horizontal=True,
        key="limites_modo",
    )
    with erros_amigaveis():
        if modo == "Limite de uma função":
            _limite_simples()
        elif modo == "Função definida por partes":
            _por_partes()
        else:
            _propriedades()


# --------------------------------------------------------------------------- #


def _limite_simples() -> None:
    exemplo = selecionar_exemplo("Exemplo pronto", EXEMPLOS, "limites_exemplo")
    sufixo = exemplo["nome"] if exemplo else "livre"
    if exemplo:
        st.caption("📌 " + exemplo["historia"])
    c1, c2 = st.columns([3, 1])
    with c1:
        expr = campo_funcao("f(x)", exemplo["funcao"] if exemplo else "(x^2 - 1)/(x - 1)", f"limites_f_{sufixo}")
    with c2:
        ponto = campo_numero("x tende a", exemplo["ponto"] if exemplo else "1", f"limites_a_{sufixo}", infinito=True)
    if expr is None or ponto is None:
        return
    with st.spinner("Calculando…"):
        r = calcular_limite(expr, ponto)
    _mostrar(r, chave=sufixo)


def _por_partes() -> None:
    st.write("f(x) = **g(x)** se x < a  ·  f(a) = **c** (opcional)  ·  **h(x)** se x > a")
    c1, c2, c3 = st.columns(3)
    with c1:
        g = campo_funcao("g(x), para x < a", "x + 1", "partes_g")
    with c2:
        h = campo_funcao("h(x), para x > a", "x^2 + 1", "partes_h")
    with c3:
        a = campo_numero("a", "1", "partes_a")
    definida = st.checkbox("f está definida em x = a", value=True, key="partes_def")
    valor = None
    if definida:
        valor = st.number_input("Valor de f(a)", value=2.0, step=0.5, key="partes_fa")
    if g is None or h is None or a is None:
        return
    r = calcular_limite_por_partes(g, h, a, sp.nsimplify(valor, rational=True) if valor is not None else None)
    _mostrar(r, chave="partes")


def _propriedades() -> None:
    st.write("Confira que o limite da soma, do produto, do quociente… é a soma, o produto, o quociente… dos limites.")
    c1, c2, c3 = st.columns(3)
    with c1:
        f = campo_funcao("f(x)", "x^2 + 1", "prop_f")
    with c2:
        g = campo_funcao("g(x)", "3*x - 2", "prop_g")
    with c3:
        a = campo_numero("x tende a", "2", "prop_a")
    if f is None or g is None or a is None:
        return
    linhas = verificar_propriedades(f, g, a)
    st.dataframe(
        pd.DataFrame(
            {
                "Propriedade": [l["propriedade"] for l in linhas],
                "Limite da operação": [l["limite_da_operacao"] for l in linhas],
                "Operação entre os limites": [l["operacao_entre_limites"] for l in linhas],
                "Confere?": ["✔" if l["confere"] else "✘" for l in linhas],
            }
        ),
        hide_index=True,
    )


# --------------------------------------------------------------------------- #


def _latex_limite(r: ResultadoLimite) -> str:
    pedido = sp.Limit(r.expr, x, r.ponto) if not isinstance(r.expr, sp.Piecewise) else None
    inicio = sp.latex(pedido) if pedido is not None else rf"\lim_{{x \to {sp.latex(r.ponto)}}} f(x)"
    if r.status == "existe":
        fim = sp.latex(r.valor)
    elif r.status == "infinito":
        fim = r"+\infty" if r.valor == sp.oo else r"-\infty"
    elif r.status == "nao_existe":
        fim = r"\text{não existe}"
    else:
        fim = r"\text{indeterminado}"
    return f"{inicio} = {fim}"


def _mostrar(r: ResultadoLimite, chave: str) -> None:
    st.latex(_latex_limite(r))
    if r.status == "existe":
        st.success(f"O limite **existe** e vale {r.resultado_texto}.")
    elif r.status == "infinito":
        st.warning(f"Limite **infinito**: f(x) tende a {r.resultado_texto} (não é um número real).")
    elif r.status == "nao_existe":
        st.error("O limite **não existe**.")
    else:
        st.info("Não foi possível determinar este limite.")

    if r.esquerda is not None and r.direita is not None:
        c1, c2, c3 = st.columns(3)
        c1.metric("Limite pela esquerda (x → a⁻)", r.esquerda.texto if len(r.esquerda.texto) < 22 else "não existe")
        c2.metric("Limite pela direita (x → a⁺)", r.direita.texto if len(r.direita.texto) < 22 else "não existe")
        c3.metric("f(a)", formatar_numero(round(float(r.valor_no_ponto), 6)) if r.valor_no_ponto is not None else "não definida")

    for linha in r.explicacao:
        st.markdown("- " + linha)
    if r.continuidade:
        st.info("**Continuidade em a.** " + r.continuidade)

    st.subheader("Tabela de aproximação")
    st.caption("Conferência numérica: veja f(x) para x cada vez mais perto do ponto.")
    if "infinito" in r.tabela:
        st.dataframe(_tabela(r.tabela["infinito"], "x"), hide_index=True)
    else:
        e, d = st.columns(2)
        e.markdown("**Pela esquerda**")
        e.dataframe(_tabela(r.tabela["esquerda"], "x"), hide_index=True)
        d.markdown("**Pela direita**")
        d.dataframe(_tabela(r.tabela["direita"], "x"), hide_index=True)

    janela = None
    if not r.ponto_e_infinito:
        janela = st.slider("Largura da janela do gráfico", 0.5, 10.0, 3.0, 0.5, key=f"limites_janela_{chave}")
    mostrar_figura(graficos.grafico_limite(r, janela))


def _tabela(linhas, rotulo: str) -> pd.DataFrame:
    return pd.DataFrame(
        {
            rotulo: [f"{a:.6g}" for a, _ in linhas],
            "f(x)": [f"{b:.8g}" if b is not None else "indefinida" for _, b in linhas],
        }
    )

