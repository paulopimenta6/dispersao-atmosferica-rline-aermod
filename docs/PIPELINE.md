# Da meteorologia à concentração: entendendo o pipeline

[Índice](README.md) · [Instalação](PRIMEIROS_PASSOS.md) · [Resultados](RESULTADOS.md) · [Ajuda](AJUDA.md)

> O roteiro foi executado e verificado em uma cópia independente. Veja o [caderno de execução](NOTAS_DE_EXECUCAO.md) e a [lista de scripts](SCRIPTS.md).

Imagine uma estrada por onde passam veículos. Eles liberam poluentes, e o vento transporta esse material. A concentração no ar depende de quanto é emitido, das características da atmosfera e de onde estamos em relação à estrada.

Neste capítulo, vamos seguir os dados desde sua preparação até os gráficos. O objetivo é compreender cada programa, e não apenas copiar comandos.

## 1. Nossa pequena experiência

Vamos representar uma estrada fictícia de **200 m**, com 20 m de largura, durante 24 horas. Queremos calcular a concentração em 25 pontos, espaçados de 50 m. Cada ponto de cálculo recebe o nome de **receptor**. Ele não é necessariamente um sensor existente na cidade.

```text
Y (m)
 100     •     •     •     •     •
  50     •     •     •     •     •
   0     •─────•─────●─────•─────•  estrada
 -50     •     •     •     •     •
-100     •     •     •     •     •
         0    50   100   150   200   X (m)
```

O ponto central (100, 0) está sobre o eixo da via. As medidas de vento e emissão deste exercício são sintéticas, ou seja, foram criadas para praticar. Não representam uma cidade real.

## 2. Veja o caminho completo

```mermaid
flowchart TD
    MET["Meteorologia bruta: ONSITE.MET"] --> QA["AERMET Stage 1: controle de qualidade"]
    QA --> QAOUT["ONSITE_QAOUT.TXT"]
    QAOUT --> PREP["AERMET Stage 2: preparação meteorológica"]
    PREP --> SFC["ONSITE.SFC"]
    PREP --> PFL["ONSITE.PFL"]
    CONFIG["config.json: fonte, emissão e receptores"] --> G["geração das entradas dos modelos"]
    G --> AIN["RLINE_TEST.INP"]
    G --> RIN["Controle, fontes e receptores do RLINE"]
    SFC --> A["AERMOD: fonte RLINE"]
    PFL --> A
    AIN --> A
    SFC --> R["RLINE v1.2 standalone"]
    RIN --> R
    A --> AO["CONC_PLOT.PLT: média do período"]
    R --> RO["CSV: valores horários e médias diárias"]
    AO --> POST["Python: validação, agregação e comparação"]
    RO --> POST
    POST --> OUT["Tabelas, gráficos, resumo e manifesto"]
    POST --> MAP["Mapas, quando georreferenciado"]
```

A preparação da meteorologia e da geometria acontece antes da modelagem. Os dois modelos recebem a mesma situação física. Eles são executados separadamente (a automação executa AERMOD e depois RLINE); um **não** precisa da concentração calculada pelo outro.

| Etapa | Programa | Pergunta que responde |
|---|---|---|
| Preparação | Python | Onde está a estrada, quanto emite, onde calcular a concentração? |
| Pré-processamento | AERMET | Quais dados meteorológicos estão disponíveis e em formato apropriado? |
| Processamento | AERMOD com fonte RLINE e RLINE standalone | Qual a contribuição calculada da via nos receptores? |
| Pós-processamento | Python | Como reunir, comparar, examinar e visualizar os resultados? |
| Verificação | Validador | Os arquivos e os resultados são coerentes com a rodada? |

## 3. Preparar o ambiente (uma vez)

Use Linux ou Ubuntu no WSL 2; Python 3.11 ou superior. A [instalação detalhada](PRIMEIROS_PASSOS.md#2-instalar-os-pré-requisitos) mostra como baixar o repositório, criar o ambiente virtual e instalar suas bibliotecas.

Se já fez a instalação e está na pasta do projeto (a que contém README.md e Makefile), ative o ambiente e compile, caso os executáveis ainda não existam:

```bash
source .venv/bin/activate
make models
```

A compilação constrói os executáveis a partir dos códigos-fonte, sob build/. São usados AERMET e AERMOD v26135 e o RLINE v1.2 corrigido. A versão original do RLINE também é compilada para reprodução.

**Confira antes de avançar:**

```bash
ls -lh build/aermet/aermet \
  build/aermod/aermod \
  build/rline-patched/RLINEv1_2_patched.x
```

Se um deles faltar ou a compilação falhar, consulte [Ajuda](AJUDA.md). Não use os binários históricos por engano.

**Nota da execução:** o diagnóstico detectou um gfortran ausente e a instalação só avançou após disponibilizar o compilador. Com o ambiente preparado, os quatro executáveis foram compilados sem modificar os fontes versionados. Consulte também as [observações sobre cache e ambiente virtual](NOTAS_DE_EXECUCAO.md#preparação-e-dificuldades-encontradas).

## 4. Preparar os dados da simulação

**O que entra?** O cenário fictício já definido pelo projeto. O gerador cria o vento, a temperatura, a estrada, os receptores e os arquivos de controle dos modelos.

Na raiz do projeto, com o ambiente Python ativo, digite:

```bash
python scripts/gerar_dados_exemplo.py --name meu-primeiro-teste
```

Escolha outro nome se a pasta já existir. Para o restante do capítulo, mantenha o mesmo nome usado nesse comando. Não há necessidade de substituir o exemplo anterior.

Agora há duas pastas dentro de build/examples/meu-primeiro-teste/:

```text
meu-primeiro-teste/
├── EXECUCAO.md
├── example-manifest.json
├── meteorology/
│   ├── ONSITE.MET
│   ├── ONSITE_S1.INP
│   ├── ONSITE_S2.INP
│   └── synthetic-data-qa.json
└── case/
    ├── config.json
    ├── controles_aermod/RLINE_TEST.INP
    └── rodada_rline/
        ├── Line_Source_Inputs.txt
        ├── Source_Road.txt
        └── Receptor_Road.txt
```

**O que significam os arquivos?**

- config.json: descreve o caso, inclusive a emissão, a geometria da via e a grade.
- ONSITE.MET: dados meteorológicos horários no formato de leitura do AERMET.
- ONSITE_S1.INP e ONSITE_S2.INP: instruções de cada estágio do pré-processador.
- RLINE_TEST.INP: arquivo que diz ao AERMOD como modelar a situação.
- Source_Road.txt: localização e emissão das fontes viárias para o RLINE standalone.
- Receptor_Road.txt: posições de cálculo do RLINE.
- Line_Source_Inputs.txt: as instruções do RLINE, inclusive os nomes dos demais arquivos necessários.

Abra a configuração e veja a meteorologia prevista:

```bash
cat build/examples/meu-primeiro-teste/case/config.json
cat build/examples/meu-primeiro-teste/meteorology/synthetic-data-qa.json
```

O exemplo tem 24 horas e 25 receptores. Até aqui você ainda não calculou nenhuma concentração.

### Um cuidado com as unidades de emissão

O AERMOD recebe a emissão por área, qs (gramas por segundo por metro quadrado). O RLINE standalone recebe a emissão por comprimento de via (gramas por segundo por metro). Na configuração padrão:

```text
qs = 0,001 g/(s·m²)
largura = 20 m
emissão por comprimento = qs × largura = 0,020 g/(s·m)
```

Assim os dois modelos representam a mesma emissão linear. Se usar o parâmetro opcional emis_fator, ele substitui o cálculo apenas no RLINE. Confira a equivalência antes de comparar os modelos. Veja os [formatos de entrada](FORMATOS_DE_ENTRADA.md).

## 5. Pré-processamento meteorológico: AERMET

**Por que esta etapa existe?** Dados de vento e temperatura, sozinhos, não são automaticamente entradas de um modelo de dispersão. O AERMET verifica e prepara informações meteorológicas no formato utilizado pelos modelos.

Neste caso o AERMET funciona em dois estágios:

| Estágio | O que recebe | O que produz |
|---|---|---|
| 1: qualidade | ONSITE.MET e ONSITE_S1.INP | ONSITE_QAOUT.TXT e relatório de verificação |
| 2: preparação | ONSITE_QAOUT.TXT e ONSITE_S2.INP | ONSITE.SFC, ONSITE.PFL e relatório |

O arquivo SFC reúne informações meteorológicas de superfície e parâmetros relevantes para a dispersão. O PFL contém informações do perfil vertical. O AERMOD usa ambos; o RLINE standalone usa o SFC.

**Execute os dois estágios com um único comando:**

```bash
bash scripts/run_aermet.sh build/examples/meu-primeiro-teste/meteorology
```

**Confira:** procure a mensagem "AERMET OK: ONSITE.SFC e ONSITE.PFL publicados". Verifique se os arquivos existem e não estão vazios:

```bash
ls -lh build/examples/meu-primeiro-teste/meteorology/ONSITE.SFC \
  build/examples/meu-primeiro-teste/meteorology/ONSITE.PFL
```

**Nota da execução:** os dois estágios terminaram em cerca de 0,6 s e produziram ONSITE.SFC (4.346 bytes) e ONSITE.PFL (4.896 bytes) neste teste. Não use tamanho exato como critério universal, pois ele depende do período e da configuração.

O próximo estágio só deve começar se a preparação terminou corretamente. Se houver erro, consulte os relatórios e os logs. Para usar meteorologia própria, será preciso adequar o formato de leitura, o período, as unidades e os parâmetros da superfície; veja [Formatos de entrada](FORMATOS_DE_ENTRADA.md#3-controles-aermet).

## 6. Processamento: calcular as concentrações

Os modelos não medem a qualidade do ar. Eles estimam a concentração associada às fontes que descrevemos e às condições da atmosfera.

### AERMOD v26135 com fonte RLINE

Lê RLINE_TEST.INP, ONSITE.SFC e ONSITE.PFL. A opção PERIOD solicita a média de todo o período simulado neste exercício. O resultado principal é CONC_PLOT.PLT, com 25 receptores. O relatório RLINE_TEST.out traz o registro e os avisos.

### RLINE v1.2 standalone

Lê Line_Source_Inputs.txt, Source_Road.txt, Receptor_Road.txt e a mesma meteorologia ONSITE.SFC. O programa calcula valores de concentração em cada receptor e hora; a configuração do exercício também gera médias diárias.

São duas implementações diferentes de modelagem de fontes viárias, não o mesmo programa com dois nomes. Não se espera que todos os valores coincidam.

### Execute os dois de forma integrada

O script `run_caso.sh` chama os dois programas e o pós-processamento. Para entender o que ocorre nos bastidores: primeiro chama `run_aermod.sh`, depois `run_rline.sh` e por fim `postprocess_caso.py`. Os modelos são executáveis Fortran. O Bash organiza a rodada e o Python prepara e interpreta os resultados. Confira a [lista de scripts](SCRIPTS.md) para entender suas funções. Indique explicitamente a pasta meteorológica; omitir essa indicação permite que o script procure por padrão os dados do caso canônico.

```bash
DIR_DADOS_AERMET=build/examples/meu-primeiro-teste/meteorology \
  bash scripts/run_caso.sh build/examples/meu-primeiro-teste/case
```

O script prepara uma área temporária isolada, usa os executáveis compilados, valida as novas saídas e publica o conjunto após as verificações. **Confira:** procure "CASO CONCLUIDO E PUBLICADO". Guarde o caminho informado em "Log exclusivo".

Não é necessário executar novamente o pós-processamento para obter os gráficos: ele já foi feito por esse comando. A rodada pequena foi concluída em cerca de 5,6 s nesta máquina, além da geração, compilação e preparação meteorológica.

## 7. Pós-processamento: transformar arquivos em informação

Nesta etapa o pacote Python lê e confere os resultados. Para comparar os modelos, precisamos usar o mesmo receptor, período e unidade.

O AERMOD fornece a concentração média do período. Como o RLINE fornece concentrações por hora, o pós-processador calcula a média das 24 horas de cada receptor. Se C₁, C₂, …, C₂₄ são os valores horários naquele ponto, a média é (C₁ + C₂ + … + C₂₄)/24.

Por exemplo, se em quatro horas fictícias o RLINE calcula 10, 20, 30 e 40 µg/m³, a média é 25 µg/m³. Não se deve comparar essas quatro horas separadamente com uma média do AERMOD.

A rotina verifica os dados temporais e espaciais, calcula a média do RLINE, associa os pares por coordenadas, calcula diferenças e razões e gera os gráficos. O código está principalmente em parsing.py, analysis.py e plotting.py, na pasta rline_pipeline/. A entrada de linha de comando é scripts/postprocess_caso.py.

**Abra os resultados:**

```bash
cat build/examples/meu-primeiro-teste/case/resumo.txt
head -n 6 build/examples/meu-primeiro-teste/case/receptores.csv
ls build/examples/meu-primeiro-teste/case/graficos
```

| Arquivo (relativo a case/) | Como interpretar |
|---|---|
| rodada_aermod/CONC_PLOT.PLT | Média AERMOD do período, por receptor |
| rodada_aermod/RLINE_TEST.out | Relatório de execução AERMOD |
| rodada_rline/Output_Road_Numerical.csv | Concentrações horárias RLINE |
| rodada_rline/Output_Road_Numerical_DailyAve.csv | Médias diárias RLINE |
| rodada_rline/avisos.txt | Avisos da rodada RLINE |
| receptores.csv | Médias dos modelos, diferença e razão para cada receptor |
| resumo.txt | Picos, estatísticas e avisos |
| graficos/conc_periodo_rline.png | Mapa AERMOD e perfil comparativo de concentração (apesar do nome) |
| graficos/conc_aermod_vs_rline.png | Diferença espacial, comparação em escala logarítmica e razão |
| rodada-manifest.json | Registro de integridade de entradas e saídas da rodada |
| mapas/ | Atlas e camadas geográficas, se o caso possuir georreferência |

As concentrações estão em µg/m³. No arquivo receptores.csv, se AERMOD = 20 e RLINE = 25 µg/m³, a diferença AERMOD − RLINE é −5 µg/m³; a razão AERMOD/RLINE é 0,8. Isso significa que, nesse ponto fictício, o AERMOD estimou 80% da média RLINE. Quando RLINE = 0, a razão não é definida.

Não devemos concluir que um modelo "está certo" apenas por ser parecido com o outro. O guia [Resultados](RESULTADOS.md) aprofunda esse assunto, usando os gráficos da primeira rodada.

## 8. Verificação: como saber se a simulação terminou corretamente?

```bash
python scripts/teste_casos.py --exigir-manifesto build/examples/meu-primeiro-teste/case
```

Para o exemplo de 24 horas e 25 receptores, espere:

- 25 receptores e 24 horas válidas;
- 600 registros horários do RLINE (25 × 24), excluídos os cabeçalhos;
- 25 médias diárias e 25 pares de médias do período;
- T1 a T4 com PASS; T5 a T8 exibem estatísticas com INFO;
- confirmação de integridade da rodada, quando os arquivos correspondem aos hashes registrados.

**Nota da execução:** observei exatamente os 600 registros e todos os 25 pares de receptores, com T1–T4 aprovados. Os dois PNGs obtidos coincidiram byte por byte com os exemplos da documentação. Os avisos, porém, continuaram presentes; [leia o caderno de execução](NOTAS_DE_EXECUCAO.md#leia-o-que-realmente-saiu) para saber quais.

O manifesto é como uma lista de identificação dos arquivos da rodada: ao mudarmos o conteúdo de um arquivo, o seu código de verificação pode mudar. Assim podemos conferir se estamos lendo os resultados daquela execução.

**Integridade não é validade científica.** Também examine os avisos do AERMET, AERMOD e RLINE. Um alerta de convergência, por exemplo, precisa ser investigado. A concordância estatística entre dois modelos não comprova que ambos reproduzem concentrações reais. Para uma avaliação ambiental, precisamos de informações de emissão e meteorologia adequadas, observações independentes e análise das fontes não representadas. Consulte a [política de validação científica](VALIDACAO_CIENTIFICA.md).

## 9. Escolha a próxima experiência

1. [Reduzir a emissão pela metade](MEU_CASO.md): alterar apenas a emissão e manter meteorologia e grade.
2. [Usar mapas e QGIS](MAPAS.md): introduzir localização geográfica e entender as camadas. Veja também [como as concentrações ficam georreferenciadas](#como-transformar-os-receptores-em-um-mapa).
3. [Copacabana](BRASIL.md): estudar a contribuição de um trecho viário para CO com dados brasileiros. A estação mede CO ambiente, não apenas a contribuição daquela via; a diferença não é, por si só, um erro de previsão do modelo.

### Como transformar os receptores em um mapa

A grade didática tem X e Y em metros, mas não sabemos em que lugar do mundo está sua origem. Para colocá-la em um mapa precisamos de um sistema de coordenadas projetadas em metros (indicado pelo código EPSG) e da posição da origem local nesse sistema. O projeto associa a via e os receptores às coordenadas projetadas e também exporta geometrias para uso em sistemas de informação geográfica.

```text
via e receptores (X, Y em metros) + sistema espacial + origem
                          ↓
           coordenadas georreferenciadas
                          ↓
               concentração por receptor
                          ↓
         mapas, GeoJSON, GeoPackage e GeoTIFF
```

Em simulações georreferenciadas, o pós-processador produz arquivos na pasta `mapas/`: atlas, mapa interativo, camadas vetoriais e rasters com estatísticas e série horária do RLINE. No [exemplo brasileiro](BRASIL.md), abra `build/examples/copacabana/case/mapas/mapa.html` ou `atlas.pdf`. As tabelas de receptores são o ponto de partida da análise.

Uma cor preenchendo a área entre os receptores não é uma medição naquele lugar. A resolução da grade limita a interpretação; informe o espaçamento, as unidades e que os valores resultam de modelagem. Consulte [Mapas](MAPAS.md) para importar a geometria de uma via e usar QGIS.

### Para aprofundar: a outra rota do projeto

O caso canônico de Caso_Pipeline/ representa cinco dias (120 h) e 806 receptores. O script run_pipeline.sh gera nova meteorologia, chama AERMET, AERMOD e RLINE e produz a comparação; run_todos_casos.sh executa os quatro casos de referência. Esses comandos **podem substituir resultados versionados**. Reproduza-os apenas em cópia separada, seguindo o [guia técnico](GUIA_PROJETO.md#rodadas-em-cópia-separada) e o [guia do pipeline canônico](../GUIA_PIPELINE_AERMET_AERMOD_RLINE.md).

Para a primeira leitura, fique no caso pequeno: ele percorre as mesmas grandes etapas com menos arquivos e menor volume de dados. Preserve suas rodadas importantes fora de build/ antes de qualquer limpeza. O comando make clean apaga todo o diretório build/, inclusive exemplos, mapas e relatórios.

**Você chegou ao fim:** sabe de onde vêm os dados, como o pré-processador os transforma, como os dois modelos os utilizam e como o Python apresenta e verifica as concentrações.
