# Dispersão atmosférica de poluentes veiculares com RLINE e AERMOD

**[Comece aqui: instalação e primeira simulação](docs/PRIMEIROS_PASSOS.md)** ·
**[Entenda o pipeline](docs/PIPELINE.md)** · [Leia os resultados](docs/RESULTADOS.md) ·
[Ajuda](docs/AJUDA.md) · [Manual completo](docs/README.md)

Como varia a concentração de um poluente quando nos afastamos de uma estrada?
Você pode investigar essa pergunta com uma via fictícia de 200 metros e um dia
de vento simulado. Os arquivos de entrada são gerados pelo projeto. Para
começar, basta seguir os comandos no Linux ou no Ubuntu dentro do Windows.

**Para ler diretamente no GitHub**, siga os capítulos Markdown abaixo.
**Para consultar sem internet**, salve o [manual interativo em HTML](docs/manual-rline.html)
e abra-o no navegador. Se estiver no GitHub, use o botão de download do arquivo.
Na versão interativa, os blocos de comandos têm um botão **Copiar**.

![Exercício sintético. À esquerda, a estrada atravessa a grade. À direita, os dois modelos estimam as maiores concentrações junto ao eixo da via.](docs/exemplos/perfil.png)

*Exemplo de saída. Cada ponto da curva à direita representa um local de cálculo.
Os números são didáticos. [Aprenda a ler os dois painéis](docs/RESULTADOS.md).*

## Aprenda em quatro capítulos

1. [Primeiros passos](docs/PRIMEIROS_PASSOS.md): instale os programas e execute um caso pequeno.
2. [Da meteorologia à concentração](docs/PIPELINE.md): acompanhe os dados pelo pré-processador, os dois modelos e o pós-processamento.
3. [Resultados](docs/RESULTADOS.md): leia as tabelas, os gráficos e os avisos.
4. [Meu primeiro caso](docs/MEU_CASO.md): altere a emissão e compare os resultados.

Se quiser, leia o capítulo do pipeline antes de instalar. Todos usam a mesma
estrada fictícia de 200 m, 24 horas de meteorologia e 25 receptores.

## Consultas e aplicações

| O que você quer fazer? | Abra este guia |
|---|---|
| Entender o que o RLINE calcula | [Conceitos e arquivos do RLINE](GUIA_RLINE.md) |
| Simular CO no Rio de Janeiro e comparar com uma estação | [Copacabana](docs/BRASIL.md) |
| Ver mapas de calor, importar uma via ou trabalhar no QGIS | [Mapas](docs/MAPAS.md) |
| Preparar dados próprios | [Formatos de entrada](docs/FORMATOS_DE_ENTRADA.md) |
| Consultar comandos e scripts | [Scripts por etapa](docs/SCRIPTS.md) |
| Conferir a experiência de execução e os resultados de referência | [Caderno de execução](docs/NOTAS_DE_EXECUCAO.md) |
| Reproduzir as rodadas históricas ou revisar o código | [Guia técnico](docs/GUIA_PROJETO.md) |

## O que acontece durante uma simulação?

1. Você descreve a estrada, a taxa de emissão e os pontos onde quer calcular a
   concentração. Cada ponto se chama **receptor**.
2. O **AERMET** verifica e prepara a meteorologia, produzindo um arquivo de
   superfície e um arquivo de perfil vertical.
3. O **RLINE v1.2** calcula a contribuição da via a cada hora. O **AERMOD**
   usa sua própria implementação de uma fonte chamada
   RLINE. Nesta configuração ele fornece a média do período.
4. O projeto compara as médias nos mesmos pontos, confere os arquivos e cria
   tabelas e gráficos. Casos com localização geográfica também produzem mapas.

[Veja o fluxo completo, com entradas, saídas e comandos por etapa](docs/PIPELINE.md).

**O que o resultado significa?** A concentração calculada representa a parcela
atribuída às fontes incluídas no cenário. A qualidade do ar em uma cidade
depende de outras fontes e condições. Uma rodada completa, por si só, não
demonstra conformidade regulatória. Veja os [limites de interpretação](docs/VALIDACAO_CIENTIFICA.md).

## Já fez a instalação?

Volte à pasta do projeto e ative o ambiente. Os caminhos seguem o
[tutorial](docs/PRIMEIROS_PASSOS.md).

```bash
cd ~/dispersao-atmosferica-rline-aermod
source .venv/bin/activate
```

Escolha **uma** das atividades abaixo. Para abrir um resultado já gerado,
use o caminho da última coluna. Cada nova simulação precisa de uma pasta livre.

| Atividade | Comando | Onde começar a leitura |
|---|---|---|
| Rever a integridade do primeiro teste | `python scripts/teste_casos.py --exigir-manifesto build/examples/meu-primeiro-teste/case` | `build/examples/meu-primeiro-teste/case/resumo.txt` |
| Desenhar um mapa com resultados históricos e posição ilustrativa | `make geo-example` | `build/reports/exemplo-geo/mapas/mapa.html` |
| Executar o exemplo de Copacabana após compilar os modelos | `make brasil-example` | `build/examples/copacabana/comparacao.csv` |

**Preserve seus resultados.** A pasta `build/` fica fora do controle de
versão. Faça uma cópia das rodadas importantes antes de qualquer limpeza.
Os comandos de reprodução dos casos históricos ficam no
[guia técnico](docs/GUIA_PROJETO.md) porque podem substituir arquivos de referência.

[Manual original do RLINE em inglês](RLINE_UserGuide_11-13-2013.pdf) ·
[Reprodutibilidade](docs/REPRODUCIBILITY.md) · [Contribuição](CONTRIBUTING.md) ·
[Origem dos componentes](NOTICE)
