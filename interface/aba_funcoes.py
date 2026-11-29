"""Aba da Aula 1 — Funções."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from calculo import graficos
from calculo.funcoes import (
    TIPOS,
    ResultadoFuncao,
    analisar_funcao,
    avaliar,
    catalogo_padrao,
    criar_funcao,
    formatar_numero,
    tabela_de_valores,
)

from .componentes import campo_funcao, erros_amigaveis, mostrar_figura


def render() -> None:
    st.header("Aula 1 — Funções")
    st.write(
        "Escolha um tipo de função (ou digite a sua) e veja a expressão, o **domínio**, a **imagem**, "
        "as raízes, a tabela de valores e o gráfico."
    )
    modo = st.radio(
        "O que você quer fazer?",
        ["Catálogo de tipos de função", "Analisar a minha função", "Comparar os 8 tipos"],
        horizontal=True,
        key="funcoes_modo",
    )
    with erros_amigaveis():
        if modo == "Catálogo de tipos de função":
            _catalogo()
        elif modo == "Analisar a minha função":
            _minha_funcao()
        else:
            _comparar()


# --------------------------------------------------------------------------- #


def _catalogo() -> None:
    tipo = st.selectbox("Tipo de função", list(TIPOS), index=3, key="funcoes_tipo")
    definicao = TIPOS[tipo]
    st.caption(f"Forma geral: **{definicao.forma_geral}**")
    colunas = st.columns(len(definicao.parametros))
    valores = {}
    for coluna, par in zip(colunas, definicao.parametros):
        valores[par.nome] = coluna.number_input(
            par.rotulo,
            value=float(par.padrao),
            min_value=float(par.minimo),
            max_value=float(par.maximo),
            step=float(par.passo),
            key=f"funcoes_{tipo}_{par.nome}",
        )
    resultado = criar_funcao(tipo, **valores)
    janela = (0.05 + float(valores["h"]), 8.0 + float(valores["h"])) if tipo == "Logarítmica" else (-5.0, 5.0)
    _mostrar(resultado, janela, chave=f"cat_{tipo}")


def _minha_funcao() -> None:
    expr = campo_funcao("Digite f(x)", "x^2 - 4*x + 3", "funcoes_texto")
    if expr is None:
        return
    resultado = analisar_funcao(expr)
    _mostrar(resultado, (-5.0, 5.0), chave="minha")


def _comparar() -> None:
    st.write("Os oito tipos exigidos na Aula 1, com parâmetros padrão, lado a lado:")
    resultados = catalogo_padrao()
    tabela = pd.DataFrame(
        {
            "Tipo": [r.tipo for r in resultados],
            "f(x)": [str(r.expr).replace("**", "^") for r in resultados],
            "Domínio": [r.dominio for r in resultados],
            "Imagem": [r.imagem for r in resultados],
        }
    )
    st.dataframe(tabela, hide_index=True)
    mostrar_figura(graficos.grafico_catalogo(resultados))


def _mostrar(r: ResultadoFuncao, janela: tuple[float, float], chave: str) -> None:
    st.latex("f(x) = " + r.latex)
    c1, c2, c3 = st.columns(3)
    c1.metric("Tipo", r.tipo)
    c2.metric("Domínio", r.dominio)
    c3.metric("Imagem", r.imagem)
    st.markdown(
        f"- **Raízes (f(x) = 0):** {r.raizes}\n"
        f"- **Cruza o eixo y em:** {r.intercepto_y}\n"
        f"- **Paridade:** {r.paridade}"
    )
    for obs in r.observacoes:
        st.markdown(f"- {obs}")
    if r.interpretacao:
        st.info("**Interpretação prática.** " + r.interpretacao)

    st.subheader("Entrada → processamento → saída")
    esquerda, direita = st.columns(2)
    entrada = esquerda.number_input("Valor de entrada x", value=2.0, step=0.5, key=f"funcoes_x_{chave}")
    saida, mensagem = avaliar(r.expr, entrada)
    if saida is None:
        direita.warning(f"f({formatar_numero(entrada)}) {mensagem}")
    else:
        direita.metric(f"f({formatar_numero(entrada)})", formatar_numero(round(saida, 6)))

    with st.expander("Janela do gráfico e tabela de valores", expanded=False):
        j1, j2, j3 = st.columns(3)
        xmin = j1.number_input("x mínimo", value=float(janela[0]), key=f"funcoes_xmin_{chave}")
        xmax = j2.number_input("x máximo", value=float(janela[1]), key=f"funcoes_xmax_{chave}")
        pontos = j3.number_input("Pontos da tabela", value=11, min_value=2, max_value=60, step=1, key=f"funcoes_n_{chave}")
        linhas = tabela_de_valores(r.expr, xmin, xmax, int(pontos))
        st.dataframe(
            pd.DataFrame(
                {
                    "x": [round(a, 4) for a, _ in linhas],
                    "f(x)": [round(b, 6) if b is not None else "fora do domínio" for _, b in linhas],
                }
            ),
            hide_index=True,
        )
    mostrar_figura(graficos.grafico_funcao(r.expr, float(xmin), float(xmax), r.tipo, ponto=entrada))
