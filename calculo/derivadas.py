"""Aula 3 — Derivadas.

Em vez de apenas chamar ``sympy.diff``, este módulo **implementa as regras de
derivação** e as aplica recursivamente sobre a árvore da expressão, registrando
cada passo (qual regra foi usada, com quais partes e o que resultou).
O resultado final é conferido contra ``sympy.diff`` — assim o passo a passo
pode ser auditado.

Regras implementadas:
    constante, potência, soma/subtração, múltiplo constante, produto,
    quociente, cadeia, exponencial, logaritmo natural, seno/cosseno/tangente,
    arco-seno/arco-cosseno/arco-tangente, módulo e derivação logarítmica
    (u^v com u e v dependendo de x).
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

import sympy as sp
from sympy.calculus.util import continuous_domain
from sympy.solvers.inequalities import solve_univariate_inequality

from .entrada import ErroDeEntrada, com_limite_de_tempo, x
from .funcoes import formatar_conjunto, formatar_numero

# Nomes das regras (usados na interface e nos testes).
R_CONSTANTE = "Regra da constante"
R_POTENCIA = "Regra da potência"
R_SOMA = "Regra da soma/subtração"
R_MULT_CONST = "Regra do múltiplo constante"
R_PRODUTO = "Regra do produto"
R_QUOCIENTE = "Regra do quociente"
R_CADEIA = "Regra da cadeia"
R_EXPONENCIAL = "Derivada da exponencial"
R_LOGARITMO = "Derivada do logaritmo natural"
R_TRIGONOMETRICA = "Derivada trigonométrica"
R_TRIG_INVERSA = "Derivada trigonométrica inversa"
R_MODULO = "Derivada do módulo"
R_LOGARITMICA = "Derivação logarítmica (u^v)"
R_SYMPY = "Regra não mapeada (calculada pelo SymPy)"

ORDEM_DAS_REGRAS = [
    R_CONSTANTE,
    R_POTENCIA,
    R_SOMA,
    R_MULT_CONST,
    R_PRODUTO,
    R_QUOCIENTE,
    R_CADEIA,
    R_EXPONENCIAL,
    R_LOGARITMO,
    R_TRIGONOMETRICA,
    R_TRIG_INVERSA,
    R_MODULO,
    R_LOGARITMICA,
    R_SYMPY,
]


@dataclass
class Passo:
    nivel: int
    regra: str
    expressao: sp.Expr
    formula: str  # LaTeX da regra aplicada
    resultado: sp.Expr | None = None


@dataclass
class ResultadoDerivada:
    expr: sp.Expr
    derivada: sp.Expr  # simplificada
    derivada_bruta: sp.Expr  # exatamente como saiu das regras
    passos: list = field(default_factory=list)
    verificada: bool = False

    @property
    def regras_usadas(self) -> list[str]:
        usadas = {p.regra for p in self.passos}
        return [r for r in ORDEM_DAS_REGRAS if r in usadas]


# --------------------------------------------------------------------------- #
# Motor de derivação                                                          #
# --------------------------------------------------------------------------- #


def _L(e) -> str:
    return sp.latex(e)


class _Derivador:
    def __init__(self) -> None:
        self.passos: list[Passo] = []

    def _novo(self, nivel: int, regra: str, expr: sp.Expr, formula: str) -> Passo:
        passo = Passo(nivel, regra, expr, formula)
        self.passos.append(passo)
        return passo

    def derivar(self, e: sp.Expr, nivel: int = 0) -> sp.Expr:
        # 1) constante e variável ---------------------------------------------
        if not e.has(x):
            p = self._novo(nivel, R_CONSTANTE, e, rf"\frac{{d}}{{dx}}[c]=0 \;\Rightarrow\; \frac{{d}}{{dx}}\left[{_L(e)}\right]=0")
            p.resultado = sp.Integer(0)
            return p.resultado
        if e == x:
            p = self._novo(nivel, R_POTENCIA, e, r"\frac{d}{dx}[x^n]=n\,x^{n-1},\; n=1 \;\Rightarrow\; \frac{d}{dx}[x]=1")
            p.resultado = sp.Integer(1)
            return p.resultado

        # 2) soma/subtração ---------------------------------------------------
        if isinstance(e, sp.Add):
            p = self._novo(nivel, R_SOMA, e, r"(u \pm v)' = u' \pm v' \;\text{(derivar termo a termo)}")
            p.resultado = sp.Add(*[self.derivar(t, nivel + 1) for t in e.args])
            return p.resultado

        # 3) produto / quociente / múltiplo constante -------------------------
        if isinstance(e, sp.Mul):
            return self._derivar_mul(e, nivel)

        # 4) potências e exponenciais -----------------------------------------
        if isinstance(e, sp.Pow):
            return self._derivar_pow(e, nivel)

        # 5) funções elementares ----------------------------------------------
        return self._derivar_funcao(e, nivel)

    # ------------------------------------------------------------------ Mul
    def _derivar_mul(self, e: sp.Mul, nivel: int) -> sp.Expr:
        constantes = [f for f in e.args if not f.has(x)]
        variaveis = [f for f in e.args if f.has(x)]
        if constantes and variaveis:
            c = sp.Mul(*constantes)
            resto = sp.Mul(*variaveis)
            p = self._novo(
                nivel, R_MULT_CONST, e, rf"(c\cdot f)' = c\cdot f' \;\text{{com }} c={_L(c)},\; f={_L(resto)}"
            )
            p.resultado = c * self.derivar(resto, nivel + 1)
            return p.resultado

        # quociente: existe alguma potência de expoente numérico negativo (1/g)
        den_fatores = [f for f in variaveis if f.is_Pow and f.exp.is_Number and f.exp.is_negative]
        if den_fatores:
            v = sp.Mul(*[f.base ** (-f.exp) for f in den_fatores])
            u = sp.Mul(*[f for f in variaveis if f not in den_fatores])
            p = self._novo(
                nivel,
                R_QUOCIENTE,
                e,
                rf"\left(\frac{{u}}{{v}}\right)'=\frac{{u'v-uv'}}{{v^2}} \;\text{{com }} u={_L(u)},\; v={_L(v)}",
            )
            du = self.derivar(u, nivel + 1)
            dv = self.derivar(v, nivel + 1)
            p.resultado = (du * v - u * dv) / v**2
            return p.resultado

        # produto: u = primeiro fator, v = o resto
        u, v = variaveis[0], sp.Mul(*variaveis[1:])
        p = self._novo(nivel, R_PRODUTO, e, rf"(u\cdot v)'=u'v+uv' \;\text{{com }} u={_L(u)},\; v={_L(v)}")
        du = self.derivar(u, nivel + 1)
        dv = self.derivar(v, nivel + 1)
        p.resultado = du * v + u * dv
        return p.resultado

    # ------------------------------------------------------------------ Pow
    def _derivar_pow(self, e: sp.Pow, nivel: int) -> sp.Expr:
        base, expo = e.args
        if not expo.has(x):
            n = expo
            if base == x:
                p = self._novo(nivel, R_POTENCIA, e, rf"\frac{{d}}{{dx}}[x^n]=n\,x^{{n-1}},\; n={_L(n)}")
                p.resultado = n * x ** (n - 1)
                return p.resultado
            p = self._novo(
                nivel,
                R_CADEIA,
                e,
                rf"(u^n)'=n\,u^{{n-1}}\cdot u' \;\text{{com }} u={_L(base)},\; n={_L(n)}",
            )
            p.resultado = n * base ** (n - 1) * self.derivar(base, nivel + 1)
            return p.resultado
        if not base.has(x):
            a = base
            if a == sp.E:
                p = self._novo(nivel, R_EXPONENCIAL, e, rf"(e^u)'=e^u\cdot u' \;\text{{com }} u={_L(expo)}")
                p.resultado = e * self.derivar(expo, nivel + 1)
            else:
                p = self._novo(
                    nivel,
                    R_EXPONENCIAL,
                    e,
                    rf"(a^u)'=a^u\,\ln(a)\cdot u' \;\text{{com }} a={_L(a)},\; u={_L(expo)}",
                )
                p.resultado = e * sp.log(a) * self.derivar(expo, nivel + 1)
            return p.resultado
        # u^v com u e v dependendo de x
        p = self._novo(
            nivel,
            R_LOGARITMICA,
            e,
            rf"(u^v)'=u^v\left(v'\ln u+\frac{{v\,u'}}{{u}}\right) \;\text{{com }} u={_L(base)},\; v={_L(expo)}",
        )
        du = self.derivar(base, nivel + 1)
        dv = self.derivar(expo, nivel + 1)
        p.resultado = e * (dv * sp.log(base) + expo * du / base)
        return p.resultado

    # --------------------------------------------------------------- funções
    def _derivar_funcao(self, e: sp.Expr, nivel: int) -> sp.Expr:
        tabela = {
            sp.sin: (R_TRIGONOMETRICA, r"(\operatorname{sen} u)'=\cos(u)\cdot u'", lambda u: sp.cos(u)),
            sp.cos: (R_TRIGONOMETRICA, r"(\cos u)'=-\operatorname{sen}(u)\cdot u'", lambda u: -sp.sin(u)),
            sp.tan: (R_TRIGONOMETRICA, r"(\tan u)'=\sec^2(u)\cdot u'", lambda u: 1 / sp.cos(u) ** 2),
            sp.exp: (R_EXPONENCIAL, r"(e^u)'=e^u\cdot u'", lambda u: sp.exp(u)),
            sp.log: (R_LOGARITMO, r"(\ln u)'=\frac{1}{u}\cdot u'", lambda u: 1 / u),
            sp.asin: (R_TRIG_INVERSA, r"(\arcsin u)'=\frac{u'}{\sqrt{1-u^2}}", lambda u: 1 / sp.sqrt(1 - u**2)),
            sp.acos: (R_TRIG_INVERSA, r"(\arccos u)'=-\frac{u'}{\sqrt{1-u^2}}", lambda u: -1 / sp.sqrt(1 - u**2)),
            sp.atan: (R_TRIG_INVERSA, r"(\arctan u)'=\frac{u'}{1+u^2}", lambda u: 1 / (1 + u**2)),
            sp.Abs: (R_MODULO, r"(|u|)'=\operatorname{sinal}(u)\cdot u' \;(u\neq 0)", lambda u: sp.sign(u)),
        }
        for classe, (regra, formula, derivada_externa) in tabela.items():
            if isinstance(e, classe):
                u = e.args[0]
                if u == x:
                    simples = formula.replace(r"\cdot u'", "").replace("u'", "1").replace("u", "x")
                    p = self._novo(nivel, regra, e, simples)
                    p.resultado = derivada_externa(x)
                    return p.resultado
                # função composta -> regra da cadeia, com a regra da função externa logo abaixo
                p = self._novo(nivel, R_CADEIA, e, rf"(f(u))' = f'(u)\cdot u' \;\text{{com }} u={_L(u)}")
                externa = self._novo(nivel + 1, regra, e, formula)
                externa.resultado = derivada_externa(u)
                p.resultado = externa.resultado * self.derivar(u, nivel + 1)
                return p.resultado

        # nenhuma regra mapeada: pede ao SymPy e avisa
        p = self._novo(nivel, R_SYMPY, e, r"\text{derivada obtida diretamente pelo SymPy}")
        p.resultado = sp.diff(e, x)
        return p.resultado


# --------------------------------------------------------------------------- #
# API pública                                                                 #
# --------------------------------------------------------------------------- #


def equivalentes(a: sp.Expr, b: sp.Expr) -> bool:
    """Duas expressões em x são iguais? Tenta simbolicamente e, se preciso, numericamente."""
    try:
        if sp.simplify(a - b) == 0:
            return True
    except Exception:  # noqa: BLE001
        pass
    sorteio = random.Random(42)
    comparados = 0
    for _ in range(40):
        ponto = sp.Float(sorteio.uniform(-3, 3), 20)
        try:
            va, vb = sp.N(a.subs(x, ponto)), sp.N(b.subs(x, ponto))
        except Exception:  # noqa: BLE001
            continue
        if not (va.is_real and vb.is_real) or va.has(sp.nan, sp.zoo) or vb.has(sp.nan, sp.zoo):
            continue
        comparados += 1
        if abs(va - vb) > 1e-8 * (1 + abs(va)):
            return False
    return comparados >= 5


def _forma_enxuta(e: sp.Expr) -> sp.Expr:
    """Escolhe a forma mais curta entre simplify e factor (ou a original, se demorar)."""
    candidatas = [e]
    for transformacao in (sp.simplify, sp.factor):
        try:
            candidatas.append(com_limite_de_tempo(transformacao, e, segundos=8))
        except Exception:  # noqa: BLE001
            pass
    return min(candidatas, key=sp.count_ops)


def derivar_com_passos(expr: sp.Expr) -> ResultadoDerivada:
    """Deriva ``expr`` em relação a x aplicando as regras e registrando cada passo."""
    motor = _Derivador()
    bruta = motor.derivar(expr)
    simples = _forma_enxuta(bruta)
    referencia = sp.diff(expr, x)
    return ResultadoDerivada(
        expr=expr,
        derivada=simples,
        derivada_bruta=bruta,
        passos=motor.passos,
        verificada=equivalentes(simples, referencia),
    )


def derivar(expr: sp.Expr, ordem: int = 1) -> sp.Expr:
    """Derivada de ordem ``ordem`` (simplificada) usando as regras implementadas."""
    if ordem < 1 or ordem > 6:
        raise ErroDeEntrada("A ordem da derivada deve estar entre 1 e 6.")
    atual = expr
    for _ in range(ordem):
        atual = derivar_com_passos(atual).derivada
    return atual


@dataclass
class DerivadaNoPonto:
    ponto: sp.Expr
    valor_funcao: sp.Expr
    inclinacao: sp.Expr
    reta_tangente: sp.Expr


def derivada_no_ponto(expr: sp.Expr, a) -> DerivadaNoPonto:
    """f'(a) e a reta tangente em (a, f(a)).

    Lança :class:`ErroDeEntrada` quando a função não é derivável em ``a``
    (fora do domínio, assíntota, bico como em |x| no zero).
    """
    a = sp.nsimplify(a) if not isinstance(a, sp.Basic) else a
    fa = sp.simplify(expr.subs(x, a))
    if fa.has(sp.zoo, sp.nan, sp.oo, -sp.oo) or not fa.is_real:
        raise ErroDeEntrada(f"A função não está definida em x = {formatar_numero(a)}, então não há derivada ali.")
    derivada = derivar_com_passos(expr).derivada
    m = sp.simplify(derivada.subs(x, a))
    if m.has(sp.zoo, sp.nan, sp.oo, -sp.oo) or not m.is_real:
        raise ErroDeEntrada(f"A derivada não existe em x = {formatar_numero(a)} (tangente vertical ou ponto singular).")
    # detecta "bicos" (|x| em 0): derivadas laterais diferentes
    h = sp.Float("1e-6", 20)
    try:
        direita = sp.N((expr.subs(x, a + h) - fa) / h)
        esquerda = sp.N((fa - expr.subs(x, a - h)) / h)
        bico = bool(abs(direita - esquerda) > 1e-3 * (1 + abs(direita)))
    except (TypeError, ValueError):
        bico = False
    if bico:
        raise ErroDeEntrada(
            f"Em x = {formatar_numero(a)} a função tem um “bico”: a inclinação à esquerda "
            f"({formatar_numero(round(float(esquerda), 4))}) é diferente da inclinação à direita "
            f"({formatar_numero(round(float(direita), 4))}), então não é derivável nesse ponto."
        )
    return DerivadaNoPonto(a, fa, m, sp.simplify(fa + m * (x - a)))


@dataclass
class AnaliseDeVariacao:
    pontos_criticos: list  # [(x0, f(x0), "máximo local" | ...)]
    crescente: str
    decrescente: str
    concavidade_cima: str
    concavidade_baixo: str


def analisar_variacao(expr: sp.Expr) -> AnaliseDeVariacao:
    """Usa f' e f'' para dizer onde a função cresce, decresce e onde há máximos/mínimos."""
    d1 = derivar(expr, 1)
    d2 = derivar(expr, 2)
    try:
        dominio = com_limite_de_tempo(continuous_domain, d1, x, sp.S.Reals, segundos=8)
    except Exception:  # noqa: BLE001
        dominio = sp.S.Reals

    def intervalo(rel) -> str:
        try:
            conjunto = com_limite_de_tempo(solve_univariate_inequality, rel, x, False, dominio, segundos=8)
            return formatar_conjunto(conjunto)
        except Exception:  # noqa: BLE001
            return "não foi possível determinar"

    criticos = []
    try:
        zeros = com_limite_de_tempo(sp.solveset, d1, x, dominio, segundos=8)
        if isinstance(zeros, sp.FiniteSet):
            for z in sorted(zeros, key=lambda t: float(t)):
                sinal = sp.simplify(d2.subs(x, z))
                if sinal.is_real and sinal < 0:
                    rotulo = "máximo local"
                elif sinal.is_real and sinal > 0:
                    rotulo = "mínimo local"
                else:
                    rotulo = "inconclusivo (f'' = 0)"
                criticos.append((z, sp.simplify(expr.subs(x, z)), rotulo))
    except Exception:  # noqa: BLE001
        pass
    return AnaliseDeVariacao(
        pontos_criticos=criticos,
        crescente=intervalo(d1 > 0),
        decrescente=intervalo(d1 < 0),
        concavidade_cima=intervalo(d2 > 0),
        concavidade_baixo=intervalo(d2 < 0),
    )


# --------------------------------------------------------------------------- #
# Demonstração de cada regra (exemplos executáveis)                           #
# --------------------------------------------------------------------------- #

DEMONSTRACOES = [
    {"regra": R_CONSTANTE, "funcao": "7", "formula": r"\frac{d}{dx}[c]=0"},
    {"regra": R_POTENCIA, "funcao": "x^5", "formula": r"\frac{d}{dx}[x^n]=n\,x^{n-1}"},
    {"regra": R_SOMA, "funcao": "x^3 - 4*x + 2", "formula": r"(u\pm v)'=u'\pm v'"},
    {"regra": R_MULT_CONST, "funcao": "5*x^2", "formula": r"(c\cdot f)'=c\cdot f'"},
    {"regra": R_PRODUTO, "funcao": "x^2*sin(x)", "formula": r"(u v)'=u'v+uv'"},
    {"regra": R_QUOCIENTE, "funcao": "(x^2 + 1)/(x - 3)", "formula": r"\left(\frac{u}{v}\right)'=\frac{u'v-uv'}{v^2}"},
    {"regra": R_CADEIA, "funcao": "(3*x^2 + 1)^4", "formula": r"(f(u))'=f'(u)\cdot u'"},
    {"regra": R_EXPONENCIAL, "funcao": "exp(2*x)", "formula": r"(e^u)'=e^u\,u'"},
    {"regra": R_LOGARITMO, "funcao": "ln(x^2 + 1)", "formula": r"(\ln u)'=\frac{u'}{u}"},
    {"regra": R_TRIGONOMETRICA, "funcao": "cos(3*x)", "formula": r"(\cos u)'=-\operatorname{sen}(u)\,u'"},
]
