"""Calculadora Inteligente de CDI (Cálculo Diferencial e Integral) — Projeto Final AP2.

Execute com:  streamlit run app.py
"""

import streamlit as st

from interface import aba_completa, aba_derivadas, aba_funcoes, aba_integrais, aba_limites
from interface.componentes import seletor
from interface.estilo import aplicar_destaque, aplicar_estilo, cabecalho, passo, rodape

INTEGRANTES = ["Luís Henrique", "Arthur Cauê", "Pedro Ramon"]

# tipo de cálculo -> (módulo da interface, frase de apoio)
CALCULOS = {
    "Funções": (aba_funcoes, "Domínio, imagem, raízes, tabela de valores e gráfico de 8 tipos de função."),
    "Limites": (aba_limites, "Limites laterais e no infinito, inexistência e continuidade."),
    "Derivadas": (aba_derivadas, "Regras de derivação passo a passo, reta tangente e análise de variação."),
    "Integrais": (aba_integrais, "Integrais indefinidas e definidas, substituição, área e somas de Riemann."),
    "Visão geral": (aba_completa, "Uma função, os quatro módulos de uma vez, com um resumo em linguagem simples."),
}

st.set_page_config(page_title="Calculadora Inteligente de CDI", page_icon="📐", layout="centered")
aplicar_estilo()
cabecalho()

passo(1, "O que você quer calcular?")
escolha = seletor("Tipo de cálculo", list(CALCULOS), "calculo")
aplicar_destaque(escolha)
modulo, apoio = CALCULOS[escolha]
st.caption(apoio)

modulo.render()

with st.expander("Como digitar as expressões"):
    st.markdown(
        "- Variável: **x**  ·  Potência: `x^2`  ·  Multiplicação: `2*x` ou `2x`\n"
        "- Frações: `(x+1)/(x-1)`  ·  Decimais: `0,5` ou `0.5`\n"
        "- Funções: `sin(x)`, `cos(x)`, `tan(x)`, `exp(x)`, `sqrt(x)`, `abs(x)`\n"
        "- Logaritmos: `ln(x)` (natural) e `log(x)` (base 10)  ·  Constantes: `pi` e `e`\n"
        "- Infinito (nos limites): `oo` e `-oo`"
    )

rodape(INTEGRANTES)
