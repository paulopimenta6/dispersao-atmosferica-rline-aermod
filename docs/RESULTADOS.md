# Como ler os resultados da primeira simulação

[Índice](README.md) · [Executar o exemplo](PRIMEIROS_PASSOS.md) · [Pipeline](PIPELINE.md) · [Ajuda](AJUDA.md)

**Pergunta do exercício** — Em qual ponto o modelo calculou a maior
concentração média e quanto ela mudou a 50 m da estrada?

Aqui usamos a rodada sintética `meu-primeiro-teste`, criada com os valores
padrão do projeto. As figuras vieram dessa execução. Os números servem para
aprender a ler os arquivos. Podem existir pequenas diferenças de arredondamento.
Uma [nova execução verificada](NOTAS_DE_EXECUCAO.md#leia-o-que-realmente-saiu) reproduziu essas duas figuras byte por byte na revisão de 30/12/2026.

## 1. Localize a informação

Abra `build/examples/meu-primeiro-teste/case/`. Todos os caminhos da tabela
partem dessa pasta.

| Quero saber… | Arquivo |
|---|---|
| Onde ocorreram os picos e quais foram os avisos | `resumo.txt` |
| Quanto cada modelo calculou em cada ponto | `receptores.csv` |
| Como a concentração varia ao atravessar a estrada | `graficos/conc_periodo_rline.png` |
| Onde as médias dos dois modelos diferem | `graficos/conc_aermod_vs_rline.png` |
| Quanto o RLINE calculou a cada hora | `rodada_rline/Output_Road_Numerical.csv` |
| Qual a média diária do RLINE por ponto | `rodada_rline/Output_Road_Numerical_DailyAve.csv` |
| Qual a média do período do AERMOD por ponto | `rodada_aermod/CONC_PLOT.PLT` |
| Quais foram as condições da simulação | `config.json` e `metadados.txt` |
| Se algum dos arquivos verificados mudou | `rodada-manifest.json`, lido pelo validador |

**Unidades.** A emissão descreve a massa liberada pela fonte ao longo do
tempo. A concentração, em **µg/m³**, expressa quantos microgramas do
poluente há em um metro cúbico de ar segundo o modelo. A quantidade inalada
por uma pessoa dependeria também de onde ela esteve, por quanto tempo e
quanto ar respirou.

## 2. Entenda o primeiro gráfico

![Concentração média no espaço à esquerda e perfil dos cinco pontos em X igual a 100 metros à direita.](exemplos/perfil.png)

1. **Localize a estrada.** No painel da esquerda, a linha horizontal
   clara é a estrada em Y = 0. A cor do fundo mostra a média do AERMOD.
   A barra ao lado indica os valores. As transições suaves ajudam a ver o
   padrão espacial. O cálculo foi feito em apenas 25 pontos.
2. **Escolha o corte.** A linha vertical tracejada atravessa a estrada em
   X = 100 m. Esse corte recebe o nome de *transecto*.
3. **Leia o perfil.** No painel da direita, o eixo horizontal agora
   representa Y, em metros. O eixo vertical indica concentração média.
   A linha azul com quadrados representa o RLINE. A vermelha com círculos
   representa o AERMOD.
4. **Compare os lados.** Os pontos Y = −50 e Y = 50 ficam à mesma distância
   do eixo, em lados diferentes. O vento varia ao longo do dia, e os dois
   lados podem ter médias diferentes.

O nome do primeiro arquivo contém `rline`, mas o mapa à esquerda mostra a
média **AERMOD**. Confira sempre o título e a legenda do painel.

## 3. Confirme o gráfico na tabela

Abra `receptores.csv` em modo de leitura ou trabalhe em uma cópia. Em uma
planilha, use a opção de importar texto ou CSV. Escolha **UTF-8**, separador
**vírgula** e decimal **ponto**. Se houver opção de idioma para ler números,
escolha inglês dos Estados Unidos. Confira a prévia. Os nomes `x_m` e
`y_m` devem ocupar duas colunas. Evite salvar a planilha sobre o CSV original.

Sem planilha, leia o início da tabela no terminal a partir da raiz do projeto.

```bash
head -n 6 build/examples/meu-primeiro-teste/case/receptores.csv
```

Para ver apenas o corte do gráfico com seu cabeçalho, execute a linha abaixo.
O comando seleciona as linhas em que a primeira coluna vale 100.

```bash
awk -F, 'NR == 1 || $1 == 100' build/examples/meu-primeiro-teste/case/receptores.csv
```

**Confira três dos cinco pontos**. Aqui os valores estão arredondados e
escritos com vírgula decimal.

| X (m) | Y (m) | AERMOD (µg/m³) | RLINE (µg/m³) | AERMOD − RLINE (µg/m³) |
|---:|---:|---:|---:|---:|
| 100 | −50 | 516,08 | 949,64 | −433,57 |
| 100 | 0 | 60.864,60 | 78.572,49 | −17.707,89 |
| 100 | 50 | 1.515,20 | 3.831,31 | −2.316,11 |

**Resposta do exercício.** A maior média dos dois modelos ocorre em
(100, 0), sobre a pista. A 50 m do eixo, o RLINE estima 949,64 µg/m³ em
um lado e 3.831,31 µg/m³ no outro. Informar apenas a distância esconderia
essa diferença. São valores de um teste com emissão artificial.

| Coluna | Como ler |
|---|---|
| `x_m`, `y_m` | Posição relativa à origem local. Um Y negativo é uma posição válida |
| `aermod_ug_m3`, `rline_ug_m3` | Médias dos modelos no mesmo ponto e período |
| `periodo_horas` | Número de horas consideradas na média |
| `distancia_ao_segmento_m` | Menor distância ao eixo finito da via, incluindo suas extremidades |
| `sobre_pista` | `True` indica que o ponto se projeta em um trecho e está a até meia largura do eixo |
| `diferenca_aermod_menos_rline_ug_m3` | Valor positivo indica AERMOD maior. Negativo indica RLINE maior |
| `razao_aermod_rline` | AERMOD dividido por RLINE. A razão 1 significa igualdade. Fica vazia se o denominador for zero |
| `leste_m`, `norte_m`, `epsg` | Coordenadas projetadas e código do sistema, presentes em casos georreferenciados |

## 4. Interprete o gráfico de comparação

![Mapa de diferenças, comparação dos pares positivos em escala logarítmica e razão entre as concentrações ao longo do corte.](exemplos/comparacao.png)

- **Esquerda.** Azul indica que o RLINE estimou mais. Vermelho indica que
  o AERMOD estimou mais. A barra usa `1e4` neste exemplo. Multiplique o
  número marcado por 10.000 para ler a diferença em µg/m³.
- **Centro.** Cada ponto representa um par de médias positivas. A linha
  central marca a igualdade. Nas escalas logarítmicas, passar de 100 para
  1.000 ocupa o mesmo espaço que passar de 1.000 para 10.000.
- **Direita.** Veja a razão AERMOD/RLINE no mesmo corte de X = 100 m.
  No centro da via, 60.864,60 dividido por 78.572,49 dá cerca de 0,775.
  O AERMOD estimou aproximadamente 77,5% do valor do RLINE.

Na rodada ilustrada, `FAC2 = 0.400` significa que 10 dos 25 pares positivos
ficaram entre metade e o dobro um do outro. Já o quadrado da correlação em
escala logarítmica foi próximo de 0,987. Os dois modelos podem acompanhar
um padrão parecido e divergir bastante em magnitude. Nenhuma dessas
estatísticas, isoladamente, informa qual modelo representa melhor o ar real.

## 5. Diferencie hora, dia e período

O arquivo horário do RLINE começa com informações da execução. Procure a
linha iniciada por `Year` para localizar o cabeçalho. `Julian_Day` é o
número do dia no ano, `Hour` vai de 1 a 24 e `C_HWY` é a contribuição
calculada do grupo de fontes viárias. Por exemplo, `0.945567E+03`
significa 945,567. A notação `E+03` multiplica o número por mil.

- **600 registros horários** correspondem aos 25 receptores em 24 horas.
  A contagem exclui as linhas de identificação do arquivo.
- **25 médias diárias** correspondem aos mesmos pontos neste exemplo de um dia.
- **25 linhas de dados em `receptores.csv`** comparam médias de todo o período.
  Em um caso de cinco dias, uma linha ainda representa um receptor.

O pico informado no resumo é a maior média do período entre os pontos.
Para descobrir a hora de maior concentração do RLINE, examine a série
horária daquele receptor. O caso padrão do AERMOD fornece apenas a média
do período.

## 6. Leia os avisos antes de concluir

No final de `resumo.txt`, procure **Avisos AERMOD** e **Avisos RLINE**.
`The NUMERICAL solution will be used` informa o método escolhido.
`numerical integrations did not converge` indica que alguns cálculos não
atingiram a precisão solicitada. Registre esse fato, preserve os arquivos e
[verifique a convergência](VALIDACAO_CIENTIFICA.md#investigar-um-alerta-de-convergência)
antes de interpretar um pico. Consulte também os
[códigos de aviso do AERMOD](VALIDACAO_CIENTIFICA.md#ler-os-avisos-do-aermod).

## Guardar e verificar uma cópia

Escolha uma pasta nova fora de `build/`. O exemplo usa sua pasta pessoal.
O comando de cópia só é executado se a criação da pasta funcionar.

```bash
mkdir ~/rline-copia-01 && cp -a build/examples/meu-primeiro-teste ~/rline-copia-01/
```

Confira a cópia a partir da raiz do projeto, com o ambiente Python ativo.

```bash
python scripts/teste_casos.py --exigir-manifesto ~/rline-copia-01/meu-primeiro-teste/case
```

Procure a confirmação de integridade e `Casos reportados: 1/1`. O manifesto
do caso cobre os arquivos indicados nele. Preserve também a meteorologia
original, os registros de execução e a versão do projeto. Para o caso de
Copacabana, copie a pasta `copacabana` inteira para incluir a comparação
com a estação.

**Próxima experiência** — [Reduza a emissão pela metade](MEU_CASO.md)
ou [abra um mapa sobre a cidade](BRASIL.md).
