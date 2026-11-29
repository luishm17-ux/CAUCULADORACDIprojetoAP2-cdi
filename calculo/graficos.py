"""Gráficos (matplotlib) usados pela interface e pelo script de demonstração.

Todas as funções devolvem uma ``matplotlib.figure.Figure``; quem chama decide
se mostra na tela (Streamlit) ou salva em arquivo (demo.py).
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # funciona sem interface gráfica (servidor, testes)
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import sympy as sp  # noqa: E402

from .entrada import x  # noqa: E402
from .funcoes import amostrar, avaliar, formatar_numero  # noqa: E402

COR_F = "#2563eb"
COR_D = "#f97316"
COR_AREA = "#10b981"
COR_NEGATIVA = "#ef4444"
COR_DESTAQUE = "#7c3aed"
COR_APOIO = "#9ca3af"
COR_TEXTO = "#111827"
COR_SUAVE = "#6b7280"
COR_GRADE = "#eceef2"

# Estilo minimalista, o mesmo da interface: fundo branco, grade discreta, sem moldura.
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#d1d5db",
        "axes.labelcolor": COR_SUAVE,
        "axes.titleweight": "semibold",
        "axes.titlesize": 11,
        "xtick.color": COR_SUAVE,
        "ytick.color": COR_SUAVE,
        "font.size": 9.5,
        "legend.frameon": False,
        "lines.solid_capstyle": "round",
    }
)


def _preparar(ax, titulo: str | None = None) -> None:
    ax.grid(True, color=COR_GRADE, lw=0.8)
    ax.set_axisbelow(True)
    ax.axhline(0, color=COR_APOIO, lw=0.9, zorder=1)
    ax.axvline(0, color=COR_APOIO, lw=0.9, zorder=1)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#d1d5db")
    ax.tick_params(length=0)
    if titulo:
        ax.set_title(titulo, fontsize=11, loc="left", color=COR_TEXTO, pad=10)
    ax.set_xlabel("x")


def _curva(expr: sp.Expr, xmin: float, xmax: float, pontos: int = 1200):
    """Amostra a função e remove picos de assíntotas para o gráfico não "explodir"."""
    xs, ys = amostrar(expr, xmin, xmax, pontos)
    finitos = ys[np.isfinite(ys)]
    if finitos.size >= 4:
        lo, hi = np.percentile(finitos, [2, 98])
        amplitude = max(hi - lo, 1e-9)
        ys = np.where((ys > hi + 3 * amplitude) | (ys < lo - 3 * amplitude), np.nan, ys)
    return xs, ys


def _limites_y(*series, margem: float = 0.15):
    todos = np.concatenate([s[np.isfinite(s)] for s in series if s is not None and np.isfinite(s).any()] or [np.array([0.0, 1.0])])
    lo, hi = np.percentile(todos, [1, 99]) if todos.size > 4 else (todos.min(), todos.max())
    if hi - lo < 1e-9:
        lo, hi = lo - 1, hi + 1
    pad = margem * (hi - lo)
    return lo - pad, hi + pad


def _figura(largura: float = 7.0, altura: float = 4.2):
    fig, ax = plt.subplots(figsize=(largura, altura), dpi=110)
    return fig, ax


# --------------------------------------------------------------------------- #
# Aula 1                                                                      #
# --------------------------------------------------------------------------- #


def grafico_funcao(expr: sp.Expr, xmin: float, xmax: float, titulo: str | None = None, ponto: float | None = None):
    """Gráfico simples de f(x); ``ponto`` marca uma entrada e sua saída."""
    fig, ax = _figura()
    xs, ys = _curva(expr, xmin, xmax)
    ax.plot(xs, ys, color=COR_F, lw=2.4, label="f(x) = " + sp.sstr(expr).replace("**", "^"))
    ax.set_ylim(*_limites_y(ys))
    ax.set_xlim(xmin, xmax)
    if ponto is not None:
        valor, _ = avaliar(expr, ponto)
        if valor is not None:
            ax.plot([ponto], [valor], "o", color=COR_DESTAQUE, ms=8, zorder=5)
            ax.annotate(
                f"f({formatar_numero(ponto)}) = {formatar_numero(round(valor, 4))}",
                (ponto, valor),
                textcoords="offset points",
                xytext=(10, 10),
                color=COR_DESTAQUE,
            )
    _preparar(ax, titulo)
    ax.set_ylabel("f(x)")
    ax.legend(loc="best", fontsize=9)
    fig.tight_layout()
    return fig


def grafico_catalogo(resultados, colunas: int = 4):
    """Painel com um gráfico pequeno para cada função do catálogo."""
    linhas = int(np.ceil(len(resultados) / colunas))
    fig, eixos = plt.subplots(linhas, colunas, figsize=(3.1 * colunas, 2.7 * linhas), dpi=100)
    eixos = np.atleast_1d(eixos).ravel()
    for ax, r in zip(eixos, resultados):
        xmin, xmax = -5.0, 5.0
        if r.tipo == "Logarítmica":  # só existe à direita de h
            h = next((-float(lg.args[0].subs(x, 0)) for lg in r.expr.atoms(sp.log) if lg.has(x)), 0.0)
            xmin, xmax = h + 0.05, h + 8.0
        xs, ys = _curva(r.expr, xmin, xmax, 500)
        ax.plot(xs, ys, color=COR_F, lw=2.0)
        ax.set_ylim(*_limites_y(ys))
        _preparar(ax, r.tipo)
        ax.set_xlabel("")
        ax.tick_params(labelsize=7)
    for ax in eixos[len(resultados):]:
        ax.axis("off")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
# Aula 2                                                                      #
# --------------------------------------------------------------------------- #


def grafico_limite(r, largura_janela: float | None = None):
    """Gráfico do limite: curva, ponto de aproximação, laterais e assíntotas."""
    fig, ax = _figura()
    expr = r.expr
    if r.ponto_e_infinito:
        xmin, xmax = (1.0, 60.0) if r.ponto == sp.oo else (-60.0, -1.0)
        xs, ys = _curva(expr, xmin, xmax)
        ax.plot(xs, ys, color=COR_F, lw=2.4, label="f(x)")
        if r.status == "existe":
            ax.axhline(float(r.valor), color=COR_DESTAQUE, ls="--", lw=1.5, label=f"y = {formatar_numero(r.valor, True)} (assíntota)")
        ax.set_ylim(*_limites_y(ys, np.array([float(r.valor)]) if r.status == "existe" else None))
        ax.set_xlim(xmin, xmax)
    else:
        a = float(r.ponto)
        w = largura_janela or 3.0
        xmin, xmax = a - w, a + w
        xs, ys = _curva(expr, xmin, xmax, 2000)
        # separa os dois lados para não ligar a curva através de uma descontinuidade
        esq = np.where(xs < a, ys, np.nan)
        dir_ = np.where(xs > a, ys, np.nan)
        ax.plot(xs, esq, color=COR_F, lw=2.4, label="f(x)")
        ax.plot(xs, dir_, color=COR_F, lw=2.4)
        ax.axvline(a, color=COR_APOIO, ls=":", lw=1.2)
        y_lo, y_hi = _limites_y(ys)
        ax.set_ylim(y_lo, y_hi)
        ax.set_xlim(xmin, xmax)

        def marcar(lat, lado):
            if lat is None:
                return
            if lat.tipo == "finito":
                ax.plot([a], [float(lat.valor)], "o", mfc="white", mec=COR_DESTAQUE, mew=2, ms=9, zorder=6)
                ax.annotate(
                    f"{lado} → {formatar_numero(lat.valor, True)}",
                    (a, float(lat.valor)),
                    textcoords="offset points",
                    xytext=(-70 if lado == "esq." else 12, 10),
                    color=COR_DESTAQUE,
                    fontsize=9,
                )
            elif lat.e_infinito:
                y = y_hi if lat.tipo == "mais_infinito" else y_lo
                ax.annotate(
                    f"{lado} → {'+∞' if lat.tipo == 'mais_infinito' else '−∞'}",
                    (a, y),
                    textcoords="offset points",
                    xytext=(-70 if lado == "esq." else 12, -16 if lat.tipo == "mais_infinito" else 8),
                    color=COR_DESTAQUE,
                    fontsize=9,
                )

        marcar(r.esquerda, "esq.")
        marcar(r.direita, "dir.")
        if r.valor_no_ponto is not None:
            ax.plot([a], [float(r.valor_no_ponto)], "o", color=COR_NEGATIVA, ms=7, zorder=7, label=f"f({formatar_numero(r.ponto)}) = {formatar_numero(round(float(r.valor_no_ponto), 4))}")
    _preparar(ax, f"x → {formatar_numero(r.ponto) if not r.ponto_e_infinito else ('+∞' if r.ponto == sp.oo else '−∞')}   |   limite: {r.resultado_texto}")
    ax.set_ylabel("f(x)")
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
# Aula 3                                                                      #
# --------------------------------------------------------------------------- #


def grafico_derivada(expr: sp.Expr, derivada: sp.Expr, xmin: float, xmax: float, ponto=None, tangente: sp.Expr | None = None):
    """Dois painéis: f(x) com a reta tangente e f'(x) com o valor da inclinação."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.0, 6.2), dpi=110, sharex=True)
    xs, ys = _curva(expr, xmin, xmax)
    ax1.plot(xs, ys, color=COR_F, lw=2.4, label="f(x)")
    y_lo, y_hi = _limites_y(ys)
    if tangente is not None and ponto is not None:
        _, yt = amostrar(tangente, xmin, xmax, 400)
        xt = np.linspace(xmin, xmax, 400)
        ax1.plot(xt, yt, color=COR_DESTAQUE, ls="--", lw=1.6, label="reta tangente")
        fa, _ = avaliar(expr, float(ponto))
        if fa is not None:
            ax1.plot([float(ponto)], [fa], "o", color=COR_DESTAQUE, ms=8, zorder=5)
    ax1.set_ylim(y_lo, y_hi)
    ax1.set_xlim(xmin, xmax)
    _preparar(ax1, "Função e reta tangente")
    ax1.set_xlabel("")
    ax1.set_ylabel("f(x)")
    ax1.legend(loc="best", fontsize=8)

    xd, yd = _curva(derivada, xmin, xmax)
    ax2.plot(xd, yd, color=COR_D, lw=2.4, label="f′(x)")
    ax2.set_ylim(*_limites_y(yd))
    if ponto is not None:
        m, _ = avaliar(derivada, float(ponto))
        if m is not None:
            ax2.plot([float(ponto)], [m], "o", color=COR_DESTAQUE, ms=8, zorder=5)
            ax2.annotate(f"f′ = {formatar_numero(round(m, 4))}", (float(ponto), m), textcoords="offset points", xytext=(10, 10), color=COR_DESTAQUE)
    _preparar(ax2, "Derivada (inclinação em cada ponto)")
    ax2.set_ylabel("f′(x)")
    ax2.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
# Aula 4                                                                      #
# --------------------------------------------------------------------------- #


def grafico_integral(expr: sp.Expr, a: float, b: float, titulo: str | None = None):
    """Área sob a curva em [a, b]: verde acima do eixo x, vermelha abaixo."""
    fig, ax = _figura()
    folga = max((b - a) * 0.25, 0.5)
    xs, ys = _curva(expr, a - folga, b + folga, 1500)
    ax.plot(xs, ys, color=COR_F, lw=2.4, label="f(x)")
    dentro = (xs >= a) & (xs <= b)
    y0 = np.where(dentro, ys, np.nan)
    ax.fill_between(xs, 0, y0, where=np.isfinite(y0) & (y0 >= 0), color=COR_AREA, alpha=0.35, label="área positiva")
    ax.fill_between(xs, 0, y0, where=np.isfinite(y0) & (y0 < 0), color=COR_NEGATIVA, alpha=0.35, label="área negativa")
    for limite in (a, b):
        ax.axvline(limite, color=COR_APOIO, ls=":", lw=1.2)
    ax.set_ylim(*_limites_y(ys, np.array([0.0])))
    ax.set_xlim(a - folga, b + folga)
    _preparar(ax, titulo or f"Área entre x = {formatar_numero(a)} e x = {formatar_numero(b)}")
    ax.set_ylabel("f(x)")
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return fig


def grafico_riemann(expr: sp.Expr, a: float, b: float, n: int = 8, tipo: str = "ponto_medio"):
    """Retângulos de uma soma de Riemann sobre o gráfico de f."""
    fig, ax = _figura()
    xs, ys = _curva(expr, a, b, 800)
    ax.plot(xs, ys, color=COR_F, lw=2.4, label="f(x)")
    h = (b - a) / n
    fn = sp.lambdify(x, expr, modules=["numpy"])
    esquerdas = a + h * np.arange(n)
    if tipo == "esquerda":
        alturas = fn(esquerdas)
    elif tipo == "direita":
        alturas = fn(esquerdas + h)
    else:
        alturas = fn(esquerdas + h / 2)
    alturas = np.asarray(alturas, dtype=float) * np.ones(n)
    cores = [COR_AREA if v >= 0 else COR_NEGATIVA for v in alturas]
    ax.bar(esquerdas, alturas, width=h, align="edge", color=cores, alpha=0.35, edgecolor="#374151", lw=0.8, label=f"{n} retângulos")
    ax.set_ylim(*_limites_y(ys, alturas, np.array([0.0])))
    _preparar(ax, f"Soma de Riemann ({'ponto médio' if tipo == 'ponto_medio' else tipo}) com n = {n}")
    ax.set_ylabel("f(x)")
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return fig
