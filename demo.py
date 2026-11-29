"""Demonstração executável dos quatro módulos, direto no terminal.

    python demo.py             imprime os resultados de cada módulo
    python demo.py --imagens   também salva os gráficos em docs/img/

Cada bloco mostra: entrada -> processamento -> saída -> conferência.
O script termina com código de saída diferente de 0 se alguma conferência falhar,
então também serve como teste de ponta a ponta.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import sympy as sp

from calculo import derivadas as D
from calculo import graficos
from calculo import integrais as I
from calculo.entrada import ler_funcao, ler_numero
from calculo.funcoes import avaliar, catalogo_padrao, tabela_de_valores
from calculo.limites import EXEMPLOS, calcular_limite, verificar_propriedades

PASTA_IMAGENS = Path(__file__).parent / "docs" / "img"
falhas: list[str] = []


def titulo(texto: str) -> None:
    print("\n" + "=" * 78)
    print(texto)
    print("=" * 78)


def conferir(condicao: bool, descricao: str) -> None:
    print(f"   [{'OK' if condicao else 'FALHOU'}] {descricao}")
    if not condicao:
        falhas.append(descricao)


def salvar(fig, nome: str, ativo: bool) -> None:
    if ativo:
        PASTA_IMAGENS.mkdir(parents=True, exist_ok=True)
        fig.savefig(PASTA_IMAGENS / nome, bbox_inches="tight")
        print(f"   (gráfico salvo em docs/img/{nome})")


# --------------------------------------------------------------------------- #


def modulo_funcoes(imagens: bool) -> None:
    titulo("MÓDULO 1 — FUNÇÕES (Aula 1): 8 tipos, domínio, imagem, tabela")
    resultados = catalogo_padrao()
    for r in resultados:
        print(f"   {r.tipo:<15} f(x) = {str(r.expr).replace('**', '^'):<22} Dom = {r.dominio:<10} Im = {r.imagem}")
    conferir(len({r.tipo for r in resultados}) >= 5, "pelo menos 5 tipos distintos implementados (são 8)")

    quad = next(r for r in resultados if r.tipo == "Quadrática")
    valor, _ = avaliar(quad.expr, 5)
    print(f"\n   Entrada x = 5 em {quad.expr}  ->  saída f(5) = {valor}")
    conferir(valor == 8, "f(5) = 5² − 4·5 + 3 = 8")
    print("\n   Tabela de valores de f(x) = ln(x) (None = fora do domínio):")
    for xi, yi in tabela_de_valores(ler_funcao("ln(x)"), -1, 3, 5):
        print(f"     x = {xi:5.1f}   f(x) = {yi}")
    salvar(graficos.grafico_catalogo(resultados), "01_funcoes_catalogo.png", imagens)


def modulo_limites(imagens: bool) -> None:
    titulo("MÓDULO 2 — LIMITES (Aula 2): laterais, infinitos, inexistência, continuidade")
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
    nomes_img = {"(x^2 - 1)/(x - 1)": "02_limite_removivel.png", "1/x": "02_limite_assintota.png",
                 "(3*x^2 + 1)/(x^2 + 4)": "02_limite_infinito.png", "abs(x)/x": "02_limite_salto.png"}
    for e in EXEMPLOS:
        r = calcular_limite(ler_funcao(e["funcao"]), ler_numero(e["ponto"], permitir_infinito=True))
        print(f"\n   lim x→{e['ponto']:<3} {e['funcao']:<24} = {r.resultado_texto}   [{r.status}]")
        for linha in r.explicacao[:-1]:
            print(f"      - {linha}")
        if r.continuidade:
            print(f"      - Continuidade: {r.continuidade}")
        conferir(r.status == esperado[e["funcao"]], f"resultado esperado ({esperado[e['funcao']]})")
        if e["funcao"] in nomes_img:
            salvar(graficos.grafico_limite(r), nomes_img[e["funcao"]], imagens)

    print("\n   Propriedades dos limites (f = x²+1, g = 3x−2, x→2):")
    for linha in verificar_propriedades(ler_funcao("x^2+1"), ler_funcao("3x-2"), 2):
        print(f"      {linha['propriedade']:<52} {linha['limite_da_operacao']:>5} = {linha['operacao_entre_limites']:<5}")
        conferir(linha["confere"], "propriedade confere")


def modulo_derivadas(imagens: bool) -> None:
    titulo("MÓDULO 3 — DERIVADAS (Aula 3): regras aplicadas passo a passo")
    for demo in D.DEMONSTRACOES:
        r = D.derivar_com_passos(ler_funcao(demo["funcao"]))
        print(f"   {demo['regra']:<28} d/dx[{demo['funcao']}] = {sp.sstr(r.derivada)}")
        conferir(demo["regra"] in r.regras_usadas and r.verificada, "regra aplicada e resultado igual ao sympy.diff")

    print("\n   Passo a passo de d/dx[x²·sen(x)]:")
    r = D.derivar_com_passos(ler_funcao("x^2*sin(x)"))
    for p in r.passos:
        print(f"   {'   ' * p.nivel}• {p.regra}: ({sp.sstr(p.expressao)})' = {sp.sstr(p.resultado)}")

    expr = ler_funcao("x^3 - 3*x")
    t = D.derivada_no_ponto(expr, 2)
    print(f"\n   f(x) = x³ − 3x em x = 2: f(2) = {t.valor_funcao}, f'(2) = {t.inclinacao}, tangente: y = {sp.expand(t.reta_tangente)}")
    conferir(t.inclinacao == 9, "f'(2) = 3·2² − 3 = 9")
    a = D.analisar_variacao(expr)
    print(f"   Pontos críticos: {[(sp.sstr(p[0]), sp.sstr(p[1]), p[2]) for p in a.pontos_criticos]}")
    salvar(graficos.grafico_derivada(expr, D.derivar(expr), -3, 3, 2, t.reta_tangente), "03_derivada_tangente.png", imagens)


def modulo_integrais(imagens: bool) -> None:
    titulo("MÓDULO 4 — INTEGRAIS (Aula 4): regras, substituição, integral definida")
    for demo in I.DEMONSTRACOES:
        r = I.integrar_com_passos(ler_funcao(demo["funcao"]))
        print(f"   {demo['regra']:<52} ∫ {demo['funcao']} dx = {sp.sstr(r.primitiva)} + C")
        conferir(demo["regra"] in r.regras_usadas and r.verificada, "regra aplicada e F'(x) = f(x)")

    print("\n   Integrais definidas (Teorema Fundamental + conferência numérica):")
    casos = [("x^2", 0, 3, 9), ("sin(x)", 0, sp.pi, 2), ("x^3 - x", -1, 1, 0), ("1/x", 1, sp.E, 1)]
    for texto, a, b, esperado in casos:
        r = I.integral_definida(ler_funcao(texto), a, b)
        print(f"   ∫[{a},{b}] {texto:<8} dx = {r.valor_texto:<6} (numérico: {r.valor_numerico:.8f}, área geométrica: {r.area_geometrica:.4f})")
        conferir(sp.simplify(r.valor - esperado) == 0 and r.erro_numerico < 1e-8, f"valor exato = {esperado} e igual ao numérico")

    print("\n   Casos especiais:")
    for texto, a, b in [("1/x", -1, 1), ("1/sqrt(x)", 0, 1), ("x^2", 3, 0), ("x^2", 2, 2)]:
        r = I.integral_definida(ler_funcao(texto), a, b)
        print(f"   ∫[{a},{b}] {texto:<10} dx = {r.valor_texto:<9} -> {r.tipo}")
    conferir(I.integral_definida(ler_funcao("1/x"), -1, 1).tipo == "impropria_divergente", "∫₋₁¹ 1/x dx diverge")
    conferir(I.integral_definida(ler_funcao("1/sqrt(x)"), 0, 1).valor == 2, "∫₀¹ 1/√x dx converge para 2")

    salvar(graficos.grafico_integral(ler_funcao("x^3 - x"), -1.5, 1.5), "04_integral_area.png", imagens)
    salvar(graficos.grafico_riemann(ler_funcao("x^2"), 0, 3, 8), "04_riemann.png", imagens)


def main() -> int:
    parser = argparse.ArgumentParser(description="Demonstração dos quatro módulos do Laboratório de Cálculo.")
    parser.add_argument("--imagens", action="store_true", help="salva os gráficos em docs/img/")
    args = parser.parse_args()

    modulo_funcoes(args.imagens)
    modulo_limites(args.imagens)
    modulo_derivadas(args.imagens)
    modulo_integrais(args.imagens)

    titulo("RESUMO")
    if falhas:
        print(f"   {len(falhas)} conferência(s) falharam:")
        for f in falhas:
            print("    -", f)
        return 1
    print("   Todas as conferências passaram: os quatro módulos estão funcionando.")
    return 0


if __name__ == "__main__":
    sys.exit(main())


