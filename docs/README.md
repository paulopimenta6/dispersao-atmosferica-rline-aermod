# Manual do usuário do RLINE

[Início do projeto](../README.md) · [Primeira instalação](PRIMEIROS_PASSOS.md) · [Ajuda com erros](AJUDA.md)

Se está começando, siga os quatro capítulos em ordem. Eles usam o mesmo
exemplo, com dados fictícios. Leia o pipeline antes da instalação se quiser
entender como os programas se relacionam. Os outros guias atendem a tarefas específicas.

Os guias Markdown são a referência principal, para leitura diretamente no GitHub.
O [manual interativo em HTML](manual-rline.html) reúne os capítulos
introdutórios, os scripts e o caderno de execução para leitura offline.

## Aprenda com uma estrada de 200 m

| Etapa | O que você vai conseguir fazer | Como saber se deu certo |
|---|---|---|
| 1. [Primeiros passos](PRIMEIROS_PASSOS.md) | Preparar o Linux ou Windows com Ubuntu, compilar e simular | 25 receptores, 24 horas e 600 registros horários |
| 2. [Da meteorologia à concentração](PIPELINE.md) | Entender entradas e saídas do AERMET, AERMOD, RLINE e Python | Saber quais arquivos passam de uma etapa à outra |
| 3. [Ler os resultados](RESULTADOS.md) | Abrir o CSV, localizar um pico e interpretar dois gráficos | Encontrar o mesmo ponto no gráfico e na tabela |
| 4. [Meu primeiro caso](MEU_CASO.md) | Alterar a emissão com a mesma meteorologia ou usar apenas o RLINE | Comparar as médias das duas rodadas em um mesmo receptor |

## Explore mapas e dados brasileiros

| Tarefa | Guia |
|---|---|
| Comparar a contribuição de um trecho da Rua Barata Ribeiro com o CO ambiente | [Um dia em Copacabana](BRASIL.md) |
| Abrir o mapa de calor, acompanhar as horas e usar o QGIS | [Mapas de concentração e emissões](MAPAS.md) |
| Preparar uma estrada curva | [Importar a geometria e rodar os modelos](MAPAS.md#importe-uma-via-e-execute-os-modelos) |
| Usar seus próprios dados de emissão e meteorologia | [Formatos, unidades e regras de entrada](FORMATOS_DE_ENTRADA.md) |
| Resolver falhas de instalação, execução, mapas ou integridade | [Ajuda por sintoma](AJUDA.md) |

## Palavras que aparecem nos guias

| Termo | Significado prático |
|---|---|
| Fonte | Trecho da via que libera o poluente |
| Emissão | Massa de poluente liberada por unidade de tempo, às vezes também por metro ou metro quadrado |
| Receptor | Ponto onde o programa calcula a concentração. Pode existir sem sensor físico |
| Grade | Conjunto ordenado de receptores |
| Concentração | Massa do poluente por volume de ar |
| Caso e rodada | O caso descreve o cenário. Uma rodada é uma execução desse caso |
| Pipeline | Sequência que prepara dados, executa modelos e verifica as saídas |
| Terminal | Janela onde você digita os comandos e lê as respostas |
| Log | Arquivo de texto com o registro da execução |
| Manifesto e hash | O manifesto lista arquivos e seus códigos de verificação. O hash muda se o conteúdo mudar |
| Georreferência | Informação que liga os pontos do exercício a uma posição na Terra |

## Consultas durante a execução

- [Scripts por etapa](SCRIPTS.md): o que cada comando faz e qual programa executa.
- [Caderno de execução](NOTAS_DE_EXECUCAO.md): uma rodada verificada, dificuldades de instalação, avisos e comparação dos resultados.
- [Ajuda](AJUDA.md): resolver um erro antes de avançar.

## Referências para aprofundar

- [Como funciona o RLINE v1.2](../GUIA_RLINE.md) e [manual original em inglês](../RLINE_UserGuide_11-13-2013.pdf).
- [Guia técnico do projeto](GUIA_PROJETO.md), [caso canônico](../GUIA_PIPELINE_AERMET_AERMOD_RLINE.md)
  e [compilação do RLINE](../PLANO_Compilacao_Uso_RLINE.md).
- [Política de validação e avisos](VALIDACAO_CIENTIFICA.md) e
  [comparação com medições de campo](VALIDACAO_CIENTIFICA.md#validação-com-observações-de-campo).
- [Reprodutibilidade](REPRODUCIBILITY.md), [origem dos arquivos](../provenance/README.md),
  [contribuição](../CONTRIBUTING.md) e [melhorias previstas](ROADMAP_MELHORIAS.md).

Os documentos [de implementação](../PIPELINE_IMPLEMENTACAO.txt) e
[de planejamento original](../PLANO_MELHORIAS_PROJETO.md) registram decisões
anteriores. Para os procedimentos atuais, use os guias acima.
