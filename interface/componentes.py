"""Peças reutilizáveis da interface (campos, mensagens de erro, figuras)."""

from __future__ import annotations

from contextlib import contextmanager

import matplotlib.pyplot as plt
import streamlit as st
import sympy as sp

from calculo.entrada import ErroDeEntrada, ler_funcao, ler_numero

AJUDA_SINTAXE = (
    "Use **x** como variável. Potência: `x^2`. Multiplicação: `2*x` ou `2x`. "
    "Funções: `sin`, `cos`, `tan`, `exp`, `ln` (natural), `log` (base 10), `sqrt`, `abs`. "
    "Constantes: `pi` e `e`. Exemplo: `3*x^2 + sin(x)`."
)


@contextmanager
def erros_amigaveis():
    """Mostra erros de entrada em português em vez de quebrar a página."""
    try:
        yield
    except ErroDeEntrada as erro:
        st.error(str(erro))
    except Exception as erro:  # noqa: BLE001 - nunca deixar a aba inteira cair
        st.error(
            "Não consegui calcular isso. Confira a expressão digitada ou tente algo mais simples. "
            f"(detalhe técnico: {type(erro).__name__})"
        )


def seletor(rotulo: str, opcoes: list[str], chave: str) -> str:
    """Escolha única em forma de botões (pílulas). Nunca devolve ``None``."""
    escolhido = st.segmented_control(
        rotulo, opcoes, default=opcoes[0], key=chave, label_visibility="collapsed"
    )
    return escolhido if escolhido in opcoes else opcoes[0]


def latex_integrando(expr: sp.Expr) -> str:
    """LaTeX do integrando; soma/subtração ganham parênteses: ∫ (x² + 1) dx."""
    texto = sp.latex(expr)
    return rf"\left({texto}\right)" if isinstance(expr, sp.Add) else texto


def mostrar_figura(fig) -> None:
    st.pyplot(fig)
    plt.close(fig)


def campo_funcao(rotulo: str, padrao: str, chave: str) -> sp.Expr | None:
    texto = st.text_input(rotulo, value=padrao, key=chave, help=AJUDA_SINTAXE)
    try:
        return ler_funcao(texto)
    except ErroDeEntrada as erro:
        st.error(str(erro))
        return None


def campo_numero(rotulo: str, padrao: str, chave: str, infinito: bool = False) -> sp.Expr | None:
    ajuda = "Aceita números (2; -1,5), frações (1/2) e pi."
    if infinito:
        ajuda += " Para o infinito, escreva oo (ou -oo)."
    texto = st.text_input(rotulo, value=padrao, key=chave, help=ajuda)
    try:
        return ler_numero(texto, permitir_infinito=infinito)
    except ErroDeEntrada as erro:
        st.error(str(erro))
        return None


def selecionar_exemplo(rotulo: str, exemplos: list[dict], chave: str):
    """Caixa de seleção de exemplos prontos; devolve (exemplo ou None, sufixo de chave)."""
    nomes = ["— digitar a minha —"] + [e["nome"] for e in exemplos]
    escolhido = st.selectbox(rotulo, nomes, key=chave)
    if escolhido == nomes[0]:
        return None
    return next(e for e in exemplos if e["nome"] == escolhido)


def selo_verificacao(ok: bool, texto_ok: str, texto_falha: str) -> None:
    if ok:
        st.success("✔ " + texto_ok)
    else:
        st.warning("⚠ " + texto_falha)


def mostrar_passos(passos, titulo_item) -> None:
    """Lista hierárquica de passos de derivação/integração."""
    for numero, passo in enumerate(passos, start=1):
        recuo = "&nbsp;" * 8 * passo.nivel
        seta = "↳ " if passo.nivel else ""
        st.markdown(f"{recuo}**{numero}. {seta}{passo.regra}**", unsafe_allow_html=True)
        st.latex(passo.formula)
        st.latex(titulo_item(passo))
