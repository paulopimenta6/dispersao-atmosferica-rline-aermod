# Primeiros passos com o RLINE

[Índice](README.md) · [Entenda o pipeline](PIPELINE.md) · [Ajuda com erros](AJUDA.md) · [Leitura dos gráficos](RESULTADOS.md)

Você vai simular **um dia em uma estrada de 200 metros**. Ao terminar,
vai conseguir apontar onde cada modelo estimou a maior concentração, abrir
os gráficos e conferir a tabela. O exercício usa **dados sintéticos**,
criados para aprender a usar o programa. Eles não servem para decisões
ambientais ou regulatórias.

Antes de digitar comandos, você pode visualizar a [sequência completa](PIPELINE.md). Este capítulo é a prática de instalação e execução; o próximo explica o que acontece dentro de cada etapa.

Você precisa de um computador com Linux ou Windows com Ubuntu no WSL 2,
internet para a instalação e permissão para instalar programas. O exemplo
já traz o necessário para criar a estrada e o vento. Você pode deixar o
QGIS, o Excel e os arquivos meteorológicos próprios para depois.

| Estou nesta situação | Começo aqui |
|---|---|
| Nunca usei o terminal | [Abrir o terminal](#1-abrir-o-terminal) |
| Já tenho Linux e Git | [Instalar os pré-requisitos](#2-instalar-os-pré-requisitos) |
| Já instalei e fechei a janela | [Voltar ao projeto](#voltar-ao-projeto) |
| Já compilei os modelos | [Criar o primeiro exemplo](#6-criar-o-primeiro-exemplo) |
| Só quero conhecer o resultado | [Ver os gráficos explicados](RESULTADOS.md) |

## 1. Abrir o terminal

O terminal é a janela onde você digita instruções e lê as respostas do
computador. O projeto começa nessa janela. As figuras serão abertas depois.

### Ubuntu ou outro Linux

Abra **Terminal** no menu de aplicativos. No Ubuntu também pode usar
**Ctrl + Alt + T**. As instruções de instalação abaixo usam o Ubuntu.
Quem usa outra distribuição pode conferir a lista de ferramentas na etapa 2.

### Windows

O WSL 2 permite usar o Linux dentro do Windows. Se você já tem um Ubuntu
com Python 3.11 ou mais recente, abra esse aplicativo e siga para a etapa 2.

1. No menu Iniciar procure **PowerShell**. Clique com o botão direito e
   escolha **Executar como administrador**.
2. Confira as distribuições disponíveis.

```powershell
wsl --list --online
```

3. Se a lista mostrar `Ubuntu-24.04`, instale essa opção. Se o Windows
   ainda não tiver o WSL, o comando `wsl --install` também instala o Ubuntu
   padrão. Escolha apenas uma das formas de instalação. Consulte o
   [guia da Microsoft](https://learn.microsoft.com/pt-br/windows/wsl/install).

```powershell
wsl --install -d Ubuntu-24.04
```

4. Reinicie se o Windows pedir. Abra o **Ubuntu** instalado no menu Iniciar.
   Crie o nome de usuário e a senha do Linux quando solicitados. Guarde a
   senha para instalar os pacotes. Para conferir a versão do WSL, rode
   `wsl -l -v` no PowerShell e procure o número `2` na coluna de versão.
5. Daqui em diante use o **terminal do Ubuntu**, inclusive para baixar o
   projeto. Mantenha os arquivos na pasta pessoal do Linux.

No macOS, use uma máquina virtual com Linux. Os scripts dependem de
ferramentas do Linux como `flock` e `setsid`.

### Como seguir os blocos de comandos

- Copie somente o texto dentro da caixa de comando. No terminal Linux, tente
  **Ctrl + Shift + V** para colar. Pressione **Enter** para executar.
- Execute as linhas em ordem. Se uma linha termina em `\`, cole junto a
  linha seguinte. A barra une as duas partes de um único comando.
- Espere o terminal voltar a aceitar digitação. Uma mensagem com `ERRO`,
  `[FALTA]`, `[FAIL]` ou `Traceback` pede uma pausa. Consulte a
  [ajuda](AJUDA.md) antes de avançar.
- `pwd` mostra onde você está, `ls` lista arquivos, `cd` muda de pasta
  e `cat` mostra o conteúdo de um arquivo de texto. O símbolo `~`
  representa sua pasta pessoal. O Linux diferencia maiúsculas e minúsculas.

## 2. Instalar os pré-requisitos

No Ubuntu, atualize a lista de pacotes. O comando `sudo` pede autorização
para instalar programas no sistema. Ao digitar a senha, os caracteres
ficam invisíveis. Digite normalmente e pressione **Enter**.

```bash
sudo apt update
```

```bash
sudo apt install git make gfortran patch python3 python3-venv python3-pip util-linux coreutils findutils
```

Confira a lista que o Ubuntu apresenta e confirme a instalação. O Git baixa
o projeto. O Python prepara arquivos e gráficos. O Make, o compilador
Fortran e o `patch` constroem os programas. Os outros pacotes ajudam a
verificar arquivos e a controlar as execuções.

```bash
python3 --version
```

**Confira antes de continuar.** O projeto exige Python **3.11 ou mais recente**.
O [Ubuntu 24.04 oferece o Python 3.12](https://packages.ubuntu.com/noble/python3-venv).
Para versões anteriores a 3.11, siga a [orientação sobre Python](AJUDA.md#python-antigo).
Use os comandos restantes com o seu usuário comum.

## 3. Baixar o projeto

Na primeira instalação, execute uma linha de cada vez.

```bash
cd ~
git clone https://github.com/paulopimenta6/dispersao-atmosferica-rline-aermod.git
cd dispersao-atmosferica-rline-aermod
```

Já tem a pasta? Entre diretamente nela. Se estiver em outro local, abra a
pasta no gerenciador de arquivos e escolha **Abrir no terminal**. Chamada
de **raiz do projeto**, essa é a pasta que contém `README.md`, `Makefile`
e `scripts/`. Execute os próximos comandos a partir dela.

```bash
pwd
ls README.md Makefile scripts/verificar_ambiente.sh
bash scripts/verificar_ambiente.sh
```

**Confira.** Os três nomes devem aparecer e o diagnóstico deve terminar
com **Ambiente básico pronto**. Ele apenas verifica os programas básicos.
Ainda faltam as bibliotecas Python e os modelos.

## 4. Preparar o Python

Crie um ambiente virtual. Essa pasta, chamada `.venv`, guarda os pacotes
Python do projeto separados dos outros programas do computador. Nesta versão,
`.venv/` pode aparecer como pasta não rastreada no Git. Não inclua o ambiente
em commits. Você também pode criá-lo fora do repositório, ajustando a ativação.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -c "import sys; print(sys.executable)"
```

**Confira.** O caminho impresso deve terminar em `/.venv/bin/python`.
Às vezes aparece `(.venv)` no início da linha do terminal. Instale as
dependências com o ambiente ativo. O instalador já inclui os pacotes de mapas.

```bash
bash .github/scripts/install-python-deps.sh
```

```bash
python -m pip check
python -c "import rline_pipeline, geopandas, rasterio, folium; print('Bibliotecas prontas')"
```

**Confira.** Procure `No broken requirements found` e `Bibliotecas prontas`.
Se o primeiro comando funcionar e o segundo falhar, consulte
[problemas de instalação](AJUDA.md). Para uma instalação que já funciona,
basta reativar o ambiente ao voltar.

## 5. Compilar os modelos

Compilar transforma os arquivos de código em programas que o computador
consegue executar. O projeto realiza essa tarefa com um comando. Se o diagnóstico indicar que
falta o compilador `gfortran`, volte à etapa de instalação; não avance sem ele.

```bash
make models
```

Podem aparecer muitas linhas. Aguarde o término. Se o Make informar um erro,
procure a primeira falha antes de continuar. Confira os três programas que
o exercício usa.

```bash
ls -lh build/aermet/aermet \
  build/aermod/aermod \
  build/rline-patched/RLINEv1_2_patched.x
```

| Programa | Função nesta atividade |
|---|---|
| AERMET | Prepara vento, temperatura e outras condições de cada hora |
| AERMOD | Calcula a concentração média do período com a fonte viária RLINE |
| RLINE v1.2 corrigido | Calcula a concentração hora a hora em cada ponto |

O comando também compila uma versão original do RLINE para estudos de
reprodução. O exercício escolhe a versão corrigida automaticamente.
Você pode repetir `make models` quando os programas faltarem ou o código mudar.

## 6. Criar o primeiro exemplo

Um **caso** reúne os dados de uma simulação. Um **receptor** é um ponto
onde queremos estimar a concentração. A **grade** é o conjunto desses pontos.
Nesta atividade a estrada segue a linha central da grade.

```text
                 X em metros
             0    50   100   150   200
Y =  100     •     •     •     •     •
Y =   50     •     •     •     •     •
Y =    0     •─────•─────●─────•─────•   eixo da estrada
Y =  -50     •     •     •     •     •
Y = -100     •     •     •     •     •

● ponto central em X = 100 m e Y = 0 m
```

Os pontos distam 50 m dos seus vizinhos na horizontal ou vertical.
Temos 5 linhas de 5 pontos, totalizando **25 receptores**. As coordenadas
são locais. Este exercício não posiciona a via em uma cidade real.

```bash
python scripts/gerar_dados_exemplo.py --name meu-primeiro-teste
```

O programa cria uma pasta nova. Se ela já existir, siga a
[orientação para repetir um caso](AJUDA.md#destino-existente).

```text
build/examples/meu-primeiro-teste/
├── EXECUCAO.md                 comandos para este exemplo
├── example-manifest.json       registro dos arquivos iniciais
├── meteorology/                meteorologia e controles do AERMET
└── case/                       estrada, emissão e receptores
    └── config.json             configuração usada para gerar o caso
```

```bash
cat build/examples/meu-primeiro-teste/meteorology/synthetic-data-qa.json
```

**Confira.** Procure `"synthetic": true` e `"periods": 24`. Até aqui o
projeto apenas preparou arquivos de entrada.

## 7. Preparar a meteorologia

```bash
bash scripts/run_aermet.sh build/examples/meu-primeiro-teste/meteorology
```

O AERMET confere as observações e prepara dois arquivos. O de superfície
(`.SFC`) é usado pelos dois modelos. O de perfil vertical (`.PFL`) também
é necessário para o AERMOD. Veja [o que cada estágio produz](PIPELINE.md#5-pré-processamento-meteorológico-aermet).

**Confira.** Procure a mensagem `AERMET OK: ONSITE.SFC e ONSITE.PFL publicados`.
Verifique se ambos existem e têm conteúdo.

```bash
ls -lh build/examples/meu-primeiro-teste/meteorology/ONSITE.SFC \
  build/examples/meu-primeiro-teste/meteorology/ONSITE.PFL
```

## 8. Calcular a dispersão

Cole as duas linhas abaixo juntas. A primeira escolhe a meteorologia de 24
horas para esta execução. A segunda inicia os modelos e a criação dos gráficos.
Se omitir a primeira, o script pode procurar a meteorologia de outro caso.
O script chama AERMOD, RLINE e o pós-processamento Python em sequência;
[entenda as três etapas](PIPELINE.md#6-processamento-calcular-as-concentrações).

```bash
DIR_DADOS_AERMET=build/examples/meu-primeiro-teste/meteorology \
  bash scripts/run_caso.sh build/examples/meu-primeiro-teste/case
```

**Confira.** Aguarde `CASO CONCLUIDO E PUBLICADO` e o caminho da pasta
`meu-primeiro-teste/case`. Guarde o caminho mostrado em `Log exclusivo`.
Esse arquivo guarda detalhes da execução.

## 9. Conferir a rodada

Use o comando com o caminho completo do caso. Sem esse caminho, o validador
procura os exemplos históricos do projeto.

```bash
python scripts/teste_casos.py --exigir-manifesto build/examples/meu-primeiro-teste/case
```

O **manifesto** registra códigos de verificação do conteúdo, chamados hashes.
A verificação recalcula cada hash para detectar se algum arquivo mudou.
Procure estas informações no texto exibido.

| O que aparece | O que conferir |
|---|---|
| `[PASS]` em T1 a T4 | Ambos os modelos concluíram o cálculo nos 25 pontos, com valores finitos e não negativos |
| `Integridade da rodada verificada` | Os arquivos conferidos correspondem ao manifesto |
| `600 linhas` em T2 | 25 receptores × 24 horas de dados do RLINE |
| `[INFO]` em T5 a T8 | São estatísticas sobre as diferenças entre os dois modelos |
| `[FAIL]` | Pare e consulte a primeira falha na [ajuda](AJUDA.md) |

A mensagem de sucesso termina assim.

```text
Casos reportados: 1/1
VALIDACAO ESTRUTURAL APROVADA; INTERCOMPARACAO REPORTADA SEM GATE CIENTIFICO
```

Isso confirma que os arquivos estão completos e coerentes. Para saber se
o cenário representa uma via real, seria necessário avaliar os dados de entrada,
as hipóteses e observações independentes.

## 10. Abrir os resultados

```bash
cat build/examples/meu-primeiro-teste/case/resumo.txt
ls build/examples/meu-primeiro-teste/case/graficos
```

Procure as linhas `Pico AERMOD` e `Pico RLINE` no resumo. Elas localizam
a maior **média do período** entre os pontos da grade. Examine também a
parte de avisos no fim do texto.

**No Linux com interface gráfica**, abra a pasta pelo gerenciador de arquivos
ou execute o comando abaixo se tiver `xdg-open` disponível.

```bash
xdg-open build/examples/meu-primeiro-teste/case/graficos
```

**No Ubuntu dentro do Windows**, abra a pasta no Explorador com o comando
abaixo. Os parênteses mantêm o terminal na raiz do projeto quando o comando
terminar. A [Microsoft explica como acessar os arquivos do Linux](https://learn.microsoft.com/pt-br/windows/wsl/filesystems).

```bash
(cd build/examples/meu-primeiro-teste/case/graficos && explorer.exe .)
```

Dê dois cliques em `conc_periodo_rline.png`. Em seguida abra
`conc_aermod_vs_rline.png`. Se estiver em um servidor sem interface gráfica,
copie a pasta do exemplo para um computador com leitor de imagens.

**Você terminou a primeira rodada.** Compare o que encontrou com os
[gráficos explicados e a tabela do exercício](RESULTADOS.md). Os mapas sobre
ruas e satélite são uma etapa opcional do [exemplo brasileiro](BRASIL.md).

## Voltar ao projeto

Depois que o terminal voltar a aceitar comandos, você pode sair do ambiente
com `deactivate` e fechar a janela. Ao voltar, abra o terminal Linux e execute
as duas linhas abaixo se seguiu o local de instalação sugerido.

```bash
cd ~/dispersao-atmosferica-rline-aermod
source .venv/bin/activate
```

- Se já simulou, retome na [conferência da rodada](#9-conferir-a-rodada).
- Se só criou os arquivos de entrada, avance para [preparar a meteorologia](#7-preparar-a-meteorologia).
- Para uma experiência diferente, siga [Meu primeiro caso](MEU_CASO.md).

**Para guardar o trabalho**, copie a pasta inteira `meu-primeiro-teste` para
fora de `build/`. A [seção de cópias](RESULTADOS.md#guardar-e-verificar-uma-cópia)
ensina a conferir a cópia. O comando `make clean` apaga todo o conteúdo de
`build/`, inclusive seus exemplos e relatórios. Ele é desnecessário para repetir uma atividade.
