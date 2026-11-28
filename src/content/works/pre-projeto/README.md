# Pré-projeto — guia da pasta

**Para imprimir:** [Passo a passo dos experimentos — PDF](experiments/reports/progress-update/main.pdf).

Organizado e atualizado em 26/11/2026.

## Para ler primeiro

0. **[Contexto das instruções e da defesa](course-materials/contexto-instrucoes-preprojeto.md)** — limites de páginas, prazos anunciados, banca, uso de IA e mapa de retomada para assistentes; extraído dos slides em 27/11/2026.
1. **[Pré-projeto](work.md)** — pergunta de pesquisa, antecedentes e método planejado, agora alinhados a Relax-and-Fix e Fix-and-Optimize.
2. **[Relatório científico consolidado](experiments/reports/relatorio-experimentos.md)** — tudo que foi executado, com tabelas, resultados negativos e limitações.
3. **[Guia dos experimentos](experiments/README.md)** — acesso aos códigos, dados e relatórios de cada etapa.

## Organização

| Pasta/arquivo | Conteúdo |
|---|---|
| `work.md` | Fonte principal do pré-projeto |
| `course-materials/` | Proposta submetida, feedback, modelo fornecido e exemplos do professor |
| `references/` | Levantamento bibliográfico e atualização sobre Amaral |
| `experiments/reports/` | Relatório consolidado, CSVs e manifestos de rastreabilidade |
| `experiments/instance-generator/` | Gerador, configuração e primeiras instâncias |
| `experiments/heuristics/` | Modelo, RF/FO, detector, pilotos, testes e resultados por etapa |

**Situação atual:** gerador e métodos implementados; quatro decisões reais pelo modelo desta conversa, sem API automática. Nenhuma vantagem da LLM foi demonstrada. Três dos quatro checkpoints mediados já eram ótimos; no quarto não foi comprovada margem de melhoria.

## Tabelas para análise

- [Campanha inicial — CSV](experiments/reports/resultados-consolidados.csv): 35 registros método/execução.
- [Recuperações — CSV](experiments/reports/recuperacoes-consolidadas.csv): 22 ramos em seis checkpoints.

Os dois CSVs descrevem unidades diferentes; não equivalem a 57 instâncias independentes. Existem 14 instâncias distintas em todo o trabalho até aqui. Os dados brutos permanecem nas pastas das respectivas etapas.

## Materiais da disciplina

- [Proposta inicial submetida](course-materials/proposta-inicial-submetida.pdf).
- [Feedback do professor](course-materials/feedback-professor.rtf).
- [Modelo para a entrega final](course-materials/modelo-pre-projeto-final.zip).
- [Exemplos recomendados](course-materials/examples).
- [Levantamento de referências](references/estado-da-arte-estagnacao.md).

A reorganização preservou o código, os resultados brutos e a localização de `work.md`, exigida pelo fluxo acadêmico do repositório. Esta pasta não foi publicada nem marcada como entrega final.
