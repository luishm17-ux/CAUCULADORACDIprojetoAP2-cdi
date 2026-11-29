"""Testes de fumaça da interface: abre o app e interage com os campos."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")

TEMPO = 90


def _ir_para(at, modulo):
    at.segmented_control(key="calculo").set_value(modulo).run()
    assert not at.exception, [e.value for e in at.exception]


def _app():
    at = AppTest.from_file(APP, default_timeout=TEMPO)
    at.run()
    return at


def test_app_abre_sem_excecoes():
    at = _app()
    assert not at.exception, [e.value for e in at.exception]
    assert at.segmented_control(key="calculo").value == "Funções"


def test_aba_funcoes_catalogo_e_minha_funcao():
    at = _app()
    at.selectbox(key="funcoes_tipo").select("Exponencial").run()
    assert not at.exception
    at.segmented_control(key="funcoes_modo").set_value("Analisar a minha função").run()
    at.text_input(key="funcoes_texto").set_value("1/x").run()
    assert not at.exception
    assert any("ℝ − {0}" in m.value for m in at.metric)


def test_entrada_invalida_mostra_erro_amigavel_e_nao_quebra():
    at = _app()
    at.segmented_control(key="funcoes_modo").set_value("Analisar a minha função").run()
    at.text_input(key="funcoes_texto").set_value("x +").run()
    assert not at.exception
    assert len(at.error) >= 1


def test_aba_limites_exemplos_prontos():
    at = _app()
    _ir_para(at, "Limites")
    at.selectbox(key="limites_exemplo").select("Assíntota vertical (laterais opostas)").run()
    assert not at.exception
    assert any("não existe" in e.value for e in at.error)


def test_aba_limites_no_infinito():
    at = _app()
    _ir_para(at, "Limites")
    at.selectbox(key="limites_exemplo").select("Estabilização no infinito").run()
    assert not at.exception
    assert any("existe" in s.value and "3" in s.value for s in at.success)


def test_aba_derivadas_calculo_e_verificacao():
    at = _app()
    _ir_para(at, "Derivadas")
    at.text_input(key="deriv_f_— digitar a minha —").set_value("x^2*sin(x)").run()
    assert not at.exception
    assert any("Conferido" in s.value for s in at.success)


def test_aba_derivadas_ponto_com_bico_avisa():
    at = _app()
    _ir_para(at, "Derivadas")
    at.text_input(key="deriv_f_— digitar a minha —").set_value("abs(x)").run()
    at.text_input(key="deriv_ponto").set_value("0").run()
    assert not at.exception
    assert any("bico" in w.value for w in at.warning)


def test_aba_integrais_indefinida_e_definida():
    at = _app()
    _ir_para(at, "Integrais")
    at.text_input(key="integ_f_— digitar a minha —").set_value("2*x*exp(x^2)").run()
    assert not at.exception
    assert any("Conferido" in s.value for s in at.success)
    at.segmented_control(key="integrais_modo").set_value("Integral definida e área").run()
    at.text_input(key="def_f").set_value("1/x").run()
    at.text_input(key="def_a").set_value("-1").run()
    at.text_input(key="def_b").set_value("1").run()
    assert not at.exception
    assert any("divergente" in m.value for m in at.markdown)


def test_visao_geral_roda_os_quatro_modulos():
    at = _app()
    _ir_para(at, "Visão geral")
    assert not at.exception
    textos = " ".join(m.value for m in at.markdown)
    assert "1 · Função" in textos and "2 · Limite" in textos
    assert "3 · Derivada" in textos and "4 · Integral" in textos
    assert any("f é uma função" in i.value for i in at.info)


def test_visao_geral_com_funcao_dificil_nao_derruba_o_resto():
    at = _app()
    _ir_para(at, "Visão geral")
    at.text_input(key="geral_f").set_value("1/x").run()
    at.text_input(key="geral_a").set_value("0").run()
    assert not at.exception
    assert any("1 · Função" in m.value for m in at.markdown)


def test_rodape_com_os_integrantes():
    at = _app()
    texto = " ".join(m.value for m in at.markdown)
    for nome in ("Luís Henrique", "Arthur Cauê", "Pedro Ramon"):
        assert nome in texto
