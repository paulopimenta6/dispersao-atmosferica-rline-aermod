# Dispersão atmosférica de poluentes veiculares com RLINE e AERMOD

**[Comece aqui, da instalação ao primeiro gráfico](docs/PRIMEIROS_PASSOS.md)** ·
[Entenda os resultados](docs/RESULTADOS.md) · [Resolva um erro](docs/AJUDA.md) ·
[Todos os guias](docs/README.md)

Como varia a concentração de um poluente quando nos afastamos de uma estrada?
Você pode investigar essa pergunta com uma via fictícia de 200 metros e um dia
de vento simulado. Os arquivos de entrada são gerados pelo projeto. Para
começar, basta seguir os comandos no Linux ou no Ubuntu dentro do Windows.

**Para consultar sem internet**, baixe o [manual em PDF](docs/manual-rline.pdf)
ou salve o [manual interativo](docs/manual-rline.html) e abra o arquivo
HTML no navegador. Se estiver no GitHub, use o botão de download do arquivo.
Na versão interativa, cada bloco de comandos tem um botão **Copiar**.

![Exercício sintético. À esquerda, a estrada atravessa a grade. À direita, os dois modelos estimam as maiores concentrações junto ao eixo da via.](docs/exemplos/perfil.png)

*Exemplo de saída. Cada ponto da curva à direita representa um local de cálculo.
Os números são didáticos. [Aprenda a ler os dois painéis](docs/RESULTADOS.md).*

## Escolha por onde começar

| O que você quer fazer? | Abra este guia |
|---|---|
| Usar o terminal pela primeira vez, instalar e executar | [Primeiros passos](docs/PRIMEIROS_PASSOS.md) |
| Entender o que o RLINE calcula | [Conceitos e arquivos do RLINE](GUIA_RLINE.md) |
| Abrir os gráficos e a tabela no Excel ou LibreOffice | [Ler os resultados](docs/RESULTADOS.md) |
| Alterar a emissão ou rodar só o RLINE | [Meu primeiro caso](docs/MEU_CASO.md) |
| Simular CO no Rio de Janeiro e comparar com uma estação | [Copacabana](docs/BRASIL.md) |
| Ver mapas de calor, importar uma via ou trabalhar no QGIS | [Mapas](docs/MAPAS.md) |
| Preparar dados próprios | [Formatos de entrada](docs/FORMATOS_DE_ENTRADA.md) |
| Reproduzir as rodadas de referência ou revisar o código | [Guia técnico](docs/GUIA_PROJETO.md) |

## O que acontece durante uma simulação?

1. Você descreve a estrada, a taxa de emissão e os pontos onde quer calcular a
   concentração. Cada ponto se chama **receptor**.
2. O **AERMET** prepara os dados meteorológicos, como vento e temperatura.
3. O **RLINE v1.2** calcula a contribuição da via a cada hora. O **AERMOD**
   usa sua própria implementação de uma fonte chamada
   RLINE. Nesta configuração ele fornece a média do período.
4. O projeto compara as médias nos mesmos pontos, confere os arquivos e cria
   tabelas e gráficos. Casos com localização geográfica também produzem mapas.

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
