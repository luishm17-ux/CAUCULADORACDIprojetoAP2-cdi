"""Leitura segura de expressões matemáticas digitadas pelo usuário.

O aplicativo recebe texto livre (por exemplo ``x^2 + 3*x - 1``) e precisa
transformá-lo em uma expressão simbólica do SymPy. Como ``parse_expr`` usa
``eval`` por baixo dos panos, a entrada passa antes por uma validação rígida
(lista branca de caracteres, nomes e tamanho), de modo que só expressões
matemáticas simples chegam ao interpretador.
"""

from __future__ import annotations

import re
import threading

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# Variável independente usada em todo o projeto.
x = sp.Symbol("x", real=True)

TAMANHO_MAXIMO = 200

# Funções aceitas na digitação -> função do SymPy correspondente.
FUNCOES_PERMITIDAS = {
    "sin": sp.sin,
    "sen": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "tg": sp.tan,
    "exp": sp.exp,
    "ln": sp.log,  # logaritmo natural
    "log": lambda u: sp.log(u) / sp.log(10),  # logaritmo decimal (base 10)
    "sqrt": sp.sqrt,
    "raiz": sp.sqrt,
    "abs": sp.Abs,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
}

CONSTANTES_PERMITIDAS = {"pi": sp.pi, "e": sp.E}

# Nomes extras aceitos apenas ao ler pontos/limites (ex.: ``oo`` = infinito).
NOMES_INFINITO = {"oo": sp.oo, "inf": sp.oo, "infinito": sp.oo}

_TRANSFORMACOES = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

_CARACTERES_OK = re.compile(r"^[0-9A-Za-z_\s+\-*/^().,]*$")
_IDENTIFICADOR = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
# Barreiras simples contra entradas que travariam o computador (9^9^9^9...).
_EXPOENTE_GIGANTE = re.compile(r"(\^|\*\*)\s*\(?\s*-?\d{3,}")
_POTENCIA_ENCADEADA = re.compile(r"\d\s*(\^|\*\*)\s*\d+\s*(\^|\*\*)")


# Espaço de nomes mínimo do ``eval``: sem builtins, só o que as transformações
# do SymPy precisam para montar números e símbolos.
_NAMESPACE_MINIMO = {
    "__builtins__": {},
    "Integer": sp.Integer,
    "Float": sp.Float,
    "Rational": sp.Rational,
    "Symbol": sp.Symbol,
    "Function": sp.Function,
}


class ErroDeEntrada(ValueError):
    """Entrada digitada pelo usuário que não pôde ser interpretada."""


def _ler(texto: str, nomes_extras: dict | None = None, permitir_x: bool = True):
    if texto is None or not str(texto).strip():
        raise ErroDeEntrada("Digite uma expressão (por exemplo: x^2 + 1).")

    bruto = str(texto).strip()
    if len(bruto) > TAMANHO_MAXIMO:
        raise ErroDeEntrada(f"Expressão muito longa (máximo de {TAMANHO_MAXIMO} caracteres).")
    if not _CARACTERES_OK.match(bruto):
        raise ErroDeEntrada(
            "A expressão contém caracteres não permitidos. Use apenas números, x, "
            "operadores (+ - * / ^), parênteses e funções como sin(x). "
            "Para módulo, escreva abs(x)."
        )
    if _EXPOENTE_GIGANTE.search(bruto) or _POTENCIA_ENCADEADA.search(bruto):
        raise ErroDeEntrada("Expoente muito grande ou potências encadeadas de números: simplifique a expressão.")

    nomes = {"x": x} if permitir_x else {}
    nomes.update(CONSTANTES_PERMITIDAS)
    nomes.update(FUNCOES_PERMITIDAS)
    if nomes_extras:
        nomes.update(nomes_extras)

    # vírgula decimal brasileira: 0,5 -> 0.5 (nenhuma função aceita 2 argumentos)
    normalizado = bruto.replace(",", ".")

    for ident in _IDENTIFICADOR.findall(normalizado):
        if ident not in nomes:
            if len(ident) > 1 and ident.startswith("x"):
                dica = " Use * entre os termos (ex.: x*sin(x))."
            elif permitir_x:
                dica = " Use apenas a variável x."
            else:
                dica = ""
            raise ErroDeEntrada(f"Nome desconhecido: '{ident}'.{dica}")

    try:
        expr = parse_expr(
            normalizado,
            local_dict=nomes,
            global_dict=_NAMESPACE_MINIMO,
            transformations=_TRANSFORMACOES,
        )
    except ErroDeEntrada:
        raise
    except Exception as erro:  # SyntaxError, TypeError, TokenError, ...
        raise ErroDeEntrada(
            "Não consegui interpretar a expressão. Confira parênteses e operadores "
            f"(detalhe técnico: {type(erro).__name__})."
        ) from erro

    if not isinstance(expr, sp.Basic):
        raise ErroDeEntrada("A expressão digitada não é uma expressão matemática válida.")
    return sp.sympify(expr)


def ler_funcao(texto: str) -> sp.Expr:
    """Converte o texto digitado em uma expressão de ``x``.

    Aceita ``^`` como potência, multiplicação implícita (``2x``, ``3sin(x)``),
    vírgula decimal e as funções de :data:`FUNCOES_PERMITIDAS`.
    Lança :class:`ErroDeEntrada` com mensagem em português se algo estiver errado.
    """
    expr = _ler(texto)
    if expr.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        raise ErroDeEntrada("A expressão resulta em valor indefinido ou infinito (divisão por zero?).")
    if expr.free_symbols - {x}:
        raise ErroDeEntrada("Use apenas a variável x.")
    if expr.has(sp.I):
        raise ErroDeEntrada("Expressões com números complexos não são suportadas.")
    return expr


def ler_numero(texto: str, permitir_infinito: bool = False) -> sp.Expr:
    """Lê um número real digitado (``2``, ``-1.5``, ``1/2``, ``pi``).

    Com ``permitir_infinito=True`` também aceita ``oo``, ``-oo`` e ``inf``.
    """
    extras = NOMES_INFINITO if permitir_infinito else None
    expr = _ler(texto, nomes_extras=extras, permitir_x=False)
    if expr.free_symbols:
        raise ErroDeEntrada("Aqui é necessário um número, sem a variável x.")
    if expr.has(sp.zoo, sp.nan):
        raise ErroDeEntrada("Valor indefinido (divisão por zero?).")
    if expr.has(sp.oo, -sp.oo) and not permitir_infinito:
        raise ErroDeEntrada("O infinito não é permitido neste campo.")
    if not (expr.is_real or expr in (sp.oo, -sp.oo)):
        raise ErroDeEntrada("Digite um número real.")
    return expr


def com_limite_de_tempo(funcao, *args, segundos: float = 15.0, **kwargs):
    """Executa ``funcao`` e desiste se demorar mais que ``segundos``.

    Algumas expressões deixam o SymPy calculando por muito tempo. Em vez de o
    aplicativo travar, devolvemos um erro amigável. A execução roda em uma
    thread *daemon*: ela não pode ser interrompida à força, mas também não
    impede o programa de encerrar nem congela a interface.
    """
    saida: dict = {}

    def alvo() -> None:
        try:
            saida["valor"] = funcao(*args, **kwargs)
        except BaseException as erro:  # noqa: BLE001 - repassado ao chamador
            saida["erro"] = erro

    thread = threading.Thread(target=alvo, daemon=True)
    thread.start()
    thread.join(segundos)
    if thread.is_alive():
        raise ErroDeEntrada("O cálculo demorou demais e foi cancelado. Tente uma expressão mais simples.")
    if "erro" in saida:
        raise saida["erro"]
    return saida["valor"]
