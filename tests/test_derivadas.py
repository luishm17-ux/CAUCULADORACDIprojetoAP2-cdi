import pytest
import sympy as sp

from calculo import derivadas as D
from calculo.entrada import ErroDeEntrada, ler_funcao, x


def d(texto):
    return D.derivar_com_passos(ler_funcao(texto))


# ---------- cada regra isoladamente, com resultado conhecido -------------------


@pytest.mark.parametrize(
    "texto, esperado, regra",
    [
        ("7", "0", D.R_CONSTANTE),
        ("x^5", "5*x^4", D.R_POTENCIA),
        ("x^3 - 4*x + 2", "3*x^2 - 4", D.R_SOMA),
        ("5*x^2", "10*x", D.R_MULT_CONST),
        ("x^2*sin(x)", "2*x*sin(x) + x^2*cos(x)", D.R_PRODUTO),
        ("(x^2 + 1)/(x - 3)", "(2*x*(x-3) - (x^2+1))/(x-3)^2", D.R_QUOCIENTE),
        ("(3*x^2 + 1)^4", "24*x*(3*x^2+1)^3", D.R_CADEIA),
        ("exp(2*x)", "2*exp(2*x)", D.R_EXPONENCIAL),
        ("2^x", "2^x*ln(2)", D.R_EXPONENCIAL),
        ("ln(x^2 + 1)", "2*x/(x^2+1)", D.R_LOGARITMO),
        ("cos(3*x)", "-3*sin(3*x)", D.R_TRIGONOMETRICA),
        ("tan(x)", "1/cos(x)^2", D.R_TRIGONOMETRICA),
        ("atan(2*x)", "2/(1+4*x^2)", D.R_TRIG_INVERSA),
        ("x^x", "x^x*(ln(x)+1)", D.R_LOGARITMICA),
    ],
)
def test_resultado_e_regra_aplicada(texto, esperado, regra):
    r = d(texto)
    assert regra in r.regras_usadas
    assert D.equivalentes(r.derivada, ler_funcao(esperado))
    assert r.verificada


def test_demonstracoes_cobrem_pelo_menos_cinco_regras_distintas():
    regras = set()
    for demo in D.DEMONSTRACOES:
        r = d(demo["funcao"])
        assert demo["regra"] in r.regras_usadas, demo
        assert r.verificada, demo
        regras.add(demo["regra"])
    assert len(regras) >= 5
    for obrigatoria in (D.R_CONSTANTE, D.R_POTENCIA, D.R_SOMA, D.R_PRODUTO, D.R_QUOCIENTE, D.R_CADEIA):
        assert obrigatoria in regras


# ---------- conferência contra o SymPy em expressões variadas -----------------


@pytest.mark.parametrize(
    "texto",
    [
        "x*exp(-x)",
        "sqrt(x^2+1)",
        "tan(x)/x",
        "sin(x)^2",
        "(x+1)/(x-1)",
        "e^(x^2)",
        "x^(1/3)",
        "1/x",
        "1/(x^2+1)",
        "log(x)",
        "sin(x)*cos(x)*x",
        "(x^2+1)*(x^3-2)*(x+5)",
        "ln(sin(x))",
        "abs(x)",
        "3*x^4 - 2*x^2 + x - 9",
    ],
)
def test_derivada_confere_com_sympy(texto):
    expr = ler_funcao(texto)
    r = D.derivar_com_passos(expr)
    assert r.verificada
    assert D.equivalentes(r.derivada, sp.diff(expr, x))


def test_passos_sao_registrados_com_hierarquia():
    r = d("x^2*sin(x)")
    assert r.passos[0].regra == D.R_PRODUTO and r.passos[0].nivel == 0
    assert all(p.resultado is not None for p in r.passos)
    assert max(p.nivel for p in r.passos) >= 1


def test_cadeia_registra_regra_da_funcao_externa():
    r = d("sin(x^2)")
    assert D.R_CADEIA in r.regras_usadas and D.R_TRIGONOMETRICA in r.regras_usadas


def test_derivadas_de_ordem_superior():
    assert D.derivar(ler_funcao("x^4"), 2) == 12 * x**2
    assert sp.simplify(D.derivar(ler_funcao("sin(x)"), 4) - sp.sin(x)) == 0
    with pytest.raises(ErroDeEntrada):
        D.derivar(ler_funcao("x"), 0)


# ---------- reta tangente e casos especiais ------------------------------------


def test_reta_tangente():
    t = D.derivada_no_ponto(ler_funcao("x^2"), 2)
    assert (t.valor_funcao, t.inclinacao) == (4, 4)
    assert sp.expand(t.reta_tangente - (4 * x - 4)) == 0


def test_bico_do_modulo_nao_e_derivavel():
    with pytest.raises(ErroDeEntrada, match="bico"):
        D.derivada_no_ponto(ler_funcao("abs(x)"), 0)
    assert D.derivada_no_ponto(ler_funcao("abs(x)"), 2).inclinacao == 1


def test_pontos_fora_do_dominio_ou_com_tangente_vertical():
    with pytest.raises(ErroDeEntrada):
        D.derivada_no_ponto(ler_funcao("1/x"), 0)
    with pytest.raises(ErroDeEntrada):
        D.derivada_no_ponto(ler_funcao("ln(x)"), -1)
    with pytest.raises(ErroDeEntrada):
        D.derivada_no_ponto(ler_funcao("sqrt(x)"), 0)


# ---------- análise de variação ------------------------------------------------


def test_analise_de_variacao_cubica():
    a = D.analisar_variacao(ler_funcao("x^3 - 3*x"))
    assert [(c[0], c[1], c[2]) for c in a.pontos_criticos] == [(-1, 2, "máximo local"), (1, -2, "mínimo local")]
    assert a.crescente == "(−∞; −1) ∪ (1; +∞)"
    assert a.decrescente == "(−1; 1)"
    assert a.concavidade_cima == "(0; +∞)"


def test_analise_de_variacao_parabola():
    a = D.analisar_variacao(ler_funcao("x^2 - 4*x + 3"))
    assert a.pontos_criticos[0][0] == 2 and a.pontos_criticos[0][2] == "mínimo local"
