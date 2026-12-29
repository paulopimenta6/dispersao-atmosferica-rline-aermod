# Mapas de concentração e emissões

## Veja o primeiro mapa

Na raiz do projeto, ative o ambiente Python dos [primeiros passos](PRIMEIROS_PASSOS.md).
O instalador do projeto já inclui as bibliotecas de mapas. Em um ambiente anterior,
instale o complemento com `python -m pip install -e '.[geo]'`.

```bash
make geo-example
```

Abra `build/reports/exemplo-geo/mapas/mapa.html` no navegador. O exemplo
reaproveita 120 horas e 806 receptores do caso de referência. A localização no
Brasil é **ilustrativa**. Os dados são sintéticos e a via desenhada é fictícia.
Para trabalhar com uma estação brasileira e um trecho inventariado, siga o
[exemplo de Copacabana](BRASIL.md).

1. Escolha **Ruas**, **Satélite** ou **Sem fundo**. Ajuste a opacidade para enxergar a base.
2. Selecione uma variável e clique em uma célula para ler o valor e a posição
   do receptor central. Passe o cursor na linha verde para ver a emissão por trecho.
3. Selecione **RLINE · evolução horária**. Mova a barra de tempo ou clique em
   **Reproduzir**. A seta aponta para onde o vento sopra. O ângulo indica de onde vem.
4. Abra **Atlas PDF** para consultar os mapas, a superfície 3D, as emissões e o vento.

O navegador usa internet para carregar Leaflet, ruas do OpenStreetMap e imagens
Esri. Para consulta local sem conexão, use o PDF, os PNGs ou o QGIS. Ao copiar o
HTML, leve a pasta `mapas` inteira para preservar os links.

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

Abra `build/examples/via-geo/mapas/mapa.html`. O importador usa o primeiro
vértice como origem, arredonda os deslocamentos ao milímetro e cria a grade
de 30 receptores. A margem mínima e o passo estão em metros. Cada par de
vértices consecutivos gera uma fonte em cada modelo. Os trechos compartilham
a largura e os fatores de emissão do arquivo indicado por `--modelo`.

Para substituir a via, use um eixo em GeoJSON, Shapefile com projeção,
GeoPackage ou extrato local do OpenStreetMap (`.osm` ou `.osm.pbf`).
Selecione uma linha contínua. Para várias feições, informe `--feicao 0`
para a primeira, `--feicao 1` para a segunda e assim por diante. Use
`--camada nome` para escolher uma camada interna. Em extratos OSM a camada
padrão é `lines`. Confira a feição no QGIS antes de usar a geometria.
O importador usa as dimensões horizontais e as fontes ao nível do solo.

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

Depois de alterar a configuração, regenere o caso com
`python scripts/gerar_caso.py caminho/config.json` e execute-o novamente.
As entradas dos modelos e o arquivo de metadados controlam a invalidação
das saídas anteriores.

## Sobreponha camadas de contexto

Para exportar uma rodada já processada em outra pasta, use o comando abaixo.
Troque os caminhos pelos arquivos locais desejados. Cada `--camada` é opcional.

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

Arraste `caso.gpkg`, `estatisticas.tif` e `horas.tif` para a janela do QGIS.
Selecione a camada dos receptores e a da rodovia. Na simbologia do raster,
escolha uma banda e uma escala de pseudocor. Cada pixel tem um receptor no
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
