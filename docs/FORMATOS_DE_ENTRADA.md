# Formatos de entrada

[Índice](README.md) · [Primeira execução](PRIMEIROS_PASSOS.md) · [Criar um caso passo a passo](MEU_CASO.md)

## O que preciso fornecer?

| Sua situação | O que preparar | O que o programa gera |
|---|---|---|
| Estou aprendendo | Um nome para [o exemplo sintético](PRIMEIROS_PASSOS.md#6-criar-o-primeiro-exemplo) | Configuração, observações fictícias e controles |
| Quero alterar a emissão | Uma cópia de `config.json` e a meteorologia correspondente | Entradas dos dois modelos |
| Tenho a linha de uma via | Arquivo geográfico e um JSON modelo com parâmetros físicos | [Geometria, grade e controles](MAPAS.md#importe-uma-via-e-execute-os-modelos) |
| Tenho observações meteorológicas | `ONSITE.MET` e os dois controles de leitura e preparação | `ONSITE.SFC` e `ONSITE.PFL` |
| Quero reproduzir o exemplo do Rio | [Três arquivos já incluídos](BRASIL.md) | Configuração, entradas, execução, mapas e comparação |

Use um editor de texto simples, codificação UTF-8 e **ponto** nos números
decimais. Os arquivos para os programas Fortran usam os nomes e a ordem
exigidos pelos controles. Comece pelo JSON. Ele descreve o caso, enquanto
a meteorologia vem de arquivos separados.

## 1. Entrada principal do projeto: `config.json`

O schema normativo é
`rline_pipeline/schemas/case-config-v1.schema.json`. Campos desconhecidos são
rejeitados. Todos os números devem ser finitos.

| Campo | Tipo/unidade | Regra |
|---|---|---|
| `schema_version` | inteiro | exatamente `1` |
| `nome` | string | comece com letra sem acento ou número. Depois também pode usar `_` e `-` |
| `descricao` | string | texto não vazio |
| `comprimento` | número, m | maior que zero |
| `y_rodovia` | número, m | dentro da extensão Y da grade |
| `qs` | número, g s⁻¹ m⁻² | maior que zero; usado por `SRCPARAM` |
| `width` | número, m | maior que zero |
| `emis_fator` | número ou `null`, g m⁻¹ s⁻¹ | opcional; se ausente, `qs × width` |
| `transecto_x` | número, m | sobre a rodovia e dentro da grade. Com `vertices_m`, seleciona um perfil de X constante na grade |
| `georreferencia` | objeto opcional | [EPSG, origem, indicação de dados sintéticos e vértices da via](MAPAS.md#configuração-da-grade) |
| `poluente` | texto opcional | `CO` para monóxido de carbono ou `OTHER` por padrão |
| `meteorologia` | objeto | obrigatório para `georreferencia.sintetico` igual a `false` |
| `meteorologia.estacao` | inteiro de 1 a 99999999 | código numérico ONSITE, igual ao `OS_ID` no SFC |
| `meteorologia.ano` | inteiro de 1900 a 2099 | ano civil de todos os registros do SFC |
| `meteorologia.altitude_base_m` | número, m | cota da base do perfil (`PROFBASE`), distinta da altura do sensor |
| `periodos_esperados` | inteiro | maior que zero e igual ao número de horas meteorológicas |
| `grid.xini`, `grid.yini` | número, m | origem da grade |
| `grid.xn`, `grid.yn` | inteiro | pelo menos 2; produto máximo 1.000.000 |
| `grid.xdelta`, `grid.ydelta` | número, m | maior que zero |

Sem o bloco meteorológico, os controles preservam os padrões históricos de
estação 99999, ano 1988 e base a 10 m. Para um caso como o de
[Copacabana](BRASIL.md), acrescente `"poluente": "CO"` e
`"meteorologia": {"estacao": 1, "ano": 2013, "altitude_base_m": 0}` à raiz.
Ao trocar o período, prepare também os arquivos meteorológicos correspondentes.

### Exemplo completo com 25 receptores

```json
{
  "schema_version": 1,
  "nome": "smoke-crosswind",
  "descricao": "Exemplo sintetico 24 h",
  "comprimento": 200.0,
  "y_rodovia": 0.0,
  "qs": 0.001,
  "width": 20.0,
  "grid": {
    "xini": 0.0,
    "xn": 5,
    "xdelta": 50.0,
    "yini": -100.0,
    "yn": 5,
    "ydelta": 50.0
  },
  "transecto_x": 100.0,
  "periodos_esperados": 24
}
```

### Como conferir a geometria e a emissão

- O eixo da estrada vai de (0, 0) a (200, 0) em metros. A grade começa em
  (0, −100). A última coordenada X é `xini + (xn − 1) × xdelta`, ou seja,
  `0 + 4 × 50 = 200`. Em Y a última é `−100 + 4 × 50 = 100`.
- `transecto_x = 100` seleciona o corte que passa pelo meio da via.
  Prefira um X da própria grade. Use o mesmo sistema para a via e os pontos.
- `qs × width` fornece a emissão do RLINE, neste caso
  `0.001 × 20 = 0.02` g/(m·s). Se fornecer `emis_fator`, ele substitui
  essa conta apenas no RLINE. Confira se a emissão continua equivalente.
- Se o inventário fornece g/(m·s), divida pela largura em metros para
  obter `qs`. Se fornece g/s para o trecho inteiro, divida antes pelo
  comprimento em metros. Para totais anuais, documente a distribuição
  no tempo. Veja a conta de [Copacabana](BRASIL.md#como-interpretar-os-números).

Salve o texto como `config.json` em uma pasta nova. Os arquivos gerados
ficarão ao lado dele. No [exercício de alteração da emissão](MEU_CASO.md)
o comando é `python scripts/gerar_caso.py build/examples/metade-da-emissao/config.json`.
Ele verifica a configuração e prepara o caso. A execução dos modelos vem depois.

## 2. `ONSITE.MET` do AERMET

O caso canônico usa formato `FREE`, três linhas por hora e três níveis de
torre. A ordem é fixada por `ONSITE_S1.INP`.

```text
linha 1: OSDY OSMO OSYR OSHR HT01 SA01 SW01 TT01 WD01 WS01 MHGT TSKC
linha 2:                     HT02 SA02 SW02 TT02 WD02 WS02
linha 3:                     HT03 SA03 SW03 TT03 WD03 WS03
```

| Código | Unidade | Significado |
|---|---|---|
| `OSDY OSMO OSYR OSHR` | dia, mês, ano, hora | hora no intervalo 1–24 |
| `HTnn` | m | altura do sensor |
| `SAnn` | grau | desvio-padrão da direção do vento |
| `SWnn` | m/s | desvio-padrão da velocidade vertical |
| `TTnn` | °C | temperatura |
| `WDnn` | grau desde norte | direção de origem do vento, 0–360 |
| `WSnn` | m/s | velocidade do vento |
| `MHGT` | m | altura de mistura observada |
| `TSKC` | décimos | cobertura total de nuvens |
| `PRES` | décimos de hPa | pressão da estação no exemplo de Copacabana |

O [caso brasileiro](BRASIL.md) usa uma linha por hora e um nível, na ordem
`OSDY OSMO OSYR OSHR HT01 TT01 WD01 WS01 MHGT TSKC PRES`.
Nesse caso `MHGT` é uma aproximação calculada a partir da reanálise ERA5.

### Leia uma hora do primeiro exercício

```text
1 3 88 1  10.0  36.2  0.071   1.50  177.84   2.04   211.2  3
 50.0  42.6  0.084   2.30  183.84   2.81
100.0  49.0  0.097   3.10  189.84   3.23
```

A primeira linha identifica o dia 1 de março de 1988, hora 1. A 10 m,
a temperatura é 1,50 °C e o vento vem de 177,84° com velocidade de 2,04 m/s.
As linhas seguintes correspondem à mesma hora a 50 e 100 m.
Assim, **72 linhas de dados representam 24 horas** neste formato.

O período de `ONSITE.MET`, `XDATES` nos controles AERMET e
`periodos_esperados` devem ser consistentes. Dados ausentes precisam usar os
códigos e faixas declarados no controle; não transforme ausência em zero.

## 3. Controles AERMET

- `ONSITE_S1.INP`: caminhos `REPORT`, `MESSAGES`, `DATA`, `QAOUT`, período
  `XDATES`, ordem `READ`, `FORMAT`, faixas `RANGE` e `THRESHOLD`.
- `ONSITE_S2.INP`: lê `QAOUT`; publica `ONSITE.SFC` e `ONSITE.PFL`; declara
  `XDATES`, localização, método de direção e características da superfície por período e setor.

### Como usar meteorologia própria

1. Guarde os dados brutos e anote estação, fuso, datas, alturas, unidades
   e códigos de ausência. Copie os controles de um exemplo com a mesma
   estrutura para uma pasta nova. Um CSV de outra estação exige conversão
   para as colunas declaradas em `READ`.
2. No estágio 1, confira `DATA`, datas, estação, coordenadas, ajuste de
   horário, ordem de leitura, formato, limites e altura dos sensores.
   Para uma única altura, use como referência os arquivos gerados em
   `build/examples/copacabana/meteorology/`. Adapte as hipóteses ao local.
3. No estágio 2, confira o arquivo de saída do estágio 1, as datas, a
   localização e as características da superfície. Documente a origem do
   albedo, da rugosidade e da razão de Bowen. Consulte o
   [manual do AERMET](../aermet_and_aermod/aermet_userguide.pdf).
4. Se a pasta preparada se chama `build/examples/meu-clima`, ela deve
   conter `ONSITE.MET`, `ONSITE_S1.INP` e `ONSITE_S2.INP`. Depois de criar
   esses arquivos, use `bash scripts/run_aermet.sh build/examples/meu-clima`.
5. Leia `ONSITE_S1_REPORT.TXT`, `ONSITE_S2_REPORT.RPT` e os arquivos de
   mensagens. Confira o período, registros ausentes e horários duplicados.
   Verifique `OS_ID` na primeira linha de `ONSITE.SFC` e o ano nas seguintes.
6. Inclua no JSON o bloco `meteorologia` e ajuste `periodos_esperados`.
   Gere os controles, execute a rodada indicando
   `DIR_DADOS_AERMET=build/examples/meu-clima` e valide o resultado como
   no [exercício de criação do caso](MEU_CASO.md). Se já possui SFC e PFL
   adequados, use o par da mesma rodada com os nomes esperados na mesma pasta.

O gerador de Copacabana é específico para aquele recorte. Usar uma via
geográfica ou mudar o ano no JSON não converte uma série meteorológica.

## 4. Controle AERMOD

O módulo `generation.py` deriva `controles_aermod/RLINE_TEST.INP` do JSON.

- `LOCATION ... RLINE Xb Yb Xe Ye`: segmento de rodovia;
- `SRCPARAM id QS Zinit WIDTH`: emissão areal, altura inicial e largura;
- `GRIDCART ... XYINC`: grade cartesiana;
- `SURFFILE`/`PROFFILE`: meteorologia AERMET;
- `PLOTFILE PERIOD ALL`: saída de período usada pelo parser.

O contrato atual exige `AVE=PERIOD`, `GRP=ALL`, `NETID=RCART`, o número exato de
horas e correspondência bijetiva com a grade configurada.

## 5. Entradas do RLINE standalone

### `Line_Source_Inputs.txt`

É um controle **posicional**, não um arquivo chave-valor. O projeto gera, nessa
ordem: fonte, receptores, meteorologia, saída, erro de integração, razão de
deslocamento, componente de concentração, médias diárias, saída horária,
supressão de avisos, solução analítica, algoritmos de rodovia rebaixada e uso da
largura. Preserve as linhas separadoras e aspas aceitas pelo programa.

### `Source_Road.txt`

Após três linhas de cabeçalho, cada registro contém:

```text
Group X_b Y_b Z_b X_e Y_e Z_e dCL sigmaz0 lanes Emis Hw1 dw1 Hw2 dw2 Depth Wtop Wbottom
```

Coordenadas e dimensões estão em metros. `Emis` é g m⁻¹ s⁻¹ no modo usado pelo
projeto. A fonte não pode ter comprimento nulo nem emissão negativa.

### `Receptor_Road.txt`

Após três linhas de cabeçalho, cada registro é `X Y Z` em metros. Pares X/Y
devem ser únicos. A ordem gerada varia X primeiro e depois Y; o parser não
depende dessa ordem, mas exige a mesma grade por correspondência bijetiva.

### `ONSITE.SFC`

É o arquivo de superfície produzido pelo AERMET. O parser extrai ano, mês, dia,
dia juliano e hora e rejeita calendário inconsistente, período duplicado ou
quantidade diferente de `periodos_esperados`.

## 6. Regras de segurança

- Gere experimentos com `scripts/gerar_dados_exemplo.py`. O destino padrão é
  `build/examples/`.
- Para atualizar as entradas derivadas, altere `config.json` e regenere.
- Após mudar uma entrada, gere uma nova rodada e valide seu manifesto.
- Preserve manifestos e hashes ao transportar resultados.
- Identifique dados sintéticos como testes de software ao compartilhar resultados.
