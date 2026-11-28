# Pontos em aberto sobre LLMs na orientação de heurísticas

Documento de apoio ao pré-projeto de Eduardo Pinhata. Consulta em 27/11/2026.

## Escopo e leitura do documento

Foram considerados a revisão de Da Ros e os sete trabalhos selecionados para importação no Zotero. As fichas distinguem **contribuição**, **pontos explicitados pelos autores** e **possível conexão com o pré-projeto**, que é uma interpretação nossa. Uma direção futura publicada não prova que a questão permaneça inédita: outros trabalhos podem tê-la abordado depois.

A comparação sugere que “usar LLM para orientar uma heurística” já é uma linha estabelecida. A oportunidade mais diretamente apoiada pelos textos consultados está em investigar o valor das informações fornecidas ao controlador, o custo total da orientação e as condições em que ela deve ser acionada. O último artigo, LELMIN, tem uma ficha parcial porque não foi possível consultar sua seção final.

## 1. Da Ros et al. — revisão sistemática

**Referência:** Francesca Da Ros, Michael Soprano, Luca Di Gaspero e Kevin Roitero. *Large Language Models for Combinatorial Optimization: A Systematic Review*. ACM Computing Surveys, 2026. [DOI](https://doi.org/10.1145/3801961).

**O que estuda e contribuição.** Organiza 103 estudos sobre usos de LLMs no processo de otimização combinatória, incluindo formulação, métodos de solução e avaliação. O corte é o final de 2024; a data de publicação não significa que cubra todos os trabalhos de 2025–2026.

**Pontos explicitados pelos autores — seção 7:**

- Ajustar estratégias e parâmetros de metaheurísticas conforme o estado da busca.
- Expandir vizinhanças mediante estruturas ou operadores sugeridos por LLMs.
- Investigar seleção de algoritmos e identificar situações em que solvers funcionam pior.
- Gerar instâncias sintéticas representativas ou desafiadoras.
- Medir sensibilidade a descrições textuais e não textuais de um mesmo problema.
- Desenvolver protocolos e métricas de avaliação padronizados.
- Investigar sistemas de agentes e aspectos de viés, equidade e sustentabilidade.

**Limitações reconhecidas — seções 8–9.** Atualização rápida do campo, possível concentração em resultados positivos, inclusão de preprints e dificuldade de replicar estudos com modelos proprietários. A revisão também não cobre a direção inversa, isto é, usar otimização para melhorar LLMs.

**Conexão com nosso projeto.** A revisão justifica estudar adaptação e avaliação, mas suas direções gerais já foram parcialmente exploradas pelos artigos seguintes. Não usá-la, isoladamente, como prova da lacuna atual.

**Localização:** seções 7–9, páginas editoriais 272:23–272:25 do PDF local.

## 2. HeurAgenix — Yang et al., 2025

**Referência e status:** *HeurAgenix: Leveraging LLMs for Solving Complex Combinatorial Optimization Challenges*. [Preprint, versão 2](https://arxiv.org/html/2506.15196v2).

**O que estuda e contribuição.** Combina evolução de um conjunto de heurísticas com seleção online. O seletor pode ser uma LLM ou um modelo menor ajustado; avaliações de continuações e duas recompensas apoiam suas decisões.

**Pontos explicitados pelos autores — seção 5:**

- Avaliar mais tamanhos e arquiteturas de modelos, investigando robustez e custo–desempenho; a limitação mencionada se refere ao modelo-base Qwen-7B do ajuste.
- Substituir a separação manual entre exemplos positivos e negativos por limiares adaptativos no treinamento.
- Estender a seleção sequencial de operadores a classes mais amplas de processos de decisão de Markov finitos.

**Conexão com nosso projeto.** Comparar o custo e a utilidade de diferentes seletores é uma possibilidade. Entretanto, o ajuste fino descrito aqui amplia bastante o escopo. Seleção dinâmica de heurísticas já é contribuição do artigo, portanto não seria novidade nossa.

**Leitura:** seções 3, 4 e 5. A versão consultada é preprint, sem confirmação de publicação revisada por pares nesta análise.

## 3. LLM-LNS — Ye et al., 2025

**Referência:** Huigen Ye, Hua Xu, An Yan e Yaoyang Cheng. *Large Language Model-driven Large Neighborhood Search for Large-Scale MILP Problems*. [ICML 2025, PMLR](https://proceedings.mlr.press/v267/ye25j.html).

**O que estuda e contribuição.** Evolui estratégias de seleção de vizinhanças para programação inteira mista. Uma camada evolui heurísticas e outra evolui estratégias de prompting. Trata principalmente do projeto das estratégias, não de uma consulta contextual obrigatória à LLM em cada decisão de execução.

**Pontos explicitados pelos autores — Apêndice I, páginas 49–50:**

- Criar arquiteturas mais modulares que se adaptem também a otimização não linear e dinâmica.
- Integrar melhor conhecimento do domínio e técnicas clássicas de otimização.
- Corrigir o risco de viés da aptidão baseada na média não normalizada dos objetivos: instâncias de maior escala podem dominar a evolução.
- Investigar aptidão com múltiplas métricas, incluindo evolução do gap e melhoria em vários passos.
- Reduzir complexidade e melhorar a alocação de recursos em instâncias muito grandes.

**Conexão com nosso projeto.** A escolha de métricas comparáveis entre instâncias e a combinação de conhecimento estrutural com orientação por LLM são caminhos pertinentes. A pesquisa deverá distinguir evolução offline e decisão online.

**Leitura:** resumo, método, conclusão e Apêndice I do PDF oficial.

## 4. LHC-CMOEA — Yi et al., 2026

**Referência:** *LHC-CMOEA: Event-Triggered LLM-Guided Hybrid Co-Evolution for Constrained Multi-Objective Optimization*. IEEE Access. [DOI](https://doi.org/10.1109/ACCESS.2026.3722750).

**O que estuda e contribuição.** Emprega chamadas pouco frequentes, acionadas por estagnação ou inviabilidade, com feedback de qualidade. Combina intervenções sobre soluções e expansão validada do conjunto de operadores.

**Pontos explicitados pelos autores — seção V:**

- Desenvolver intervenções e recompensas voltadas à cobertura de frentes com três objetivos.
- Quantificar e reduzir variabilidade das respostas da LLM sob orçamentos de chamadas equivalentes.
- Ampliar a avaliação para outros benchmarks restritos e aplicações de engenharia.

**Limite relevante.** O artigo relata desempenho dependente do problema; não há domínio em todas as métricas e variantes.

**Conexão com nosso projeto.** O gatilho por estagnação não pode ser apresentado como novidade. A estabilidade das intervenções e o equilíbrio entre chamadas e qualidade são conexões possíveis. Nosso caso inicial é mono-objetivo e de catálogo fixo, portanto não reproduz diretamente a questão de cobertura de Pareto.

**Leitura:** resumo, descrição metodológica, experimentos e conclusão da página IEEE indexada. [Página consultada](https://xplorestaging.ieee.org/document/11648173).

## 5. Supervisão de ALNS por telemetria — Raoofi et al., 2026

**Referência:** Mehdi Raoofi, Julien Maheut e Flavio Tonelli. *Representing Search State to a Large Language Model: A Structured Telemetry Interface for Runtime Control of Adaptive Large Neighbourhood Search*. [Systems](https://www.mdpi.com/2079-8954/14/10/1200).

**O que estuda e contribuição.** Resume a busca em sete blocos de indicadores para uma LLM ajustar parâmetros. Construção de soluções e viabilidade permanecem no algoritmo. A comparação usa orçamento fixo de iterações, com maior tempo na versão supervisionada.

**Pontos explicitados pelos autores — seções 5.6 e 6:**

- Isolar a contribuição dos blocos de informação por ablações com informação reduzida ou blocos individuais.
- Testar outros modelos, orçamentos mais longos e sensibilidade aos limiares.
- Ampliar a análise dos resultados posteriores às decisões para os outros controladores.

**Limite relevante.** As associações entre sinais e ações não estabelecem causalmente a contribuição de cada bloco. A comparação convencional também possui diferenças de detalhamento das regras.

**Conexão com nosso projeto.** É a ligação mais direta com a avaliação do histórico. Nossa proposta pode examinar o ganho incremental dessa informação com controles equiparáveis e custo total contabilizado. A novidade da combinação ainda exige busca específica.

## 6. Busca contextual em produção — Skapinyecz, 2026

**Referência:** Róbert Skapinyecz. *Context-Aware LLM-Guided Neighbourhood Search for Simulation-Based Production Scheduling*. [Machine Learning and Knowledge Extraction](https://www.mdpi.com/2504-4990/8/9/284).

**O que estuda e contribuição.** Propõe sequências de produção usando uma LLM informada pelo resultado de simulações. Compara com algoritmo genético e simulated annealing. A LLM reduz a demanda de simulações em algumas condições, mas é geralmente inferior em qualidade final e custo total.

**Pontos explicitados pelos autores — seção 6.3:**

- Testar outros modelos, inclusive modelos de fronteira.
- Melhorar prompts e diversificação para reduzir estagnação.
- Fornecer mais informações da simulação, como estatísticas de trabalhadores.
- Combinar o método com heurísticas clássicas.
- Expandir parâmetros otimizados e domínios de simulação; avaliar modelos mais complexos e caros.

**Conexão com nosso projeto.** Reforça a necessidade de separar economia de avaliações e economia de tempo. Uma pergunta possível é quando informações adicionais compensam o custo de obtê-las e processá-las. A vantagem em simulações industriais mais caras é hipótese a testar, não resultado estabelecido.

## 7. CIPHEUR — Cheng et al., 2026

**Referência:** *CIPHEUR: LLM-Guided Structural Search Control for Conflict-Graph Optimization*. [Preprint, versão 1](https://arxiv.org/html/2610.16158v1).

**O que estuda e contribuição.** Representa intervenções estruturais e sua recuperação como unidades de decisão. Compara políticas geradas offline e decisões online assíncronas; a busca continua enquanto aguarda a LLM.

**Limitações explicitadas — seções 4.3–4.4, especialmente “Scope”:**

- Evidência restrita a poucas fontes de contatos e um conjunto pequeno de comparações finas.
- Testes de controle síncrono e generalização online entre fontes ainda incompletos.
- Escalonamento de características temporais continua dependente de configuração.
- Ausência de registros completos de tokens impede contabilizar integralmente a inferência.
- Contrastes entre componentes são menores e dependentes das sementes; mudanças observadas após intervenções não isolam causalidade.

**Conexão com nosso projeto.** Estudar recuperação ao longo de uma janela, em vez de apenas ganho imediato, é pertinente. A comparação entre políticas offline e consultas online pode testar quando consultar realmente compensa. Custo e comparações pareadas precisam ser completos.

## 8. LELMIN — Yang et al., 2026

**Referência:** Hangrui Yang et al. *Large language model-driven adaptive large neighborhood search for designing large-scale heat exchanger networks*. [Chemical Engineering Science](https://www.sciencedirect.com/science/article/pii/S0009250926023845). Publicação online em 19/11/2026.

**O que estuda e contribuição.** Combina descrição do problema, indicadores da execução e evolução de código para estratégias de LNS em programação inteira mista não linear, com aplicação a redes de trocadores de calor.

**Pontos explicitados pelos autores: pendentes de verificação.** Foram acessíveis metadados, resumo, destaques e trechos da introdução. O acesso posterior ao texto completo foi bloqueado pelo site. Esses trechos não permitem atribuir uma lista de trabalhos futuros aos autores.

**Conexão com nosso projeto — interpretação nossa.** Comparar descrição estrutural, indicadores e custo de evolução pode ser pertinente, mas isso não será apresentado como lacuna declarada pelo artigo. A extensão a MINLP já é parte de sua contribuição, não uma oportunidade ainda não explorada.

**Próxima verificação necessária:** obter o texto completo por acesso institucional ou cópia autorizada e examinar discussão, conclusão e material suplementar.

## Temas que se repetem e oportunidades candidatas

As conexões abaixo são uma síntese analítica das fichas, não afirmações de originalidade.

| Tema | Apoio nas fichas | Pergunta candidata para nosso projeto |
|---|---|---|
| Valor da informação | Da Ros; supervisão de ALNS; produção por simulação | Qual conjunto de indicadores e histórico melhora decisões, depois de descontado seu custo? |
| Robustez e custo do modelo | HeurAgenix; LHC-CMOEA; supervisão de ALNS | Em quais condições um seletor menor ou convencional é suficiente? |
| Momento e efeito da intervenção | LHC-CMOEA; CIPHEUR | Quando consultar e por quanto tempo observar a recuperação para avaliar a ação? |
| Representatividade da avaliação | Da Ros; LLM-LNS; CIPHEUR | O efeito persiste em instâncias independentes com escalas e restrições distintas? |
| Integração com métodos existentes | LLM-LNS; produção por simulação | Que informação do modelo matemático torna uma orientação útil ao solver e à heurística? |

## Direção mais próxima do pré-projeto atual

Uma direção candidata é **avaliar o valor incremental de informações de estado e histórico na seleção de ações de recuperação, sob orçamento total equivalente**. Ela se aproxima de uma pendência explicitada no trabalho de supervisão de ALNS e permite aproveitar RF/FO no estudo de cartões.

Um desenho inicial poderia comparar: estado atual; estado e histórico; histórico reduzido; e um controle com histórico permutado. A última condição é uma proposta nossa para investigar se o conteúdo temporal é útil, e não uma recomendação atribuída aos artigos. Deve preservar tamanho e custo comparáveis das mensagens, quando possível, e não introduzir informações da solução de referência.

Todas as condições precisariam compartilhar ações admissíveis, instâncias, checkpoints, orçamento e regras de validação. Controladores convencionais devem ter acesso aos mesmos sinais; o custo de coletar indicadores também conta. Os resultados devem incluir perdas, falhas e casos sem margem de melhoria, sem selecionar apenas situações favoráveis.

Antes de assumir essa direção como contribuição de doutorado, é necessário verificar trabalhos específicos sobre ablação de memória, representação do estado e seleção adaptativa. A hipótese deve indicar qual efeito se espera medir; o estudo de cartões fornece evidência delimitada e não prova generalidade para toda a otimização combinatória.

## Cobertura e pendências

- Fichas concluídas a partir de trechos de método, conclusão ou limitações: revisão Da Ros e seis artigos recentes.
- Ficha parcial: LELMIN, por indisponibilidade do texto completo.
- A lista é um levantamento dirigido dos materiais selecionados, não uma revisão sistemática exaustiva.
- EoH e ReEvo aparecem na versão de entrega como antecedentes, mas não fazem parte dos sete registros recentes importados; suas agendas futuras podem formar uma extensão separada.
- HeurAgenix possui versão anterior de submissão; usar “trabalhos recentes complementares”, sem presumir que todos surgiram apenas depois da revisão.
- Não houve agendamento de execução futura: esta análise foi realizada na conversa, e a pendência de leitura está registrada aqui.
