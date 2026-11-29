import math

import pytest
import sympy as sp

from calculo import integrais as I
from calculo.derivadas import derivar_com_passos, equivalentes
from calculo.entrada import ErroDeEntrada, ler_funcao, x


def integ(texto):
    return I.integrar_com_passos(ler_funcao(texto))


# ---------- cada regra isoladamente --------------------------------------------


@pytest.mark.parametrize(
    "texto, esperado, regra",
    [
        ("5", "5*x", I.I_CONSTANTE),
        ("x^4", "x^5/5", I.I_POTENCIA),
        ("sqrt(x)", "2*x^(3/2)/3", I.I_POTENCIA),
        ("1/x^2", "-1/x", I.I_POTENCIA),
        ("3*x^2 - 2*x + 7", "x^3 - x^2 + 7*x", I.I_SOMA),
        ("6*x^2", "2*x^3", I.I_MULT_CONST),
        ("exp(x)", "exp(x)", I.I_EXPONENCIAL),
        ("2^x", "2^x/ln(2)", I.I_EXPONENCIAL),
        ("sin(x)", "-cos(x)", I.I_TRIGONOMETRICA),
        ("cos(x)", "sin(x)", I.I_TRIGONOMETRICA),
        ("tan(x)", "-ln(abs(cos(x)))", I.I_TRIGONOMETRICA),
        ("1/x", "ln(abs(x))", I.I_LOGARITMO),
        ("1/(1+x^2)", "atan(x)", I.I_TRIG_INVERSA),
        ("2*x*exp(x^2)", "exp(x^2)", I.I_SUBSTITUICAO),
        ("cos(3*x + 1)", "sin(3*x+1)/3", I.I_SUBSTITUICAO),
        ("x*(x^2+1)^3", "(x^2+1)^4/8", I.I_SUBSTITUICAO),
        ("3*x^2/(x^3+1)", "ln(abs(x^3+1))", I.I_SUBSTITUICAO),
        ("sin(x)*cos(x)", "sin(x)^2/2", I.I_SUBSTITUICAO),
        ("x*(x+1)^2", "x^4/4 + 2*x^3/3 + x^2/2", I.I_EXPANSAO),
    ],
)
def test_primitiva_e_regra(texto, esperado, regra):
    r = integ(texto)
    assert regra in r.regras_usadas, r.regras_usadas
    assert r.verificada
    # primitivas diferem por constante: compara as derivadas
    assert equivalentes(derivar_com_passos(r.primitiva).derivada, ler_funcao(texto))
    assert equivalentes(derivar_com_passos(ler_funcao(esperado)).derivada, ler_funcao(texto))


def test_demonstracoes_cobrem_pelo_menos_cinco_regras():
    regras = set()
    for demo in I.DEMONSTRACOES:
        r = integ(demo["funcao"])
        assert demo["regra"] in r.regras_usadas, demo
        assert r.verificada, demo
        regras.add(demo["regra"])
    assert len(regras) >= 5


def test_metodo_nao_mapeado_e_sinalizado():
    r = integ("x*exp(x)")  # integração por partes
    assert I.I_SYMPY in r.regras_usadas
    assert r.verificada


def test_passos_tem_hierarquia_e_resultados():
    r = integ("2*x*exp(x^2)")
    assert r.passos[0].nivel == 0
    assert any(p.nivel >= 1 for p in r.passos)
    assert all(p.resultado is not None for p in r.passos)


def test_integral_sem_forma_fechada_gera_erro():
    # SymPy devolve Integral sem avaliar -> ErroDeEntrada amigável
    with pytest.raises(ErroDeEntrada):
        integ("x^x")  # não tem primitiva elementar


# ---------- integral definida --------------------------------------------------


def definida(texto, a, b):
    return I.integral_definida(ler_funcao(texto), sp.sympify(a), sp.sympify(b))


def test_definida_polinomio():
    r = definida("x^2", 0, 3)
    assert r.tipo == "propria" and r.valor == 9
    assert r.valor_numerico == pytest.approx(9)
    assert r.erro_numerico < 1e-9
    assert r.area_geometrica == pytest.approx(9)


def test_definida_trigonometrica():
    assert definida("sin(x)", 0, sp.pi).valor == 2


def test_definida_logaritmica_resulta_em_um():
    assert definida("1/x", 1, sp.E).valor == 1


def test_funcao_que_muda_de_sinal_area_geometrica_difere():
    r = definida("x^3", -1, 1)
    assert r.valor == 0
    assert r.area_geometrica == pytest.approx(0.5)
    assert "muda de sinal" in " ".join(I.interpretar_definida(r))


def test_limites_invertidos_trocam_o_sinal():
    r = definida("x^2", 3, 0)
    assert r.valor == -9 and r.limites_trocados
    assert "ordem inversa" in " ".join(I.interpretar_definida(r))


def test_limites_iguais_resultam_zero():
    r = definida("x^2", 2, 2)
    assert r.tipo == "nula" and r.valor == 0


def test_impropria_convergente():
    r = definida("1/sqrt(x)", 0, 1)
    assert r.tipo == "impropria_convergente" and r.valor == 2
    assert r.pontos_singulares == [0]


@pytest.mark.parametrize("texto, a, b", [("1/x", -1, 1), ("1/x^2", -1, 1), ("1/(x-1)", 0, 2), ("tan(x)", 0, sp.pi / 2)])
def test_impropria_divergente(texto, a, b):
    r = definida(texto, a, b)
    assert r.tipo == "impropria_divergente"
    assert r.valor is None and r.valor_texto == "diverge"


def test_limites_nao_reais_sao_rejeitados():
    with pytest.raises(ErroDeEntrada):
        definida("x", 0, sp.oo)


def test_somas_de_riemann_convergem_para_a_integral():
    linhas = I.somas_de_riemann(ler_funcao("x^2"), 0, 3, ns=(4, 64, 1024))
    erros = [abs(l["ponto_medio"] - 9) for l in linhas]
    assert erros[0] > erros[1] > erros[2]
    assert linhas[-1]["trapezio"] == pytest.approx(9, abs=1e-4)
    assert linhas[-1]["esquerda"] < 9 < linhas[-1]["direita"]  # f crescente


def test_valor_numerico_independente_confere_com_exato():
    r = definida("exp(-x^2)", 0, 1)
    assert float(r.valor) == pytest.approx(math.sqrt(math.pi) / 2 * math.erf(1))
    assert r.valor_numerico == pytest.approx(float(r.valor))
