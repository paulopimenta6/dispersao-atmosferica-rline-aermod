# Scripts e comandos por etapa

[Índice](README.md) · [Pipeline](PIPELINE.md) · [Caderno de execução](NOTAS_DE_EXECUCAO.md)

O roteiro inicial usa quatro comandos, além da compilação. Este capítulo é uma consulta para quando você quiser entender o que cada ferramenta faz ou executar uma etapa individualmente.

A divisão encontrada no repositório é bastante coerente: **Makefile e Bash** compilam, coordenam e isolam os executáveis Fortran; **Python** gera entradas, executa tarefas mais abrangentes, trata arquivos e fornece a análise e as verificações. Não existe um script Python genérico dedicado à compilação nesta revisão.

| Script ou comando | O que faz | Uso recomendado |
|---|---|---|
| make models | Compila os quatro executáveis padrão; sem Python como coordenador do build | Primeira instalação ou atualização dos fontes |
| .github/scripts/build-models.sh | Executa build limpo por componente ou todos, inclui debug e verifica se a árvore Git permaneceu intacta | CI ou cópia descartável; modo all chama make clean e apaga build/ |
| .github/scripts/install-python-deps.sh | Instala dependências Python travadas, incluindo dev e geo | Ambiente virtual ativo |
| scripts/gerar_dados_exemplo.py | Cria meteorologia sintética, configuração e controles dos dois modelos, além de manifesto inicial | Primeiro exemplo; não calcula as concentrações |
| scripts/gerar_caso.py | Lê e valida config.json, gera as entradas dos modelos | Casos novos a partir de parâmetros próprios; pode invalidar saídas antigas se reutilizar mesma pasta |
| scripts/gerar_grade.py | Gera entradas RLINE a partir dos parâmetros da grade, via e emissão | RLINE isolado; a saída padrão aponta para Caso_Pipeline/rodada_rline, portanto indique uma nova pasta |
| scripts/caso_brasil.py | Prepara dados brasileiros, chama AERMET e run_caso.sh com subprocess, verifica manifesto e compara com a estação | Automação completa de Copacabana, depois do build |
| scripts/postprocess_caso.py | Lê resultados já existentes, gera tabelas, gráficos e resumo | Chamado automaticamente por run_caso.sh; não é um comando de compilação |
| scripts/teste_casos.py | Valida cobertura de horas/receptores, integridade, pares e métricas | Execute após cada rodada, indicando o caminho |
| scripts/mapas.py | Importa geometria de via e exporta mapas/camadas | Casos com georreferência; não substitui AERMET/modelos |
| scripts/scientific_regression.py | Orquestra testes e experimentos de regressão; opcionalmente executa o pipeline canônico e o lote em diretórios temporários | Desenvolvimento e reprodução; exige binários previamente compilados (make scientific-regression é a entrada pelo Makefile) |
| scripts/gerar_resumo_qualidade.py e scripts/comparar_campo.py | Relatórios de qualidade e de comparação com observações de experimentos de campo | Estudo técnico; não são a simulação inicial |
| scripts/plot_casos_resumo.py | Resumo gráfico de diversos casos | Análise de lote; controle o destino para não substituir gráfico histórico |
| scripts/write_run_manifest.py | Grava metadados da execução para os wrappers | Interno, chamado pela automação |
| Caso_Pipeline/scripts/*.py | Gerador meteorológico e três rotinas de comparação e gráficos da rota histórica (mais um módulo comum) | Chamados por run_pipeline.sh, na cópia separada |

A geração do caso sintético, a geração de caso com outra emissão, o teste estrutural e a automação brasileira foram executados nesta revisão. Os demais scripts da tabela foram identificados por leitura do código. O caso histórico de 120 h, a regressão EPA completa e toda a suíte de testes não fizeram parte dessa execução. Consulte o [caderno de execução](NOTAS_DE_EXECUCAO.md).

## Um caminho para cada situação

A arquitetura separa a compilação e execução dos modelos dos cálculos de análise em Python. Para quem está aprendendo, usar o roteiro explícito em quatro comandos (gerar → AERMET → caso → verificar). Não há um comando Python genérico que faça a compilação e todo o exemplo sintético por conta própria. Para Copacabana o script `caso_brasil.py` já integra a preparação, a execução e a comparação; a compilação continua sendo um passo separado. Para a reprodução dos casos históricos, use o [guia técnico](GUIA_PROJETO.md#rodadas-em-cópia-separada).
