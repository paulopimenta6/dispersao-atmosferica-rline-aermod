# Mapas de concentração e emissões

[Índice](README.md) · [Instalação](PRIMEIROS_PASSOS.md) · [Pipeline](PIPELINE.md#como-transformar-os-receptores-em-um-mapa) · [Ajuda com mapas](AJUDA.md#gráficos-e-mapas)

Um mapa de calor atribui uma cor ao **valor calculado no receptor central**
de cada célula. Um quadrado vermelho não significa que um sensor mediu
o mesmo valor em toda a sua área. Use a barra de cores e as unidades da
variável selecionada. A georreferência associa a via e cada receptor a um
sistema de coordenadas e permite cruzar a concentração calculada com outras
camadas espaciais. Não use o mapa sintético com localização ilustrativa como
estimativa ambiental de uma cidade real.

| O que você tem | Caminho |
|---|---|
| O projeto instalado, mas ainda sem compilar | Veja o primeiro mapa abaixo com os resultados já incluídos |
| A primeira simulação em coordenadas locais | [Posicione a grade para praticar](#posicione-a-grade-para-praticar) |
| Interesse em dados de uma cidade brasileira | [Execute Copacabana](BRASIL.md) e abra `build/examples/copacabana/case/mapas/mapa.html` |
| Uma linha de estrada em arquivo geográfico | [Importe a via](#importe-uma-via-e-execute-os-modelos) |

## Veja o primeiro mapa

Na raiz do projeto, ative o ambiente Python dos [primeiros passos](PRIMEIROS_PASSOS.md).
O instalador do projeto já inclui as bibliotecas de mapas. Se precisar, repita `bash .github/scripts/install-python-deps.sh` se faltarem bibliotecas.

```bash
make geo-example
```

Abra `build/reports/exemplo-geo/mapas/mapa.html` no navegador. O exemplo
reaproveita 120 horas e 806 receptores do caso de referência. A localização no
Brasil é **ilustrativa**. Os dados são sintéticos e a via desenhada é fictícia.
Para trabalhar com uma estação brasileira e um trecho inventariado, siga o
[exemplo de Copacabana](BRASIL.md).

Para localizar a pasta, use `xdg-open build/reports/exemplo-geo/mapas`
no Linux com interface gráfica ou
`(cd build/reports/exemplo-geo/mapas && explorer.exe .)` no Ubuntu do
Windows. Dê dois cliques no HTML. Se a tela for pequena, toque no título
**Dispersão viária** para abrir os controles.

1. Escolha **Ruas**, **Satélite** ou **Sem fundo**. Ajuste a opacidade para enxergar a base.
2. Selecione uma variável e clique em uma célula para ler o valor e a posição
   do receptor central. Passe o cursor na linha verde para ver a emissão por trecho.
3. Selecione **RLINE · evolução horária**. Mova a barra de tempo ou clique em
   **Reproduzir**. A seta aponta para onde o vento sopra. O ângulo indica de onde vem.
4. Abra **Atlas PDF** para consultar os mapas, a superfície 3D, as emissões e o vento.

**Experimente uma leitura.** Em **Variável**, escolha a média do RLINE.
Clique em um quadrado. Anote a concentração e as coordenadas mostradas
no painel. Selecione a máxima horária do RLINE. No mesmo ponto, o máximo
deve ser pelo menos igual à média. Depois escolha a diferença AERMOD − RLINE.
Um valor negativo indica uma média maior do RLINE. O cinza indica valor
indefinido quando a legenda sinaliza dados ausentes.

O navegador usa internet para carregar Leaflet, ruas do OpenStreetMap e imagens
Esri. Para consulta local sem conexão, use o PDF, os PNGs ou o QGIS. Ao copiar o
HTML, leve a pasta `mapas` inteira para preservar os links.

## Posicione a grade para praticar

A primeira simulação usa X e Y locais. Por isso, ela gera duas figuras
em `graficos/` e não cria `mapas/`. Depois de concluir o exercício, você
pode exportar seus resultados sem repetir os cálculos. Escolha uma pasta
separada. A origem abaixo é **fictícia**.

```bash
python scripts/mapas.py exportar build/examples/meu-primeiro-teste/case \
  --epsg 31983 --origem 333000 7395000 \
  --saida build/reports/meu-primeiro-mapa
```

Abra `build/reports/meu-primeiro-mapa/mapas/mapa.html`. Devem aparecer
25 receptores e 24 horas na opção de evolução horária. Essa exportação
mantém o caso original e identifica a localização como sintética.

## Importe uma via e execute os modelos

Após [preparar os binários](PRIMEIROS_PASSOS.md), experimente uma
[via fictícia de dois trechos](exemplos/via-sintetica.geojson) e meteorologia
sintética de 24 horas. Use nomes de pasta novos em cada importação.

```bash
python scripts/gerar_dados_exemplo.py --name clima-geo
bash scripts/run_aermet.sh build/examples/clima-geo/meteorology
python scripts/mapas.py importar docs/exemplos/via-sintetica.geojson \
  --modelo build/examples/clima-geo/case/config.json \
  --epsg 31983 --passo 50 --margem 40 --saida build/examples/via-geo
DIR_DADOS_AERMET=build/examples/clima-geo/meteorology \
  bash scripts/run_caso.sh build/examples/via-geo
python scripts/teste_casos.py --exigir-manifesto build/examples/via-geo
```

**Confira.** Espere 30 receptores × 24 horas, ou 720 registros horários.
No último comando o destino é `via-geo` porque o importador grava
`config.json` diretamente nessa pasta. Abra
`build/examples/via-geo/mapas/mapa.html`. O importador usa o primeiro
vértice como origem, arredonda os deslocamentos ao milímetro e cria a grade
de 30 receptores. A margem mínima e o passo estão em metros. Cada par de
vértices consecutivos gera uma fonte em cada modelo. Os trechos compartilham
a largura e os fatores de emissão do arquivo indicado por `--modelo`.

### Se a geometria vier de outro arquivo

Um **sistema de referência** informa como localizar os números das
coordenadas no planeta. Um **EPSG** é um código que identifica esse sistema.
O arquivo de entrada deve indicar o sistema original. A opção `--epsg`
identifica o sistema UTM de destino, com distâncias em metros.
O código `31983` vale para o fuso do exemplo.

Para substituir a via, use um eixo em GeoJSON, Shapefile com projeção,
GeoPackage ou extrato local do OpenStreetMap (`.osm` ou `.osm.pbf`).
Selecione uma linha contínua. Para várias feições, informe `--feicao 0`
para a primeira, `--feicao 1` para a segunda e assim por diante. Use
`--camada nome` para escolher uma camada interna. Em extratos OSM a camada
padrão é `lines`. Confira a feição no QGIS antes de usar a geometria.
O importador usa as dimensões horizontais e as fontes ao nível do solo.
No primeiro teste, copie o comando de importação acima, troque o caminho
do GeoJSON pelo seu arquivo e dê um nome novo ao destino. Troque esse nome
também na execução e na validação. Se o caminho contiver espaços, use aspas
duplas. Um passo menor cria mais receptores e aumenta o custo do cálculo.

O modo padrão identifica o exemplo como sintético. Use `--dados-reais` apenas
com geometria, emissões e meteorologia documentadas. Essa opção exige o
bloco [`meteorologia`](FORMATOS_DE_ENTRADA.md) no modelo JSON. Se já tiver
um caso com `sintetico: false`, inclua esse bloco e regenere as entradas.
O importador preserva o ano, a estação e a altitude do modelo. Use os arquivos
SFC e PFL preparados para o mesmo local e período.

## Configuração da grade

Em um caso próprio, este bloco opcional entra no primeiro nível de
`config.json`, junto de `grid`. Exemplo para SIRGAS 2000 / UTM 23S.

```json
{
  "georreferencia": {
    "epsg": 31983,
    "origem_x_m": 333000,
    "origem_y_m": 7395000,
    "sintetico": true
  }
}
```

- Use o EPSG do fuso e do hemisfério da área estudada. O programa verifica
  projeção UTM, eixos leste e norte, unidades em metros e área de uso do EPSG.
- A origem é a posição projetada do ponto local `(0, 0)`. Cada receptor fica
  em `(origem_x_m + X, origem_y_m + Y)`. Por exemplo, o ponto `(40, -20)`
  fica em `(333040, 7394980)`. A primeira célula depende de `grid.xini` e
  `grid.yini`.
- O campo opcional `vertices_m` dentro de `georreferencia` descreve a
  orientação e as curvas em pares locais `[X, Y]`. Mantenha os vértices
  dentro da grade, `comprimento` igual à soma dos trechos e `y_rodovia`
  igual ao Y inicial. Sem vértices, a via segue de X zero até `comprimento`
  no mesmo Y. O perfil de X constante pode cruzar uma curva obliquamente.
- A estação meteorológica tem localização própria. Os cabeçalhos SFC de
  CALTRANS, Idaho Falls e Raleigh repetem as mesmas coordenadas. Para localizar
  esses experimentos, é necessário confirmar a origem e a orientação de cada
  campanha. O programa nunca usa o cabeçalho como origem automática.

Antes de alterar a configuração de uma rodada importante, guarde uma cópia.
Para a via de exemplo, regenere com
`python scripts/gerar_caso.py build/examples/via-geo/config.json` e execute
outra vez os passos de simulação e validação. Mudanças nos arquivos de
entrada ou na georreferência podem apagar saídas incompatíveis.

## Sobreponha camadas de contexto

Para exportar uma rodada já processada em outra pasta, use o comando abaixo.
Os arquivos de municípios, setores, escolas, hospitais e áreas residenciais
abaixo são exemplos de nomes e não acompanham o repositório. Troque os
caminhos pelos seus arquivos e retire as linhas que não for usar. Só mantenha
a barra invertida nas linhas que continuam na seguinte.

```bash
python scripts/mapas.py exportar build/examples/via-geo \
  --saida build/reports/via-com-contexto \
  --camada municipios=dados/municipios_ibge.shp \
  --camada setores=dados/setores_ibge.gpkg \
  --camada escolas=dados/escolas.geojson \
  --camada hospitais=dados/hospitais.geojson \
  --camada residencial=dados/areas_residenciais.geojson
```

O programa reprojeta e recorta as camadas na área da grade. Cada arquivo deve
conter a camada desejada como primeira camada, com projeção identificada.
O mapa interativo permite ligar e desligar cada sobreposição. O GeoPackage
preserva os atributos. A exportação de um caso local sem `georreferencia`
exige `--epsg` e `--origem LESTE NORTE` e recebe a identificação de exemplo
sintético. O caso de origem fica disponível para verificação pelo manifesto.

## Abra os resultados no QGIS

O QGIS é opcional. Se já estiver instalado, abra um projeto vazio e
entre na pasta `mapas/` do caso escolhido.

1. Arraste `caso.gpkg` para o QGIS. Escolha as camadas `receptores` e
   `rodovia`. O GeoPackage guarda os pontos, linhas e suas tabelas.
2. Arraste `estatisticas.tif` para o projeto e coloque essa camada abaixo
   da rodovia. Um raster é uma grade de células. Cada banda guarda uma
   variável diferente para a mesma grade.
3. Abra as propriedades do raster. Em **Simbologia**, escolha a opção de
   pseudocor de banda única, selecione a banda 2 e aplique uma rampa de
   cores. Confira se o eixo da estrada aparece sobre a grade.
4. Abra a tabela de atributos de `receptores`. Compare o valor
   `rline_ug_m3` com a banda 2 no centro da célula correspondente.
5. Adicione `horas.tif` para explorar uma hora específica. Alterne a
   visibilidade dos dois rasters para ver um de cada vez.

Cada pixel tem um receptor no
centro, com a linha mais ao norte no topo. Os GeoJSON usam longitude e latitude
em WGS 84. O GeoPackage e os GeoTIFF usam o sistema projetado do caso.

| Banda de `estatisticas.tif` | Medida |
|---|---|
| 1 e 2 | Média do período AERMOD e média RLINE em µg/m³ |
| 3 | Máxima horária RLINE em µg/m³ |
| 4, 5 e 6 | Percentis 50, 95 e 98 da série horária RLINE por receptor |
| 7 e 8 | AERMOD menos RLINE e valor absoluto da diferença em µg/m³ |
| 9 | 100 × (AERMOD − RLINE) / RLINE, em %. Denominador zero gera célula sem dado |

`horas.tif` usa uma banda por hora RLINE, na ordem de `metadados.json`.
As horas vão de 1 a 24. O vento representa a referência do arquivo SFC para
aquela hora. A emissão por trecho em g/s é o produto da taxa linear pelo
comprimento. As cores em escala de raiz cúbica tornam visíveis as variações
longe da pista. As legendas e os dados conservam as unidades físicas.

O HTML indica a amostragem quando há mais de 10 mil receptores ou mais de
2 milhões de valores horários na visualização. Para análise completa, use os
GeoTIFF. A superfície 3D conecta pontos para visualização. Consulte também
`resumo.txt` e os avisos de convergência antes de interpretar os picos.
