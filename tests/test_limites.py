import pytest
import sympy as sp

from calculo.entrada import ErroDeEntrada, ler_funcao, ler_numero
from calculo.limites import (
    EXEMPLOS,
    calcular_limite,
    calcular_limite_por_partes,
    tabela_de_aproximacao,
    verificar_propriedades,
)


def lim(texto, ponto):
    return calcular_limite(ler_funcao(texto), ler_numero(ponto, permitir_infinito=True))


# ---------- resultados e casos de inexistência ---------------------------------


def test_limite_finito_com_cancelamento():
    r = lim("(x^2-1)/(x-1)", "1")
    assert r.status == "existe" and r.valor == 2
    assert r.valor_no_ponto is None
    assert "removível" in r.continuidade


def test_limite_fundamental_do_seno():
    r = lim("sin(x)/x", "0")
    assert r.status == "existe" and r.valor == 1


def test_limite_por_substituicao_direta_e_continuidade():
    r = lim("x^2 + 3*x", "2")
    assert r.status == "existe" and r.valor == 10
    assert r.valor_no_ponto == pytest.approx(10)
    assert r.continuidade.startswith("Contínua")


def test_laterais_infinitas_opostas_nao_existe():
    r = lim("1/x", "0")
    assert r.status == "nao_existe"
    assert r.esquerda.tipo == "menos_infinito"
    assert r.direita.tipo == "mais_infinito"
    assert "assíntota vertical" in r.continuidade


def test_laterais_infinitas_iguais_limite_infinito():
    r = lim("1/x^2", "0")
    assert r.status == "infinito" and r.valor == sp.oo
    assert r.resultado_texto == "+∞"


def test_salto_laterais_diferentes():
    r = lim("abs(x)/x", "0")
    assert r.status == "nao_existe"
    assert (r.esquerda.valor, r.direita.valor) == (-1, 1)
    assert "salto" in r.continuidade


def test_oscilacao_nao_existe():
    r = lim("sin(1/x)", "0")
    assert r.status == "nao_existe"
    assert r.esquerda.tipo == "oscila" and r.direita.tipo == "oscila"
    assert "essencial" in r.continuidade


def test_funcao_definida_so_de_um_lado():
    r = lim("sqrt(x)", "0")
    assert r.status == "nao_existe"
    assert r.esquerda.tipo == "fora_do_dominio"
    assert r.direita.tipo == "finito" and r.direita.valor == 0
    assert "direita" in r.continuidade


# ---------- limites no infinito -----------------------------------------------


def test_limite_no_infinito_finito():
    r = lim("(3*x^2 + 1)/(x^2 + 4)", "oo")
    assert r.status == "existe" and r.valor == 3
    assert "assíntota horizontal" in " ".join(r.explicacao)


def test_limite_no_infinito_numero_e():
    r = lim("(1 + 1/x)^x", "oo")
    assert r.status == "existe" and r.valor == sp.E
    assert r.resultado_texto.startswith("e ≈ 2,7183")


def test_limite_no_menos_infinito_e_infinito():
    assert lim("x^3", "-oo").valor == -sp.oo
    assert lim("x^3", "-oo").status == "infinito"
    assert lim("exp(x)", "-oo").valor == 0


def test_limite_no_infinito_oscilante():
    assert lim("sin(x)", "oo").status == "nao_existe"


def test_funcao_constante():
    r = calcular_limite(sp.Integer(7), sp.Integer(3))
    assert r.status == "existe" and r.valor == 7


# ---------- funções por partes -------------------------------------------------


def test_por_partes_continua_removivel_e_salto():
    esq, dir_ = ler_funcao("x+1"), ler_funcao("x^2+1")
    assert "Contínua" in calcular_limite_por_partes(esq, dir_, 1, 2).continuidade
    r = calcular_limite_por_partes(esq, dir_, 1, 5)
    assert r.status == "existe" and "removível" in r.continuidade
    r = calcular_limite_por_partes(esq, ler_funcao("x+3"), 1, 2)
    assert r.status == "nao_existe" and "salto" in r.continuidade


def test_por_partes_rejeita_ponto_infinito():
    with pytest.raises(ErroDeEntrada):
        calcular_limite_por_partes(ler_funcao("x"), ler_funcao("x"), sp.oo)


# ---------- propriedades dos limites -------------------------------------------


def test_propriedades_conferem():
    linhas = verificar_propriedades(ler_funcao("x^2+1"), ler_funcao("3x-2"), 2)
    assert len(linhas) == 6
    assert all(l["confere"] for l in linhas)


def test_propriedades_sem_quociente_quando_limite_de_g_zero():
    linhas = verificar_propriedades(ler_funcao("x+1"), ler_funcao("x-2"), 2)
    assert len(linhas) == 5  # lim g = 0: quociente não se aplica


def test_propriedades_exigem_limites_existentes():
    with pytest.raises(ErroDeEntrada):
        verificar_propriedades(ler_funcao("1/x"), ler_funcao("x"), 0)


# ---------- tabelas de aproximação ---------------------------------------------


def test_tabela_converge_para_o_limite():
    tab = tabela_de_aproximacao(ler_funcao("sin(x)/x"), sp.Integer(0))
    assert tab["esquerda"][-1][1] == pytest.approx(1, abs=1e-9)
    assert tab["direita"][-1][1] == pytest.approx(1, abs=1e-9)
    tab = tabela_de_aproximacao(ler_funcao("1/x"), sp.oo)
    assert tab["infinito"][-1][1] == pytest.approx(1e-6)


def test_todos_os_exemplos_prontos_rodam():
    esperado = {
        "(x^2 - 1)/(x - 1)": "existe",
        "sin(x)/x": "existe",
        "1/x": "nao_existe",
        "1/x^2": "infinito",
        "abs(x)/x": "nao_existe",
        "sin(1/x)": "nao_existe",
        "(3*x^2 + 1)/(x^2 + 4)": "existe",
        "(1 + 1/x)^x": "existe",
        "sqrt(x)": "nao_existe",
    }
    assert {e["funcao"] for e in EXEMPLOS} == set(esperado)
    for e in EXEMPLOS:
        assert lim(e["funcao"], e["ponto"]).status == esperado[e["funcao"]]
