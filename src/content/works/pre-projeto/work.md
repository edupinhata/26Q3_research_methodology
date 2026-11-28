# Orientação por grandes modelos de linguagem na recuperação de heurísticas em estagnação: estudo de caso em produção e distribuição de cartões

Eduardo Pinhata — Universidade Federal do ABC  
Programa de Pós-graduação em Ciência da Computação  
CCM-002 — Metodologia de Pesquisa em Ciência da Computação — 2026.3

Versão de trabalho para revisão do autor. Atualizada em 26/11/2026 após os pilotos computacionais; não constitui versão submetida.

## 1. Resumo

Esta pesquisa investigará em quais condições a orientação por um grande modelo de linguagem (LLM), acionado durante a estagnação de uma heurística, proporciona ganhos de qualidade que compensam seu custo computacional em comparação com estratégias convencionais. O objeto de estudo será a seleção de estratégias de recuperação com base no estado e no histórico da busca. O planejamento integrado de produção e distribuição de cartões, formulado por Pinto e estudado por Amaral, constituirá o estudo de caso principal. Será utilizado Fix-and-Optimize, inicialmente precedido por Relax-and-Fix, com um catálogo comum de ações de recuperação. A avaliação comparará controladores sob tempo total equivalente, incluindo consultas à LLM, e investigará os efeitos do histórico disponível, do orçamento restante e das características das instâncias. Serão considerados qualidade, viabilidade, frequência de recuperação e custos de execução. Os protótipos existentes serão utilizados como evidência exploratória para definir o protocolo, sem pressupor vantagem da LLM ou generalização para outros problemas.

## 2. Introdução e motivação

O planejamento da cadeia de cartões de crédito exige coordenar a produção em gráficas e a distribuição aos destinos, respeitando capacidades, lotes mínimos e condições de atendimento. Pinto (2022) apresenta uma abordagem hierárquica, na qual produção e distribuição são resolvidas sequencialmente, e uma formulação integrada com horizonte temporal detalhado. Nesta última, decisões de produção, estoque e distribuição são tomadas conjuntamente, com flexibilidade na demanda atendida e janelas de entrega. A função objetivo maximiza a receita descontada dos custos de produção, armazenagem e distribuição e das perdas associadas à postergação da entrega.

O objeto central deste projeto será a orientação da recuperação de heurísticas por LLM. A formulação integrada do Capítulo 4 de Pinto (2022) será o estudo de caso principal e o único domínio obrigatório da avaliação. A qualidade das soluções será medida por essa função objetivo. Como o volume atendido pode variar, uma redução de custos isolada não necessariamente representa uma melhoria econômica. A formulação fornecerá um ambiente para investigar as decisões de recuperação, mantendo suas restrições explícitas e documentando qualquer correção necessária à implementação.

Heurísticas permitem explorar soluções sob um orçamento de execução limitado. Entretanto, podem atravessar períodos prolongados sem melhorar a melhor solução conhecida. Neste projeto, essa situação será denominada estagnação, definida operacionalmente por uma janela sem melhoria relevante. A ausência de progresso não será tomada como prova de ótimo local ou global. A questão é como escolher uma estratégia de recuperação adequada ao estado da busca e ao orçamento restante.

Da Ros et al. (2026) apontam a adaptação de metaheurísticas conforme o estado da busca como direção de pesquisa. Estudos posteriores investigam seleção dinâmica de heurísticas, supervisão por indicadores e intervenção acionada por eventos. Esses antecedentes mostram que consultar uma LLM durante a estagnação já é uma possibilidade estudada. A questão específica deste projeto será avaliar o benefício líquido dessa orientação no planejamento integrado de cartões, separando a contribuição do controlador do efeito dos operadores disponíveis e incluindo o custo de inferência.

### 2.1. Problema e pergunta de pesquisa

Os trabalhos discutidos na seção seguinte não estabelecem em quais condições a seleção de estratégias de recuperação por uma LLM oferece vantagem para a formulação de Pinto. Resultados obtidos em outros problemas, ou com igualdade de iterações, não demonstram que a orientação produzirá melhores soluções nesse domínio sob igualdade de tempo total. Essa é a questão empírica delimitada pelo projeto, sem pressupor ineditismo da arquitetura geral.

**Pergunta de pesquisa:** em quais condições e com base em quais informações da busca a orientação por LLM melhora o desempenho de heurísticas para otimização combinatória, considerando o custo dessa orientação?

O objeto da pesquisa será a contribuição e os limites da orientação por LLM na busca heurística. O planejamento integrado de produção e distribuição de cartões será o estudo de caso para investigar essa questão. A escolha é motivada pela atuação profissional do autor e pela possibilidade de acesso a dados reais, ainda a confirmar; a avaliação não pressupõe a disponibilidade desses dados.

A recuperação da estagnação por seleção de partições no Fix-and-Optimize constitui o recorte experimental inicial descrito neste documento. Nesse recorte, serão investigadas três questões: se há vantagem frente a estratégias convencionais sob tempo total equivalente; como essa vantagem depende do orçamento, das características das instâncias e do estado da busca; e qual é a contribuição do histórico fornecido ao seletor. A pergunta tem alcance conceitual mais amplo que a aplicação, mas as conclusões empíricas ficarão delimitadas ao método, ao domínio e às condições efetivamente avaliados. Resultados sem vantagem ou favoráveis aos controladores convencionais também contribuirão para caracterizar os limites da orientação por LLM.

### 2.2. Hipótese e contribuições esperadas

**Hipótese de trabalho:** em checkpoints com margem de melhoria demonstrada por uma solução viável melhor e com orçamento suficiente para executar a recuperação, a seleção orientada por LLM, informada pelo estado e pelo histórico da busca, produzirá, em média, soluções viáveis de melhor qualidade que o controlador convencional escolhido previamente na validação, sob tempo total equivalente.

A margem conhecida, os níveis de orçamento e os grupos de análise serão definidos antes do teste. A expressão “orçamento suficiente” será operacionalizada por um limiar de tempo restante, estimado na validação a partir dos custos de consulta e de execução das ações, sem selecionar posteriormente apenas casos favoráveis. A solução melhor usada para caracterizar a margem não será revelada aos seletores. Casos sem margem demonstrada e controles com ótimo certificado serão mantidos e relatados separadamente. Esses critérios delimitam a hipótese e não asseguram que a LLM encontrará a melhoria disponível.

A hipótese será examinada pela diferença pareada de desempenho entre os métodos, agregando primeiro as execuções de cada instância. Ausência de vantagem, efeito incerto ou perda de desempenho serão resultados compatíveis com a não sustentação da hipótese. A preservação da viabilidade será condição de admissibilidade das soluções, e não uma capacidade atribuída ao julgamento textual da LLM.

O benefício computacional será avaliado principalmente pela qualidade final sob tempo total equivalente, contabilizando consultas e instrumentação. Custo monetário e consumo de tokens serão apresentados separadamente: uma vantagem em qualidade e tempo não implicará, por si só, vantagem econômica. Limiares de melhoria relevante e limites de gasto serão estabelecidos antes do teste.

Espera-se contribuir com uma caracterização das condições em que a orientação é útil ou ineficaz, uma avaliação controlada da contribuição do histórico e uma análise da relação entre qualidade e custo. Será disponibilizado um protocolo reproduzível com instâncias compartilháveis, implementações, prompts e registros. O estudo de cartões será o meio de obter essas evidências; não se pressupõe ineditismo do uso geral de LLMs na recuperação nem superioridade universal. Um segundo domínio poderá ser considerado como extensão futura, sem integrar as entregas obrigatórias deste projeto.

## 3. Estado da arte e trabalhos relacionados

Amaral (2025), em dissertação disponibilizada em 2026, retoma o problema integrado de Pinto e estuda Relax-and-Fix para construção de soluções e Fix-and-Optimize para refinamento, variando o particionamento por períodos, cartões e gráficas. A configuração de destaque combina RF com blocos de três períodos e FO com blocos de cinco. O autor indica adaptação das partições e aprendizado de máquina como direções futuras. Assim, implementar heurísticas para esse problema não constitui, por si só, a contribuição deste projeto. A questão será avaliar a seleção de partições pela LLM após estagnação, diante de políticas convencionais e com custo de consulta contabilizado. O uso de LLM não foi demonstrado na dissertação.

Da Ros et al. (2026) reúnem 103 estudos sobre LLMs em otimização combinatória e organizam suas aplicações no processo de otimização. Na categoria de métodos de solução, distinguem geração de código, geração de soluções, ajuste de parâmetros e seleção de algoritmos. A revisão propõe investigar mudanças de estratégia conforme o estado da busca. Embora publicada em 2026, seu corte bibliográfico corresponde ao final de 2024, com buscas realizadas em janeiro de 2025; por isso, ela será complementada por estudos posteriores.

Uma linha importante usa LLMs para construir heurísticas antes de aplicá-las às instâncias de interesse. EoH evolui descrições de ideias e código executável (Liu et al., 2024), enquanto ReEvo incorpora reflexão ao processo evolutivo de geração de heurísticas (Ye et al., 2024). Esses trabalhos fundamentam o potencial das LLMs para projetar métodos, mas diferem do recorte deste projeto: a LLM atuará como controladora durante a execução, escolhendo ações previamente implementadas.

HeurAgenix combina evolução de um conjunto de heurísticas com seleção dinâmica conforme o estado do problema (Yang et al., 2025). O seletor pode empregar uma LLM ou um modelo menor ajustado. Esse trabalho é um antecedente do uso da linguagem na decisão de qual heurística aplicar. O projeto proposto restringirá o conjunto de ações e acionará a seleção apenas após a detecção de estagnação, permitindo estudar o custo e o efeito dessa intervenção específica.

LHC-CMOEA é um antecedente direto: utiliza intervenção de baixa frequência acionada por inviabilidade persistente ou estagnação em otimização multiobjetivo com restrições (Yi et al., 2026). O método pode gerar modificações de soluções e ampliar o conjunto de operadores, com validação e feedback. Neste projeto, será investigado um mecanismo mais restrito, com objetivo escalar e conjunto fixo de ações de recuperação. A restrição facilita manter o mesmo espaço de decisões entre os controladores comparados; ela não constitui, isoladamente, uma alegação de novidade.

Raoofi, Maheut e Tonelli (2026) apresentam uma LLM supervisora de busca adaptativa em grandes vizinhanças (ALNS) em roteamento com janelas de tempo. A supervisão usa indicadores estruturados e atua em pontos periódicos. Os resultados mostram melhoria de qualidade sob igualdade de iterações, acompanhada de maior tempo de execução. Essa diferença motiva contabilizar tanto inferência quanto instrumentação na comparação proposta, em vez de equiparar apenas o número de movimentos.

CIPHEUR investiga controle estrutural e recuperação da busca em grafos de conflito, com execução assíncrona para manter o algoritmo ativo durante a inferência (Cheng et al., 2026). O estudo também evidencia a necessidade de observar ganhos posteriores à intervenção. Seu domínio e o caráter de preprint limitam a transferência direta das conclusões. Neste projeto, a avaliação começará com consultas síncronas, contabilizadas integralmente, para reduzir a complexidade da implementação e da atribuição dos efeitos.

O controle adaptativo não depende de LLMs. Krempser, Fialho e Barbosa (2012) estudam seleção de metaheurísticas e operadores com mecanismos de adaptação, incluindo bandits. Ropke e Pisinger (2006) fornecem a referência metodológica de ALNS, cuja escolha de operadores pode ser ajustada pelo desempenho observado. Assim, a avaliação incluirá controladores convencionais com acesso aos mesmos indicadores e às mesmas ações. ALNS permanece como referência de controle adaptativo; a implementação principal deste projeto será Fix-and-Optimize, motivada pelo antecedente específico de Amaral.

## 4. Objetivos

### 4.1. Objetivo geral

Investigar em quais condições a seleção de estratégias de recuperação por LLM proporciona ganhos de qualidade que compensam seu custo computacional frente a controladores convencionais, utilizando Fix-and-Optimize no planejamento integrado de produção e distribuição de cartões como estudo de caso principal.

### 4.2. Objetivos específicos

- **O1:** quantificar a diferença de qualidade entre a orientação por LLM e os controladores convencionais em instâncias independentes de teste.
- **O2:** caracterizar a relação entre melhoria das soluções, tempo total, frequência de consultas e custo de inferência.
- **O3:** avaliar a frequência e o tempo de recuperação após a estagnação, identificando intervenções sem efeito, inválidas ou prejudiciais à trajetória da busca.
- **O4:** analisar como os efeitos variam entre sementes, níveis de orçamento e grupos de instâncias com diferentes tamanhos, capacidades relativas e flexibilidades de atendimento.
- **O5:** avaliar a contribuição do histórico da busca por experimentos de ablação, comparando a seleção por LLM com e sem essas informações, e delimitar as explicações sustentadas pelos resultados.

## 5. Metodologia, plano de trabalho e cronograma

### 5.1. Formulação e instâncias

A pesquisa será experimental e quantitativa. Inicialmente, a formulação integrada de Pinto será transcrita, auditada e implementada em um solver de programação inteira mista. Serão conferidos índices, domínios, vínculos entre variáveis, balanços e tratamento das janelas. Ambiguidades entre a notação e a descrição serão documentadas e resolvidas antes das comparações. Instâncias pequenas permitirão verificar soluções e valores da função objetivo por inspeção e pelo solver.

Será construído um gerador de instâncias inspirado nas dimensões e procedimentos descritos por Pinto. Não se pressupõe acesso aos dados confidenciais da empresa ou à implementação original. Na ausência desses recursos, os dados serão apresentados como sintéticos, sem alegar reprodução exata dos experimentos da dissertação. Serão variados número de famílias de cartões, gráficas, regiões, operadores e períodos, além de relações entre demanda e capacidade e flexibilidade das janelas. A geração e a triagem distinguirão instâncias comprovadamente inviáveis daquelas para as quais apenas não se encontrou solução.

As instâncias serão separadas em desenvolvimento, validação e teste. Variações muito próximas de uma mesma instância-base permanecerão na mesma partição. Parâmetros, prompts, limiares e orçamento serão definidos nas duas primeiras partições e congelados antes do teste. Todas as versões receberão os mesmos dados e condições de execução.

### 5.2. Heurística de referência e ações de recuperação

O método principal será Fix-and-Optimize, inicialmente precedido por Relax-and-Fix, seguindo o encadeamento investigado por Amaral. RF tentará construir uma solução viável; somente com essa solução FO iniciará o refinamento. A ausência de solução inicial será registrada separadamente da estagnação. Nos experimentos voltados à recuperação, todas as políticas partirão do mesmo checkpoint viável, cuja origem será documentada; uma solução inicial obtida diretamente pelo solver não será apresentada como resultado de RF.

O piloto implementado relaxa/fixa binárias em RF e libera blocos de binárias em FO, mantendo as quantidades reotimizáveis. As interpretações das equações, inclusive ligações de entrega por serviço e de fluxo por operador ativo, deverão ser auditadas antes de alegar equivalência com os trabalhos originais. O verificador é comum às políticas e a melhor solução viável é preservada.

O catálogo inicial inclui ampliar um bloco de períodos, deslocar a janela ou reotimizar grupos de cartões. Identificadores, tamanho dos blocos e duração das ações serão definidos antes do teste. A LLM escolherá apenas ações implementadas, sem gerar código executável. A regra adaptativa inicial do piloto usa ganho por tempo observado e preferência por ações inéditas; ela não será tratada como bandit treinado nem como baseline definitivo sem avaliação própria.

### 5.3. Detecção da estagnação e intervenção da LLM

No piloto, estagnação significa uma rodada completa de FO sem melhoria superior ao máximo entre uma tolerância absoluta e uma tolerância relativa ao objetivo no início da rodada. Rodadas interrompidas pelo orçamento não disparam o gatilho. Subproblemas encerrados por tempo podem completar uma rodada sem progresso; por isso, o gatilho não certifica ótimo local. A definição será refinada na validação. O denominador utilizará escala positiva protegida contra zero, pois o valor econômico pode ser nulo ou negativo. Janela, tolerância, intervalo mínimo entre consultas e limite de chamadas serão definidos na validação.

A LLM receberá uma descrição compacta do problema, as ações permitidas e indicadores do estado: melhoria recente, iterações sem avanço, uso e desempenho dos operadores, taxa de candidatos viáveis, folgas relevantes e orçamento restante. A resposta terá formato estruturado com identificador da ação e parâmetros limitados. Um validador rejeitará identificadores inexistentes e parâmetros incompatíveis. Falhas, tempo excedido ou respostas inválidas acionarão uma estratégia convencional de contingência e serão contabilizados.

Os primeiros testes usaram o modelo desta conversa, com decisões registradas em arquivo antes da execução. Essa mediação não é uma API automática e não permite recuperar snapshot exato, tokens ou custo de inferência. Na avaliação planejada, as consultas serão síncronas por uma interface programática. O modelo, sua versão, configurações de geração, prompt, entrada e resposta serão registrados. Será utilizado um modelo já disponível, sem treinamento de rede neural ou ajuste fino como parte do escopo principal. O custo das consultas integrará a avaliação, inclusive quando a resposta não produzir uma ação aproveitável.

### 5.4. Comparadores e protocolo experimental

Serão comparadas a continuação da busca sem intervenção, recuperação por regra fixa, escolha aleatória entre ações admissíveis, controlador adaptativo convencional e controlador por LLM. O piloto já inclui continuação sem intervenção, escolha aleatória, uma regra adaptativa simples e seleção intermediada pela conversa. A adaptação convencional poderá empregar um bandit, atribuindo crédito às ações pelo progresso posterior. Essa definição será concluída na validação. Todas as versões compartilharão operadores, limites das ações, detector de estagnação e indicadores disponíveis.

O comparador principal será o controlador convencional de melhor desempenho na validação, escolhido antes do teste. Também serão relatados os resultados frente a cada alternativa, evitando selecionar retrospectivamente a referência mais favorável à LLM. Uma análise secundária, se viável, comparará consulta por estagnação e consulta periódica com limites equivalentes de chamadas.

A comparação formal ainda não foi realizada: os pilotos mediados igualaram somente o teto de otimização após a seleção, registrando separadamente o tempo externo, sem igualar o tempo total. Cada execução da avaliação planejada terá um limite de tempo total que incluirá construção inicial, coleta de indicadores, preparação de mensagens, inferência, tentativas adicionais, reparo e execução das ações. Serão utilizadas sementes pareadas e várias repetições por instância; a quantidade será definida pelo piloto e pelo orçamento, antes do teste. Hardware, versões, disponibilidade do serviço e latências serão registrados. Resultados do solver constituirão uma referência adicional; apenas soluções acompanhadas de certificação serão chamadas de ótimas.

A medida principal será o valor final da melhor solução viável. Diferenças serão agregadas por instância, evitando que repetições da mesma instância sejam tratadas como problemas independentes. Serão apresentados intervalos de confiança e tamanhos de efeito, com teste pareado e correção para comparações múltiplas quando aplicável. Gaps serão identificados como relativos a ótimo certificado, limite do solver ou melhor solução conhecida, conforme a referência disponível.

As medidas secundárias incluirão curvas de qualidade pelo tempo, tempo até uma qualidade-alvo, frequência de recuperação, número de consultas, tokens, custo monetário e respostas inválidas. Recuperação será definida como uma melhoria relevante posterior ao gatilho dentro de uma janela de observação predefinida. Execuções sem solução viável serão reportadas separadamente e não omitidas da análise. A afirmação de vantagem exigirá considerar conjuntamente qualidade e disponibilidade de soluções viáveis.

Para investigar a contribuição do histórico, uma análise de ablação comparará a LLM com estado atual e histórico à mesma LLM com apenas o estado atual. Serão mantidos o modelo, as instruções, o catálogo, os checkpoints iniciais e o orçamento total; a diferença de custo das mensagens também será registrada. Os grupos de instâncias, níveis de orçamento e limites de tamanho das partições serão definidos na validação, com um conjunto reduzido de configurações para manter a avaliação executável. Interações entre esses fatores serão tratadas como análises secundárias predefinidas; relações identificadas depois do teste serão explicitamente exploratórias.

Essa análise buscará explicar efeitos observáveis da informação fornecida e das condições de execução. As justificativas textuais da LLM poderão ser registradas, mas não serão tomadas como evidência de seu mecanismo interno de raciocínio. Resultados de ablação poderão sustentar conclusões sobre o efeito de disponibilizar o histórico nesse protocolo, sem demonstrar uma explicação universal do comportamento das LLMs.

### 5.5. Infraestrutura e limites

A implementação preliminar utiliza Python e HiGHS por SciPy. A integração automática futura poderá usar API de LLM ou serviço local, conforme disponibilidade; nenhuma credencial foi configurada nos pilotos mediados pela conversa. A seleção do solver considerará licença e acesso institucional. O piloto medirá memória, duração das execuções e custo por chamada para fixar um orçamento executável. Não se pressupõe disponibilidade de GPU ou financiamento para serviços externos.

As principais limitações são a representatividade das instâncias sintéticas, a sensibilidade a prompts e versões do modelo e a latência variável das consultas. O protocolo reduzirá essas ameaças por separação dos dados, congelamento de configurações, registros completos e análises por grupos de instâncias. Não se pretende generalizar os resultados a toda otimização combinatória nem demonstrar superioridade universal da LLM.

### 5.6. Plano de trabalho e cronograma preliminar

O cronograma utiliza meses relativos a partir do início do projeto, em um horizonte proposto de 24 meses. Sua compatibilidade com o calendário individual, a qualificação e a defesa deverá ser confirmada com a orientação.

| Período | Atividades e entregas |
|---|---|
| Meses 1–3 | Revisão dirigida, auditoria da formulação e definição do protocolo inicial. |
| Meses 3–6 | Implementação do modelo, verificador e gerador; validação em instâncias pequenas. |
| Meses 6–9 | Construção da heurística, operadores e controladores convencionais; experimentos piloto. |
| Meses 9–12 | Integração da LLM, detector de estagnação e registro das intervenções; consolidação do projeto para qualificação conforme calendário. |
| Meses 12–15 | Validação de parâmetros, definição das partições, grupos, ablações e limites de custo; congelamento do protocolo. |
| Meses 15–19 | Execução dos experimentos de teste, ablações do histórico e comparações entre orçamentos previstas. |
| Meses 19–21 | Análise estatística, interpretação dos resultados e preparação de artigo. |
| Meses 21–24 | Consolidação da dissertação, revisão, organização dos materiais reproduzíveis e defesa conforme calendário. |

A leitura e a escrita acompanharão todas as etapas. Os resultados do piloto orientarão o tamanho do experimento, sem alterar hipóteses ou configurações em função dos resultados finais de teste.

### 5.7. Evidências preliminares e ajustes do protocolo

A campanha inicial contém dez instâncias sintéticas e doze execuções de RF–FO/resolução direta, incluindo duas calibrações. Posteriormente, foram avaliados seis checkpoints de estagnação: dois com políticas convencionais (seis ramos) e quatro com seleção intermediada pela conversa (dezesseis ramos). Os dois primeiros reutilizam instâncias anteriores; as sementes 45 a 48 acrescentam quatro instâncias, totalizando quatorze instâncias distintas. Esses números descrevem etapas diferentes, não uma única amostra independente.

No piloto convencional, intervenções produziram ganhos pequenos. Nos quatro checkpoints com LLM, nenhuma das políticas produziu melhora significativa. A referência posterior confirmou que três checkpoints já eram ótimos dentro da precisão numérica; no quarto, permaneceu diferença de aproximadamente R$ 3,21 entre incumbent e limite superior, sem prova de solução melhor. Logo, não há evidência de vantagem da LLM nem teste conclusivo de recuperação de soluções subótimas.

O próximo passo será definir prospectivamente casos com margem de melhoria demonstrada por uma solução viável melhor, mantendo controles sem margem e separando limitação de tempo de ausência de progresso. Limites superiores folgados não demonstram a existência dessa margem. Não serão removidos os resultados negativos já obtidos. A descrição completa, as tabelas e a rastreabilidade estão em [relatório dos experimentos](experiments/reports/relatorio-experimentos.md).

## 6. Uso de inteligência artificial

Nota para a revisão do autor: houve uso de IA na organização do texto, na busca exploratória de referências e na proposição do desenho experimental, na implementação dos protótipos e na escolha de ações nos pilotos mediados pela conversa. A declaração final deverá ser redigida pessoalmente pelo autor, descrevendo o uso efetivo e a revisão realizada, conforme a orientação do modelo fornecido pela disciplina. Esta nota não substitui essa declaração.

## Referências

AMARAL, João Victor Duda do. Métodos de Solução para um Problema de Planejamento da Produção e Distribuição de Cartões. Dissertação de mestrado, ICMC, Universidade de São Paulo, 2025. Disponibilizada em 2026. DOI: https://doi.org/10.11606/D.55.2025.tde-29062026-134959.

CHENG, Yuqing et al. CIPHEUR: LLM-Guided Structural Search Control for Conflict-Graph Optimization. Preprint, arXiv:2610.16158, 2026. Disponível em: https://arxiv.org/abs/2610.16158.

DA ROS, Francesca; SOPRANO, Michael; DI GASPERO, Luca; ROITERO, Kevin. Large Language Models for Combinatorial Optimization: A Systematic Review. ACM Computing Surveys, v. 58, n. 11, artigo 272, 2026. DOI: https://doi.org/10.1145/3801961.

KREMPSER, Eduardo; FIALHO, Álvaro; BARBOSA, Helio J. C. Adaptive Operator Selection at the Hyper-level. In: Parallel Problem Solving from Nature — PPSN XII. LNCS, v. 7492, p. 378–387, 2012. Disponível em: https://www.cmap.polytechnique.fr/~nikolaus.hansen/proceedings/2012/PPSN/papers/7492/74920378.pdf.

LIU, Fei et al. Evolution of Heuristics: Towards Efficient Automatic Algorithm Design Using Large Language Model. In: International Conference on Machine Learning. PMLR, v. 235, p. 32201–32223, 2024. Disponível em: https://proceedings.mlr.press/v235/liu24bs.html.

PINTO, Lucas Thomaz Januario. Modelos Matemáticos para Redução de Custos com Manufatura e Distribuição de Cartões de Crédito. Dissertação de mestrado, Instituto de Ciências Matemáticas e de Computação, Universidade de São Paulo, São Carlos, 2022. Versão revisada consultada de 2023. DOI: https://doi.org/10.11606/D.55.2022.tde-04042023-100559.

RAOOFI, Mehdi; MAHEUT, Julien; TONELLI, Flavio. Representing Search State to a Large Language Model: A Structured Telemetry Interface for Runtime Control of Adaptive Large Neighbourhood Search. Systems, v. 14, n. 10, artigo 1200, 2026. Disponível em: https://www.mdpi.com/2079-8954/14/10/1200.

ROPKE, Stefan; PISINGER, David. An Adaptive Large Neighborhood Search Heuristic for the Pickup and Delivery Problem with Time Windows. Transportation Science, 2006. DOI: https://doi.org/10.1287/trsc.1050.0135.

YANG, Xianliang et al. HeurAgenix: Leveraging LLMs for Solving Complex Combinatorial Optimization Challenges. Preprint, arXiv:2506.15196, versão 2, 2025. Disponível em: https://arxiv.org/abs/2506.15196.

YE, Haoran et al. ReEvo: Large Language Models as Hyper-Heuristics with Reflective Evolution. In: Advances in Neural Information Processing Systems, v. 37, 2024. Disponível em: https://proceedings.neurips.cc/paper_files/paper/2024/hash/4ced59d480e07d290b6f29fc8798f195-Abstract.html.

YI, Honghui et al. LHC-CMOEA: Event-Triggered LLM-Guided Hybrid Co-Evolution for Constrained Multi-Objective Optimization. IEEE Access, v. 14, p. 124211–124226, 2026. DOI: https://doi.org/10.1109/ACCESS.2026.3722750.
