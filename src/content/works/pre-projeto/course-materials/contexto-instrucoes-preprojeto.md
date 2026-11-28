# Contexto das instruções do pré-projeto

Registro em 27/11/2026 para retomada de contexto por assistentes de IA.

## Fonte e escopo

Fonte: [slides de instruções do professor](../ccm-002-instrucoes-preprojeto-2026.3%20(1).pdf), 11 páginas, CCM-002, Metodologia de Pesquisa em Ciência da Computação, 2026.3. Professores: Carlos A. Kamienski e Jesús P. Mena-Chalco. As páginas abaixo são as posições no PDF, contando a capa como página 1.

Estes slides contêm as regras da atividade; não são a apresentação da pesquisa de Eduardo. O conteúdo científico está em `../work.md`. As datas abaixo são as anunciadas nos slides da turma 2026.3, não comprovação de entrega nem confirmação de uma agenda individual atualizada.

## Regras para consulta rápida

| Item | Regra dos slides | Páginas |
|---|---|---|
| Proposta inicial | Até 2 páginas, incluindo referências e declaração de uso de IA; prazo anunciado: 25/10 | 4, 9, 10 |
| Relatório final | Até 6 páginas, incluindo referências e declaração de uso de IA; prazo anunciado: 22/11 | 5, 9, 10 |
| Defesa | Apresentações em aula de 30/11 a 09/12; reposição em 14 e 16/12, se necessário | 7, 10 |
| Obrigatoriedade | Apresentar o próprio pré-projeto e participar das bancas dos outros alunos | 7 |
| Organização das bancas | Definição com uma semana de antecedência; membros recebem o documento previamente para estudar e preparar perguntas | 7 |
| Composição | Três membros: presidente e dois membros que fazem perguntas e comentários | 8 |
| Duração | Aproximadamente 15 a 20 minutos para toda a banca: apresentação, perguntas, respostas e discussão | 8 |
| Uso de IA | Toda entrega deve declarar como a IA foi usada ou informar explicitamente que não foi usada | 9 |

## Objetivo e evolução esperada

O objetivo é vivenciar a concepção, escrita, feedback e defesa de um projeto preliminar, transformando uma ideia em proposta clara e defensável. É preciso definir o problema, justificar sua relevância, propor uma estratégia inicial de investigação e comunicar/defender as escolhas (p. 1–3).

A proposta inicial deve apresentar problema, motivação, objetivos e estratégia inicial de pesquisa com clareza suficiente para discussão e aprimoramento. Ela existe para receber feedback antes da versão final (p. 3–4).

O relatório final deve refletir amadurecimento, e não apenas aumento de extensão. Deve considerar o feedback e incorporar os comentários quando pertinentes. Questões abertas são aceitáveis; decisões justificadas e um plano coerente são centrais (p. 5).

## Preparação para a defesa

Explicar o projeto com clareza e dentro do tempo, ouvir perguntas, justificar escolhas, reconhecer limitações e usar a discussão para refinar a pesquisa. Participar das bancas dos colegas também integra o aprendizado (p. 6).

O presidente coordena a banca, controla o tempo e equilibra apresentação, perguntas, respostas e discussão. Os outros dois membros fazem perguntas e comentários. O tempo das perguntas é distribuído entre os membros (p. 8).

Os slides não fixam um tempo exclusivo para a fala do autor, número de slides, data individual da defesa ou nomes da banca. Não interpretar os 15–20 minutos como tempo exclusivo de exposição. Qualquer distribuição mais específica deve ser identificada como planejamento, até haver orientação adicional.

## Declaração de IA

A declaração deve ser breve e objetiva, caber no limite total de páginas e descrever o uso efetivo. O aluno permanece responsável pela verificação, coerência e autoria intelectual. Caso não haja uso de IA, a ausência deve ser declarada explicitamente (p. 9).

## Contexto científico local em 27/11/2026

Esta seção deriva de `../work.md` e `../README.md`, versões de 26/11/2026, e não dos slides da disciplina. Reler essas fontes antes de afirmar o estado atual da pesquisa.

- Autor: Eduardo Pinhata, UFABC, pós-graduação em Ciência da Computação.
- Tema: orientação por LLM na recuperação de heurísticas em estagnação, com estudo de caso no planejamento integrado de produção e distribuição de cartões.
- Pergunta: em quais condições a escolha de estratégias de recuperação por LLM produz ganhos de qualidade que compensam seu custo computacional frente a estratégias convencionais?
- Método principal: Fix-and-Optimize, inicialmente precedido por Relax-and-Fix. A LLM escolhe ações de um catálogo implementado; não gera código executável.
- Comparação planejada: controladores com os mesmos indicadores e ações, sob tempo total equivalente, incluindo consultas à LLM; investigar também a contribuição do histórico da busca.
- Estado exploratório: gerador e métodos implementados, quatro decisões reais mediadas pelo modelo da conversa, sem API automática. Nenhuma vantagem da LLM demonstrada. Três checkpoints já eram ótimos; no quarto não foi comprovada margem de melhoria.
- Contagens registradas: 14 instâncias distintas; 35 registros método/execução na campanha inicial e 22 ramos em seis checkpoints nas recuperações. Essas unidades não equivalem a 57 instâncias independentes.
- `work.md` se identifica como versão de trabalho para revisão do autor, não como versão submetida. Não deduzir submissão a partir dos prazos dos slides.

## Mapa de retomada

1. `../work.md`: pergunta, hipótese, antecedentes, objetivos e método planejado.
2. `feedback-professor.rtf`: comentários do professor; consultar ao revisar a versão final.
3. `proposta-inicial-submetida.pdf`: proposta inicial efetivamente identificada como submetida.
4. `modelo-pre-projeto-final.zip` e `examples/`: modelo e exemplos da disciplina; consultar para requisitos de formatação não detalhados nestes slides.
5. `../experiments/reports/relatorio-experimentos.md`: resultados, limitações e evidências experimentais.
6. `../experiments/README.md`: índice de códigos, dados e etapas.
7. `../references/estado-da-arte-estagnacao.md`: levantamento bibliográfico.

## Conferência antes de preparar uma entrega

- Verificar problema, relevância, objetivos, estratégia de investigação e justificativa das decisões.
- Considerar o feedback recebido e distinguir resultados exploratórios de avaliação futura.
- Conferir o limite no PDF final renderizado: referências e declaração de IA contam.
- Descrever o uso real de IA e verificar referências e afirmações científicas.
- Para a defesa, reservar espaço para perguntas e respostas dentro do tempo total; confirmar orientações específicas que não constam dos slides.

## Rastreabilidade

A transcrição textual integral está em `instrucoes-preprojeto-2026.3.extraido.txt`, dividida por página. A transcrição auxilia buscas; consultar o PDF original para conferir layout ou eventuais ambiguidades da extração.

SHA-256 do PDF lido: `37364e15e5dd8008640fda9e3ae0c5776c93d5fe5cddbeecd4879a9e111614c5`.
