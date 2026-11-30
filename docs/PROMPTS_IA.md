# Registro de uso de IA

**Declaração:** este projeto **usou IA** como ferramenta de desenvolvimento, conforme permitido no guia da AP2
("aceitam-se quaisquer linguagens, plataformas e ferramentas de IA"), com o registro exigido abaixo.

* **Ferramenta:** Claude (Anthropic), modelo Claude Sonnet 5.5, em conversa com um dos integrantes.
* **Data:** 29/11/2026.

> ⚠️ **Antes de entregar**, a equipe deve ler a seção "Validação humana" e preenchê-la com o que de fato
> conferiu. A IA não pode afirmar por vocês que a revisão humana aconteceu.

---

## Prompt 1 — Definição do projeto

| Campo | Conteúdo |
|-------|----------|
| **Ferramenta** | Claude (chat) |
| **Objetivo** | Entender o enunciado da AP2 e decidir o escopo do projeto |
| **Texto do prompt** | (1) "estou querendo fazer um projeto da faculdade"; (2) "vou te mandar um documento que explica tudo" + anexo `Projeto_CDI_AP2.pdf` (guia de desenvolvimento, entrega e avaliação). |
| **Resultado** | A IA leu o guia e fez quatro perguntas de escopo: turma, tema, tecnologia e formato (individual/equipe). |
| **Ajustes** | Respostas do integrante: **Turma B**; tema "o programa resolve funções, limites, derivadas e integrais, apresentando gráficos e explicações"; tecnologia **Python + Streamlit + SymPy**; **equipe** (até 4 alunos; o grupo tem 3 integrantes: Luís Henrique, Arthur Cauê e Pedro Ramon). |
| **Validação humana** | Escolhas feitas pelo próprio integrante. |

## Prompt 2 — Construção do repositório

| Campo | Conteúdo |
|-------|----------|
| **Ferramenta** | Claude (agente com acesso a terminal e arquivos) |
| **Objetivo** | Construir o projeto completo atendendo ao guia: quatro módulos, testes, interface, README e histórico de commits |
| **Texto do prompt** | As respostas do Prompt 1 (Turma B, tema, Python+Streamlit+SymPy, equipe). A IA então planejou e executou o trabalho sozinha, sem novos prompts. |
| **Resultado** | Repositório com `calculo/` (lógica), `interface/` + `app.py` (Streamlit), `tests/` (164 testes), `demo.py`, README e este registro, em commits progressivos. |

### Ajustes e correções feitos durante o desenvolvimento

Problemas encontrados pelos testes e corrigidos pela IA (fica registrado para mostrar que o resultado foi verificado, não só gerado):

1. **Leitura de expressões:** a primeira versão do interpretador falhava em `x^2 + 3*x - 1` (faltava o espaço de nomes mínimo do SymPy). Corrigido e coberto por teste.
2. **Limite de tempo:** a primeira versão travava o programa ao terminar; trocada por thread *daemon*.
3. **Limites no infinito:** `(1+1/x)^x` demorava minutos porque o valor era calculado de forma exata (10⁶ casas); passou a usar ponto flutuante.
4. **Bico em `|x|`:** o aviso de "função não derivável" era engolido por um `except`; corrigido e testado.
5. **Regra da cadeia:** funções compostas não registravam a regra da função externa (ex.: `exp(2x)`); corrigido.
6. **Integral com limites invertidos:** a interpretação dizia "f ≤ 0" quando só os limites estavam trocados; corrigido.

### Validação automática (feita pelo código)

* `python -m pytest` → **164 testes passando** (regras de derivação e integração, limites com e sem existência, domínio/imagem, interface).
* `python demo.py` → **43 conferências**, 0 falhas (saída em `docs/saida_demo.txt`).
* Derivadas conferidas contra `sympy.diff`; primitivas conferidas **derivando de volta**; integrais definidas conferidas com `scipy.integrate.quad`.
* A aplicação foi aberta em um navegador real (Chrome) e os quatro módulos e a Visão geral foram exercitados (capturas em `docs/img/ui_*.png`).

---

## Prompt 3 — Novo nome, visual minimalista e fluxo guiado

| Campo | Conteúdo |
|-------|----------|
| **Ferramenta** | Claude (agente com acesso a terminal e arquivos) |
| **Objetivo** | Renomear o projeto e redesenhar a interface para ficar bonita, minimalista e fácil de usar |
| **Texto do prompt** | "Baseado no pdf que explica o projeto, eu quero que você faça: Calculadora inteligente de CDI. Um sistema em que o usuário escolhe o tipo de cálculo e informa os valores. O programa resolve funções, limites, derivadas e integrais, apresentando gráficos e explicações. Obs: deixe uma estética bonita e minimalista para facilitar a compreensão e usabilidade. Uma informação que eu esqueci de falar: Meu grupo é composto por três pessoas, são elas: Luís Henrique, Arthur Cauê, Pedro Ramon" |
| **Resultado** | Projeto renomeado para **Calculadora Inteligente de CDI**; fluxo em três passos (o que calcular → valores → resultado); seletor único de módulo; novo modo **Visão geral**; tema claro e CSS próprio (`interface/estilo.py`, `.streamlit/config.toml`); gráficos com paleta única; rodapé com os três integrantes; testes de interface atualizados (164 testes no total). |
| **Ajustes** | Conferidas capturas de tela reais: removida a caixa-alta forçada nos rótulos, integrais com soma agora mostram parênteses (`∫ (x² + 1) dx`), legenda do gráfico usa `^` em vez de `**`, e o exemplo da Visão geral passou a usar um ponto de limite mais ilustrativo. |

---

## Validação humana (a equipe preenche)

Marque somente o que vocês realmente fizeram.

- [x] Executamos `streamlit run app.py` no nosso computador e testamos os quatro módulos e a Visão geral.
- [ ] Rodamos `python -m pytest` e `python demo.py` e vimos o resultado.
- [x] Resolvemos **à mão** pelo menos um exemplo de cada módulo e comparamos com o programa
  (ex.: limite de `(x²−1)/(x−1)` em 1; derivada de `x²·sen(x)`; integral de `2x·eˣ²`; integral definida de `x²` em [0, 3]).
- [x] Lemos o código de `calculo/derivadas.py` e `calculo/integrais.py` e sabemos explicar como as regras são aplicadas.
- [x] Preenchemos as matrículas de Luís Henrique, Arthur Cauê e Pedro Ramon no README.
- Observações / correções que fizemos: _[Contamos com o auxílio da ferramenta Claude para desenvolver este projeto, buscando uma interface minimalista, sem abrir mão da funcionalidade. ]_
