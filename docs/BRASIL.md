# Um dia em Copacabana

[Índice](README.md) · [Instalação](PRIMEIROS_PASSOS.md) · [Pipeline](PIPELINE.md) · [Como usar o mapa](MAPAS.md)

Quanto monóxido de carbono (CO) um trecho da Rua Barata Ribeiro pode
acrescentar ao ar perto da estação de Copacabana, no Rio de Janeiro?
Este exemplo simula 2 de julho de 2013 em 25 pontos. O ponto central
coincide com a estação. A medição inclui o ar que chega de outras ruas e
fontes. Os modelos calculam apenas a parcela de um trecho.

O caso foi reproduzido no [caderno de execução](NOTAS_DE_EXECUCAO.md#caso-brasileiro-executado-por-python). O script Python prepara os dados, chama AERMET e os dois modelos, gera mapas e compara a contribuição do trecho à medição da estação. Compile os modelos antes de executá-lo.

## O que já está pronto?

| Arquivo local | O que ele representa |
|---|---|
| `dados/brasil/copacabana/estudo.json` | Uma via, os dados da estação, a emissão de CO e as hipóteses de cálculo |
| `dados/brasil/copacabana/monitorar.csv` | 24 medições horárias locais de CO e meteorologia |
| `dados/brasil/copacabana/era5.csv` | 25 instantes em horário universal para estimar as condições entre horas |

A **estação** é o local físico de medição. O **receptor central** é o
ponto de cálculo situado nas mesmas coordenadas. Os outros 24 receptores
mostram como o resultado varia ao redor desse ponto. Só o ponto central
entra na tabela de comparação com a estação.

## Execute na raiz do projeto

Siga os [primeiros passos](PRIMEIROS_PASSOS.md) até ativar o ambiente,
instalar as dependências de mapas e compilar os modelos com `make models`.
Os três arquivos do estudo já estão [no projeto](../dados/brasil/copacabana).
A simulação dispensa chamadas às fontes externas.

```bash
make brasil-example
```

Aguarde a mensagem `Relatório em` seguida do caminho para `comparacao.json`.
Depois confira a rodada.

```bash
python scripts/teste_casos.py --exigir-manifesto build/examples/copacabana/case
head -n 3 build/examples/copacabana/comparacao.csv
```

Procure 25 receptores, 24 períodos, 600 linhas de modelo e a aprovação
estrutural. Na segunda saída, aparecem os nomes das colunas e duas das
24 linhas da estação.

O comando `make brasil-example` prepara os dados, roda AERMET, AERMOD e RLINE, confere as saídas e
gera a comparação.
Cada execução usa uma pasta nova. Para repetir preservando a primeira, use
`make brasil-example BRASIL_DIR=build/examples/copacabana-02`.

Se escolher `copacabana-02`, substitua `copacabana` por esse nome
nos caminhos de saída. Mantenha a pasta de origem em `dados/brasil/`.

## Explore a pasta `build/examples/copacabana/`

| Para fazer isto | Abra este arquivo |
|---|---|
| Ver o mapa de calor e clicar no ponto central | `case/mapas/mapa.html` |
| Ver o atlas sem internet | `case/mapas/atlas.pdf` |
| Comparar as 24 horas da estação no Excel ou LibreOffice | `comparacao.csv` |
| Ler as médias, os avisos e as assinaturas SHA-256 | `comparacao.json` |
| Conferir a emissão, a grade e a estação | `case/config.json` |
| Consultar os registros enviados ao AERMET | `meteorology/ONSITE.MET` |

Para abrir a pasta no Linux com interface gráfica, execute
`xdg-open build/examples/copacabana`. No Ubuntu do Windows use
`(cd build/examples/copacabana && explorer.exe .)`.
Dentro de `case`, abra `mapas` e dê dois cliques em `mapa.html`.

![Atlas do exemplo de Copacabana. Nove painéis com médias, máximas, percentis e diferenças. A linha tracejada marca o trecho modelado.](exemplos/atlas-copacabana.png)

*Comece pelos dois painéis superiores à esquerda. Eles mostram médias do
mesmo período. Leia o número de cada legenda, pois as escalas são diferentes.
Os demais painéis destacam máximas, percentis e diferenças.*

## Compare a primeira hora com o dia inteiro

No [mapa](MAPAS.md), selecione **RLINE · evolução horária**. Compare a
leitura do centro com `rline_trecho_ug_m3` na mesma hora do CSV. A coluna
`co_ambiente_ug_m3` traz a medição convertida. A coluna `diferenca_ug_m3`
subtrai o ambiente da contribuição simulada. Um resultado negativo indica
que a medição foi maior. O AERMOD fornece apenas a média do período.

Abra `comparacao.csv` [como tabela](RESULTADOS.md#3-confirme-o-gráfico-na-tabela)
e localize a primeira linha. Neste exemplo, o horário local **00h30**
está associado a **H01** no mapa. Para conferir a leitura, selecione a
primeira hora e clique na célula central, próxima de latitude −22,9650°
e longitude −43,1805°. Uma execução com os dados incluídos produziu
os seguintes números arredondados.

| O que foi calculado | Primeira hora | Média das 24 horas |
|---|---:|---:|
| CO ambiente da estação, convertido em µg/m³ | 23,33 | 228,16 |
| CO do trecho pelo RLINE, em µg/m³ | 287,36 | 211,06 |
| CO do trecho pelo AERMOD, em µg/m³ | Sem saída horária | 111,82 |

Na primeira hora, a diferença RLINE menos ambiente é **+264,03 µg/m³**.
Na média do dia ela é **−17,10 µg/m³**. As diferenças positivas e negativas
podem se compensar. A média dos valores absolutos das diferenças horárias
foi **240,15 µg/m³**. Consulte `comparacao.json` para ler esses indicadores.

**Atenção aos sinais.** Em `comparacao.csv`, a conta é RLINE do trecho
menos CO ambiente. Em `case/receptores.csv`, a diferença é AERMOD menos
RLINE. Em ambos, confira as unidades antes de comparar. O valor em
`co_ppm` precisa de conversão para µg/m³.

O JSON da comparação registra separadamente as assinaturas dos três arquivos
de origem, do manifesto da rodada e do CSV.

## De onde vieram os dados

- **Estação AV, código 1.** Secretaria Municipal do Ambiente e Clima da
  Prefeitura do Rio de Janeiro, MonitorAr-Rio. A [consulta horária](https://services1.arcgis.com/OlP4dGNtIcnD3RYf/arcgis/rest/services/Qualidade_do_ar_dados_horarios_2011_2018/FeatureServer/2/query?where=codnum%3D1%20AND%20data%20%3E%3D%20TIMESTAMP%20%272013-07-02%2000%3A00%3A00%27%20AND%20data%20%3C%20TIMESTAMP%20%272013-07-03%2000%3A00%3A00%27&outFields=*&orderByFields=data&returnGeometry=false&f=json)
  retorna os registros 3218257 a 3218280. O arquivo [monitorar.csv](../dados/brasil/copacabana/monitorar.csv)
  preserva os identificadores e as horas locais, com temperatura em °C,
  pressão em hPa, velocidade em m/s, direção em graus e CO em ppm. Os
  [metadados municipais](https://www.arcgis.com/sharing/rest/content/items/5b1bf5c3e5114564bbf9b7a372b85e17/info/metadata/metadata.xml?format=default&output=html)
  orientam a leitura em UTC−3. O registro 00h30 representa a primeira hora
  local (H01) e 23h30 representa H24. Zeros de CO foram preservados.
- **Via e emissão.** O [inventário veicular do INEA, ano-base 2013](https://www.inea.rj.gov.br/wp-content/uploads/2019/01/Invent%C3%A1rio-de-Emiss%C3%B5es-de-Fontes-Veiculares.pdf)
  traz a Rua Barata Ribeiro, trecho 1, na tabela 10, página 82, e na tabela 25,
  página 280. O [estudo.json](../dados/brasil/copacabana/estudo.json) contém
  os extremos UTM e a estimativa de 0,71 t de CO por ano.
  SHA-256 do PDF consultado `d30e46cd4f5f030023187a2d9369fcd694ae140f6c6089b4f00707214163bc72`.
- **Atmosfera.** A [consulta ERA5 via Open-Meteo](https://archive-api.open-meteo.com/v1/archive?latitude=-22.96500373&longitude=-43.18048165&start_date=2013-07-02&end_date=2013-07-03&hourly=boundary_layer_height,cloud_cover&timezone=GMT&models=era5&cell_selection=nearest)
  usa a célula de 23° S e 43,25° O. O [era5.csv](../dados/brasil/copacabana/era5.csv)
  reúne 25 registros de hora cheia em UTC, das 03h do dia 2 às 03h do dia 3.
  A altura da camada limite e a cobertura de nuvens vêm da reanálise
  ERA5 do ECMWF/Copernicus, distribuída pelo
  [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api).
  Para cada meia hora usamos a média dos dois extremos. A altura aproxima
  `MHGT` e a nebulosidade é arredondada para décimos em `TSKC`.

## Como interpretar os números

A distância de 0,14 km no inventário é arredondada. A linha entre os
extremos mede 136,74 m. Distribuímos 710.000 g uniformemente pelos
31.536.000 segundos do ano e pelo comprimento da linha. Isso dá cerca de
0,00016465 g/(m·s) no RLINE. O AERMOD recebe esse valor dividido pela
largura de 12 m. O código mantém a massa anual mesmo com o arredondamento
da extensão publicada.

A conversão do CO ambiente segue a lei dos gases ideais com a temperatura
e a pressão de cada hora, conforme a relação entre unidades no
[guia técnico do MMA, p. 36](https://www.gov.br/mma/pt-br/centrais-de-conteudo/publicacoes/qualidade-ambiental-e-meio-ambiente-urbano/guia-tecnico-monitoramento-avaliacao-qualidade-do-ar-2026.pdf#page=36).

```text
CO em µg/m³ = CO em ppm × 28,01 × pressão em hPa × 100 / (8,314462618 × (temperatura em °C + 273,15))
```

**Limites do exemplo.** Adotamos SIRGAS 2000 / UTM 23S (EPSG 31983) para
interpretar os extremos do inventário. A tabela não especifica o datum.
Usamos uma grade de 5 × 5 com passo de 50 m, terreno plano, receptor ao
nível do solo e as opções padrão de dispersão do projeto, incluindo o modo
rural do AERMOD. Largura, sensor a 10 m, cota de base de 0 m, albedo,
razão de Bowen e rugosidade são hipóteses explícitas em `estudo.json`.
A geometria simplificada ignora prédios e o efeito das demais vias.

Na preparação do exemplo, uma grade de 50 × 30 m incluiu um receptor
sobre a pista e registrou uma integração sem convergência. Na grade
quadrada publicada, esse aviso não se repetiu. As duas grades amostram
posições diferentes. Ao mudar o espaçamento, confira novamente os avisos.

O AERMOD pode emitir W205 e W214 pelas cotas padrão e W531 pelos campos
de superfície e radiossondagem vazios. O perfil local é identificado por
`OS_ID`, que o pipeline confere junto com o ano. Consulte os
[avisos dos modelos](VALIDACAO_CIENTIFICA.md) em `case/resumo.txt`.

**A comparação é descritiva.** Um único dia, sem tráfego horário nem
concentração de fundo, não permite validar a exposição da população,
classificar a qualidade do ar ou demonstrar conformidade regulatória.
