# Meu primeiro caso com outra emissão

[Índice](README.md) · [Primeira execução](PRIMEIROS_PASSOS.md) · [Leitura dos gráficos](RESULTADOS.md)

**O que acontece se a mesma estrada emitir metade do poluente?** Vamos
manter a via, o vento, a grade e as 24 horas do primeiro exemplo. Assim,
podemos atribuir as mudanças do resultado à alteração da emissão.

Confira como as etapas se conectam no [pipeline](PIPELINE.md). A [reprodução independente do exercício](NOTAS_DE_EXECUCAO.md#outra-experiência-executada-metade-da-emissão) confirmou razões próximas de 0,5 nos mesmos receptores quando a emissão foi reduzida à metade.

## 1. Confira o ponto de partida

Termine o [primeiro exercício](PRIMEIROS_PASSOS.md), volte à raiz do projeto
e ative o ambiente. Vamos aproveitar os dois arquivos de meteorologia.

```bash
ls build/examples/meu-primeiro-teste/meteorology/ONSITE.SFC \
  build/examples/meu-primeiro-teste/meteorology/ONSITE.PFL
```

Se algum faltar, volte à [preparação da meteorologia](PRIMEIROS_PASSOS.md#7-preparar-a-meteorologia).
Para este exercício não é preciso compilar de novo.

## 2. Prepare uma pasta nova

O [arquivo de exemplo](exemplos/meia-emissao.json) já vem com a alteração.
O comando cria a pasta e só copia o arquivo se ela for nova.

```bash
mkdir build/examples/metade-da-emissao && \
  cp docs/exemplos/meia-emissao.json build/examples/metade-da-emissao/config.json
```

Se o terminal informar que o destino existe, pare e use [um nome novo](AJUDA.md#destino-existente).
Observe que aqui `config.json` fica diretamente em `metade-da-emissao/`.
É a localização desse arquivo que define a pasta do caso.

```bash
cat build/examples/metade-da-emissao/config.json
```

**A conta que o projeto faz** — `qs` é a emissão por metro quadrado de via
a cada segundo. `width` é a largura em metros. A multiplicação das duas
fornece a emissão por metro linear para o RLINE quando `emis_fator` está
ausente ou é `null`.

| Configuração | `qs` no JSON | Largura | Emissão por metro e segundo | Emissão ao longo de 200 m |
|---|---:|---:|---:|---:|
| Primeiro teste | `0.001` | 20 m | 0,02 g/(m·s) | 4 g/s |
| Nova experiência | `0.0005` | 20 m | 0,01 g/(m·s) | 2 g/s |

O campo `nome` e a descrição também mudam para identificar a experiência.
Use **ponto decimal** nos arquivos, mesmo que a sua planilha use vírgulas.

## 3. Verifique e gere as entradas

```bash
python -m json.tool --no-ensure-ascii build/examples/metade-da-emissao/config.json
```

Se o conteúdo aparecer formatado, a escrita do JSON está correta. O passo
seguinte verifica as regras do projeto e cria as entradas dos modelos.

```bash
python scripts/gerar_caso.py build/examples/metade-da-emissao/config.json
```

**Confira.** Procure `25 receptores`, `1 trecho(s)` e
`Emis RLINE = 0.01 g/m/s`. O gerador cria o controle do AERMOD e os
arquivos de fonte, receptores e controle do RLINE.

## 4. Execute e compare

```bash
DIR_DADOS_AERMET=build/examples/meu-primeiro-teste/meteorology \
  bash scripts/run_caso.sh build/examples/metade-da-emissao
```

Quando aparecer `CASO CONCLUIDO E PUBLICADO`, confira as duas rodadas juntas.

```bash
python scripts/teste_casos.py --exigir-manifesto \
  build/examples/meu-primeiro-teste/case build/examples/metade-da-emissao
```

Procure `Casos reportados: 2/2` e a aprovação estrutural. Para consultar
o receptor central nas duas tabelas, copie este comando por inteiro.

```bash
awk -F, '$1 == 100 && $2 == 0 {print FILENAME, $3, $4}' \
  build/examples/meu-primeiro-teste/case/receptores.csv \
  build/examples/metade-da-emissao/receptores.csv
```

Após o nome do arquivo aparecem as médias do AERMOD e do RLINE, nessa
ordem. Uma execução do exercício deu estes valores em µg/m³.

| Ponto (100, 0) | AERMOD | RLINE |
|---|---:|---:|
| Primeiro teste | 60.864,60 | 78.572,49 |
| Metade da emissão | 30.432,30 | 39.286,26 |

Para essa configuração, os dois valores caem aproximadamente pela metade.
As duas imagens podem parecer parecidas, pois cada gráfico ajusta a própria
escala de cores. Compare as unidades, a legenda e a tabela. **Reduzir o
tráfego pela metade** seria outra hipótese e exigiria estimar as emissões.

## 5. Crie sua própria variação

Escolha um identificador curto, como `minha-via`. Use letras sem acento,
números, hífen ou sublinhado. Comece com uma letra ou número. Copie só a
configuração de entrada para preservar o resultado anterior.

```bash
mkdir build/examples/minha-via && \
  cp build/examples/meu-primeiro-teste/case/config.json build/examples/minha-via/config.json
```

1. Abra `build/examples/minha-via/config.json` em um editor de texto simples.
   Se tiver `nano`, use `nano build/examples/minha-via/config.json`.
2. Troque o valor de `nome` por `"minha-via"` e ajuste `descricao`.
   Para começar, teste `0.00075` em `qs`. Deixe os demais números como estão.
3. Salve em UTF-8 com o nome exato `config.json`. No nano, pressione
   **Ctrl + O**, **Enter** e **Ctrl + X**.
4. Gere, execute e confira. Pare se uma etapa falhar.

```bash
python scripts/gerar_caso.py build/examples/minha-via/config.json
```

```bash
DIR_DADOS_AERMET=build/examples/meu-primeiro-teste/meteorology \
  bash scripts/run_caso.sh build/examples/minha-via
```

```bash
python scripts/teste_casos.py --exigir-manifesto build/examples/minha-via
```

Acesse `build/examples/minha-via/resumo.txt`. Em uma próxima experiência,
leia as [regras da grade e da meteorologia](FORMATOS_DE_ENTRADA.md)
antes de alterar a geometria ou o período. Se regenerar as entradas de um
caso já calculado, o programa pode remover resultados que ficaram desatualizados.

## Executar somente o RLINE

Quando só precisar da série horária, use uma pasta separada. A sequência
abaixo reaproveita o arquivo de superfície do primeiro exercício e indica
explicitamente o executável corrigido. A primeira linha cria outro caso
sintético de 24 horas.

```bash
python scripts/gerar_dados_exemplo.py --name apenas-rline
```

```bash
bash scripts/run_rline.sh build/examples/apenas-rline/case/rodada_rline \
  build/rline-patched/RLINEv1_2_patched.x \
  build/examples/meu-primeiro-teste/meteorology/ONSITE.SFC
```

Procure `RLINE output publicado`. Os dois CSVs e o arquivo `avisos.txt`
ficam em `build/examples/apenas-rline/case/rodada_rline/`.
O script valida as saídas do RLINE e grava os registros em `logs/`.
O validador `teste_casos.py`, os gráficos de comparação e o manifesto
conjunto exigem a rodada com **ambos** os modelos.

## Quando usar dados de uma via real

Reúna o eixo da via com sistema de coordenadas, a largura, a taxa de
emissão do poluente, o período, a localização da estação e a meteorologia.
Uma contagem de carros por dia precisa ser convertida em emissão com fatores
apropriados ao estudo. Registre fontes, unidades e hipóteses antes de rodar.

Comece pelo [exemplo de Copacabana](BRASIL.md) para ver como esses dados
se relacionam. Depois siga [Importar uma via](MAPAS.md#importe-uma-via-e-execute-os-modelos)
e consulte os [formatos de entrada](FORMATOS_DE_ENTRADA.md).
