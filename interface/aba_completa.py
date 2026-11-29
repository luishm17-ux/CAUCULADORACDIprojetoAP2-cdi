"""Modo "Visão geral": uma única função, os quatro módulos de uma vez."""

from __future__ import annotations

import sympy as sp
import streamlit as st

from calculo import derivadas as D
from calculo import graficos
from calculo import integrais as I
from calculo.entrada import ErroDeEntrada
from calculo.funcoes import analisar_funcao, formatar_numero
from calculo.limites import calcular_limite

from .aba_limites import latex_do_limite
from .componentes import campo_funcao, campo_numero, erros_amigaveis, latex_integrando, mostrar_figura
from .estilo import passo


def _tentar(funcao, *args):
    """Executa um cálculo e devolve ``(resultado, mensagem_de_erro)``; nunca levanta."""
    try:
        return funcao(*args), None
    except ErroDeEntrada as erro:
        return None, str(erro)
    except Exception as erro:  # noqa: BLE001 - uma seção com problema não derruba as outras
        return None, f"Não foi possível calcular esta parte ({type(erro).__name__})."


def render() -> None:
    passo(2, "Informe a função", "um único valor alimenta os quatro módulos")
    c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
    with c1:
        expr = campo_funcao("f(x)", "x^3 - 3*x + 2", "geral_f")
    with c2:
        a = campo_numero("Ponto a", "2", "geral_a", infinito=True)
    with c3:
        lo = campo_numero("Integral de", "0", "geral_lo")
    with c4:
        hi = campo_numero("até", "3", "geral_hi")
    if expr is None or a is None or lo is None or hi is None:
        return

    with erros_amigaveis():
        _resultado(expr, a, lo, hi)


def _resultado(expr: sp.Expr, a: sp.Expr, lo: sp.Expr, hi: sp.Expr) -> None:
    passo(3, "Resultado")
    with st.spinner("Calculando os quatro módulos…"):
        analise, erro_funcao = _tentar(analisar_funcao, expr)
        limite, erro_limite = _tentar(calcular_limite, expr, a)
        derivada, erro_derivada = _tentar(D.derivar_com_passos, expr)
        no_ponto, erro_ponto = (None, None) if a.has(sp.oo, -sp.oo) else _tentar(D.derivada_no_ponto, expr, a)
        primitiva, erro_primitiva = _tentar(I.integrar_com_passos, expr)
        definida, erro_definida = _tentar(I.integral_definida, expr, lo, hi)

    _resumo(analise, limite, a, no_ponto, definida, lo, hi)

    # ---- 1. Funções ---------------------------------------------------------------
    with st.container(border=True):
        st.markdown("#### 1 · Função")
        if analise:
            st.latex("f(x) = " + sp.latex(expr))
            c1, c2, c3 = st.columns(3)
            c1.metric("Tipo", analise.tipo)
            c2.metric("Domínio", analise.dominio)
            c3.metric("Imagem", analise.imagem)
            st.caption(f"Raízes: {analise.raizes}  ·  Cruza o eixo y em: {analise.intercepto_y}  ·  {analise.paridade}")
        else:
            st.warning(erro_funcao)

    # ---- 2. Limites ---------------------------------------------------------------
    with st.container(border=True):
        st.markdown("#### 2 · Limite")
        if limite:
            st.latex(latex_do_limite(limite))
            st.markdown("\n".join(f"- {linha}" for linha in limite.explicacao[:-1]))
            if limite.continuidade:
                st.caption(limite.continuidade)
        else:
            st.warning(erro_limite)

    # ---- 3. Derivadas -------------------------------------------------------------
    with st.container(border=True):
        st.markdown("#### 3 · Derivada")
        if derivada:
            st.latex(r"f'(x) = " + sp.latex(derivada.derivada))
            st.caption("Regras usadas: " + " · ".join(derivada.regras_usadas) + (" · ✔ conferido com SymPy" if derivada.verificada else ""))
            if no_ponto:
                c1, c2 = st.columns(2)
                c1.metric(f"f′({formatar_numero(a)})", formatar_numero(round(float(no_ponto.inclinacao), 6)))
                c2.metric("Reta tangente", "y = " + sp.sstr(sp.expand(no_ponto.reta_tangente)).replace("**", "^"))
            elif erro_ponto:
                st.caption(erro_ponto)
        else:
            st.warning(erro_derivada)

    # ---- 4. Integrais -------------------------------------------------------------
    with st.container(border=True):
        st.markdown("#### 4 · Integral")
        if primitiva:
            st.latex(r"\int " + latex_integrando(expr) + r"\,dx = " + sp.latex(primitiva.primitiva) + " + C")
            st.caption("Regras usadas: " + " · ".join(primitiva.regras_usadas) + (" · ✔ F′(x) = f(x)" if primitiva.verificada else ""))
        else:
            st.warning(erro_primitiva)
        if definida:
            texto = r"\text{diverge}" if definida.tipo == "impropria_divergente" else sp.latex(definida.valor)
            st.latex(rf"\int_{{{sp.latex(lo)}}}^{{{sp.latex(hi)}}} f(x)\,dx = {texto}")
            for frase in I.interpretar_definida(definida)[:1]:
                st.caption(frase)
        elif erro_definida:
            st.caption(erro_definida)

    # ---- gráficos -----------------------------------------------------------------
    st.markdown("#### Gráficos")
    centro = float(a) if a.is_real and not a.has(sp.oo, -sp.oo) else 0.0
    tangente = no_ponto.reta_tangente if no_ponto else None
    if derivada:
        mostrar_figura(
            graficos.grafico_derivada(
                expr, derivada.derivada, centro - 3, centro + 3, ponto=a if tangente is not None else None, tangente=tangente
            )
        )
    if definida and definida.tipo in ("propria", "impropria_convergente"):
        inicio, fim = sorted([float(lo), float(hi)])
        mostrar_figura(graficos.grafico_integral(expr, inicio, fim))


def _resumo(analise, limite, a, no_ponto, definida, lo, hi) -> None:
    """Resumo em linguagem simples, montado só com o que foi calculado com sucesso."""
    frases = []
    if analise:
        frases.append(f"**f é uma função {analise.tipo.lower()}**, definida em {analise.dominio} e com imagem {analise.imagem}.")
    if limite and not limite.ponto_e_infinito and limite.status in ("existe", "infinito", "nao_existe"):
        alvo = formatar_numero(a)
        if limite.status == "existe":
            frases.append(f"Quando x se aproxima de {alvo}, f(x) se aproxima de **{limite.resultado_texto}**.")
        elif limite.status == "infinito":
            frases.append(f"Perto de x = {alvo}, f(x) tende a **{limite.resultado_texto}** (assíntota vertical).")
        else:
            frases.append(f"**O limite em x = {alvo} não existe** (veja o motivo no módulo 2).")
    elif limite and limite.ponto_e_infinito and limite.status == "existe":
        frases.append(f"No infinito, f(x) se estabiliza em **{limite.resultado_texto}**.")
    if no_ponto:
        m = float(no_ponto.inclinacao)
        sentido = "crescendo" if m > 0 else "decrescendo" if m < 0 else "com tangente horizontal"
        frases.append(f"Em x = {formatar_numero(a)} a função está **{sentido}** (f′ = {formatar_numero(round(m, 4))}).")
    if definida and definida.valor is not None and definida.tipo in ("propria", "impropria_convergente"):
        frases.append(
            f"A integral de {formatar_numero(lo)} até {formatar_numero(hi)} vale **{formatar_numero(definida.valor, True)}**."
        )
    elif definida and definida.tipo == "impropria_divergente":
        frases.append("A integral definida informada **diverge** (a função não é limitada no intervalo).")
    if frases:
        st.info("\n\n".join(frases))
