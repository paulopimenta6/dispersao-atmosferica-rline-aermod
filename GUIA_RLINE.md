# Entenda o RLINE v1.2

[Primeira simulação](docs/PRIMEIROS_PASSOS.md) · [Rodar só o RLINE](docs/MEU_CASO.md#executar-somente-o-rline) · [Manual original](RLINE_UserGuide_11-13-2013.pdf)

## 1. O que o RLINE calcula?

Imagine uma estrada com dois pontos de observação, um de cada lado.
Se o vento soprar em direção ao primeiro, o poluente liberado pelos
veículos tende a chegar mais facilmente a ele. Na hora seguinte, uma
mudança de vento pode inverter a situação.

O **RLINE** estima quanto as vias descritas no cenário contribuem para a
concentração de um poluente em cada ponto e em cada hora. Esses pontos de
cálculo são os **receptores**. A concentração é expressa em microgramas por
metro cúbico de ar (µg/m³) quando a emissão da linha é fornecida em g/(m·s).
Para estimar a dose inalada por uma pessoa, seriam necessários outros
dados, como o tempo de permanência e o volume de ar inspirado.

| Pergunta | Entrada ou saída correspondente |
|---|---|
| Onde está a estrada? | Coordenadas das extremidades dos trechos |
| Quanto a estrada libera? | Taxa de emissão por unidade de comprimento |
| Onde queremos saber o efeito? | Posições dos receptores |
| Em que condições o poluente se espalha? | Meteorologia de cada hora |
| Quanto da concentração vem da via? | Série horária prevista para cada receptor |

O projeto também executa o **AERMOD**, que tem uma formulação própria
de fonte viária chamada RLINE. O [gráfico de comparação](docs/RESULTADOS.md)
coloca a média do RLINE v1.2 e a média do AERMOD lado a lado.

## 2. Como o cálculo funciona?

1. **Representar a via.** Cada par de pontos consecutivos define um
   segmento reto. Uma curva pode ser descrita por vários segmentos.
2. **Calcular a dispersão.** O modelo usa uma formulação gaussiana em
   estado estacionário. Em cada hora, considera as condições do período
   e estima como vento e turbulência distribuem o poluente no espaço.
   A animação do mapa mostra uma sequência dessas estimativas.
3. **Somar as contribuições.** Na solução numérica, o programa avalia
   a contribuição de vários pontos ao longo do segmento e refina a
   aproximação. Se o cálculo não atingir a precisão pedida, a rodada
   pode terminar com [aviso de convergência](docs/VALIDACAO_CIENTIFICA.md#investigar-um-alerta-de-convergência).
4. **Registrar cada hora.** O controle do projeto pede concentração total
   (`T`), com a parcela da pluma direta (`P`) e a de meandro (`M`),
   associada à variação da direção do vento, especialmente em ventos fracos.

### Limites importantes

- O modelo trata fontes de linha e considera o terreno plano.
  As alturas de fonte e receptor referem-se ao solo local.
- Segundo o manual, o RLINE adota 1 m como distância mínima no cálculo
  quando o par fonte e receptor está mais próximo. Os pontos sobre a pista
  merecem atenção especial na análise.
- Os exemplos usam a solução numérica. O original também inclui opções
  experimentais para solução analítica, barreiras e vias rebaixadas.
  A versão corrigida recusa uma segunda barreira, que o cálculo v1.2
  não implementa.
- O resultado descreve os trechos incluídos. Para estudar a concentração
  ambiente é necessário considerar outras fontes, o fundo e a qualidade
  dos dados, como mostra o [caso de Copacabana](docs/BRASIL.md).

## 3. Estrutura do projeto

```
dispersao-atmosferica-rline-aermod/
├── RLINE_UserGuide_11-13-2013.pdf        ← manual do RLINE v1.2
├── RLINE_v1_2.Source/v1_2/               ← snapshot upstream preservado
│   ├── *.f90                             ← 29 arquivos Fortran
│   └── Makefile.gfortran                 ← build da variante original
├── patches/rline-v1.2/
│   ├── UPSTREAM_SHA256.txt               ← identidade dos 29 fontes + Makefile
│   ├── 0001-...patch a 0008-...patch     ← oito correções auditáveis
│   └── Makefile                          ← staging e builds corrigidos
├── build/                                ← artefatos locais, ignorados pelo Git
│   ├── rline-original/
│   ├── rline-patched/
│   └── rline-patched-debug/
├── RLINE_v1_2.Example_Cases/Example_case/
├── RLINE_v1_2.Evaluation_Data/Evaluation_data/
│   ├── CALTRANS_RLINE/
│   ├── IdahoFalls_RLINE/
│   └── Raleigh_RLINE/
├── rline_pipeline/                       ← parsing, métricas e gráficos
└── scripts/                              ← wrappers e orquestração
```

Os executáveis antigos rastreados nas distribuições são preservados como
material histórico, mas não são o padrão dos wrappers.

### 3.1 Variantes construídas

```bash
make rline-original
make rline-release
make rline-debug
```

| Variante | Binário |
|---|---|
| upstream original | `build/rline-original/RLINEv1_2_gfortran.x` |
| corrigida release | `build/rline-patched/RLINEv1_2_patched.x` |
| corrigida debug | `build/rline-patched-debug/RLINEv1_2_patched_debug.x` |

O checksum do snapshot é validado antes da aplicação dos patches. As correções
são aplicadas somente em `build/`, e cada build corrigido grava
`BUILD-INFO.txt`.

### 3.2 Arquivos de código (resumo dos `.f90`)

| Arquivo | Função |
|---|---|
| `RLINE_Main.f90` | Programa principal: lê tudo, calcula e grava as saídas |
| `Data_Structures.f90`, `Line_Source_Data.f90` | Definem os tipos de dados e variáveis globais |
| `Read_Line_Source_Inputs.f90`, `Read_Met_Inputs.f90`, `Read_Receptors.f90`, `Read_Sources.f90` | Leem os 4 arquivos de entrada |
| `Numerical_Line_Source.f90`, `Point_Conc.f90`, `Meander.f90`, `Sigmay.f90`, `Sigmaz.f90`, `MOST_Wind.f90`, `Effective_Wind.f90`, `Compute_Met.f90` | Coração do cálculo: integram a linha, calculam pluma, meandro e espalhamento |
| `Analytical_Line_Source.f90`, `Analytical_Line_Parallel.f90` | Opção beta: solução analítica (mais rápida, menos precisa) |
| `Barrier_Displacement.f90`, `Depressed_Displacement.f90` | Opção beta: barreiras e rodovias deprimidas |
| `Write_Hourly_All.f90`, `Write_Hourly_by_Month.f90`, `Write_Daily_Ave.f90` | Escrevem os arquivos de saída |
| `RLINE_Validation.f90` | Adicionado pelo patch `0004` somente à árvore corrigida em `build/` |

---

## 4. Os 4 arquivos de entrada

No [primeiro exercício](docs/PRIMEIROS_PASSOS.md), os arquivos ficam em
`build/examples/meu-primeiro-teste/case/rodada_rline/` após a simulação.
O projeto gera os três primeiros e prepara a meteorologia com o AERMET.

| Arquivo | Finalidade |
|---|---|
| `Line_Source_Inputs.txt` | Caminhos e opções de cálculo |
| `Source_Road.txt` | Geometria e emissão de cada trecho |
| `Receptor_Road.txt` | Coordenadas dos pontos de cálculo |
| `ONSITE.SFC` | Meteorologia de superfície por hora |

### 4.1 Controle de nome fixo

O RLINE procura `Line_Source_Inputs.txt` na pasta da execução. A ordem
das linhas importa. Para ver um controle completo, execute na raiz do projeto
após a geração do exemplo.

```bash
cat build/examples/meu-primeiro-teste/case/rodada_rline/Line_Source_Inputs.txt
```

O gerador define os caminhos, o limite de integração (`1.0e-03`) e a razão
entre altura de deslocamento e rugosidade (`5.0`). O projeto usa as opções
de saída `T`, `Y`, `A`, `Y`, nessa ordem. Mude os parâmetros do caso pelo
[JSON](docs/FORMATOS_DE_ENTRADA.md) para manter a rodada verificável.

**Opções de saída do programa original**

| Opção | O que controla | Valores |
|---|---|---|
| 1 | Que componente de concentração sai | `P` (pluma), `M` (meandro), `T` (total) |
| 2 | Média diária de 24 h | `Y` (sim) / `N` (não) |
| 3 | Arquivos horários | `A` (um arquivo só), `M` (um por mês), `N` (nenhum) |
| 4 | Suprimir avisos de proximidade fonte-receptor | `Y` / `N` |

**Opções experimentais**

| Opção | O que faz |
|---|---|
| 1 | Usa a **solução analítica** em vez da numérica (mais rápida, menos precisa) |
| 2 | Ativa algoritmos de **barreira lateral e rodovia deprimida** |
| 3 | Ativa **largura inicial da pluma** (para simular rodovias largas como uma única fonte). Você também informa a **largura da faixa em metros** (ex.: `'Y' 3.6`) |

A execução integrada espera um único arquivo horário e as médias diárias.
O manual original descreve também os outros modos possíveis.

### 4.2 Arquivo de fontes (ex.: `Source_Example.txt`)

Cada trecho ocupa uma linha com 18 colunas, após três linhas de cabeçalho.

| Col | Campo | O que é |
|---|---|---|
| 1 | `group` | Nome do grupo. Fontes do mesmo grupo têm suas concentrações **somadas** na saída |
| 2–4 | `X_b, Y_b, Z_b` | Coordenadas (m) do **início** do trecho |
| 5–7 | `X_e, Y_e, Z_e` | Coordenadas (m) do **fim** do trecho |
| 8 | `dCL` | Distância (m) da pista ao centro da via. `0` = sem deslocamento. Positivo = leste/norte, negativo = oeste/sul |
| 9 | `sigmaz0` | Espalhamento vertical inicial (m). Recomenda-se ≈ altura média dos veículos × 1,7 / 2,15 |
| 10 | `#lanes` | Número de faixas (não precisa ser inteiro; cada faixa ≈ 3,5 m) |
| 11 | `Emis` | Taxa de emissão. Em **g/(m·s)** → resultado em **µg/m³**. No uso integrado, converta contagens de tráfego em emissão antes do cálculo |
| 12–18 | `Hw1 dw1 Hw2 dw2 Depth Wtop Wbottom` | Parâmetros de barreiras e rodovias deprimidas (só para opção beta 2). Preencher com `0` se não usar |

No exemplo da distribuição, uma fonte do grupo G1 é descrita desta forma.

```
G1    -8.5 -500.0   1.0   -8.5  500.0   1.0    0      2.0    1.0   1.0    0    0    0    0      0    0        0
```

O trecho vai de (−8,5, −500, 1) a (−8,5, 500, 1). O grupo G1 tem, nessa linha, emissão de 1 g/(m·s) e dispersão vertical inicial de 2 m.

**Duas maneiras de escrever as fontes**
- **a)** Endpoints de cada pista (`Source_Example.txt`): você dá as coordenadas de cada pista.
- **b)** Centro + deslocamento (`Source_Example_dCL.txt`): você dá o centro da via e usa `dCL` para posicionar cada pista. Confira se a posição final das fontes é equivalente.

### 4.3 Arquivo de receptores (ex.: `Receptor_Example.txt`)

Define os pontos onde queremos saber a concentração. 3 linhas de cabeçalho, depois **uma linha por receptor** com `X, Y, Z` (metros):

```
  10    10  1.5
  10    20  1.5
  ...
```

### 4.4 Arquivo de meteorologia (ex.: `Met_Example.sfc`)

Arquivo no formato de superfície do **AERMET**. A primeira linha é cabeçalho. Cada linha seguinte representa um período (geralmente 1 hora) com valores separados por espaços/tabs. Os campos usados pelo R-LINE são:

| Campo | Significado |
|---|---|
| Ano, Mês, Dia, Dia Juliano, Hora | Identificação do período (não usados no cálculo, apenas repassados à saída) |
| `Hs` | Fluxo de calor sensível (W/m²) |
| `u*` | Velocidade de atrito (m/s) |
| `w*` | Escala de velocidade convectiva (m/s) |
| `CBL` / `SBL` | Altura da camada limite convectiva / estável (m) |
| `Lmo` | Comprimento de Monin-Obukhov (m) |
| `z0` | Rugosidade da superfície (m) |
| `Ws`, `Wd` | Velocidade (m/s) e direção (graus) do vento na altura de referência |
| `zref` | Altura de referência do vento (m) |

No upstream original, a hora é marcada como ausente principalmente quando
`u* <= 0` ou `Hs == -999`; outros campos inválidos podiam alcançar os cálculos.
A variante corrigida valida finitude, data/hora e domínios físicos de `Hs`,
`u*`, `w*`, alturas de mistura, `Lmo`, `z0`, vento e altura de referência. Um
registro meteorológico inválido gera aviso e concentração **-99** para todos os
receptores daquele período. Os parsers do pipeline rejeitam essa sentinela em
casos que exigem todos os períodos válidos.

---

## 5. Arquivos de saída

O nome base é informado no `Line_Source_Inputs.txt`. Arquivos gerados:

| Arquivo | Conteúdo |
|---|---|
| `Output_Base.csv` | Concentrações horárias (opção 3 = `A`), todas as horas em um arquivo |
| `Output_Base_MM-YY.csv` | Concentrações horárias divididas por mês/ano (opção 3 = `M`) |
| `Output_Base_DailyAve.csv` | Médias diárias de 24 h (opção 2 = `Y`) |

Cada arquivo começa com um cabeçalho com a versão, os arquivos usados, o erro, a altura de deslocamento e as opções. Depois vêm as linhas de dados.

**Colunas horárias**

```
Ano, DiaJuliano, Hora, X, Y, Z, C_grupo1, C_grupo2, ...
```

**Colunas de média diária**

```
Ano, DiaJuliano, Nº_horas, X, Y, Z, C_grupo1, C_grupo2, ...
```

As colunas finais são as concentrações de cada grupo de fontes. Unidade: **µg/m³**, se a emissão foi dada em g/(m·s).

---

## 6. Execução segura neste repositório

Siga o [exemplo de execução isolada](docs/MEU_CASO.md#executar-somente-o-rline).
O primeiro argumento de `scripts/run_rline.sh` aponta para a pasta que
contém `Line_Source_Inputs.txt`. O segundo seleciona o binário e o terceiro
indica o arquivo de superfície. Os resultados e avisos aparecem na pasta da
rodada do RLINE e os registros em sua subpasta `logs/`.

Se o CSV mencionar `wrapper_source_input.txt` e `wrapper_receptor_input.txt`,
esses são os nomes adotados nas cópias temporárias. Preserve os originais.
Consulte [compilação e variantes](PLANO_Compilacao_Uso_RLINE.md) para comparar
com o programa original em um diretório separado.

## 7. Guia rápido de referência (tabela-resumo)

| Conceito | Explicação |
|---|---|
| **Fonte de linha** | Um trecho reto de rodovia, definido por 2 pontos (início e fim) |
| **Receptor** | Ponto onde se quer a concentração (X, Y, Z) |
| **Grupo** | Rótulo que junta várias fontes na saída |
| **Pluma direta (P)** | Poluente arrastado pelo vento |
| **Meandro (M)** | Espalhamento em ventos fracos |
| **Total (T)** | Pluma e meandro |
| **σy0, σz0** | Espalhamento lateral/vertical inicial da pluma |
| **dCL** | Offset da pista em relação ao centro da via |
| **MOST** | Teoria de Monin-Obukhov (perfil de vento perto do solo) |
| **AERMET** | Pré-processador meteorológico do AERMOD; formato do arquivo `.sfc` |

---

## 8. Referências científicas

- Snyder, M. G., Venkatram, A., Heist, D. K., Perry, S. G., Petersen, W. B., Isakov, V., 2013. *RLINE: A Line Source Dispersion Model for Near-Surface Releases.* Atmospheric Environment, 77, 748-756.
- Venkatram, A., Snyder, M. G., Heist, D. K., Perry, S. G., Petersen, W. B., Isakov, V., 2013. *Re-formulation of Plume Spread for Near-Surface Dispersion.* Atmospheric Environment, 77, 846-855.
- Heist, D., et al., 2013. *Estimating near-road pollutant dispersion: a model inter-comparison.* Transportation Research Part D, 25, 93-105.
- Cimorelli, A. J., et al., 2005. *AERMOD: a dispersion model for industrial source applications.* J. Appl. Meteorol., 44, 682-693.
- Grimmond, C. S. B., Oke, T. R., 1999. *Aerodynamic properties of urban areas derived from analysis of surface form.* J. Appl. Meteorol., 38, 1262-1292.

---

## 9. Próximo passo

[Altere uma emissão](docs/MEU_CASO.md), [importe uma via](docs/MAPAS.md)
ou consulte o [guia do caso canônico](GUIA_PIPELINE_AERMET_AERMOD_RLINE.md)
para conhecer a sequência completa de processamento.
