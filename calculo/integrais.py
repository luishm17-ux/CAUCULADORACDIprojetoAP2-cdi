"""Aula 4 — Integrais.

Assim como em ``derivadas``, o módulo **implementa as regras de integração** e
registra o passo a passo, em vez de apenas chamar ``sympy.integrate``.

Regras implementadas (integral indefinida):
    constante, potência (inclusive 1/x → ln|x|), soma/subtração, múltiplo
    constante, exponencial, trigonométricas (seno, cosseno, tangente, sec²),
    arco-tangente/arco-seno, **substituição** (u = g(x)) e expansão algébrica.
Quando nenhuma regra se aplica (por exemplo, integração por partes), o passo é
delegado ao SymPy e isso aparece explicitamente na resposta.

Toda primitiva é **verificada derivando-a** com o módulo de derivadas e
comparando com o integrando. A integral definida usa o Teorema Fundamental do
Cálculo, é conferida numericamente (``scipy``) e trata integrais impróprias.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np
import sympy as sp
from sympy.calculus.util import continuous_domain

from .derivadas import derivar_com_passos, equivalentes
from .entrada import ErroDeEntrada, com_limite_de_tempo, x
from .funcoes import formatar_numero

I_CONSTANTE = "Integral da constante"
I_POTENCIA = "Regra da potência"
I_LOGARITMO = "Integral de 1/x"
I_SOMA = "Regra da soma/subtração"
I_MULT_CONST = "Regra do múltiplo constante"
I_EXPONENCIAL = "Integral da exponencial"
I_TRIGONOMETRICA = "Integral trigonométrica"
I_TRIG_INVERSA = "Integral que resulta em função trigonométrica inversa"
I_SUBSTITUICAO = "Método da substituição"
I_EXPANSAO = "Expansão algébrica"
I_SYMPY = "Regra não mapeada (calculada pelo SymPy)"

ORDEM_DAS_REGRAS = [
    I_CONSTANTE,
    I_POTENCIA,
    I_LOGARITMO,
    I_SOMA,
    I_MULT_CONST,
    I_EXPONENCIAL,
    I_TRIGONOMETRICA,
    I_TRIG_INVERSA,
    I_SUBSTITUICAO,
    I_EXPANSAO,
    I_SYMPY,
]

_NOMES_SUBSTITUICAO = ["u", "w", "t", "s"]
_PROFUNDIDADE_MAXIMA = len(_NOMES_SUBSTITUICAO)


@dataclass
class Passo:
    nivel: int
    regra: str
    integrando: sp.Expr
    formula: str
    resultado: sp.Expr | None = None
    variavel: sp.Symbol = x


@dataclass
class ResultadoIntegral:
    integrando: sp.Expr
    primitiva: sp.Expr  # simplificada, sem a constante C
    primitiva_bruta: sp.Expr
    passos: list = field(default_factory=list)
    verificada: bool = False

    @property
    def regras_usadas(self) -> list[str]:
        usadas = {p.regra for p in self.passos}
        return [r for r in ORDEM_DAS_REGRAS if r in usadas]


def _L(e) -> str:
    return sp.latex(e)


# --------------------------------------------------------------------------- #
# Motor de integração                                                         #
# --------------------------------------------------------------------------- #


class _Integrador:
    def __init__(self, variavel: sp.Symbol = x, profundidade: int = 0, passos: list | None = None) -> None:
        self.v = variavel
        self.profundidade = profundidade
        self.passos: list[Passo] = passos if passos is not None else []

    def _novo(self, nivel: int, regra: str, integrando: sp.Expr, formula: str) -> Passo:
        passo = Passo(nivel, regra, integrando, formula, variavel=self.v)
        self.passos.append(passo)
        return passo

    # ------------------------------------------------------------------ geral
    def integrar(self, e: sp.Expr, nivel: int = 0) -> sp.Expr:
        v = self.v
        dv = sp.latex(v)

        if not e.has(v):
            p = self._novo(nivel, I_CONSTANTE, e, rf"\int k\,d{dv}=k\,{dv}+C \;\Rightarrow\; \int {_L(e)}\,d{dv}={_L(e)}\,{dv}")
            p.resultado = e * v
            return p.resultado

        if e == v or (e.is_Pow and e.base == v and not e.exp.has(v)):
            n = sp.Integer(1) if e == v else e.exp
            if n == -1:
                p = self._novo(nivel, I_LOGARITMO, e, rf"\int \frac{{1}}{{{dv}}}\,d{dv}=\ln|{dv}|+C")
                p.resultado = sp.log(sp.Abs(v))
            else:
                p = self._novo(
                    nivel,
                    I_POTENCIA,
                    e,
                    rf"\int {dv}^n\,d{dv}=\frac{{{dv}^{{n+1}}}}{{n+1}}+C \;(n\neq-1),\; n={_L(n)}",
                )
                p.resultado = v ** (n + 1) / (n + 1)
            return p.resultado

        if isinstance(e, sp.Add):
            p = self._novo(nivel, I_SOMA, e, rf"\int (f\pm g)\,d{dv}=\int f\,d{dv}\pm\int g\,d{dv} \;\text{{(integrar termo a termo)}}")
            p.resultado = sp.Add(*[self.integrar(t, nivel + 1) for t in e.args])
            return p.resultado

        if isinstance(e, sp.Mul):
            constantes = [f for f in e.args if not f.has(v)]
            if constantes:
                c = sp.Mul(*constantes)
                resto = sp.Mul(*[f for f in e.args if f.has(v)])
                p = self._novo(
                    nivel,
                    I_MULT_CONST,
                    e,
                    rf"\int c\,f\,d{dv}=c\int f\,d{dv} \;\text{{com }} c={_L(c)},\; f={_L(resto)}",
                )
                p.resultado = c * self.integrar(resto, nivel + 1)
                return p.resultado

        direta = self._tabela(e)
        if direta is not None:
            regra, formula, primitiva = direta
            p = self._novo(nivel, regra, e, formula)
            p.resultado = primitiva
            return p.resultado

        subst = self._substituicao(e, nivel)
        if subst is not None:
            return subst

        expandida = sp.expand(e)
        if expandida != e and isinstance(expandida, sp.Add):
            p = self._novo(nivel, I_EXPANSAO, e, rf"\text{{expandir o produto/potência para obter uma soma de termos simples}}")
            p.resultado = self.integrar(expandida, nivel + 1)
            return p.resultado

        return self._sympy(e, nivel)

    # ----------------------------------------------------------- tabela direta
    def _tabela(self, e: sp.Expr):
        v = self.v
        dv = sp.latex(v)
        if isinstance(e, sp.exp) and e.args[0] == v:
            return I_EXPONENCIAL, rf"\int e^{dv}\,d{dv}=e^{dv}+C", sp.exp(v)
        if e.is_Pow and not e.base.has(v) and e.exp == v and e.base != sp.E:
            a = e.base
            return (
                I_EXPONENCIAL,
                rf"\int a^{dv}\,d{dv}=\frac{{a^{dv}}}{{\ln a}}+C \;\text{{com }} a={_L(a)}",
                a**v / sp.log(a),
            )
        if isinstance(e, sp.sin) and e.args[0] == v:
            return I_TRIGONOMETRICA, rf"\int \operatorname{{sen}} {dv}\,d{dv}=-\cos {dv}+C", -sp.cos(v)
        if isinstance(e, sp.cos) and e.args[0] == v:
            return I_TRIGONOMETRICA, rf"\int \cos {dv}\,d{dv}=\operatorname{{sen}} {dv}+C", sp.sin(v)
        if isinstance(e, sp.tan) and e.args[0] == v:
            return I_TRIGONOMETRICA, rf"\int \tan {dv}\,d{dv}=-\ln|\cos {dv}|+C", -sp.log(sp.Abs(sp.cos(v)))
        if e.is_Pow and e.base == sp.cos(v) and e.exp == -2:
            return I_TRIGONOMETRICA, rf"\int \sec^2 {dv}\,d{dv}=\tan {dv}+C", sp.tan(v)
        if e.is_Pow and e.base == sp.sin(v) and e.exp == -2:
            return I_TRIGONOMETRICA, rf"\int \operatorname{{cossec}}^2 {dv}\,d{dv}=-\cot {dv}+C", -sp.cos(v) / sp.sin(v)
        if e.is_Pow and e.base == 1 + v**2 and e.exp == -1:
            return I_TRIG_INVERSA, rf"\int \frac{{1}}{{1+{dv}^2}}\,d{dv}=\arctan {dv}+C", sp.atan(v)
        if e.is_Pow and e.base == 1 - v**2 and e.exp == sp.Rational(-1, 2):
            return I_TRIG_INVERSA, rf"\int \frac{{1}}{{\sqrt{{1-{dv}^2}}}}\,d{dv}=\arcsin {dv}+C", sp.asin(v)
        return None

    # ------------------------------------------------------------ substituição
    def _candidatos(self, e: sp.Expr) -> list[sp.Expr]:
        v = self.v
        achados: list[sp.Expr] = []

        def adicionar(c: sp.Expr) -> None:
            if c.has(v) and c != v and not c.is_Number and c != e and c not in achados:
                achados.append(c)

        for no in sp.preorder_traversal(e):
            if isinstance(no, sp.Pow):
                adicionar(no.base)
                adicionar(no.exp)
            elif isinstance(no, sp.Function):
                adicionar(no)  # a própria função (ex.: sen x, com cos x como du)
                for a in no.args:
                    adicionar(a)
        return achados

    def _substituicao(self, e: sp.Expr, nivel: int):
        if self.profundidade >= _PROFUNDIDADE_MAXIMA:
            return None
        v = self.v
        nome = _NOMES_SUBSTITUICAO[self.profundidade]
        U = sp.Symbol(nome, real=True)
        for u in self._candidatos(e):
            du = sp.diff(u, v)
            if du == 0:
                continue
            for ajuste in (lambda r: r, sp.simplify, sp.factor, sp.cancel, sp.together):
                try:
                    razao = ajuste(e / du)
                    em_u = razao.subs(u, U)
                except Exception:  # noqa: BLE001
                    continue
                if em_u.has(v) or em_u == e or not em_u.has(U):
                    continue
                p = self._novo(
                    nivel,
                    I_SUBSTITUICAO,
                    e,
                    rf"{nome}={_L(u)} \;\Rightarrow\; d{nome}={_L(du)}\,d{sp.latex(v)} \;\Rightarrow\; "
                    rf"\int {_L(e)}\,d{sp.latex(v)}=\int {_L(em_u)}\,d{nome}",
                )
                interno = _Integrador(U, self.profundidade + 1, self.passos)
                F_u = interno.integrar(em_u, nivel + 1)
                p.resultado = F_u.subs(U, u)
                return p.resultado
        return None

    # ----------------------------------------------------------------- sympy
    def _sympy(self, e: sp.Expr, nivel: int) -> sp.Expr:
        p = self._novo(nivel, I_SYMPY, e, r"\text{método não implementado aqui (por exemplo, integração por partes): resolvido pelo SymPy}")
        try:
            r = com_limite_de_tempo(sp.integrate, e, self.v, segundos=15)
        except ErroDeEntrada:
            raise
        except Exception as erro:  # noqa: BLE001
            raise ErroDeEntrada(f"Não consegui integrar esta função ({type(erro).__name__}).") from erro
        if r.has(sp.Integral):
            raise ErroDeEntrada("Não encontrei uma primitiva em forma fechada para esta função.")
        p.resultado = r
        return r


# --------------------------------------------------------------------------- #
# API pública — integral indefinida                                           #
# --------------------------------------------------------------------------- #


def _forma_enxuta(e: sp.Expr) -> sp.Expr:
    candidatas = [e]
    for transformacao in (sp.simplify, sp.factor):
        try:
            candidatas.append(com_limite_de_tempo(transformacao, e, segundos=8))
        except Exception:  # noqa: BLE001
            pass
    return min(candidatas, key=sp.count_ops)


def integrar_com_passos(expr: sp.Expr) -> ResultadoIntegral:
    """Integral indefinida de ``expr`` em x, com o passo a passo das regras usadas.

    A primitiva devolvida é conferida derivando-a (``verificada``).
    """
    motor = _Integrador()
    bruta = motor.integrar(expr)
    simples = _forma_enxuta(bruta)
    derivada = derivar_com_passos(simples).derivada
    return ResultadoIntegral(
        integrando=expr,
        primitiva=simples,
        primitiva_bruta=bruta,
        passos=motor.passos,
        verificada=equivalentes(derivada, expr),
    )


# --------------------------------------------------------------------------- #
# API pública — integral definida                                             #
# --------------------------------------------------------------------------- #


@dataclass
class ResultadoDefinida:
    integrando: sp.Expr
    a: sp.Expr
    b: sp.Expr
    primitiva: ResultadoIntegral | None
    tipo: str  # propria | impropria_convergente | impropria_divergente | nula
    valor: sp.Expr | None
    valor_numerico: float | None = None
    erro_numerico: float | None = None
    area_geometrica: float | None = None
    pontos_singulares: list = field(default_factory=list)
    riemann: list = field(default_factory=list)
    explicacao: list = field(default_factory=list)
    limites_trocados: bool = False

    @property
    def valor_texto(self) -> str:
        if self.tipo == "impropria_divergente":
            return "diverge"
        return formatar_numero(self.valor, True) if self.valor is not None else "—"


def _finito(valor) -> bool:
    return valor is not None and not valor.has(sp.zoo, sp.nan, sp.oo, -sp.oo) and bool(valor.is_real)


def _limite_primitiva(F: sp.Expr, ponto: sp.Expr, lado: str):
    """Valor (ou limite lateral) da primitiva em ``ponto``."""
    direto = sp.simplify(F.subs(x, ponto))
    if _finito(direto):
        return direto
    try:
        return com_limite_de_tempo(sp.limit, F, x, ponto, lado, segundos=10)
    except ErroDeEntrada:
        raise
    except Exception:  # noqa: BLE001
        return sp.nan


def _numerico(f, a: float, b: float) -> float | None:
    from scipy import integrate

    fn = sp.lambdify(x, f, modules=["numpy"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            valor, _ = integrate.quad(lambda t: float(np.real(fn(t))), a, b, limit=200)
        except Exception:  # noqa: BLE001
            return None
    return float(valor) if np.isfinite(valor) else None


def somas_de_riemann(expr: sp.Expr, a: float, b: float, ns=(4, 16, 64, 256)) -> list[dict]:
    """Aproximações da integral por somas de Riemann (esquerda, direita, ponto médio) e trapézios."""
    fn = sp.lambdify(x, expr, modules=["numpy"])
    linhas = []
    for n in ns:
        h = (b - a) / n
        xs = a + h * np.arange(n + 1)
        with np.errstate(all="ignore"):
            ys = np.asarray(fn(xs), dtype=float) * np.ones_like(xs)
            meio = np.asarray(fn(xs[:-1] + h / 2), dtype=float) * np.ones(n)
        linhas.append(
            {
                "n": n,
                "esquerda": float(np.sum(ys[:-1]) * h),
                "direita": float(np.sum(ys[1:]) * h),
                "ponto_medio": float(np.sum(meio) * h),
                "trapezio": float((np.sum(ys) - (ys[0] + ys[-1]) / 2) * h),
            }
        )
    return linhas


def integral_definida(expr: sp.Expr, a, b) -> ResultadoDefinida:
    """Integral definida de ``a`` até ``b`` pelo Teorema Fundamental do Cálculo.

    Trata:
    * ``a == b`` (resultado zero) e ``a > b`` (troca de limites e de sinal);
    * integrais **impróprias** (descontinuidade no intervalo), decidindo se
      convergem ou divergem por meio de limites da primitiva;
    * conferência numérica com ``scipy.integrate.quad`` e somas de Riemann.
    """
    a, b = sp.sympify(a), sp.sympify(b)
    if not (a.is_real and b.is_real) or a.has(sp.oo, -sp.oo) or b.has(sp.oo, -sp.oo):
        raise ErroDeEntrada("Os limites de integração devem ser números reais finitos.")

    if a == b:
        return ResultadoDefinida(expr, a, b, None, "nula", sp.Integer(0), 0.0, 0.0, 0.0,
                                 explicacao=["Os limites são iguais, então a integral vale 0 (intervalo de largura zero)."])

    sinal = 1
    explicacao: list[str] = []
    if a > b:
        a, b, sinal = b, a, -1
        explicacao.append("Como o limite inferior é maior que o superior, usamos ∫ₐᵇ f = −∫ᵦᵃ f (trocamos os limites e o sinal).")

    primitiva = integrar_com_passos(expr)
    F = primitiva.primitiva

    intervalo = sp.Interval(a, b)
    try:
        dominio = com_limite_de_tempo(continuous_domain, expr, x, intervalo, segundos=8)
        ruins = intervalo - dominio
        pontos = sorted(ruins, key=float) if isinstance(ruins, sp.FiniteSet) else []
    except Exception:  # noqa: BLE001
        pontos = []

    cortes = sorted({a, b, *pontos}, key=float)
    total = sp.Integer(0)
    divergiu = False
    for p, q in zip(cortes[:-1], cortes[1:]):
        valor_q = _limite_primitiva(F, q, "-")
        valor_p = _limite_primitiva(F, p, "+")
        if not (_finito(valor_q) and _finito(valor_p)):
            divergiu = True
            break
        total += valor_q - valor_p
    total = sp.simplify(sinal * total)

    resultado = ResultadoDefinida(
        expr, a if sinal == 1 else b, b if sinal == 1 else a, primitiva, "propria", total,
        pontos_singulares=list(pontos),
    )
    resultado.explicacao = explicacao
    resultado.limites_trocados = sinal == -1

    if divergiu:
        resultado.tipo = "impropria_divergente"
        resultado.valor = None
        resultado.explicacao.append(
            "Integral imprópria divergente: a função não é limitada perto de "
            + ", ".join(f"x = {formatar_numero(p)}" for p in pontos)
            + ", e o limite da primitiva é infinito. A “área” é infinita (não há valor numérico)."
        )
        return resultado

    if pontos:
        resultado.tipo = "impropria_convergente"
        resultado.explicacao.append(
            "Integral imprópria convergente: há descontinuidade em "
            + ", ".join(f"x = {formatar_numero(p)}" for p in pontos)
            + ", mas os limites da primitiva são finitos, então a área é finita."
        )
    else:
        resultado.explicacao.append(
            f"Teorema Fundamental do Cálculo: ∫ₐᵇ f(x) dx = F(b) − F(a), com F(x) = {sp.sstr(F).replace('**', '^')}."
        )
        fa, fb = float(a), float(b)
        numerico = _numerico(expr, fa, fb)
        if numerico is not None:
            resultado.valor_numerico = sinal * numerico
            resultado.erro_numerico = abs(float(total) - resultado.valor_numerico)
        resultado.riemann = somas_de_riemann(expr, fa, fb)
        resultado.area_geometrica = _area_geometrica(expr, F, a, b)
    return resultado


def _area_geometrica(expr: sp.Expr, F: sp.Expr, a: sp.Expr, b: sp.Expr) -> float | None:
    """Área total entre a curva e o eixo x (trechos abaixo do eixo contam como positivos)."""
    try:
        zeros = com_limite_de_tempo(sp.solveset, expr, x, sp.Interval.open(a, b), segundos=8)
        if isinstance(zeros, sp.FiniteSet):
            cortes = [a, *sorted(zeros, key=float), b]
            area = sum(abs(sp.N(F.subs(x, q) - F.subs(x, p))) for p, q in zip(cortes[:-1], cortes[1:]))
            if _finito(sp.sympify(area)):
                return float(area)
    except Exception:  # noqa: BLE001
        pass
    fn = sp.lambdify(x, sp.Abs(expr), modules=["numpy"])
    from scipy import integrate

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            valor, _ = integrate.quad(lambda t: float(np.real(fn(t))), float(a), float(b), limit=200)
            return float(valor)
        except Exception:  # noqa: BLE001
            return None


def interpretar_definida(r: ResultadoDefinida) -> list[str]:
    """Frases de interpretação prática para o resultado de uma integral definida."""
    if r.tipo == "nula":
        return []
    if r.tipo == "impropria_divergente":
        return ["Interpretação prática: a quantidade acumulada cresce sem limite perto do ponto crítico — o modelo “explode” ali."]
    frases = []
    if r.limites_trocados:
        frases.append(
            "Os limites foram dados em ordem inversa (a > b), por isso o resultado é o oposto do valor "
            "obtido com os limites em ordem crescente."
        )
    elif r.valor is not None and r.area_geometrica is not None:
        valor = float(r.valor)
        if abs(abs(valor) - r.area_geometrica) < 1e-9 * (1 + r.area_geometrica):
            if valor >= 0:
                frases.append(
                    f"Como f(x) ≥ 0 em todo o intervalo, o valor {formatar_numero(r.valor, True)} é exatamente a área "
                    "entre o gráfico e o eixo x."
                )
            else:
                frases.append(
                    f"Como f(x) ≤ 0 no intervalo, a integral é negativa; a área geométrica vale "
                    f"{formatar_numero(round(r.area_geometrica, 6))}."
                )
        else:
            frases.append(
                f"A função muda de sinal: a integral ({formatar_numero(r.valor, True)}) soma áreas acima do eixo "
                "(positivas) e abaixo (negativas). A área geométrica total é "
                f"{formatar_numero(round(r.area_geometrica, 6))}."
            )
    frases.append(
        "Se f(x) for uma taxa (por exemplo, litros por minuto), a integral é a quantidade total acumulada no intervalo."
    )
    return frases


# --------------------------------------------------------------------------- #
# Demonstração de cada regra (exemplos executáveis)                           #
# --------------------------------------------------------------------------- #

DEMONSTRACOES = [
    {"regra": I_CONSTANTE, "funcao": "5", "formula": r"\int k\,dx=kx+C"},
    {"regra": I_POTENCIA, "funcao": "x^4", "formula": r"\int x^n\,dx=\frac{x^{n+1}}{n+1}+C"},
    {"regra": I_SOMA, "funcao": "3*x^2 - 2*x + 7", "formula": r"\int (f\pm g)=\int f\pm\int g"},
    {"regra": I_MULT_CONST, "funcao": "6*x^2", "formula": r"\int c f=c\int f"},
    {"regra": I_EXPONENCIAL, "funcao": "exp(x) + 2^x", "formula": r"\int e^x\,dx=e^x+C"},
    {"regra": I_TRIGONOMETRICA, "funcao": "sin(x) + cos(x)", "formula": r"\int \operatorname{sen}x\,dx=-\cos x+C"},
    {"regra": I_SUBSTITUICAO, "funcao": "2*x*exp(x^2)", "formula": r"u=g(x),\; du=g'(x)dx"},
    {"regra": I_SUBSTITUICAO, "funcao": "cos(3*x + 1)", "formula": r"u=3x+1"},
    {"regra": I_LOGARITMO, "funcao": "1/x", "formula": r"\int \frac{1}{x}dx=\ln|x|+C"},
]
