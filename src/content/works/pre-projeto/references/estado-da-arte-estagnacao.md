# Estado da arte sobre orientação de heurísticas por LLM em situações de estagnação

## Atualização do recorte — 26/11/2026

A dissertação de João Victor Duda do Amaral, defendida em 2025 e disponibilizada em 2026, é antecedente direto: retoma o problema integrado de Pinto e avalia Relax-and-Fix seguido de Fix-and-Optimize. Propõe como continuidade a adaptação das partições e uso de aprendizado de máquina. [Registro e DOI](https://doi.org/10.11606/D.55.2025.tde-29062026-134959).

O recorte adotado passou a ser seleção de partições de FO durante estagnação, com RF como construtor inicial. ALNS permanece como trabalho relacionado, não como implementação principal atual. O código usa HiGHS e contém interpretações explícitas das equações; não reproduz os dados ou o código original.

Os pilotos locais foram consolidados no [relatório experimental](../experiments/reports/relatorio-experimentos.md). Houve quatro decisões pelo modelo da conversa, sem integração automática, e nenhuma vantagem observada nesses casos; três checkpoints já eram ótimos. Isso não estabelece novidade nem invalida a hipótese geral: limita o que a evidência atual permite concluir. Esta atualização incorpora o trabalho já consultado e os experimentos locais; não representa uma nova busca bibliográfica sistemática.

## Levantamento original

Levantamento exploratório realizado em 23 de novembro de 2026 para apoiar o pré-projeto. A direção escolhida é usar uma LLM durante a execução de uma heurística, acionada por sinais de estagnação. A busca não constitui revisão sistemática nem comprovação de originalidade.

## Escopo e procedimento da busca

Foram consultados artigos e registros de editoras, anais e preprints, com combinações de large language models, stagnation, online operator selection, event-triggered, search control, metaheuristic e production scheduling. Também foram feitas buscas específicas sobre produção e distribuição de cartões de crédito. Foram priorizados mecanismos de controle durante a resolução de uma instância. Trabalhos de geração de algoritmos foram separados como antecedentes. Os resultados abaixo distinguem leitura das seções metodológicas em HTML de consulta a resumo e registro bibliográfico.

## Revisão de referência de Da Ros e colaboradores

DA ROS, Francesca; SOPRANO, Michael; DI GASPERO, Luca; ROITERO, Kevin. Large Language Models for Combinatorial Optimization: A Systematic Review. ACM Computing Surveys, 58(11), 2026. DOI: [10.1145/3801961](https://doi.org/10.1145/3801961).

Esta é a revisão de base utilizada na proposta inicial e deve organizar o panorama da versão final. A seção 6.1.2 situa o uso de LLMs nos métodos de solução, distinguindo geração de código, geração de soluções, ajuste de parâmetros e seleção de algoritmos. A seção 7 propõe investigar ajuste dinâmico de metaheurísticas e troca de estratégias conforme o estado da busca, além da expansão de vizinhanças. Essa direção fundamenta a motivação do projeto.

O corte bibliográfico é o final de 2024, embora a publicação seja de 2026. A seção 5.3.2 informa busca em Scopus e Google Scholar em 7 de janeiro de 2025; o fluxograma registra rastreamento de citações em 13 de janeiro. A revisão inclui 103 estudos. Portanto, o levantamento de trabalhos de 2025–2026 complementa a revisão. A indicação de uma direção futura não deve ser tratada como evidência de que ela permaneceu inexplorada.

Leitura: seções 5.3.2, 6.1.2, 7 e 9 e trechos do Apêndice B no PDF fornecido pelo autor. O BibTeX recebido registra agosto, enquanto o rodapé do PDF informa abril de 2026; o mês deve ser conferido nos metadados da editora antes da referência final.

## Trabalhos diretamente relacionados

### LHC-CMOEA

LHC-CMOEA: Event-Triggered LLM-Guided Hybrid Co-Evolution for Constrained Multi-Objective Optimization. IEEE Access, volume 14, pp. 124211–124226, publicado em 11 de agosto de 2026. DOI: 10.1109/ACCESS.2026.3722750.

É o antecedente mais direto do gatilho proposto. Aciona a LLM em situações de inviabilidade persistente ou estagnação, controla o intervalo entre consultas por feedback e pode gerar alterações de soluções e novos operadores. Validação precede a incorporação desses elementos à busca. O contexto é multiobjetivo com restrições. Nosso desenho candidato é mais restrito: selecionar ações previamente implementadas para uma heurística do modelo de Pinto. Isso é uma diferença de escopo, não uma prova de novidade. O protocolo consultado iguala populações, gerações e sementes; não deve ser interpretado automaticamente como igualdade de tempo total.

Leitura: resumo, método, configuração experimental e conclusão disponibilizados na página IEEE indexada. [Fonte](https://doi.org/10.1109/ACCESS.2026.3722750).

### Supervisão de ALNS por representação estruturada da busca

RAOOFI, Mehdi; MAHEUT, Julien; TONELLI, Flavio. Representing Search State to a Large Language Model: A Structured Telemetry Interface for Runtime Control of Adaptive Large Neighbourhood Search. Systems, 14(10), 1200, 25 de setembro de 2026.

A LLM recebe indicadores agregados de progresso, uso de operadores, diversidade, restrições e histórico. Ajusta parâmetros de controle; construção e validação ficam no algoritmo. É consultada a cada 50 iterações, não exclusivamente na estagnação. Em nove instâncias de roteamento com quatro sementes, o gap médio à melhor referência por instância cai de 2,93% para 0,18%, sob 1000 iterações. Entretanto, o tempo médio passa de aproximadamente 238 s na ALNS adaptativa para 979 s na versão com LLM. Os autores reconhecem limites na atribuição causal aos indicadores e diferenças de especificação entre os controladores. A evidência não demonstra superioridade sob tempo total igual.

Leitura: método, resultados e limitações em HTML. [Fonte](https://www.mdpi.com/2079-8954/14/10/1200).

### CIPHEUR

CHENG, Yuqing et al. CIPHEUR: LLM-Guided Structural Search Control for Conflict-Graph Optimization. Preprint arXiv:2610.16158, 12 de outubro de 2026.

Combina observações de conflitos com intervenções estruturais e fases de recuperação. A versão online escolhe ações registradas e mantém a busca nativa ativa enquanto aguarda a inferência. Avalia oito visões de restrições da mesma fonte de escalonamento satélite-solo, com cinco sementes e limite de 900 s. Há ganhos sobre referências e ganhos adicionais menores e variáveis sobre controladores programáticos. A origem compartilhada das instâncias limita conclusões de generalização. É relevante para tratar latência e medir efeitos posteriores à intervenção, mas continua sendo preprint no registro consultado.

Leitura: método e resultados em HTML. [Fonte](https://arxiv.org/html/2610.16158v1).

### HeurAgenix

YANG, Xianliang et al. HeurAgenix: Leveraging LLMs for Solving Complex Combinatorial Optimization Challenges. Preprint arXiv:2506.15196, versão 2, junho de 2025.

Combina evolução prévia de um conjunto de heurísticas com seleção dinâmica durante a resolução. O seletor considera o estado da instância; o procedimento também usa avaliações prospectivas. A seleção pode empregar uma LLM ou um modelo menor ajustado. É antecedente para o papel de seletor, sem se restringir a consultas motivadas pela estagnação. O custo de construção do conjunto de heurísticas e de avaliação das alternativas precisa ser separado do custo de seleção.

Leitura: resumo, descrição do método e parâmetros em HTML. [Artigo](https://arxiv.org/html/2506.15196v2). [Código dos autores](https://github.com/microsoft/HeurAgenix).

### Busca guiada por LLM em programação da produção

Context-Aware LLM-Guided Neighbourhood Search for Simulation-Based Production Scheduling. Machine Learning and Knowledge Extraction, 8(9), 284, 2026.

A LLM propõe sequências avaliadas por simulação, usando informações de utilização e gargalos. O método muda para diversificação após três iterações sem melhora e prevê reinício após dez. É próximo do domínio de produção e explicita a resposta à estagnação, mas a LLM participa da geração de candidatos ao longo da busca; não é apenas um supervisor ocasional de operadores fixos. Comparações com algoritmo genético e simulated annealing discutem o custo da inferência e da simulação.

Leitura: método e trechos de discussão de custo e limitações em HTML. [Fonte](https://www.mdpi.com/2504-4990/8/9/284).

## Antecedentes e comparadores

EoH evolui descrições e códigos de heurísticas; ReEvo combina evolução e reflexão para gerar heurísticas. Fundamentam o uso de LLMs no projeto de métodos, mas não são equivalentes ao controle acionado pela estagnação durante a solução de uma instância. Foram consultados os resumos e registros oficiais: [EoH, ICML 2024](https://proceedings.mlr.press/v235/liu24bs.html) e [ReEvo, NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/4ced59d480e07d290b6f29fc8798f195-Abstract.html).

A seleção adaptativa de operadores já usa mecanismos sem LLM. Krempser, Fialho e Barbosa propõem controle de metaheurística e operador durante a busca, com Adaptive Pursuit e bandits. Esse antecedente justifica incluir um controlador adaptativo convencional, além de regras fixas e escolha aleatória. [Adaptive Operator Selection at the Hyper-level, PPSN 2012](https://www.cmap.polytechnique.fr/~nikolaus.hansen/proceedings/2012/PPSN/papers/7492/74920378.pdf). Consulta ao resumo e introdução.

Como referência adjacente, Large Language Models as Optimization Controllers: Adaptive Continuation for SIMP Topology Optimization usa estado estruturado, incluindo contador de estagnação, para controle periódico de parâmetros. Trata otimização topológica, não o mesmo problema combinatório. [Preprint, 2026](https://arxiv.org/abs/2603.25099). Consulta ao resumo.

## Delimitação da contribuição candidata

A ideia genérica de consultar uma LLM na estagnação já possui antecedentes diretos. As buscas exploratórias não identificaram aplicação exatamente à formulação de manufatura e distribuição de cartões de crédito de Pinto. Essa ausência nos resultados não comprova ineditismo.

Propõe-se investigar se uma LLM, acionada por estagnação e limitada a um conjunto fixo de estratégias de recuperação, melhora a qualidade das soluções sob tempo total equivalente em relação a controladores convencionais. A contribuição pode incluir caracterizar em quais instâncias e condições de busca a intervenção compensa seu custo.

## Implicações para o experimento

- Definir estagnação com janela e tolerância de melhoria; calibrar apenas em instâncias de desenvolvimento.
- Usar uma heurística principal, com ações de recuperação implementadas e verificadas previamente.
- Comparar controle fixo, aleatório, adaptativo sem LLM e por LLM, mantendo os mesmos operadores e sinais disponíveis.
- Comparar consultas por estagnação com consultas periódicas, se o orçamento permitir, para separar o efeito do gatilho do efeito do controlador.
- Contabilizar medição do estado, construção do prompt, latência, tentativas e execução das ações no tempo total. Registrar tokens e custo monetário separadamente.
- Medir qualidade final, curva de qualidade no tempo, frequência de recuperação, tempo até nova melhoria e decisões inválidas ou sem efeito.
- Preservar a melhor solução viável e avaliar também ganhos atrasados, pois uma perturbação pode exigir recuperação antes de produzir benefício.
- Separar desenvolvimento e teste por instância ou família, repetir sementes e relatar tamanho do efeito e incerteza.

A proposta permanece experimental: resultados negativos sobre benefício líquido da LLM também respondem à pergunta de pesquisa.
