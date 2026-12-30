# Caderno de execução

[Índice](README.md) · [Pipeline](PIPELINE.md) · [Scripts](SCRIPTS.md)

Teste realizado em 30/12/2026.

A execução abaixo confirma que o roteiro didático funciona na revisão 8282d757fc09e044d50ab184c30ec8cd7aaf1e76. A rodada foi realizada em uma cópia de trabalho independente, sem alteração do código-fonte nem dos arquivos versionados. Os três modelos foram realmente compilados do código-fonte.

## Preparação e dificuldades encontradas

Ambiente: Debian 13 x86-64, Python 3.12.16, GNU Fortran 14.2.0, uv 0.12.2, NumPy 2.5.2, pandas 2.3.3 e Matplotlib 3.11.1. As bibliotecas foram instaladas usando o instalador do repositório e as versões travadas em uv.lock.

- O diagnóstico inicial identificou a falta de gfortran. A compilação não deve começar antes de o diagnóstico retornar **Ambiente básico pronto**. No ambiente isolado do teste, o compilador foi disponibilizado numa pasta local (pacotes Debian 14.2.0-19), sem privilégios administrativos. Em um Ubuntu comum, siga a instalação normal já indicada em Primeiros passos.
- A primeira instalação Python falhou porque o uv não conseguia gravar em sua pasta padrão de cache. Não era erro do projeto ou de dependência. O instalador foi repetido, indicando diretórios graváveis de cache, e retornou **No broken requirements found**. Por exemplo, se a pasta pessoal suscitasse esse erro, após ativar o ambiente virtual, defina a partir da raiz do projeto:

```bash
export UV_CACHE_DIR="$PWD/.venv/uv-cache"
export PIP_CACHE_DIR="$PWD/.venv/pip-cache"
bash .github/scripts/install-python-deps.sh
```

- Matplotlib também avisou sobre o diretório de configuração sem permissão. No teste em servidor sem interface gráfica, MPLBACKEND=Agg, MPLCONFIGDIR e XDG_CACHE_HOME foram configurados, com as pastas de cache apontando para uma pasta gravável de cache fora da cópia Git. Em um Ubuntu normal isso costuma não ser necessário. Não confunda avisos de cache de fontes com falha de simulação.
- O .gitignore da revisão testada **não inclui .venv/**. A etapa sugerida no próprio tutorial pode, portanto, aparecer no git status como `?? .venv/`, com muitos arquivos de pacotes. Nenhum deles deve ser incluído em commit. Crie o ambiente Python fora da pasta do repositório e adapte seu comando de ativação, ou mantenha a pasta .venv/ fora dos commits; excluí-la do controle de versão é uma melhoria possível de manutenção.
- O comando make model-provenance-check conferiu os 69 arquivos listados nos manifestos de origem e todos retornaram OK. A compilação de AERMET, AERMOD e RLINE original e corrigido, com make -j2 models, levou cerca de 29,2 s nesta máquina. Os quatro executáveis existiam após o build.

## Evidência do caso inicial

| Etapa | Comando executado | Resultado real | Tempo aproximado |
|---|---|---|---:|
| Geração | python scripts/gerar_dados_exemplo.py --name meu-primeiro-teste | 24 h, 25 receptores, semente 42, três níveis de meteorologia | 1,8 s |
| Pré-processamento | bash scripts/run_aermet.sh build/examples/meu-primeiro-teste/meteorology | Stage 1 e Stage 2 concluídos, SFC e PFL publicados | 0,6 s |
| Modelagem e análise | DIR_DADOS_AERMET=build/examples/meu-primeiro-teste/meteorology bash scripts/run_caso.sh build/examples/meu-primeiro-teste/case | AERMOD, RLINE e Python concluídos | 5,6 s |
| Verificação | python scripts/teste_casos.py --exigir-manifesto build/examples/meu-primeiro-teste/case | T1–T4 PASS, integridade SHA-256 confirmada | 0,7 s |

Esses tempos excluem o download e a instalação das dependências; variam conforme a máquina. O teste de documentação make docs-check também passou (3 testes).

O verificador encontrou 25 receptores × 24 horas, ou **600 registros horários**, e 25 pares de médias no período, sem valores negativos ou não finitos. Os dois PNGs produzidos coincidiram **byte por byte (SHA-256)** com docs/exemplos/perfil.png e docs/exemplos/comparacao.png da versão testada.

## Leia o que realmente saiu

| Receptor (X, Y), m | Média AERMOD (µg/m³) | Média RLINE (µg/m³) | AERMOD − RLINE (µg/m³) |
|---|---:|---:|---:|
| (100, −50) | 516,08 | 949,64 | −433,57 |
| (100, 0) | 60.864,60 | 78.572,49 | −17.707,89 |
| (100, 50) | 1.515,20 | 3.831,31 | −2.316,11 |

A maior média dos dois modelos ocorreu no receptor sobre o eixo da via (100, 0). Em ambos os lados a concentração diminuiu ao afastar-se da via, mas não simetricamente. O vento e a dispersão do cenário explicam por que não basta informar apenas a distância. Os valores altos decorrem de um exercício de emissão fictícia e não indicam poluição observada.

O validador reportou r(log) = 0,9936, r²(log) = 0,9873, FAC2 = 0,4000 e FB = −0,2975. FAC2 de 0,4 indica que apenas 10 dos 25 pares positivos estiveram dentro de um fator dois. R² elevado no espaço logarítmico e FAC2 relativamente baixo são compatíveis: padrão espacial semelhante não implica que os valores sejam próximos.

**Não ignorar os avisos:** mesmo com sucesso estrutural, o AERMOD reportou W205 (elevação da fonte padrão zero), W214 (elevação padrão dos receptores), dois W531 (campos de identificação de estação ausentes no SFC para SURFDATA e UAIRDATA) e W403 (uso de turbulência com ADJ_U* desativado). No RLINE apareceu o aviso informativo de método numérico, e o resumo esclarece que avisos individuais de proximidade foram suprimidos: isso não garante ausência de dificuldades junto à fonte. Leia os relatórios e a política de validação antes de interpretar uma aplicação real. A execução de um caso didático não certifica uso regulatório.

## Outra experiência executada: metade da emissão

Foi criada uma nova configuração em build/examples/metade-da-emissao/config.json, copiando a configuração do primeiro exemplo e alterando nome, descrição e qs de 0,001 para 0,0005 g/(s·m²). A largura de 20 m, a grade e a meteorologia foram mantidas. Não foi definido emis_fator, de modo que o RLINE recebeu 0,01 g/(s·m).

```bash
python scripts/gerar_caso.py build/examples/metade-da-emissao/config.json
DIR_DADOS_AERMET=build/examples/meu-primeiro-teste/meteorology \
  bash scripts/run_caso.sh build/examples/metade-da-emissao
python scripts/teste_casos.py --exigir-manifesto build/examples/metade-da-emissao
```

Resultado: todos os 25 receptores passaram na verificação. Ao dividir cada média nova pela média original de seu receptor, as razões ficaram aproximadamente em 0,5 para os dois modelos. Desvio máximo da razão 0,5 foi de 3,63 × 10⁻⁸ no AERMOD e 1,09 × 10⁻⁶ no RLINE. Essa é uma demonstração numérica útil da proporcionalidade da concentração em relação à taxa de emissão nesse cenário. Não é uma demonstração de que o ambiente real responda sempre dessa maneira.

## Caso brasileiro executado por Python

Com os modelos já compilados e as bibliotecas geográficas disponíveis, o teste executou:

```bash
python scripts/caso_brasil.py --saida build/examples/copacabana
python scripts/teste_casos.py --exigir-manifesto build/examples/copacabana/case
```

É a mesma automação invocada por make brasil-example. Utiliza os dados já incluídos no repositório (sem buscar novos dados) e uma pasta de saída nova. Em aproximadamente 8,1 s, produziu o caso e a comparação, e passou T1–T4, 25 receptores e 600 registros horários. Gerou comparacao.csv, comparacao.json, atlas PNG/PDF, mapa HTML, GeoPackage, GeoJSON e rasters GeoTIFF.

Para as 24 horas do dia 02/07/2013, no receptor correspondente à estação:

- CO ambiente da estação: média 228,16 µg/m³;
- contribuição estimada pelo RLINE para um trecho: média 211,06 µg/m³;
- contribuição estimada pelo AERMOD para o trecho: média do período 111,82 µg/m³.

Uma média próxima não significa que o modelo estimou adequadamente o CO da cidade. As séries horárias são distintas, o estudo não inclui fundo urbano nem todas as vias, e a meteorologia incorpora uma aproximação de reanálise. A comparação é **descritiva**, não uma validação científica da concentração ambiente.

## Limite da verificação

As três rodadas foram empacotadas, extraídas em outra pasta e conferidas novamente com o validador: 3/3 casos aprovados estruturalmente. O teste da documentação (`make docs-check`) passou na revisão original. Não foram executados o caso histórico de 120 h, a regressão EPA completa ou toda a suíte de testes. Confira a [política de validação](VALIDACAO_CIENTIFICA.md) para entender as diferentes classes de evidência.
