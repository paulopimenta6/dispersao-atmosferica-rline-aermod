# Guia técnico do projeto RLINE, AERMET e AERMOD

[Índice](README.md) · [Primeira execução](PRIMEIROS_PASSOS.md) · [Formatos de entrada](FORMATOS_DE_ENTRADA.md)

Esta referência reúne a arquitetura, os comandos de manutenção e os
resultados históricos. Para aprender o fluxo com linguagem introdutória,
use [Pipeline](PIPELINE.md). Consulte [Scripts por etapa](SCRIPTS.md) para
a lista das interfaces Python e Bash. Para uma simulação pequena use o [exercício de
24 horas](PRIMEIROS_PASSOS.md#6-criar-o-primeiro-exemplo). Para trabalhar
com modelos já compilados e dados brasileiros, siga [Copacabana](BRASIL.md).

[Arquitetura](#arquitetura) · [Comandos principais](#comandos-principais) ·
[Rodadas em cópia separada](#rodadas-em-cópia-separada) ·
[Saídas](#saídas-e-interpretação) · [Casos históricos](#casos-parametrizados) ·
[Regressão EPA](#regressão-epa)

## Finalidade e limite da alegação

O repositório automatiza uma intercomparação de dispersão próxima a rodovias:
AERMET v26135 prepara meteorologia, AERMOD v26135 executa sua fonte `RLINE` e o
RLINE v1.2 standalone executa uma formulação histórica. O pacote Python valida,
combina e descreve os resultados.

A fonte `RLINE` entrou no AERMOD como beta na v19191, foi reformulada na v23132
e passou à configuração regulatória na v24142. Portanto, semelhança numérica
entre AERMOD v26135 e o standalone v1.2 não demonstra equivalência de códigos,
validade externa ou aprovação de um uso regulatório.

## Arquitetura

```mermaid
flowchart LR
    M[ONSITE.MET sintético ou observado] --> A1[AERMET Stage 1 / QA]
    A1 --> A2[AERMET Stage 2 / METPREP]
    A2 --> S[ONSITE.SFC]
    A2 --> P[ONSITE.PFL]
    C[config.json v1] --> G[geração determinística]
    G --> AI[controle e receptores AERMOD]
    G --> RI[controle, fonte e receptores RLINE]
    S --> AM[AERMOD v26135]
    P --> AM
    AI --> AM
    S --> RL[RLINE v1.2 corrigido]
    RI --> RL
    AM --> V[parser e validação canônicos]
    RL --> V
    V --> Q[métricas, gráficos e resumo de qualidade]
```

### Onde cada etapa é implementada

| Local | Responsabilidade |
|---|---|
| `rline_pipeline/config.py` | JSON Schema, regras semânticas e grade decimal |
| `rline_pipeline/generation.py` | inputs dos modelos e invalidação de resultados antigos |
| `rline_pipeline/parsing.py` | estrutura, período, grade, grupo, rede e bijeção |
| `rline_pipeline/analysis.py` | agregação, merge espacial e métricas |
| `rline_pipeline/provenance.py` | SHA-256 das referências históricas e dos manifestos das rodadas novas |
| `rline_pipeline/plotting.py` | tabelas, gráficos e resumo por receptor |
| `rline_pipeline/spatial.py` | projeção, importação de vias e distâncias |
| `rline_pipeline/maps.py` e `atlas.py` | camadas geográficas, atlas e mapa interativo |
| `rline_pipeline/brazil.py` e `scripts/caso_brasil.py` | preparação, execução e comparação de CO em Copacabana |
| `scripts/lib/run_common.sh` | locks, timeout, staging, publicação e rollback |
| `scripts/scientific_regression.py` | regressão da variante corrigida contra goldens |

## Executáveis

| Componente | Variante | Binário gerado |
|---|---|---|
| AERMET v26135 | fonte distribuída no repositório | `build/aermet/aermet` |
| AERMOD v26135 | fonte distribuída no repositório | `build/aermod/aermod` |
| RLINE v1.2 | upstream original, sem patches | `build/rline-original/RLINEv1_2_gfortran.x` |
| RLINE v1.2 | corrigido, release | `build/rline-patched/RLINEv1_2_patched.x` |
| RLINE v1.2 | corrigido, debug | `build/rline-patched-debug/RLINEv1_2_patched_debug.x` |

O `Makefile` da raiz compila cada modelo em uma árvore isolada sob `build/`.
Ele não grava objetos, módulos ou executáveis nas árvores de fonte. Os wrappers
usam por padrão os binários de `build/`; os binários históricos rastreados no
repositório não são usados implicitamente.

O [instalador do projeto](../.github/scripts/install-python-deps.sh) usa
`uv==0.12.2`, exporta as dependências `dev` e `geo` do `uv.lock` com
`--frozen` e instala o projeto em modo editável. Use um ambiente virtual
ativo. Para conferir os programas do sistema, rode `make doctor`.

## Comandos principais

| Comando | Efeito |
|---|---|
| `make doctor` | mostra, sem alterar o computador, quais programas necessários estão disponíveis |
| `make docs-check` | verifica os links dos guias principais e a presença dos passos essenciais |
| `make models` | builds isolados de AERMET, AERMOD, RLINE original e RLINE corrigido release |
| `make model-provenance-check` | identidade SHA-256 dos snapshots locais AERMET, AERMOD e RLINE |
| `make rline-debug` | RLINE corrigido com checks, inicialização sentinela e traps IEEE |
| `make test` | suíte rápida, excluindo testes marcados como científicos |
| `make quality` | Ruff e sintaxe de todos os scripts Shell rastreados ou não ignorados |
| `make quality-report` | contrato JSON do painel em `build/reports/quality-summary.json` |
| `make field-report` | três tabelas de comparação com medições, resumo JSON e gráfico `campo.png` em `build/reports/campo/` |
| `make geo-example` | atlas e mapa interativo da grade sintética com posição ilustrativa em `build/reports/exemplo-geo/mapas/` |
| `make brasil-example` | 24 horas de CO, mapas e comparação com o MonitorAr-Rio em `build/examples/copacabana/` |
| `make example-data` | prepara entradas para `build/examples/smoke-crosswind/`, 24 h e 25 receptores |
| `make scientific-regression` | testes rápidos, casos versionados e regressões EPA em diretórios temporários |
| `RUN_FULL_PIPELINE=1 make scientific-regression` | acrescenta o pipeline canônico completo e, depois, os quatro casos configurados |
| `make clean` | **apaga todo o conteúdo de `build/`, inclusive exemplos, mapas e relatórios** |

O relatório científico local é gravado por padrão em
`build/scientific-regression/scientific-regression-report.json`, com logs no
mesmo diretório de artefatos.

## Rodadas em cópia separada

Os comandos `bash scripts/run_pipeline.sh` e
`bash scripts/run_todos_casos.sh` podem substituir arquivos versionados
em `Caso_Pipeline/` e `casos/`. A primeira opção executa o exemplo
canônico de 120 horas. A segunda regenera as entradas e executa o lote
a partir de `caso*_*/config.json`. Para consultar os resultados já
incluídos sem os recalcular, use apenas `python scripts/teste_casos.py`
na raiz com o ambiente ativo.

Para repetir as rodadas extensas, crie uma cópia de trabalho separada
com Git. Ela usa o último commit local e deixa de fora alterações sem
commit. Escolha uma pasta ainda inexistente. Se a primeira operação
falhar, pare antes de prosseguir.

```bash
git worktree add --detach ~/rline-reproducao HEAD
```

Em um **novo terminal**, prepare um ambiente nessa cópia. A instalação
em modo editável ficará vinculada à cópia correta.

```bash
cd ~/rline-reproducao
pwd
python3 -m venv .venv
source .venv/bin/activate
bash .github/scripts/install-python-deps.sh
make models
```

Confirme com `pwd` que o diretório termina em `rline-reproducao`.
Para o caso canônico, execute e confirme o manifesto.

```bash
bash scripts/run_pipeline.sh
python scripts/teste_casos.py --exigir-manifesto Caso_Pipeline
```

Para o lote que compartilha a meteorologia de 120 horas, execute somente
depois de conferir o caso canônico.

```bash
bash scripts/run_todos_casos.sh
python scripts/teste_casos.py --exigir-manifesto
```

Guarde a cópia até terminar a análise. Os procedimentos de
[reprodutibilidade](REPRODUCIBILITY.md) detalham os testes científicos.
A conferência dos arquivos-fonte locais comprova a correspondência com
os [manifestos do repositório](../provenance/README.md). A auditoria de
um ZIP externo é um procedimento separado.

## Saídas e interpretação

- `CONC_PLOT.PLT`: média `PERIOD` do AERMOD, grupo `ALL`, rede `RCART`.
- `Output_Road_Numerical.csv`: série horária do RLINE por receptor.
- `Output_Road_Numerical_DailyAve.csv` reúne as médias diárias. A validação
  recalcula o número de horas e a média para cada ano, dia, receptor e grupo.
  A tolerância relativa de 0,001% acomoda o arredondamento dos dois arquivos.
  Ao desativar a média diária no `run_rline.sh` isolado, uma publicação
  bem-sucedida retira o CSV diário anterior associado à mesma saída horária.
- `receptores.csv` traz uma linha por receptor com a média do período,
  diferença, razão, posição em metros e indicação de receptor sobre a pista.
  Casos com `georreferencia` incluem também leste, norte e EPSG.
- `mapas/` contém o [atlas, o HTML e as camadas para QGIS](MAPAS.md).
  O pós-processamento de casos geográficos inclui esses arquivos no manifesto
  da rodada, tanto na execução individual quanto no lote.
- `rodada-manifest.json` reúne os hashes dos controles, meteorologia, resultados,
  tabelas e gráficos do caso. Os caminhos relativos permitem verificar uma cópia.
  Para o pipeline canônico use o layout padrão com as subpastas sob `Caso_Pipeline`.
  Execute `python scripts/teste_casos.py --exigir-manifesto Caso_Pipeline` para
  conferir uma rodada canônica nova. O comando também aceita o caminho da cópia.
  Quando as pastas de saída são distribuídas, consulte os manifests em `logs/`.
- `resumo.txt` compara a grade inteira, os receptores sobre a pista e os
  receptores fora dela. Cada linha informa a contagem de receptores, a média
  das diferenças AERMOD − RLINE e o erro absoluto médio em µg/m³.
- `build/reports/quality-summary.json`: contrato do painel; valores ausentes
  permanecem `null`, acompanhados da limitação correspondente.
- `build/reports/campo/` recebe a comparação com medições dos três experimentos
  após `make field-report`.

A comparação exige integridade estrutural. Os
resultados científicos devem ser interpretados conforme
[`VALIDACAO_CIENTIFICA.md`](VALIDACAO_CIENTIFICA.md).

## Builds e patches do RLINE

`RLINE_v1_2.Source/v1_2/` permanece como snapshot upstream. Antes de preparar
uma variante corrigida, `make rline-release` ou `make rline-debug` executa
`sha256sum --check --strict patches/rline-v1.2/UPSTREAM_SHA256.txt`. Os oito
patches são aplicados, sem fuzz, somente a uma cópia em `build/`:

| Patch | Correção principal |
|---|---|
| `0001` | inicializa e valida a velocidade efetiva antes de `sigmaz` |
| `0002` | remove a singularidade geométrica para vento paralelo e trata convergência/alocação |
| `0003` | usa índice explícito na via deprimida e inicializa o limite analítico |
| `0004` | valida meteorologia, I/O e recursos críticos |
| `0005` | valida o arquivo de controle e suas opções |
| `0006` | valida fontes e receptores; rejeita fonte nula e segunda barreira não implementada |
| `0007` | verifica escrita/fechamento das saídas e alocações das médias diárias |
| `0008` | amplia os caminhos de entrada e saída aceitos pelo RLINE |

Cada build corrigido inclui `BUILD-INFO.txt` com variante, flags, compilador e
checksums do executável e dos patches. O build debug usa, entre outras opções,
`-fcheck=all`, `-finit-real=snan` e
`-ffpe-trap=invalid,zero,overflow`.

## Execução transacional

Os wrappers `run_aermet.sh`, `run_aermod.sh`, `run_rline.sh`, `run_caso.sh` e
`run_pipeline.sh` compartilham `scripts/lib/run_common.sh`. Eles:

- normalizam caminhos absolutos ou relativos à raiz;
- adquirem um lock não bloqueante por componente e destino;
- copiam entradas para um workspace exclusivo ao lado do destino;
- removem do workspace saídas potencialmente antigas;
- executam cada comando em um novo grupo de processos;
- aplicam timeout, `TERM`, período de graça e `KILL` ao grupo inteiro;
- validam exit code, assinatura e estrutura mínima dos artefatos;
- copiam cada saída validada para um temporário no filesystem do destino e
  substituem cada arquivo atomicamente;
- mantêm backups até o manifesto ser gravado e revertem o conjunto quando a
  publicação ou o manifesto falha;
- geram log e manifesto JSON exclusivos em `<destino>/logs/`.

Uma publicação com vários caminhos não é um único snapshot atômico: leitores
sem lock podem observar substituições intermediárias. Os locks serializam os
escritores, e falhas tratadas são revertidas; `SIGKILL` e falha de energia não
são uma transação durável com journal.

O manifesto usa `schema_version: 1` e registra commit/estado do Git, duração,
exit codes, timeout, checksum do executável, inputs, outputs e log. Os timeouts
podem ser ajustados por `RUN_TIMEOUT_SECONDS` ou pelas variáveis específicas
`AERMET_TIMEOUT_SECONDS`, `AERMOD_TIMEOUT_SECONDS` e
`RLINE_TIMEOUT_SECONDS`. Os wrappers isolados usam 1800 s por comando de modelo;
`run_pipeline.sh` e `run_caso.sh` usam 7200 s por etapa. O lote
`run_todos_casos.sh` usa um orçamento agregado de 21600 s e execução sequencial
por padrão; `MAX_PARALLEL_CASES` habilita paralelismo limitado.

As assinaturas abaixo indicam a ordem dos argumentos. Colchetes marcam
argumentos opcionais. Para comandos prontos, use o [tutorial](PRIMEIROS_PASSOS.md).

```text
bash scripts/run_aermet.sh [dir_dados] [bin_aermet]
bash scripts/run_aermod.sh [dir_rodada] [bin_aermod] [control.inp] [dir_meteorologia]
bash scripts/run_rline.sh [dir_rodada] [bin_rline] [arquivo.sfc]
bash scripts/run_caso.sh <dir_caso> [transecto_x] [diretorio_de_logs]
```

Sem argumentos de binário, os três primeiros wrappers selecionam os executáveis
de `build/`, e o RLINE selecionado é a variante corrigida release.

## Casos parametrizados

| Caso | Rodovia | `QS` | Largura | Grade | Questão |
|---|---:|---:|---:|---:|---|
| `caso1_referencia` | 1000 m | 0,001 | 20 m | 26 x 31 | referência |
| `caso2_rodovia_curta` | 300 m | 0,001 | 20 m | 21 x 21 | trecho urbano curto |
| `caso3_emissao_alta` | 1000 m | 0,005 | 20 m | 21 x 21 | emissão cinco vezes maior |
| `caso4_rodovia_larga` | 1000 m | 0,001 | 40 m | 21 x 21 | largura duas vezes maior |

Os resultados versionados abaixo pertencem ao fluxo histórico com o RLINE
original. Eles são preservados como baseline; uma execução nova dos wrappers
usa o RLINE corrigido e deve ser identificada por seu manifesto.

| Caso | máx. AERMOD (µg/m³) | máx. RLINE original (µg/m³) | R²(log) no trecho | razão mediana AERMOD/RLINE |
|---|---:|---:|---:|---:|
| caso 1 | 48 966,6 | 154 045,2 | 0,9584 | 0,643 |
| caso 2 | 48 378,6 | 150 076,9 | 0,9790 | 0,499 |
| caso 3 | 244 833,0 | 770 226,2 | 0,9638 | 0,581 |
| caso 4 | 90 142,0 | 256 727,6 | 0,9551 | 0,608 |

## Verificação T1-T8

`python3 scripts/teste_casos.py` procura `casos/*/config.json`.
Um caso sem resultado também aparece. Para outra pasta, passe o caminho explicitamente.

| Teste | Contrato atual |
|---|---|
| T1 | relatório AERMOD concluído, zero erros fatais, horas, grade e receptores completos |
| T2 | RLINE com todos os receptores e exatamente todos os períodos esperados |
| T3 | merge AERMOD/RLINE bijetivo e completo (`one_to_one`) |
| T4 | concentrações finitas e não negativas; zeros são contabilizados |
| T5 | informação: correlação e R² em log, com número de pares positivos |
| T6 | informação: FB, NMSE e FAC2 |
| T7 | informação: mediana e percentil 95 do erro log absoluto |
| T8 | informação: FB dos 25 maiores valores e concordância/discordância de zeros |

Somente T1–T4 são gates estruturais. T5–T8 caracterizam a intercomparação entre
modelos e não têm limiar de aprovação pós-hoc. A política versionada está em
`rline_pipeline/policies/validation-policy-v1.json`.

## Regressão EPA

A regressão científica executa cada caso em diretório temporário, compara todas
as chaves e colunas de concentração com os arquivos golden e nunca substitui os
goldens. As variantes corrigida e original são executadas duas vezes por padrão;
a original é diagnóstica, enquanto a aprovação exige que todas as repetições da
corrigida permaneçam determinísticas e dentro dos limites.

| Caso | máxima diferença relativa observada | limite |
|---|---:|---:|
| Example Case | 1,789152% | 1,9% |
| CALTRANS | 0,523329% | 0,55% |
| Idaho Falls | 0,088408% | 0,095% |
| Raleigh | 0,314472% | 0,33% |

Todos os valores observados estão dentro dos limites documentados em
`scripts/scientific_regression.py`.

## Integração contínua

- `.github/workflows/ci.yml`: em push, pull request e execução manual, roda a
  suíte rápida, exige pelo menos 90% de cobertura de linhas, verifica Ruff e
  Bash e recompila os modelos. Executa o exemplo inicial, a via curva e o
  caso de Copacabana. Confere os manifestos e testa o mapa no Chrome.
- `.github/workflows/scientific-regression.yml`: semanal e manual, cria um
  worktree isolado, executa a regressão completa com `RUN_FULL_PIPELINE=1`,
  verifica que resultados versionados não mudaram e publica apenas diagnósticos.

## Estrutura principal

```text
Makefile                         builds e alvos de verificação
pyproject.toml                   pacote e dependências Python
rline_pipeline/                  schema, geração, parsing, análise e gráficos
scripts/                         wrappers e interfaces de linha de comando
scripts/lib/run_common.sh        locks, timeout, publicação, logs e manifestos
patches/rline-v1.2/              checksums, oito patches e build corrigido
tests/                           testes rápidos e fixtures
.github/workflows/               CI rápida e regressão científica
Caso_Pipeline/                   pipeline canônico
casos/                           quatro cenários parametrizados
RLINE_v1_2.Source/v1_2/          snapshot original do RLINE
RLINE_v1_2.Example_Cases/        Example Case e golden
RLINE_v1_2.Evaluation_Data/      CALTRANS, Idaho Falls e Raleigh
dados/brasil/copacabana/         recorte de dados brasileiros
build/                           artefatos locais ignorados pelo Git
```

## Fontes primárias

- [EPA — Preferred and Recommended Air Quality Models](https://www.epa.gov/scram/air-quality-dispersion-modeling-preferred-and-recommended-models)
- [EPA — 2024 Appendix W Final Rule](https://www.epa.gov/scram/2024-appendix-w-final-rule)
- [EPA HERO — artigo original do RLINE](https://hero.epa.gov/reference/2329610/)
- [EPA — Meteorological Guidance](https://www.epa.gov/scram/air-modeling-meteorological-guidance)
