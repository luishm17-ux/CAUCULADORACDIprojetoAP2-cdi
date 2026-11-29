import numpy as np
import pytest
import sympy as sp

from calculo.entrada import ErroDeEntrada, ler_funcao, x
from calculo.funcoes import (
    TIPOS,
    amostrar,
    analisar_funcao,
    avaliar,
    catalogo_padrao,
    classificar,
    criar_funcao,
    formatar_conjunto,
    tabela_de_valores,
)


def test_catalogo_tem_oito_tipos_distintos():
    tipos = [r.tipo for r in catalogo_padrao()]
    assert len(set(tipos)) == 8
    assert set(tipos) == set(TIPOS)


@pytest.mark.parametrize(
    "tipo, params, dominio, imagem",
    [
        ("Constante", {"c": 3}, "ℝ", "{3}"),
        ("Afim", {"a": 2, "b": 1}, "ℝ", "ℝ"),
        ("Linear", {"a": 3}, "ℝ", "ℝ"),
        ("Quadrática", {"a": 1, "b": -4, "c": 3}, "ℝ", "[−1; +∞)"),
        ("Quadrática", {"a": -1, "b": 0, "c": 4}, "ℝ", "(−∞; 4]"),
        ("Modular", {"a": 1, "h": 1, "k": 0}, "ℝ", "[0; +∞)"),
        ("Modular", {"a": -2, "h": 0, "k": 5}, "ℝ", "(−∞; 5]"),
        ("Exponencial", {"a": 1, "b": 2}, "ℝ", "(0; +∞)"),
        ("Exponencial", {"a": -3, "b": 0.5}, "ℝ", "(−∞; 0)"),
        ("Logarítmica", {"a": 1, "b": 2, "h": 0}, "(0; +∞)", "ℝ"),
        ("Logarítmica", {"a": 1, "b": 10, "h": 2}, "(2; +∞)", "ℝ"),
        ("Trigonométrica", {"a": 2, "b": 1, "c": 0, "d": 0}, "ℝ", "[−2; 2]"),
        ("Trigonométrica", {"a": 1, "b": 2, "c": 0, "d": 3}, "ℝ", "[2; 4]"),
    ],
)
def test_dominio_e_imagem_do_catalogo(tipo, params, dominio, imagem):
    r = criar_funcao(tipo, **params)
    assert r.dominio == dominio
    assert r.imagem == imagem


def test_vertice_da_parabola_confere_com_valor_numerico():
    r = criar_funcao("Quadrática", a=1, b=-4, c=3)
    _, ys = amostrar(r.expr, -10, 10, 4001)
    assert np.nanmin(ys) == pytest.approx(-1.0, abs=1e-6)
    assert "(2; −1)" in " ".join(r.observacoes)


def test_imagem_da_senoide_confere_com_valor_numerico():
    r = criar_funcao("Trigonométrica", a=2, b=3, c=1, d=-1)
    _, ys = amostrar(r.expr, -10, 10, 20001)
    assert np.nanmin(ys) == pytest.approx(-3.0, abs=1e-3)
    assert np.nanmax(ys) == pytest.approx(1.0, abs=1e-3)
    assert r.imagem == "[−3; 1]"


def test_raizes_da_quadratica():
    assert criar_funcao("Quadrática", a=1, b=-4, c=3).raizes == "{1; 3}"


def test_parametros_invalidos_levantam_erro():
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Afim", a=0, b=1)
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Quadrática", a=0, b=1, c=1)
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Exponencial", a=1, b=1)
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Exponencial", a=1, b=-2)
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Logarítmica", a=1, b=0.0, h=0)
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Trigonométrica", a=1, b=0, c=0, d=0)
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Inexistente")
    with pytest.raises(ErroDeEntrada):
        criar_funcao("Afim", a=1)  # falta b


@pytest.mark.parametrize(
    "texto, tipo",
    [
        ("5", "Constante"),
        ("2x+1", "Afim"),
        ("3x", "Linear"),
        ("x^2-4x+3", "Quadrática"),
        ("abs(x-1)", "Modular"),
        ("2^x", "Exponencial"),
        ("e^x", "Exponencial"),
        ("ln(x)", "Logarítmica"),
        ("sin(x)", "Trigonométrica"),
        ("x^3-x", "Polinomial de grau 3"),
        ("1/x", "Racional"),
        ("sqrt(x)", "Radical"),
    ],
)
def test_classificacao(texto, tipo):
    assert classificar(ler_funcao(texto)) == tipo


def test_dominio_e_imagem_de_funcoes_digitadas():
    r = analisar_funcao(ler_funcao("1/x"))
    assert r.dominio == "ℝ − {0}"
    assert r.imagem == "ℝ − {0}"
    r = analisar_funcao(ler_funcao("sqrt(x)"))
    assert r.dominio == "[0; +∞)"
    assert r.imagem == "[0; +∞)"
    r = analisar_funcao(ler_funcao("x^2"))
    assert r.imagem == "[0; +∞)"
    assert "par" in r.paridade


def test_paridade():
    assert "ímpar" in analisar_funcao(ler_funcao("x^3")).paridade
    assert "par (" in analisar_funcao(ler_funcao("cos(x)")).paridade
    assert analisar_funcao(ler_funcao("x+1")).paridade == "nem par nem ímpar"


def test_entrada_saida_e_fora_do_dominio():
    assert avaliar(ler_funcao("x^2"), 3) == (9.0, "ok")
    valor, msg = avaliar(ler_funcao("1/x"), 0)
    assert valor is None and "indefinida" in msg
    valor, msg = avaliar(ler_funcao("ln(x)"), -1)
    assert valor is None


def test_tabela_marca_pontos_fora_do_dominio_com_none():
    tab = tabela_de_valores(ler_funcao("ln(x)"), -2, 2, 5)
    assert [t[1] is None for t in tab] == [True, True, True, False, False]
    assert tab[-1][1] == pytest.approx(float(sp.log(2)))
    with pytest.raises(ErroDeEntrada):
        tabela_de_valores(ler_funcao("x"), 2, 1)
    with pytest.raises(ErroDeEntrada):
        tabela_de_valores(ler_funcao("x"), 0, 1, passos=1)


def test_amostrar_usa_nan_fora_do_dominio():
    xs, ys = amostrar(ler_funcao("sqrt(x)"), -4, 4, 9)
    assert np.isnan(ys[:4]).all()
    assert ys[-1] == pytest.approx(2.0)
    xs, ys = amostrar(ler_funcao("1/x"), -1, 1, 3)
    assert np.isnan(ys[1])  # x = 0


def test_formatacao_de_conjuntos():
    assert formatar_conjunto(sp.S.Reals) == "ℝ"
    assert formatar_conjunto(sp.Interval.Lopen(0, sp.oo)) == "(0; +∞)"
    assert formatar_conjunto(sp.FiniteSet(3, 1)) == "{1; 3}"
    assert formatar_conjunto(sp.S.EmptySet) == "∅"
