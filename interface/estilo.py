"""Identidade visual: um único CSS minimalista aplicado a todo o aplicativo.

Princípios: muito espaço em branco, uma cor de destaque (azul), cantos suaves,
tipografia clara e nada que distraia do resultado.
"""

from __future__ import annotations

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  --texto: #111827;
  --suave: #6b7280;
  --linha: #e8eaee;
  --fundo-suave: #f7f8fa;
  --destaque: #2563eb;
  --destaque-fundo: #eff4ff;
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
.hero { margin-bottom: 1.6rem; }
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
  display: inline-flex; align-items: center; justify-content: center; font-size: .8rem; font-weight: 600; }
.passo .dica { color: var(--suave); font-weight: 400; font-size: .88rem; }

/* --- campos --- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {
  border-radius: 10px !important;
}
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { font-size: .98rem; }
label p, [data-testid="stWidgetLabel"] p { font-size: .84rem !important; color: var(--suave) !important; font-weight: 500; }

/* --- seletor de tipo de cálculo --- */
[data-testid="stSegmentedControl"] button, [data-testid="stPills"] button { border-radius: 999px !important; font-weight: 500; }

/* --- cartões --- */
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px !important; border-color: var(--linha) !important; background: #fff; }
[data-testid="stExpander"] { border-radius: 12px !important; border-color: var(--linha) !important; }

/* --- números em destaque --- */
[data-testid="stMetric"] { background: var(--fundo-suave); border-radius: 14px; padding: .85rem 1.05rem; }
[data-testid="stMetricLabel"] p { font-size: .76rem !important; color: var(--suave) !important; }
[data-testid="stMetricValue"] { font-size: 1.45rem !important; font-weight: 600; letter-spacing: -0.02em; }

/* --- fórmulas --- */
.katex-display { margin: .7rem 0 !important; }
.katex-display > .katex { font-size: 1.22em; }

/* --- avisos mais discretos --- */
[data-testid="stAlert"] { border-radius: 12px; border: 0; }

/* --- tabelas --- */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; border: 1px solid var(--linha); }

/* --- rodapé --- */
.rodape { margin-top: 3.5rem; padding-top: 1.1rem; border-top: 1px solid var(--linha); color: var(--suave); font-size: .82rem; line-height: 1.6; }
.rodape b { color: var(--texto); font-weight: 600; }
</style>
"""


def aplicar_estilo() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def cabecalho() -> None:
    st.markdown(
        """
        <div class="hero">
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
