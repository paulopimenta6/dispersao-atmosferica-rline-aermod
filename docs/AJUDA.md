# Ajuda durante a execução

[Índice](README.md) · [Primeiros passos](PRIMEIROS_PASSOS.md)

**Pare na primeira falha.** Guarde o comando e a primeira mensagem de erro.
No fim da saída, o projeto costuma indicar o caminho de um arquivo de registro
com a expressão `Log exclusivo`. Um arquivo antigo na pasta do caso pode
pertencer à última rodada bem-sucedida.

## Em que etapa você está?

| Sinal no terminal | O que fazer |
|---|---|
| `No such file or directory`, `can't open file` ou Make não encontra um alvo | [Conferir a pasta e o ambiente](#pasta-e-ambiente) |
| `[FALTA]`, `command not found` ou versão incompatível | [Instalar os pré-requisitos](PRIMEIROS_PASSOS.md#2-instalar-os-pré-requisitos) |
| `No module named`, `externally-managed-environment` | [Verificar as bibliotecas](#bibliotecas-python) |
| `binario ... nao encontrado` ou erro do Make | [Conferir a compilação](#compilação) |
| `destino ja existe` ou `File exists` | [Preservar o exemplo anterior](#destino-existente) |
| `config invalido` ou erro de JSON | [Verificar as entradas](#entradas-e-meteorologia) |
| `ONSITE.SFC`, `ONSITE.PFL`, `OS_ID` ou horas divergentes | [Conferir a meteorologia](#entradas-e-meteorologia) |
| `[FAIL]`, hash diferente, manifesto ausente | [Conferir os arquivos](#falha-na-validação) |
| Mapa vazio ou sem botão de reprodução | [Abrir gráficos e mapas](#gráficos-e-mapas) |

## Pasta e ambiente

Na instalação sugerida, execute cada linha separadamente.

```bash
cd ~/dispersao-atmosferica-rline-aermod
pwd
ls README.md Makefile scripts/verificar_ambiente.sh
bash scripts/verificar_ambiente.sh
```

Se baixou o projeto em outra pasta, abra o terminal dentro dela. Se o diagnóstico
mostrar `[FALTA]`, resolva o item indicado. Quando estiver tudo pronto,
ative o ambiente que criou na [instalação](PRIMEIROS_PASSOS.md#4-preparar-o-python).

```bash
source .venv/bin/activate
python -c "import sys; print(sys.executable)"
```

O caminho deve apontar para o Python da pasta `.venv`. Se o arquivo
`activate` estiver ausente, confira se está na pasta certa com `ls -a`.

## Python antigo

Confira `python3 --version`. Para Python 3.10 ou anterior, use um ambiente
Linux com Python 3.11 ou mais recente, como Ubuntu 24.04. Se já tiver um
interpretador compatível instalado em paralelo, por exemplo `python3.12`,
verifique `python3.12 --version` e crie um ambiente com nome próprio.

```bash
python3.12 -m venv .venv312
source .venv312/bin/activate
bash scripts/verificar_ambiente.sh
```

Esse caminho exige o módulo `venv` da mesma versão do interpretador.
Continue com `bash .github/scripts/install-python-deps.sh`. Use
`source .venv312/bin/activate` toda vez que voltar. Preserve a instalação
do Python que veio com o sistema.

## Bibliotecas Python

Confirme o ambiente ativo antes de instalar. Se a criação de `.venv`
falhou por falta de `ensurepip`, instale `python3-venv` no Ubuntu e refaça
a [etapa 4](PRIMEIROS_PASSOS.md#4-preparar-o-python). Se faltarem pacotes,
inclusive os de mapas, repita a instalação no ambiente do projeto.

```bash
bash .github/scripts/install-python-deps.sh
python -m pip check
```

Use a conexão à internet para baixar as dependências. Erros de conexão,
proxy ou certificado devem ser resolvidos antes de prosseguir. Em uma
rede institucional, peça orientação ao suporte local. Evite `sudo pip`.

## Compilação

Execute `make models` na raiz e procure o **primeiro** erro. Se faltar
`gfortran`, `make` ou `patch`, volte à instalação de pacotes. Se uma soma
SHA-256 divergir, preserve as alterações locais e compare os arquivos com
uma cópia íntegra da mesma versão do projeto. Mantenha as verificações
ativas. Os programas esperados ficam em `build/`.

Se o terminal parece parado, aguarde o comando terminar. Os scripts de
execução têm limites de tempo. Se aparecer um aviso de execução simultânea,
use outra pasta para o novo caso ou aguarde o fim do anterior. A presença
de um arquivo `.lock` por si só não significa que o cálculo ainda está ativo.
Preserve esse arquivo.

## Destino existente

Se só quer **rever os resultados**, volte à
[verificação da rodada](PRIMEIROS_PASSOS.md#9-conferir-a-rodada).
Para **repetir**, escolha um nome novo e use o mesmo nome em todas as etapas.
Por exemplo, os comandos abaixo preparam uma nova pasta.

```bash
python scripts/gerar_dados_exemplo.py --name meu-teste-02
cat build/examples/meu-teste-02/EXECUCAO.md
```

O arquivo `EXECUCAO.md` contém os comandos já adaptados. Para o exemplo
brasileiro, use `make brasil-example BRASIL_DIR=build/examples/copacabana-02`.
O gerador protege o destino. Reexecutar um modelo numa pasta existente pode
atualizar os resultados anteriores. [Faça uma cópia](RESULTADOS.md#guardar-e-verificar-uma-cópia)
antes de alterar dados importantes.

## Entradas e meteorologia

- **JSON.** Confira aspas duplas, chaves, vírgulas e ponto decimal. O comando
  `python -m json.tool build/examples/meu-primeiro-teste/case/config.json`
  indica a linha de um erro de escrita. Para o seu caso, use o caminho do
  seu arquivo. Corrija o JSON e regenere a entrada em uma pasta de trabalho.
- **SFC ou PFL ausente.** Confira se o AERMET terminou e publicou os dois
  arquivos na mesma pasta. Depois execute o bloco completo com
  `DIR_DADOS_AERMET` e `bash scripts/run_caso.sh`.
- **Ano, estação ou número de períodos divergente.** Compare o cabeçalho e as
  primeiras linhas do SFC com o `config.json`. Use a meteorologia preparada
  para aquele local e período. Confira também o horário local e os controles
  `XDATES`. Preserve os valores originais para investigar a causa.

```bash
head -n 3 build/examples/meu-primeiro-teste/meteorology/ONSITE.SFC
cat build/examples/meu-primeiro-teste/case/config.json
```

Se houver dúvida sobre campos e unidades, consulte os
[formatos de entrada](FORMATOS_DE_ENTRADA.md).

## Falha na validação

Confirme que passou a pasta que **contém** `config.json` ao validador.
No primeiro exercício ela termina em `/case`. Na via importada ela é
`build/examples/via-geo`. O teste completo exige AERMOD e RLINE.

Se uma assinatura divergir, identifique o arquivo indicado e confira se
a pasta foi copiada por inteiro. Salvar um CSV pela planilha, mesmo sem
alterar valores visíveis, pode mudar a formatação. Recupere uma cópia
verificada ou refaça o caso em outro destino. Mantenha o manifesto original.

Se o aviso for de convergência, leia a
[orientação científica](VALIDACAO_CIENTIFICA.md#investigar-um-alerta-de-convergência).
Um aviso específico do modelo pode aparecer mesmo com os testes de
integridade aprovados.

## Gráficos e mapas

- No primeiro exercício procure dois PNGs em `case/graficos/`. Para obter
  HTML e mapas geográficos, siga o [guia de mapas](MAPAS.md).
- Se aparecer apenas **Carregando o mapa**, confira o acesso à internet.
  Sem internet, abra `atlas.pdf`. Se apenas as ruas desaparecerem, teste
  **Sem fundo**. Se o painel estiver fechado, clique em **Dispersão viária**.
- Escolha **RLINE · evolução horária** no campo **Variável** para ativar o
  botão **Reproduzir**.
- Se o Matplotlib reclamar de uma pasta de cache sem permissão de escrita,
  execute na raiz `mkdir -p build/matplotlib-cache` e depois
  `export MPLCONFIGDIR="$PWD/build/matplotlib-cache"` no mesmo terminal.

## Se ainda precisar de ajuda

Registre em que etapa parou, o sistema usado, a saída de `python --version`,
o resultado de `git rev-parse --short HEAD`, o comando executado e as
linhas em torno do primeiro erro. Na primeira simulação, estes comandos
listam os arquivos de registro mais recentes primeiro.

```bash
ls -lt build/examples/meu-primeiro-teste/meteorology/logs
ls -lt build/examples/meu-primeiro-teste/case/logs
```

Abra o arquivo `.log` da etapa que falhou em um editor de texto.
Se uma etapa ainda não começou, sua pasta de registros pode não existir.
Antes de compartilhar, retire dados pessoais, credenciais e caminhos privados.
