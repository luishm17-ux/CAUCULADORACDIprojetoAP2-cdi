"""Aula 1 — Funções.

Este módulo faz duas coisas:

1. **Catálogo** de oito tipos de função (constante, afim, linear, quadrática,
   modular, exponencial, logarítmica e trigonométrica). Para cada tipo o
   usuário escolhe os parâmetros e recebe a expressão, o domínio, a imagem,
   as raízes, uma tabela de valores e uma interpretação prática.
2. **Análise de uma função digitada**: classifica o tipo e calcula domínio,
   imagem, raízes, intercepto e paridade com SymPy.

Domínio e imagem do catálogo são obtidos por fórmulas (vértice da parábola,
amplitude da senoide etc.); os testes conferem essas fórmulas numericamente.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import sympy as sp
from sympy.calculus.util import continuous_domain, function_range

from .entrada import ErroDeEntrada, com_limite_de_tempo, x

# --------------------------------------------------------------------------- #
# Formatação em português                                                     #
# --------------------------------------------------------------------------- #


def formatar_numero(valor, aproximar: bool = False) -> str:
    """Número com vírgula decimal, sem zeros inúteis (1,75 ; 3 ; −2).

    Com ``aproximar=True``, constantes irracionais ganham o valor aproximado:
    ``e ≈ 2,7183``.
    """
    valor = sp.sympify(valor)
    if valor == sp.oo:
        return "+∞"
    if valor == -sp.oo:
        return "−∞"
    if valor.is_Integer:
        texto = str(int(valor))
    elif valor.is_number and valor.is_real and (valor.is_Rational or valor.is_Float):
        texto = f"{float(valor):.4f}".rstrip("0").rstrip(".")
    else:
        texto = re.sub(r"\bE\b", "e", sp.sstr(valor)).replace("pi", "π").replace("*", "·")
        if aproximar and valor.is_number and valor.is_real:
            texto += f" ≈ {float(valor):.4f}".replace(".", ",")
    return texto.replace("-", "−").replace(".", ",") if "≈" not in texto else texto.replace("-", "−")


def formatar_conjunto(conjunto) -> str:
    """Escreve um conjunto do SymPy em notação usada em sala de aula."""
    if conjunto == sp.S.Reals:
        return "ℝ"
    if conjunto == sp.S.EmptySet:
        return "∅"
    if isinstance(conjunto, sp.FiniteSet):
        ordenados = sorted(conjunto, key=lambda e: float(e) if e.is_number and e.is_real else 0.0)
        return "{" + "; ".join(formatar_numero(e) for e in ordenados) + "}"
    if isinstance(conjunto, sp.Interval):
        esq = "(" if conjunto.left_open else "["
        dir_ = ")" if conjunto.right_open else "]"
        return f"{esq}{formatar_numero(conjunto.start)}; {formatar_numero(conjunto.end)}{dir_}"
    if isinstance(conjunto, sp.Union):
        # "todo ℝ menos alguns pontos" é mais legível que uma união de intervalos
        try:
            faltando = sp.S.Reals - conjunto
            if isinstance(faltando, sp.FiniteSet) and len(faltando) > 0:
                return "ℝ − " + formatar_conjunto(faltando)
        except Exception:  # noqa: BLE001 - só tentamos embelezar
            pass
        partes = sorted(conjunto.args, key=lambda s: float(s.inf) if s.inf.is_finite else -1e300)
        return " ∪ ".join(formatar_conjunto(p) for p in partes)
    return sp.sstr(conjunto)


# --------------------------------------------------------------------------- #
# Estruturas                                                                  #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Parametro:
    nome: str
    rotulo: str
    padrao: float
    minimo: float = -10.0
    maximo: float = 10.0
    passo: float = 0.5


@dataclass(frozen=True)
class TipoFuncao:
    nome: str
    forma_geral: str
    parametros: tuple
    interpretacao: str


@dataclass
class ResultadoFuncao:
    """Tudo o que o módulo sabe dizer sobre uma função."""

    tipo: str
    expr: sp.Expr
    dominio: str
    imagem: str
    raizes: str = ""
    intercepto_y: str = ""
    paridade: str = ""
    observacoes: list = field(default_factory=list)
    interpretacao: str = ""

    @property
    def latex(self) -> str:
        return sp.latex(self.expr)


TIPOS: dict[str, TipoFuncao] = {
    "Constante": TipoFuncao(
        "Constante",
        "f(x) = c",
        (Parametro("c", "c", 3.0),),
        "Representa uma grandeza que não muda, como uma taxa fixa ou uma mensalidade: "
        "qualquer que seja x, a saída é sempre a mesma.",
    ),
    "Afim": TipoFuncao(
        "Afim",
        "f(x) = ax + b   (a ≠ 0)",
        (Parametro("a", "a (coeficiente angular)", 2.0), Parametro("b", "b (coeficiente linear)", 1.0)),
        "Modela custos com parte fixa e parte variável, como uma corrida de aplicativo: "
        "b é a bandeirada e a é o valor por quilômetro.",
    ),
    "Linear": TipoFuncao(
        "Linear",
        "f(x) = ax   (a ≠ 0)",
        (Parametro("a", "a (constante de proporcionalidade)", 3.0),),
        "Modela proporcionalidade direta: dobrar a entrada dobra a saída (preço × quantidade, "
        "distância a velocidade constante).",
    ),
    "Quadrática": TipoFuncao(
        "Quadrática",
        "f(x) = ax² + bx + c   (a ≠ 0)",
        (
            Parametro("a", "a", 1.0),
            Parametro("b", "b", -4.0),
            Parametro("c", "c", 3.0),
        ),
        "Modela trajetórias e problemas de máximo/mínimo (lucro máximo, altura de um lançamento): "
        "o vértice da parábola é o ponto ótimo.",
    ),
    "Modular": TipoFuncao(
        "Modular",
        "f(x) = a·|x − h| + k   (a ≠ 0)",
        (
            Parametro("a", "a", 1.0),
            Parametro("h", "h (deslocamento horizontal)", 1.0),
            Parametro("k", "k (deslocamento vertical)", 0.0),
        ),
        "Mede distância ou desvio sem sinal, como o erro de uma medição em relação a um valor "
        "de referência h.",
    ),
    "Exponencial": TipoFuncao(
        "Exponencial",
        "f(x) = a·bˣ   (a ≠ 0, b > 0, b ≠ 1)",
        (Parametro("a", "a (valor inicial)", 1.0), Parametro("b", "b (base)", 2.0, 0.1, 10.0, 0.1)),
        "Modela crescimento (b > 1) ou decaimento (0 < b < 1) proporcional ao valor atual: "
        "juros compostos, população de bactérias, meia-vida.",
    ),
    "Logarítmica": TipoFuncao(
        "Logarítmica",
        "f(x) = a·log_b(x − h)   (a ≠ 0, b > 0, b ≠ 1, x > h)",
        (
            Parametro("a", "a", 1.0),
            Parametro("b", "b (base)", 2.0, 0.1, 10.0, 0.1),
            Parametro("h", "h (deslocamento horizontal)", 0.0),
        ),
        "É a inversa da exponencial: responde “quantas vezes preciso multiplicar?”. Aparece em "
        "escalas de intensidade (decibéis, pH, Richter) e no tempo necessário para um capital dobrar.",
    ),
    "Trigonométrica": TipoFuncao(
        "Trigonométrica",
        "f(x) = a·sen(bx + c) + d   (a ≠ 0, b ≠ 0)",
        (
            Parametro("a", "a (amplitude)", 2.0),
            Parametro("b", "b (frequência)", 1.0),
            Parametro("c", "c (fase)", 0.0),
            Parametro("d", "d (deslocamento vertical)", 0.0),
        ),
        "Modela fenômenos periódicos: marés, ondas sonoras, corrente alternada, ciclos sazonais.",
    ),
}


# --------------------------------------------------------------------------- #
# Catálogo                                                                    #
# --------------------------------------------------------------------------- #


def _racional(valor) -> sp.Rational:
    """0.5 -> 1/2, para que a expressão fique exata e bonita."""
    return sp.nsimplify(str(valor), rational=True)


def _intervalo_pt(a, b, fecha_a=True, fecha_b=True) -> str:
    return formatar_conjunto(sp.Interval(a, b, not fecha_a, not fecha_b))


def _exigir(condicao: bool, mensagem: str) -> None:
    if not condicao:
        raise ErroDeEntrada(mensagem)


def criar_funcao(tipo: str, **parametros) -> ResultadoFuncao:
    """Monta uma função do catálogo e calcula domínio, imagem e raízes.

    Lança :class:`ErroDeEntrada` quando os parâmetros violam a definição do tipo
    (por exemplo, ``a = 0`` em uma função afim, que viraria constante).
    """
    if tipo not in TIPOS:
        raise ErroDeEntrada(f"Tipo de função desconhecido: {tipo}.")
    p = {k: _racional(v) for k, v in parametros.items()}
    for par in TIPOS[tipo].parametros:
        _exigir(par.nome in p, f"Faltou o parâmetro '{par.nome}'.")

    obs: list[str] = []
    paridade = ""

    if tipo == "Constante":
        c = p["c"]
        expr = sp.Integer(0) + c
        dominio, imagem = "ℝ", "{" + formatar_numero(c) + "}"
        obs.append("O gráfico é uma reta horizontal; não é injetora nem sobrejetora.")

    elif tipo == "Afim":
        a, b = p["a"], p["b"]
        _exigir(a != 0, "Em uma função afim, a deve ser diferente de 0 (com a = 0 ela vira constante).")
        expr = a * x + b
        dominio, imagem = "ℝ", "ℝ"
        obs.append("Crescente" if a > 0 else "Decrescente")
        obs[-1] += f"; cruza o eixo y em (0; {formatar_numero(b)})."

    elif tipo == "Linear":
        a = p["a"]
        _exigir(a != 0, "Em uma função linear, a deve ser diferente de 0.")
        expr = a * x
        dominio, imagem = "ℝ", "ℝ"
        obs.append("Passa pela origem; é uma função ímpar.")

    elif tipo == "Quadrática":
        a, b, c = p["a"], p["b"], p["c"]
        _exigir(a != 0, "Em uma função quadrática, a deve ser diferente de 0.")
        expr = a * x**2 + b * x + c
        xv, yv = -b / (2 * a), c - b**2 / (4 * a)
        dominio = "ℝ"
        imagem = _intervalo_pt(yv, sp.oo, True, False) if a > 0 else _intervalo_pt(-sp.oo, yv, False, True)
        obs.append(
            f"Parábola com concavidade para {'cima' if a > 0 else 'baixo'}; vértice em "
            f"({formatar_numero(xv)}; {formatar_numero(yv)}), que é o ponto de "
            f"{'mínimo' if a > 0 else 'máximo'}."
        )
        obs.append(f"Discriminante Δ = b² − 4ac = {formatar_numero(b**2 - 4 * a * c)}.")

    elif tipo == "Modular":
        a, h, k = p["a"], p["h"], p["k"]
        _exigir(a != 0, "Em uma função modular, a deve ser diferente de 0.")
        expr = a * sp.Abs(x - h) + k
        dominio = "ℝ"
        imagem = _intervalo_pt(k, sp.oo, True, False) if a > 0 else _intervalo_pt(-sp.oo, k, False, True)
        obs.append(
            f"Gráfico em V com vértice em ({formatar_numero(h)}; {formatar_numero(k)}); simétrico em relação a x = {formatar_numero(h)}."
        )

    elif tipo == "Exponencial":
        a, b = p["a"], p["b"]
        _exigir(a != 0, "Em uma função exponencial, a deve ser diferente de 0.")
        _exigir(b > 0 and b != 1, "A base b deve ser positiva e diferente de 1.")
        expr = a * b**x
        dominio = "ℝ"
        imagem = _intervalo_pt(0, sp.oo, False, False) if a > 0 else _intervalo_pt(-sp.oo, 0, False, False)
        obs.append(("Crescimento" if b > 1 else "Decaimento") + " exponencial; o eixo x (y = 0) é assíntota horizontal e nunca é tocado.")

    elif tipo == "Logarítmica":
        a, b, h = p["a"], p["b"], p["h"]
        _exigir(a != 0, "Em uma função logarítmica, a deve ser diferente de 0.")
        _exigir(b > 0 and b != 1, "A base b deve ser positiva e diferente de 1.")
        expr = a * sp.log(x - h) / sp.log(b)
        dominio = _intervalo_pt(h, sp.oo, False, False)
        imagem = "ℝ"
        obs.append(f"Só existe para x > {formatar_numero(h)}; a reta x = {formatar_numero(h)} é assíntota vertical.")

    else:  # Trigonométrica
        a, b, c, d = p["a"], p["b"], p["c"], p["d"]
        _exigir(a != 0, "Em uma função trigonométrica, a (amplitude) deve ser diferente de 0.")
        _exigir(b != 0, "O parâmetro b (frequência) deve ser diferente de 0.")
        expr = a * sp.sin(b * x + c) + d
        dominio = "ℝ"
        imagem = _intervalo_pt(d - abs(a), d + abs(a), True, True)
        periodo = 2 * sp.pi / abs(b)
        obs.append(
            f"Periódica de período {sp.sstr(sp.nsimplify(periodo))} ≈ {formatar_numero(sp.N(periodo))}; "
            f"oscila entre {formatar_numero(d - abs(a))} e {formatar_numero(d + abs(a))}."
        )

    resultado = ResultadoFuncao(
        tipo=tipo,
        expr=expr,
        dominio=dominio,
        imagem=imagem,
        observacoes=obs,
        interpretacao=TIPOS[tipo].interpretacao,
    )
    resultado.raizes = _raizes(expr)
    resultado.intercepto_y = _intercepto_y(expr)
    resultado.paridade = _paridade(expr)
    return resultado


def catalogo_padrao() -> list[ResultadoFuncao]:
    """Uma função de cada um dos oito tipos, com os parâmetros padrão."""
    return [criar_funcao(nome, **{p.nome: p.padrao for p in t.parametros}) for nome, t in TIPOS.items()]


# --------------------------------------------------------------------------- #
# Análise de funções quaisquer                                                #
# --------------------------------------------------------------------------- #


def avaliar(expr: sp.Expr, valor) -> tuple[float | None, str]:
    """Entrada → saída. Devolve ``(f(valor), mensagem)``; ``None`` se não definida."""
    try:
        resultado = sp.N(expr.subs(x, sp.nsimplify(str(valor), rational=True)))
    except Exception:  # noqa: BLE001
        return None, "não foi possível calcular"
    if resultado.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        return None, "indefinida (divisão por zero)"
    if not resultado.is_real:
        return None, "fora do domínio (resultado não real)"
    return float(resultado), "ok"


def tabela_de_valores(expr: sp.Expr, inicio: float, fim: float, passos: int = 11) -> list[tuple[float, float | None]]:
    """Tabela (x, f(x)); ``None`` marca pontos fora do domínio."""
    _exigir(passos >= 2, "A tabela precisa de pelo menos 2 pontos.")
    _exigir(inicio < fim, "O início do intervalo deve ser menor que o fim.")
    xs = [inicio + i * (fim - inicio) / (passos - 1) for i in range(passos)]
    return [(xi, avaliar(expr, round(xi, 10))[0]) for xi in xs]


def classificar(expr: sp.Expr) -> str:
    """Diz de que tipo é a função (heurística baseada na forma da expressão)."""
    if not expr.has(x):
        return "Constante"

    tem_abs = expr.has(sp.Abs)
    tem_trig = expr.has(sp.sin, sp.cos, sp.tan, sp.asin, sp.acos, sp.atan)
    tem_log = expr.has(sp.log)
    tem_exp = expr.has(sp.exp) or any(
        isinstance(no, sp.Pow) and no.exp.has(x) for no in sp.preorder_traversal(expr)
    )
    tem_radical = any(
        isinstance(no, sp.Pow) and no.base.has(x) and no.exp.is_Rational and not no.exp.is_Integer
        for no in sp.preorder_traversal(expr)
    )
    tipos_presentes = [
        nome
        for nome, presente in (
            ("Modular", tem_abs),
            ("Trigonométrica", tem_trig),
            ("Logarítmica", tem_log),
            ("Exponencial", tem_exp),
            ("Radical", tem_radical),
        )
        if presente
    ]
    if len(tipos_presentes) == 1:
        return tipos_presentes[0]
    if len(tipos_presentes) > 1:
        return "Composta (mistura de " + ", ".join(t.lower() for t in tipos_presentes) + ")"

    if expr.is_polynomial(x):
        grau = sp.degree(expr, x)
        if grau == 1:
            return "Linear" if sp.simplify(expr.subs(x, 0)) == 0 else "Afim"
        if grau == 2:
            return "Quadrática"
        return f"Polinomial de grau {grau}"
    if expr.is_rational_function(x):
        return "Racional"
    return "Outra"


def _conjunto_simples(conjunto) -> bool:
    """True se o conjunto é finito ou formado por intervalos (fácil de escrever)."""
    if conjunto == sp.S.Reals or isinstance(conjunto, (sp.FiniteSet, sp.Interval)) or conjunto == sp.S.EmptySet:
        return True
    return isinstance(conjunto, sp.Union) and all(_conjunto_simples(a) for a in conjunto.args)


def _raizes(expr: sp.Expr) -> str:
    """Zeros reais da função. Se forem infinitos (periódica), lista os de [−2π; 2π]."""
    try:
        conjunto = com_limite_de_tempo(sp.solveset, expr, x, sp.S.Reals, segundos=8)
        if _conjunto_simples(conjunto):
            return formatar_conjunto(conjunto)
        janela = sp.Interval(-2 * sp.pi, 2 * sp.pi)
        restrito = com_limite_de_tempo(sp.solveset, expr, x, janela, segundos=8)
        if _conjunto_simples(restrito):
            return formatar_conjunto(restrito) + "  (infinitas; listadas as de [−2π; 2π])"
    except Exception:  # noqa: BLE001
        pass
    return "não determinadas"


def _intercepto_y(expr: sp.Expr) -> str:
    valor, _ = avaliar(expr, 0)
    return "(0; " + formatar_numero(sp.nsimplify(valor, rational=False)) + ")" if valor is not None else "não existe (0 fora do domínio)"


def _paridade(expr: sp.Expr) -> str:
    try:
        espelho = expr.subs(x, -x)
        if sp.simplify(espelho - expr) == 0:
            return "par (f(−x) = f(x), simétrica em relação ao eixo y)"
        if sp.simplify(espelho + expr) == 0:
            return "ímpar (f(−x) = −f(x), simétrica em relação à origem)"
    except Exception:  # noqa: BLE001
        pass
    return "nem par nem ímpar"


def analisar_funcao(expr: sp.Expr) -> ResultadoFuncao:
    """Classifica uma função digitada e calcula domínio, imagem, raízes e paridade."""
    tipo = classificar(expr)

    try:
        dominio_set = com_limite_de_tempo(continuous_domain, expr, x, sp.S.Reals, segundos=8)
        dominio = formatar_conjunto(dominio_set)
    except Exception:  # noqa: BLE001
        dominio_set, dominio = None, "não foi possível determinar"

    imagem = "não foi possível determinar"
    if dominio_set is not None:
        try:
            imagem = formatar_conjunto(com_limite_de_tempo(function_range, expr, x, dominio_set, segundos=8))
        except Exception:  # noqa: BLE001
            pass

    resultado = ResultadoFuncao(tipo=tipo, expr=expr, dominio=dominio, imagem=imagem)
    resultado.raizes = _raizes(expr)
    resultado.intercepto_y = _intercepto_y(expr)
    resultado.paridade = _paridade(expr)
    base = tipo.split(" ")[0]
    if base in TIPOS:
        resultado.interpretacao = TIPOS[base].interpretacao
    return resultado


def amostrar(expr: sp.Expr, inicio: float, fim: float, pontos: int = 800):
    """Valores numéricos (numpy) para desenhar o gráfico, com NaN fora do domínio."""
    import numpy as np

    xs = np.linspace(inicio, fim, pontos)
    f = sp.lambdify(x, expr, modules=["numpy"])
    with np.errstate(all="ignore"):
        try:
            ys = np.asarray(f(xs), dtype=complex)
        except Exception:  # noqa: BLE001
            ys = np.full(xs.shape, np.nan, dtype=complex)
    ys = np.broadcast_to(ys, xs.shape).astype(complex)
    reais = np.where(np.abs(ys.imag) < 1e-9, ys.real, np.nan)
    reais[~np.isfinite(reais)] = np.nan
    return xs, reais


__all__ = [
    "Parametro",
    "ResultadoFuncao",
    "TIPOS",
    "TipoFuncao",
    "amostrar",
    "analisar_funcao",
    "avaliar",
    "catalogo_padrao",
    "classificar",
    "criar_funcao",
    "formatar_conjunto",
    "formatar_numero",
    "tabela_de_valores",
]

