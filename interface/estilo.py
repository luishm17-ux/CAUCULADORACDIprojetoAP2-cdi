"""Identidade visual: um único CSS minimalista aplicado a todo o aplicativo.

Princípios: muito espaço em branco, cantos suaves, tipografia clara e cor com propósito:
cada módulo tem a sua cor (a mesma usada nos gráficos) e a página inteira assume a cor do módulo escolhido.
"""

from __future__ import annotations

import streamlit as st

# cor de cada módulo: (destaque, fundo suave, texto escuro sobre o fundo)
PALETA = {
    "Funções": ("#2563eb", "#eef3ff", "#1e40af"),
    "Limites": ("#7c3aed", "#f3eeff", "#5b21b6"),
    "Derivadas": ("#ea580c", "#fff2e8", "#9a3412"),
    "Integrais": ("#059669", "#e9f9f2", "#065f46"),
    "Visão geral": ("#db2777", "#fdeef6", "#9d174d"),
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  --texto: #111827;
  --suave: #6b7280;
  --linha: #e8eaee;
  --fundo-suave: #f7f8fa;
  --destaque: #2563eb;
  --destaque-fundo: #eef3ff;
  --destaque-texto: #1e40af;
}

html, body, .stApp, [data-testid="stAppViewContainer"], button, input, textarea, select {
  font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, sans-serif !important;
  color: var(--texto);
}

/* --- limpeza do que é do Streamlit e distrai --- */
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stHeader"] { display: none !important; }

.block-container { max-width: 960px !important; padding-top: 2.6rem !important; padding-bottom: 4rem !important; }

/* --- cabeçalho --- */
.hero { margin-bottom: 1.6rem; padding: 1.5rem 1.7rem 1.6rem 1.7rem; border-radius: 20px;
  background: linear-gradient(135deg, var(--destaque-fundo) 0%, #ffffff 70%); border: 1px solid var(--linha); }
.hero .faixa { display: flex; gap: 4px; width: 7.5rem; margin-bottom: 1rem; }
.hero .faixa i { flex: 1; height: 5px; border-radius: 99px; display: block; }
.hero .kicker { font-size: .72rem; letter-spacing: .14em; font-weight: 600; color: var(--destaque); text-transform: uppercase; }
.hero h1 { font-size: 2.1rem; font-weight: 700; letter-spacing: -0.03em; margin: .25rem 0 .35rem 0; padding: 0; }
.hero p { color: var(--suave); font-size: 1rem; margin: 0; max-width: 40rem; line-height: 1.55; }

/* --- títulos --- */
h2, h3 { font-weight: 600 !important; letter-spacing: -0.02em; }
h2 { font-size: 1.35rem !important; margin-top: 1.4rem !important; }
h3 { font-size: 1.05rem !important; color: var(--texto); }

/* passo numerado (1, 2, 3) */
.passo { display: flex; align-items: center; gap: .6rem; margin: 1.6rem 0 .6rem 0; font-weight: 600; font-size: 1rem; }
.passo .num { width: 1.55rem; height: 1.55rem; border-radius: 50%; background: var(--destaque); color: #fff;
  box-shadow: 0 0 0 4px var(--destaque-fundo);
  display: inline-flex; align-items: center; justify-content: center; font-size: .8rem; font-weight: 600; }
.passo .dica { color: var(--suave); font-weight: 400; font-size: .88rem; }

/* --- campos --- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {
  border-radius: 10px !important;
}
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { font-size: .98rem; }
label p, [data-testid="stWidgetLabel"] p { font-size: .84rem !important; color: var(--suave) !important; font-weight: 500; }

/* --- seletor de tipo de cálculo --- */
button[data-variant="segmented_control"] { border-radius: 999px !important; font-weight: 500; }
button[data-variant="segmented_control"][data-selected="true"] {
  background: var(--destaque) !important; border-color: var(--destaque) !important; }
button[data-variant="segmented_control"][data-selected="true"] p { color: #fff !important; font-weight: 600; }
button[data-variant="segmented_control"]:hover { border-color: var(--destaque) !important; }
/* bolinha de cor de cada módulo no seletor principal */
.st-key-calculo button[data-variant="segmented_control"] p::before { content: ""; display: inline-block; width: 7px; height: 7px;
  border-radius: 50%; margin-right: .45rem; vertical-align: middle; background: var(--c, #9ca3af); }
.st-key-calculo button[data-selected="true"] p::before { background: #fff; }
.st-key-calculo button:nth-of-type(1) { --c: #2563eb; } .st-key-calculo button:nth-of-type(2) { --c: #7c3aed; }
.st-key-calculo button:nth-of-type(3) { --c: #ea580c; } .st-key-calculo button:nth-of-type(4) { --c: #059669; }
.st-key-calculo button:nth-of-type(5) { --c: #db2777; }

/* --- cartões --- */
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px !important; border-color: var(--linha) !important; background: #fff;
  border-top: 3px solid var(--destaque) !important; }
[data-testid="stExpander"] { border-radius: 12px !important; border-color: var(--linha) !important; }

/* --- números em destaque --- */
[data-testid="stMetric"] { background: var(--destaque-fundo); border-radius: 14px; padding: .85rem 1.05rem;
  border-left: 4px solid var(--destaque); }
[data-testid="stMetricLabel"] p { font-size: .76rem !important; color: var(--destaque-texto) !important; opacity: .8; }
[data-testid="stMetricValue"] { font-size: 1.45rem !important; font-weight: 600; letter-spacing: -0.02em; color: var(--destaque-texto); }

/* --- fórmulas --- */
.katex-display { margin: .7rem 0 !important; }
.katex-display > .katex { font-size: 1.22em; }

/* --- avisos mais discretos --- */
[data-testid="stAlert"] { border-radius: 12px; border: 0; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background: var(--destaque-fundo) !important; }
[data-testid="stAlertContentInfo"], [data-testid="stAlertContentInfo"] p, [data-testid="stAlertContentInfo"] svg { color: var(--destaque-texto) !important; fill: var(--destaque-texto) !important; }
[data-testid="stExpander"] summary:hover { color: var(--destaque); }
a { color: var(--destaque) !important; }
::selection { background: var(--destaque-fundo); }

/* --- tabelas --- */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; border: 1px solid var(--linha); }

/* --- rodapé --- */
.rodape { margin-top: 3.5rem; border-image: linear-gradient(90deg, #2563eb, #7c3aed, #ea580c, #059669, #db2777) 1; padding-top: 1.1rem; border-top: 2px solid; color: var(--suave); font-size: .82rem; line-height: 1.6; }
.rodape b { color: var(--texto); font-weight: 600; }
</style>
"""


def aplicar_estilo() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def aplicar_destaque(modulo: str) -> None:
    """A página inteira assume a cor do módulo escolhido."""
    destaque, fundo, texto = PALETA.get(modulo, PALETA["Funções"])
    st.markdown(
        f"<style>:root {{ --destaque: {destaque}; --destaque-fundo: {fundo}; --destaque-texto: {texto}; }}</style>",
        unsafe_allow_html=True,
    )


def cabecalho() -> None:
    st.markdown(
        """
        <div class="hero">
          <div class="faixa"><i style="background:#2563eb"></i><i style="background:#7c3aed"></i><i style="background:#ea580c"></i><i style="background:#059669"></i><i style="background:#db2777"></i></div>
          <div class="kicker">Cálculo Diferencial e Integral</div>
          <h1>Calculadora Inteligente de CDI</h1>
          <p>Escolha o tipo de cálculo, informe os valores e veja o resultado com o passo a passo,
          o gráfico e uma explicação do que ele significa.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def passo(numero: int, titulo: str, dica: str = "") -> None:
    """Título de etapa numerado: ① Escolha  ② Informe  ③ Resultado."""
    extra = f'<span class="dica">{dica}</span>' if dica else ""
    st.markdown(
        f'<div class="passo"><span class="num">{numero}</span><span>{titulo}</span>{extra}</div>',
        unsafe_allow_html=True,
    )


def rodape(integrantes: list[str]) -> None:
    nomes = " · ".join(f"<b>{n}</b>" for n in integrantes)
    st.markdown(
        f"""
        <div class="rodape">
          Projeto Final de CDI (AP2) · Engenharia de Software · Unicatólica RN · Turma B<br>
          Equipe: {nomes}
        </div>
        """,
        unsafe_allow_html=True,
    )
