Calculadora Inteligente de CDI
Projeto Final de CDI (AP2) — Engenharia de Software — Unicatólica RN — 2026.2
Este projeto é uma calculadora web desenvolvida para a disciplina de Cálculo Diferencial e Integral. A ideia é facilitar o estudo de funções, limites, derivadas e integrais, mostrando não só o resultado, mas também as etapas do cálculo e os gráficos.
Para utilizar a calculadora, basta escolher o módulo, preencher os campos e consultar o resultado. Também existe a opção Visão geral, que reúne os quatro módulos para uma mesma função.
Integrantes
Nome	Matrícula
Luís Henrique	[matrícula]
Arthur Cauê	[matrícula]
Pedro Ramon	[matrícula]
Turma B — segunda-feira, 19h–22h15.
Objetivo do projeto
Durante o estudo de CDI, nem sempre é fácil conferir se um cálculo está correto ou entender qual regra deve ser aplicada. A proposta do projeto é servir como ferramenta de apoio para essas situações.
O programa recebe uma expressão matemática, verifica se a entrada é válida, realiza o cálculo e apresenta o resultado com as etapas da resolução. Dependendo do módulo, também são exibidos gráficos, tabelas e uma interpretação do resultado.
Tecnologias utilizadas
Python 3.10 ou superior (testado na versão 3.13);
Streamlit: interface web;
SymPy: representação de expressões e conferência dos cálculos;
NumPy e SciPy: verificações numéricas;
Matplotlib: geração dos gráficos;
pytest: testes automatizados.
As regras de derivação e integração implementadas no projeto ficam nos arquivos `calculo/derivadas.py` e `calculo/integrais.py`. O SymPy também auxilia nos cálculos que não possuem implementação própria.
Como instalar e executar
```bash
git clone <URL-DO-REPOSITÓRIO>
cd projeto-cdi
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py               # abre o aplicativo em http://localhost:8501
```
Outras formas de executar e validar:
```bash
python demo.py                     # roda os 4 módulos no terminal, com 43 conferências automáticas
python demo.py --imagens           # idem e salva os gráficos em docs/img/
python -m pytest                   # 164 testes (módulos + interface)
```
A saída completa do `demo.py` está em `docs/saida_demo.txt`.
Estrutura do projeto
```
projeto-cdi/
├── app.py                     página principal (Streamlit)
├── demo.py                    demonstração executável no terminal
├── calculo/                   lógica matemática (sem dependência da interface)
│   ├── entrada.py             leitura segura das expressões (lista branca, limite de tempo)
│   ├── funcoes.py             Aula 1 — funções, domínio, imagem, tabela
│   ├── limites.py             Aula 2 — limites, laterais, infinitos, continuidade
│   ├── derivadas.py           Aula 3 — motor de derivação por regras
│   ├── integrais.py           Aula 4 — motor de integração por regras, integral definida
│   └── graficos.py            gráficos (matplotlib)
├── interface/                 telas Streamlit
│   ├── estilo.py              estilos da interface (CSS, cabeçalho e rodapé)
│   ├── componentes.py         campos, seletor, mensagens de erro e peças reaproveitadas
│   ├── aba_funcoes.py · aba_limites.py · aba_derivadas.py · aba_integrais.py   um módulo por tela
│   └── aba_completa.py        "Visão geral": uma função nos quatro módulos
├── .streamlit/config.toml     tema claro (cores e tipografia)
├── tests/                     164 testes automatizados
└── docs/                      saída do demo, capturas de tela e registro de uso de IA
```
Os arquivos responsáveis pelos cálculos ficam separados da interface. Dessa forma, é possível testar os módulos sem precisar abrir o Streamlit, utilizando também o `demo.py`.
Os quatro módulos
Aula 1 — Funções (`calculo/funcoes.py`)
O módulo trabalha com oito tipos de funções: constante, afim, linear, quadrática, modular, exponencial,
logarítmica e trigonométrica. Para cada um o programa informa tipo, domínio, imagem, raízes, intercepto,
paridade, entrada → saída, tabela de valores e gráfico.
Alguns exemplos de como são determinados o domínio e a imagem:
Quadrática `ax²+bx+c`: vértice em `(−b/2a, −Δ/4a)`; imagem `[yᵥ, +∞)` se a>0 e `(−∞, yᵥ]` se a<0.
Exponencial `a·bˣ`: domínio ℝ; imagem `(0, +∞)` se a>0 (nunca toca o eixo x).
Logarítmica `a·log_b(x−h)`: só existe para `x > h` (o argumento do log é positivo); imagem ℝ.
Trigonométrica `a·sen(bx+c)+d`: imagem `[d−|a|, d+|a|]`, período `2π/|b|`.
Também é possível digitar outras expressões para análise de tipo, domínio e imagem, conforme o suporte do SymPy.
Parâmetros inválidos (ex.: `a = 0` numa função afim, base `b = 1` numa exponencial) geram erro explicativo.
Aula 2 — Limites (`calculo/limites.py`)
Limite em um ponto pelos dois lados e no infinito (`+∞` e `−∞`).
Decide entre existe, infinito e não existe, aplicando o teorema dos limites laterais
(`lim = L ⇔ lim⁻ = lim⁺ = L`) e explicando o motivo: salto, oscilação (`sen(1/x)`),
laterais infinitas opostas (`1/x`) ou função definida só de um lado (`√x`).
Continuidade em `a`: contínua, removível, salto, infinita ou essencial (três condições: f(a) existe,
o limite existe e são iguais).
Propriedades dos limites (soma, diferença, múltiplo constante, produto, potência, quociente) verificadas numericamente.
Funções por partes e tabela de aproximação (x → a⁻ e x → a⁺) para acompanhar a aproximação.
Interpretação prática em cada resultado (valor de equilíbrio no infinito, assíntota vertical, tarifa que muda por faixa…).
Exemplo	Resultado	Caso
`(x²−1)/(x−1)`, x→1	2	existe; descontinuidade removível
`sen(x)/x`, x→0	1	limite fundamental
`1/x`, x→0	não existe	laterais −∞ e +∞
`1/x²`, x→0	+∞	limite infinito
`abs(x)/x`, x→0	não existe	salto (−1 e +1)
`sen(1/x)`, x→0	não existe	oscilação
`(3x²+1)/(x²+4)`, x→∞	3	assíntota horizontal
`(1+1/x)ˣ`, x→∞	e ≈ 2,7183	juros compostos contínuos
![Limite sem existência](docs/img/02_limite_assintota.png)
Aula 3 — Derivadas (`calculo/derivadas.py`)
O programa percorre a estrutura da expressão, aplica as regras de derivação e registra os resultados de cada etapa. Ao todo, o módulo possui 13 regras:
Regra	Fórmula
Constante	`(c)′ = 0`
Potência	`(xⁿ)′ = n·xⁿ⁻¹`
Soma/subtração	`(u ± v)′ = u′ ± v′`
Múltiplo constante	`(c·f)′ = c·f′`
Produto	`(u·v)′ = u′v + uv′`
Quociente	`(u/v)′ = (u′v − uv′)/v²`
Cadeia	`(f(u))′ = f′(u)·u′`
Exponencial	`(eᵘ)′ = eᵘ·u′` · `(aᵘ)′ = aᵘ·ln a·u′`
Logaritmo natural	`(ln u)′ = u′/u`
Seno, cosseno, tangente	`(sen u)′ = cos u·u′` …
Trigonométricas inversas	`(arctg u)′ = u′/(1+u²)` …
Módulo	`(
Derivação logarítmica	`(uᵛ)′ = uᵛ·(v′ ln u + v u′/u)`
Validação: o resultado das regras é comparado com `sympy.diff` (simbólica e numericamente). Além disso:
derivadas de ordem superior, derivada em um ponto + reta tangente, detecção de "bicos" (`|x|` em 0 não é derivável)
e de pontos fora do domínio, e análise de variação (crescimento, máximos/mínimos locais, concavidade, via f′ e f″).
![Derivada e tangente](docs/img/03_derivada_tangente.png)
Aula 4 — Integrais (`calculo/integrais.py`)
O módulo apresenta a resolução das integrais utilizando as seguintes regras e técnicas:
constante, potência (inclusive `1/x → ln|x|`), soma/subtração, múltiplo constante, exponencial,
trigonométricas, arco-tangente/arco-seno, substituição (`u = g(x)`, inclusive substituição linear) e expansão algébrica.
Quando o método necessário não foi implementado no projeto, como a integração por partes, o cálculo é feito com o SymPy. A interface informa quando isso acontece.
Validação: toda primitiva é derivada de volta (com o módulo de derivadas) e comparada com o integrando.
Integral definida: Teorema Fundamental do Cálculo `∫ₐᵇ f = F(b) − F(a)`, conferido com `scipy.integrate.quad`,
com somas de Riemann (esquerda, direita, ponto médio, trapézios) e área geométrica. Casos especiais tratados:
limites iguais (0), limites invertidos (troca de sinal), função que muda de sinal (integral ≠ área) e
integrais impróprias (`∫₀¹ 1/√x dx = 2` converge; `∫₋₁¹ 1/x dx` diverge).
![Área sob a curva](docs/img/04_integral_area.png)
Validação e tratamento de entradas inválidas
164 testes automatizados (`python -m pytest`): cada regra de derivação/integração, cada caso de existência
e inexistência de limites, fórmulas de domínio/imagem conferidas numericamente e a interface (via `streamlit.testing`).
`demo.py`: 43 verificações dos módulos (código de saída ≠ 0 se alguma falhar).
Entradas inválidas: texto vazio, parênteses abertos, variável desconhecida, divisão por zero, expoentes gigantes,
tentativas de injetar código (`__import__(...)`, `x.__class__`) — todas rejeitadas com mensagem em português
(lista branca de caracteres e nomes em `calculo/entrada.py`).
Casos especiais: domínio restrito, assíntotas, bicos, integrais impróprias, cálculos lentos (limite de tempo).
Capturas de tela
Funções	Limites
![Funções](docs/img/ui_01_funcoes.png)	![Limites](docs/img/ui_02_limites.png)

Derivadas	Integrais
![Derivadas](docs/img/ui_03_derivadas.png)	![Integrais](docs/img/ui_04_integrais.png)

Visão geral (uma função, quatro módulos)
![Visão geral](docs/img/ui_05_visao_geral.png)
Uso de inteligência artificial
O desenvolvimento contou com o auxílio do Claude (Anthropic). As informações sobre o uso da ferramenta, os prompts, os ajustes e a validação estão no arquivo `docs/PROMPTS_IA.md`.
Os commits realizados com esse apoio possuem a identificação `Co-Authored-By`. Os cálculos passam por testes automatizados, e cabe aos integrantes revisar os resultados e compreender o funcionamento do código.
Limitações conhecidas
Só aceita a variável `x`.
A integração por partes e outros métodos avançados são delegados ao SymPy (e marcados como tal).
`log(x)` é logaritmo decimal e `ln(x)` é o natural.
O limite de tempo (15 s) evita travar a página, mas a conta em segundo plano não pode ser interrompida à força.
