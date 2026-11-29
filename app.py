"""Laboratório de Cálculo — Projeto Final de CDI (AP2).

Execute com:  streamlit run app.py
"""

import streamlit as st

from interface import aba_derivadas, aba_funcoes, aba_integrais, aba_limites

st.set_page_config(page_title="Laboratório de Cálculo — CDI", page_icon="📐", layout="wide")

st.title("📐 Laboratório de Cálculo")
st.caption(
    "Projeto Final de CDI (AP2) · Engenharia de Software · Unicatólica RN — "
    "funções, limites, derivadas e integrais com gráficos, passo a passo e conferência dos resultados."
)

with st.sidebar:
    st.header("Como digitar")
    st.markdown(
        "- Variável: **x**\n"
        "- Potência: `x^2`\n"
        "- Multiplicação: `2*x` ou `2x`\n"
        "- Frações: `(x+1)/(x-1)`\n"
        "- Funções: `sin(x)`, `cos(x)`, `tan(x)`, `exp(x)`, `sqrt(x)`, `abs(x)`\n"
        "- Logaritmos: `ln(x)` (natural) e `log(x)` (base 10)\n"
        "- Constantes: `pi` e `e`\n"
        "- Infinito (nos limites): `oo` e `-oo`\n"
        "- Decimais: `0,5` ou `0.5`"
    )
    st.divider()
    st.markdown(
        "**Os 4 módulos**\n\n"
        "1. Funções — 8 tipos, domínio, imagem, tabela\n"
        "2. Limites — laterais, infinitos, continuidade\n"
        "3. Derivadas — regras passo a passo\n"
        "4. Integrais — regras, substituição, área"
    )

abas = st.tabs(["1 · Funções", "2 · Limites", "3 · Derivadas", "4 · Integrais"])
with abas[0]:
    aba_funcoes.render()
with abas[1]:
    aba_limites.render()
with abas[2]:
    aba_derivadas.render()
with abas[3]:
    aba_integrais.render()
