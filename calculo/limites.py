"""Aula 2 — Limites.

Calcula limites de funções (em um ponto ou no infinito), sempre pelos dois
lados, e decide se o limite **existe**, é **infinito** ou **não existe**.
Também classifica a continuidade no ponto, verifica as propriedades dos
limites (soma, produto, quociente...) e monta tabelas de aproximação numérica
para que o resultado possa ser conferido "na mão".

Convenção adotada (a mesma da maioria dos livros de CDI):

* ``existe``      — os limites laterais são finitos e iguais;
* ``infinito``    — os dois lados tendem ao mesmo infinito (o limite não é um
  número real, mas descreve o comportamento: assíntota vertical);
* ``nao_existe``  — laterais diferentes, oscilação ou função definida só de
  um lado do ponto.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import sympy as sp

from .entrada import ErroDeEntrada, com_limite_de_tempo, x
from .funcoes import formatar_numero

# --------------------------------------------------------------------------- #
# Estruturas                                                                  #
# --------------------------------------------------------------------------- #


@dataclass
class Lateral:
    """Resultado de um limite por um dos lados (ou no infinito)."""

    tipo: str  # finito | mais_infinito | menos_infinito | oscila | fora_do_dominio | indefinido
    valor: sp.Expr | None = None

    @property
    def texto(self) -> str:
        return {
            "finito": formatar_numero(self.valor, True) if self.valor is not None else "?",
            "mais_infinito": "+∞",
            "menos_infinito": "−∞",
            "oscila": "não existe (a função oscila)",
            "fora_do_dominio": "não existe (função não definida desse lado)",
            "indefinido": "não foi possível determinar",
        }[self.tipo]

    @property
    def e_infinito(self) -> bool:
        return self.tipo in ("mais_infinito", "menos_infinito")

    @property
    def latex(self) -> str:
        if self.tipo == "finito":
            return sp.latex(self.valor)
        if self.tipo == "mais_infinito":
            return r"+\infty"
        if self.tipo == "menos_infinito":
            return r"-\infty"
        return r"\text{não existe}"


@dataclass
class ResultadoLimite:
    expr: sp.Expr
    ponto: sp.Expr
    esquerda: Lateral | None
    direita: Lateral | None
    no_infinito: Lateral | None
    status: str  # existe | infinito | nao_existe | indeterminado
    valor: sp.Expr | None
    valor_no_ponto: sp.Expr | None = None
    continuidade: str = ""
    explicacao: list = field(default_factory=list)
    tabela: dict = field(default_factory=dict)

    @property
    def ponto_e_infinito(self) -> bool:
        return self.ponto in (sp.oo, -sp.oo)

    @property
    def resultado_texto(self) -> str:
        if self.status == "existe":
            return formatar_numero(self.valor, True)
        if self.status == "infinito":
            return "+∞" if self.valor == sp.oo else "−∞"
        if self.status == "nao_existe":
            return "não existe"
        return "indeterminado"


# --------------------------------------------------------------------------- #
# Núcleo                                                                      #
# --------------------------------------------------------------------------- #


def _numero(expr: sp.Expr, ponto, exato: bool = False) -> sp.Expr | None:
    """Valor numérico real de ``expr`` em ``ponto`` ou ``None`` se não definido.

    Por padrão a substituição é feita em ponto flutuante (rápida e segura para
    x grande, como em (1 + 1/x)^x com x = 10^6). Com ``exato=True`` substitui o
    valor exato, útil para f(a) em pontos como π ou 1/3.
    """
    try:
        valor = sp.N(expr.subs(x, ponto if exato else sp.N(ponto, 30)))
    except Exception:  # noqa: BLE001
        return None
    if valor.has(sp.zoo, sp.nan, sp.oo, -sp.oo) or not valor.is_real:
        return None
    return valor


def _definida_perto(expr: sp.Expr, a: sp.Expr, sinal: int) -> bool:
    """A função tem valores reais logo à esquerda (-1) ou à direita (+1) de ``a``?"""
    for h in (sp.Rational(1, 10**3), sp.Rational(1, 10**5), sp.Rational(1, 10**7)):
        if _numero(expr, a + sinal * h) is not None:
            return True
    return False


def _normalizar(valor) -> Lateral:
    if isinstance(valor, sp.AccumBounds):
        return Lateral("oscila")
    if valor == sp.oo:
        return Lateral("mais_infinito", sp.oo)
    if valor == -sp.oo:
        return Lateral("menos_infinito", -sp.oo)
    if valor is sp.nan or valor == sp.zoo or valor.has(sp.Limit, sp.nan, sp.zoo, sp.AccumBounds):
        return Lateral("indefinido")
    if valor.is_real:
        return Lateral("finito", valor)
    return Lateral("indefinido")


def _limite_lateral(expr: sp.Expr, a: sp.Expr, sinal: int) -> Lateral:
    if not _definida_perto(expr, a, sinal):
        return Lateral("fora_do_dominio")
    try:
        valor = com_limite_de_tempo(sp.limit, expr, x, a, "+" if sinal > 0 else "-", segundos=12)
    except ErroDeEntrada:
        raise
    except Exception:  # noqa: BLE001
        return Lateral("indefinido")
    return _normalizar(valor)


def _limite_no_infinito(expr: sp.Expr, ponto: sp.Expr) -> Lateral:
    try:
        valor = com_limite_de_tempo(sp.limit, expr, x, ponto, segundos=12)
    except ErroDeEntrada:
        raise
    except Exception:  # noqa: BLE001
        return Lateral("indefinido")
    return _normalizar(valor)


def _iguais(a: Lateral, b: Lateral) -> bool:
    if a.tipo != b.tipo:
        return False
    if a.tipo == "finito":
        return sp.simplify(a.valor - b.valor) == 0
    return a.tipo in ("mais_infinito", "menos_infinito")


def _decidir(esq: Lateral, dir_: Lateral) -> tuple[str, sp.Expr | None, str]:
    """Aplica o teorema dos limites laterais. Devolve (status, valor, motivo)."""
    lados = (esq, dir_)
    if any(l.tipo == "indefinido" for l in lados):
        return "indeterminado", None, "O SymPy não conseguiu determinar um dos limites laterais."
    if any(l.tipo == "oscila" for l in lados):
        return "nao_existe", None, "A função oscila infinitas vezes perto do ponto e não se aproxima de nenhum valor."
    if any(l.tipo == "fora_do_dominio" for l in lados):
        return (
            "nao_existe",
            None,
            "A função não está definida em um dos lados do ponto, então o limite bilateral não existe "
            "(só faz sentido falar do limite lateral do outro lado).",
        )
    if _iguais(esq, dir_):
        if esq.tipo == "finito":
            return "existe", esq.valor, "Os limites laterais são finitos e iguais."
        return (
            "infinito",
            esq.valor,
            "As duas laterais tendem ao mesmo infinito: o limite não é um número real, "
            "mas a função cresce (ou decresce) sem limite — há uma assíntota vertical.",
        )
    if esq.tipo == "finito" and dir_.tipo == "finito":
        return "nao_existe", None, "Os limites laterais são finitos, porém diferentes (salto)."
    return "nao_existe", None, "Os limites laterais são diferentes (um deles é infinito)."


def _classificar_continuidade(esq: Lateral, dir_: Lateral, status: str, valor, fa) -> str:
    if status == "existe":
        if fa is None:
            return (
                "Descontinuidade removível: o limite existe, mas f(a) não está definida. "
                f"Definir f(a) = {formatar_numero(valor)} eliminaria a falha."
            )
        if sp.simplify(fa - valor) == 0:
            return "Contínua em a: f(a) existe, o limite existe e os dois são iguais."
        return (
            f"Descontinuidade removível: o limite vale {formatar_numero(valor)}, mas f(a) = {formatar_numero(fa)}."
        )
    if status == "infinito" or (esq.e_infinito or dir_.e_infinito):
        return "Descontinuidade infinita: o gráfico tem assíntota vertical em x = a."
    if esq.tipo == "oscila" or dir_.tipo == "oscila":
        return "Descontinuidade essencial: a função oscila perto de a."
    if esq.tipo == "finito" and dir_.tipo == "finito":
        return "Descontinuidade de salto: os limites laterais existem, mas são diferentes."
    if esq.tipo == "fora_do_dominio" and dir_.tipo == "finito":
        if fa is not None and sp.simplify(fa - dir_.valor) == 0:
            return "Contínua à direita de a (a é o extremo esquerdo do domínio)."
        return "Função definida só à direita de a; não é contínua em a no sentido bilateral."
    if dir_.tipo == "fora_do_dominio" and esq.tipo == "finito":
        if fa is not None and sp.simplify(fa - esq.valor) == 0:
            return "Contínua à esquerda de a (a é o extremo direito do domínio)."
        return "Função definida só à esquerda de a; não é contínua em a no sentido bilateral."
    return "Não foi possível classificar a continuidade."


def tabela_de_aproximacao(expr: sp.Expr, ponto: sp.Expr, casas: int = 6) -> dict:
    """Valores de f(x) para x cada vez mais perto do ponto (ou cada vez maior)."""
    def f(xv):
        v = _numero(expr, xv)
        return None if v is None else float(v)

    if ponto in (sp.oo, -sp.oo):
        sinal = 1 if ponto == sp.oo else -1
        return {"infinito": [(sinal * 10.0**k, f(sinal * sp.Integer(10) ** k)) for k in range(1, casas + 1)]}
    esq, dir_ = [], []
    for k in range(1, casas + 1):
        dx = sp.Rational(1, 10**k)
        esq.append((float(ponto - dx), f(ponto - dx)))
        dir_.append((float(ponto + dx), f(ponto + dx)))
    return {"esquerda": esq, "direita": dir_}


def calcular_limite(expr: sp.Expr, ponto, *, valor_no_ponto="auto") -> ResultadoLimite:
    """Calcula o limite de ``expr`` quando x → ``ponto`` (número, ``oo`` ou ``-oo``).

    ``valor_no_ponto`` é usado só para a análise de continuidade: ``"auto"``
    calcula f(a) a partir da própria expressão; ``None`` indica que f(a) não existe.
    """
    ponto = sp.sympify(ponto)
    if not expr.has(x):
        # função constante: o limite é a própria constante
        lateral = Lateral("finito", expr)
        resultado = ResultadoLimite(expr, ponto, lateral, lateral, None, "existe", expr)
        resultado.explicacao = ["A função é constante, então o limite é a própria constante."]
        resultado.tabela = tabela_de_aproximacao(expr, ponto)
        return resultado

    if ponto in (sp.oo, -sp.oo):
        lat = _limite_no_infinito(expr, ponto)
        resultado = _resultado_no_infinito(expr, ponto, lat)
    else:
        esq = _limite_lateral(expr, ponto, -1)
        dir_ = _limite_lateral(expr, ponto, +1)
        status, valor, motivo = _decidir(esq, dir_)
        fa = _numero(expr, ponto, exato=True) if valor_no_ponto == "auto" else valor_no_ponto
        resultado = ResultadoLimite(expr, ponto, esq, dir_, None, status, valor, fa)
        resultado.explicacao = [
            f"Limite pela esquerda (x → {formatar_numero(ponto)}⁻): {esq.texto}.",
            f"Limite pela direita (x → {formatar_numero(ponto)}⁺): {dir_.texto}.",
            motivo,
        ]
        if status != "indeterminado":
            resultado.continuidade = _classificar_continuidade(esq, dir_, status, valor, fa)
        _acrescentar_interpretacao(resultado)
    resultado.tabela = tabela_de_aproximacao(expr, ponto)
    return resultado


def calcular_limite_por_partes(esq_expr: sp.Expr, dir_expr: sp.Expr, ponto, valor_no_ponto=None) -> ResultadoLimite:
    """Limite de uma função definida por partes: ``esq_expr`` se x < a e ``dir_expr`` se x > a.

    ``valor_no_ponto`` é f(a) (ou ``None`` se f não estiver definida em a).
    """
    a = sp.sympify(ponto)
    if a in (sp.oo, -sp.oo):
        raise ErroDeEntrada("Em uma função por partes, o ponto deve ser um número real.")
    partes = [(esq_expr, x < a), (dir_expr, x > a)]
    if valor_no_ponto is not None:
        partes.append((sp.sympify(valor_no_ponto), sp.Eq(x, a)))
    expr = sp.Piecewise(*partes)
    esq = _limite_lateral(esq_expr, a, -1)
    dir_ = _limite_lateral(dir_expr, a, +1)
    status, valor, motivo = _decidir(esq, dir_)
    fa = None if valor_no_ponto is None else sp.sympify(valor_no_ponto)
    resultado = ResultadoLimite(expr, a, esq, dir_, None, status, valor, fa)
    resultado.explicacao = [
        f"Limite pela esquerda (usa a 1ª expressão): {esq.texto}.",
        f"Limite pela direita (usa a 2ª expressão): {dir_.texto}.",
        motivo,
    ]
    if status != "indeterminado":
        resultado.continuidade = _classificar_continuidade(esq, dir_, status, valor, fa)
    _acrescentar_interpretacao(resultado)
    resultado.tabela = tabela_de_aproximacao(expr, a)
    return resultado


def _resultado_no_infinito(expr: sp.Expr, ponto: sp.Expr, lat: Lateral) -> ResultadoLimite:
    sinal_txt = "+∞" if ponto == sp.oo else "−∞"
    if lat.tipo == "finito":
        status, valor = "existe", lat.valor
    elif lat.e_infinito:
        status, valor = "infinito", lat.valor
    elif lat.tipo == "oscila":
        status, valor = "nao_existe", None
    else:
        status, valor = "indeterminado", None

    resultado = ResultadoLimite(expr, ponto, None, None, lat, status, valor)
    expl = [f"Limite quando x → {sinal_txt}: {lat.texto}."]
    if status == "existe":
        expl.append(
            f"Para valores de x muito {'grandes' if ponto == sp.oo else 'negativos'}, f(x) se aproxima de "
            f"{formatar_numero(valor)}: a reta y = {formatar_numero(valor)} é uma assíntota horizontal."
        )
    elif status == "infinito":
        expl.append("A função cresce (ou decresce) sem limite quando |x| aumenta: não há assíntota horizontal.")
    elif status == "nao_existe":
        expl.append("A função continua oscilando e não se estabiliza em nenhum valor, então o limite não existe.")
    resultado.explicacao = expl
    _acrescentar_interpretacao(resultado)
    return resultado


def _acrescentar_interpretacao(r: ResultadoLimite) -> None:
    """Texto de interpretação prática, adequado ao tipo de resultado."""
    a = formatar_numero(r.ponto) if not r.ponto_e_infinito else ("+∞" if r.ponto == sp.oo else "−∞")
    if r.ponto_e_infinito:
        if r.status == "existe":
            texto = (
                f"Interpretação prática: no longo prazo (x cada vez maior), a grandeza modelada se estabiliza em "
                f"{formatar_numero(r.valor)} — um valor de equilíbrio ou de saturação."
            )
        elif r.status == "infinito":
            texto = "Interpretação prática: a grandeza cresce indefinidamente; o modelo não prevê estabilização."
        else:
            texto = "Interpretação prática: a grandeza continua variando sem se estabilizar."
    elif r.status == "existe":
        texto = (
            f"Interpretação prática: mesmo que f({a}) não exista ou seja diferente, os valores de f ficam "
            f"tão próximos de {formatar_numero(r.valor)} quanto se queira ao chegar perto de x = {a}. "
            "É o valor que a função “promete” nesse ponto."
        )
    elif r.status == "infinito":
        texto = (
            f"Interpretação prática: ao se aproximar de x = {a}, a grandeza explode "
            f"({'+∞' if r.valor == sp.oo else '−∞'}). Em um modelo real, isso sinaliza um ponto proibido ou crítico "
            "(divisão por algo que tende a zero)."
        )
    elif r.status == "nao_existe":
        texto = (
            f"Interpretação prática: a grandeza se comporta de modo diferente conforme se chega a x = {a} por um lado "
            "ou pelo outro (ou oscila). Não há um único valor para o qual ela tenda — por exemplo, uma tarifa que "
            "muda de valor ao passar de uma faixa."
        )
    else:
        return
    r.explicacao.append(texto)


# --------------------------------------------------------------------------- #
# Propriedades dos limites                                                    #
# --------------------------------------------------------------------------- #


def verificar_propriedades(f: sp.Expr, g: sp.Expr, ponto, constante: int = 3, potencia: int = 2) -> list[dict]:
    """Confere as propriedades operatórias dos limites para f e g em ``ponto``.

    Cada linha traz o lado esquerdo (limite da operação), o lado direito
    (operação entre os limites) e se os dois coincidem.
    """
    a = sp.sympify(ponto)
    lim_f = calcular_limite(f, a)
    lim_g = calcular_limite(g, a)
    if lim_f.status != "existe" or lim_g.status != "existe":
        raise ErroDeEntrada(
            "As propriedades só valem quando os limites de f e de g existem (são números reais). "
            f"Resultado: lim f = {lim_f.resultado_texto}; lim g = {lim_g.resultado_texto}."
        )
    L, M = lim_f.valor, lim_g.valor

    casos = [
        ("Soma: lim(f+g) = lim f + lim g", f + g, L + M),
        ("Diferença: lim(f−g) = lim f − lim g", f - g, L - M),
        (f"Múltiplo constante: lim({constante}·f) = {constante}·lim f", constante * f, constante * L),
        ("Produto: lim(f·g) = lim f · lim g", f * g, L * M),
        (f"Potência: lim(fⁿ) = (lim f)ⁿ, com n = {potencia}", f**potencia, L**potencia),
    ]
    if sp.simplify(M) != 0:
        casos.append(("Quociente: lim(f/g) = lim f / lim g (lim g ≠ 0)", f / g, L / M))

    linhas = []
    for nome, composta, esperado in casos:
        r = calcular_limite(composta, a)
        obtido = r.valor if r.status == "existe" else None
        confere = obtido is not None and sp.simplify(obtido - esperado) == 0
        linhas.append(
            {
                "propriedade": nome,
                "limite_da_operacao": formatar_numero(obtido) if obtido is not None else r.resultado_texto,
                "operacao_entre_limites": formatar_numero(sp.nsimplify(esperado)),
                "confere": bool(confere),
            }
        )
    return linhas


# --------------------------------------------------------------------------- #
# Exemplos prontos (cada um ilustra um caso diferente)                        #
# --------------------------------------------------------------------------- #

EXEMPLOS = [
    {
        "nome": "Descontinuidade removível",
        "funcao": "(x^2 - 1)/(x - 1)",
        "ponto": "1",
        "historia": "Uma fórmula de desconto que fica 0/0 no valor-limite: o limite existe (2), mas f(1) não.",
    },
    {
        "nome": "Limite fundamental",
        "funcao": "sin(x)/x",
        "ponto": "0",
        "historia": "Aparece em física e processamento de sinais; vale 1 mesmo com 0/0.",
    },
    {
        "nome": "Assíntota vertical (laterais opostas)",
        "funcao": "1/x",
        "ponto": "0",
        "historia": "Um tempo de espera 1/x: à direita explode para +∞ e à esquerda para −∞. O limite não existe.",
    },
    {
        "nome": "Infinito dos dois lados",
        "funcao": "1/x^2",
        "ponto": "0",
        "historia": "Intensidade de sinal que cresce ao chegar perto da fonte: as duas laterais vão a +∞.",
    },
    {
        "nome": "Salto (laterais diferentes)",
        "funcao": "abs(x)/x",
        "ponto": "0",
        "historia": "Função “sinal”: vale −1 à esquerda e +1 à direita. O limite não existe.",
    },
    {
        "nome": "Oscilação",
        "funcao": "sin(1/x)",
        "ponto": "0",
        "historia": "Oscila infinitas vezes entre −1 e 1 perto de 0: não se aproxima de valor algum.",
    },
    {
        "nome": "Estabilização no infinito",
        "funcao": "(3*x^2 + 1)/(x^2 + 4)",
        "ponto": "oo",
        "historia": "Taxa de uso de um sistema que satura: com o tempo tende a 3 (assíntota horizontal).",
    },
    {
        "nome": "Juros compostos contínuos (número e)",
        "funcao": "(1 + 1/x)^x",
        "ponto": "oo",
        "historia": "Capitalizando juros cada vez mais vezes, o montante tende a e ≈ 2,718.",
    },
    {
        "nome": "Função definida de um lado só",
        "funcao": "sqrt(x)",
        "ponto": "0",
        "historia": "Raiz quadrada não existe para x < 0: só há limite lateral à direita (0).",
    },
]
