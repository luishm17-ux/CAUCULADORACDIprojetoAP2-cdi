import sympy as sp
import pytest

from calculo.entrada import ErroDeEntrada, com_limite_de_tempo, ler_funcao, ler_numero, x


def test_le_polinomio_com_circunflexo():
    assert sp.simplify(ler_funcao("x^2 + 3*x - 1") - (x**2 + 3 * x - 1)) == 0


def test_multiplicacao_implicita_e_virgula_decimal():
    assert sp.simplify(ler_funcao("2x + 0,5") - (2 * x + sp.Rational(1, 2))) == 0
    assert sp.simplify(ler_funcao("3sin(x)") - 3 * sp.sin(x)) == 0


def test_log_e_decimal_e_ln_e_natural():
    assert ler_funcao("ln(x)") == sp.log(x)
    assert sp.simplify(ler_funcao("log(x)") - sp.log(x) / sp.log(10)) == 0


def test_constantes_pi_e_e():
    assert ler_funcao("e^x") == sp.exp(x)
    assert ler_funcao("sin(pi*x)") == sp.sin(sp.pi * x)


@pytest.mark.parametrize(
    "texto",
    [
        "",
        "   ",
        "x +",
        "(x + 1",
        "y + 1",
        "x.__class__",
        "__import__('os')",
        "open('arquivo')",
        "x; import os",
        "lambda: 1",
        "9^9^9^9",
        "2^100000",
        "|x|",
        "1/0",
        "x" * 300,
    ],
)
def test_entradas_invalidas_geram_erro_amigavel(texto):
    with pytest.raises(ErroDeEntrada):
        ler_funcao(texto)


def test_numero_aceita_fracao_pi_e_infinito():
    assert ler_numero("1/2") == sp.Rational(1, 2)
    assert ler_numero("pi") == sp.pi
    assert ler_numero("oo", permitir_infinito=True) == sp.oo
    assert ler_numero("-oo", permitir_infinito=True) == -sp.oo


def test_numero_rejeita_x_e_infinito_quando_nao_permitido():
    with pytest.raises(ErroDeEntrada):
        ler_numero("x + 1")
    with pytest.raises(ErroDeEntrada):
        ler_numero("oo")


def test_limite_de_tempo_interrompe_calculo_lento():
    import time

    with pytest.raises(ErroDeEntrada):
        com_limite_de_tempo(time.sleep, 3, segundos=0.2)
    assert com_limite_de_tempo(lambda: 42, segundos=1) == 42
