# Orientação de heurísticas por grandes modelos de linguagem em otimização combinatória: estudo de caso em produção e distribuição de cartões

Eduardo Pinhata — Universidade Federal do ABC

Programa de Pós-graduação em Ciência da Computação

CCM-002 — Metodologia de Pesquisa em Ciência da Computação — 2026.3

## 1. Resumo

Estudos recentes investigam grandes modelos de linguagem (LLMs) na geração e no controle de heurísticas para otimização combinatória. Em continuidade a esses trabalhos, esta pesquisa avaliará o efeito das informações de estado e histórico sobre a seleção de ações, verificando se, nas condições avaliadas, os ganhos compensam o custo das consultas. O estudo de caso será o problema integrado de dimensionamento de lotes de produção e distribuição de cartões, com janelas de entrega. O recorte inicial será a seleção de ações de recuperação da estagnação em Fix-and-Optimize, precedido por Relax-and-Fix. Serão comparados controladores convencionais e por LLM com ações comuns e tempo total equivalente. Uma ablação avaliará a contribuição do histórico da busca. Espera-se caracterizar benefícios e limites da orientação, sem pressupor superioridade da LLM ou generalização para outros domínios.

## 2. Introdução e motivação

Grandes modelos de linguagem (LLMs) têm sido explorados em diferentes etapas da otimização combinatória, desde a formulação de modelos até a construção e a seleção de métodos de solução. A revisão de Da Ros et al. (2026) organiza essas aplicações e aponta a adaptação de estratégias conforme o estado da busca como direção de investigação. Nesse contexto, interessa compreender como uma LLM pode utilizar informações sobre a execução de uma heurística para orientar suas próximas decisões.

Heurísticas procuram soluções de boa qualidade dentro de um orçamento computacional limitado. Seu desempenho depende, entre outros fatores, das escolhas feitas durante a busca: quais variáveis reconsiderar, qual região explorar e quando mudar de estratégia. Uma LLM pode atuar nesse processo selecionando ações previamente implementadas a partir do estado e do histórico da execução. Entretanto, uma decisão aparentemente adequada não garante melhoria, e o tempo de consulta pode consumir recursos que seriam utilizados pela própria heurística. A contribuição dessa orientação precisa, portanto, ser avaliada frente a alternativas convencionais e com seus custos contabilizados.

Diante desse contexto, esta pesquisa busca responder à seguinte questão: **em quais condições e com base em quais informações da busca a orientação por LLM melhora o desempenho de heurísticas para otimização combinatória, considerando o custo dessa orientação?** Em continuidade aos trabalhos sobre orientação de heurísticas por LLMs, esta pesquisa investigará o efeito das informações de estado e histórico sobre a seleção de ações de busca, considerando a qualidade das soluções e o custo computacional.

O estudo de caso será o problema integrado de dimensionamento de lotes de produção e distribuição de cartões, com janelas de entrega, apresentado por Amaral (2025) a partir de Pinto (2022). Dimensionar lotes significa decidir quanto produzir e em quais períodos. Nesse problema, uma instituição precisa decidir quanto produzir de cada tipo de cartão, em quais gráficas e períodos, quanto manter em estoque e quais operadores e serviços utilizar para atender diferentes regiões. As decisões devem respeitar capacidades produtivas, lotes mínimos, limites de atendimento e prazos de entrega. Como produção, estoque e transporte estão interligados, uma escolha localmente barata pode tornar o plano completo mais caro ou inviável. O modelo integrado de Pinto (2022), retomado por Amaral (2025), maximiza a receita descontada dos custos operacionais e das perdas por postergação da entrega.

A escolha desse ambiente é motivada pela atuação profissional do autor e pela possibilidade, ainda a confirmar, de obter dados reais. O recorte inicial será a recuperação da estagnação em Fix-and-Optimize, utilizando Relax-and-Fix para construir a solução inicial. Os cartões fornecerão o ambiente experimental para investigar a orientação da busca. A contribuição esperada será uma caracterização das condições de benefício ou perda de desempenho, do efeito do histórico e da relação entre qualidade e custo. As conclusões permanecerão delimitadas às condições efetivamente avaliadas.

## 3. Estado da arte e trabalhos relacionados

Da Ros et al. (2026, seções 5.3.1, 6.1 e 7, pp. 272:8, 272:12–14 e 272:23–24) organizam os usos de LLMs na formulação de problemas, nos métodos de solução, na validação e no benchmarking. Entre os métodos, distinguem geração de código e soluções, ajuste de parâmetros e seleção de algoritmos. A revisão inclui estudos até o final de 2024 e propõe investigar adaptação ao estado da busca e protocolos de avaliação; trabalhos posteriores complementam esse panorama.

EoH (Liu et al., 2024, seções 3.1–3.4, pp. 3–4 do PDF) utiliza LLMs para gerar descrições de heurísticas e seu código, avaliados em instâncias e selecionados para compor novas gerações. ReEvo (Ye et al., 2024, seção 4, pp. 3–5) combina uma LLM geradora de código com uma LLM que compara o desempenho das heurísticas e produz reflexões para orientar cruzamento e mutação. A contribuição metodológica desses trabalhos está no projeto automático de heurísticas por geração, avaliação e evolução, e não em uma demonstração de superioridade geral das LLMs.

LLM-LNS (Ye et al., 2025, seção 3.1, pp. 3–6; Apêndice B.1, p. 14) utiliza uma LLM para evoluir estratégias de seleção de vizinhanças e os prompts empregados para gerá-las. As estratégias são avaliadas em instâncias menores e a melhor é utilizada no ALNS em instâncias maiores. A seleção pontua variáveis, libera um subconjunto e resolve o subproblema com um solver (seção 3.2, p. 6; Apêndice B.4, pp. 18–19). Esse mecanismo fundamenta a geração de estratégias para guiar a busca; não se deduz dele, isoladamente, a frequência de consultas ao modelo durante a resolução.

HeurAgenix (Yang et al., 2025, versão 2, seções 3.1–3.3, pp. 5–9), consultado como preprint, combina evolução e seleção de heurísticas. Na evolução, a LLM recebe comparações entre trajetórias e resultados para propor refinamentos. Na seleção, filtra candidatas conforme o estado; simulações de continuações estimam o desempenho e determinam a escolha final. O trabalho também propõe ajustar um modelo menor para seleção. Assim, a orientação por LLM é combinada com avaliação computacional, não sendo a LLM a única responsável pela escolha executada.

LHC-CMOEA (Yi et al., 2026, seções III-B–III-E, pp. 124215–124217) aciona a LLM conforme indicadores de inviabilidade, estagnação e desempenho dos operadores. A LLM propõe alterações de soluções ou código de novos operadores, submetidos a validação e avaliação. O mecanismo integra expansão do conjunto de operadores e ajuste do intervalo entre chamadas por feedback. Esse antecedente mostra que o gatilho por estagnação já foi explorado; nosso catálogo comum é uma escolha experimental para separar seleção de ações e geração de operadores.

Raoofi, Maheut e Tonelli (2026, seções 4.2–4.4, pp. 7–11) estruturam sete blocos de indicadores para uma LLM ajustar parâmetros de ALNS, como intensidade de remoção, ênfase nos operadores e temperatura de aceitação. O algoritmo mantém a construção e a avaliação das soluções. Sob orçamento de 1000 iterações, relatam menor gap médio para a versão supervisionada que para ALNS adaptativo, mas maior tempo de execução (seções 5.1, 5.3–5.4, pp. 12, 15–17). O gap usa a melhor solução do conjunto comparado, não um ótimo comprovado. Esses resultados motivam, neste projeto, contabilizar o tempo total da orientação.

CIPHEUR (Cheng et al., 2026, versão 1, seções 3.2–3.5, pp. 4–5 do PDF), consultado como preprint, define unidades que combinam alvo estrutural, intervenção e recuperação em grafos de conflitos. Em um modo, a LLM gera previamente código de controle; em outro, recebe indicadores, histórico e alternativas e devolve a identificação de uma unidade registrada. A busca continua durante a consulta assíncrona. O método oferece uma interface comum aos dois modos; nossa opção inicial por consultas síncronas é uma decisão de protocolo, não uma conclusão do artigo.

Sem empregar LLM, Pinto (2022, seção 4.1, pp. 53–57) apresenta uma formulação integrada de produção e distribuição de cartões, retomada por Amaral (2025, seção 3.3, pp. 37–40). Amaral estuda RF e FO com partições por períodos, cartões e gráficas (seções 4.1–4.3, pp. 41–47). Krempser, Fialho e Barbosa (2012, seções 2.3–4, pp. 381–383) combinam seleção adaptativa de algoritmos genéticos, evolução diferencial e seus operadores, avaliados em otimização contínua. Sua contribuição fundamenta mecanismos de comparação adaptativa, sem demonstrar desempenho no problema de cartões.

Nossa síntese desses antecedentes delimita um recorte candidato: avaliar o efeito das informações de estado e histórico na seleção de ações de recuperação sob tempo total equivalente. Essa formulação é uma proposta deste projeto, não uma lacuna cuja originalidade esteja comprovada pelos artigos. A contribuição dependerá da avaliação controlada e da delimitação das condições em que a informação adicional produz benefício.

## 4. Objetivos

### 4.1. Objetivo geral

Avaliar, em uma campanha experimental delimitada no problema integrado de cartões, o efeito da seleção por LLM e da inclusão do histórico sobre a recuperação de estagnação em Fix-and-Optimize, comparando qualidade das soluções e custos sob orçamento de tempo equivalente.

### 4.2. Objetivos específicos

- Quantificar diferenças de qualidade e viabilidade entre controladores por LLM e convencionais sob tempo total equivalente.
- Descrever a variação dos resultados entre as instâncias e os estados de estagnação avaliados, sem pretender isolar todos os fatores que explicam essa variação.
- Estimar o efeito incremental do histórico por uma ablação que compare a mesma LLM com e sem essa informação.
- Mensurar a proporção de episódios de estagnação com retomada de melhoria, o tempo até essa retomada, a taxa de respostas inválidas e os custos de inferência.
- Identificar, na amostra e no orçamento avaliados, casos de ganho, ausência de evidência ou perda de desempenho frente aos comparadores.

## 5. Metodologia, plano de trabalho e cronograma

### 5.1. Estudo de caso e métodos de solução

A pesquisa será experimental e quantitativa. A implementação existente do modelo integrado de Pinto, apresentado por Amaral, será conferida e consolidada com o solver HiGHS. Sua função objetivo pode ser resumida como receita menos custos de produção, estoque, distribuição e perdas por atraso. Como o volume atendido pode variar, reduzir apenas custos não assegura melhoria do resultado econômico. As restrições serão verificadas por uma rotina independente, e ambiguidades de notação ou adaptações serão documentadas.

Relax-and-Fix (RF) construirá uma solução por etapas. As decisões inteiras são organizadas em blocos; resolve-se o bloco corrente, fixam-se suas decisões e avança-se, mantendo uma relaxação para decisões futuras. Fix-and-Optimize (FO) partirá de uma solução viável e reconsiderará um bloco de decisões por vez, preservando as demais fixações. Um solver resolverá cada subproblema. Uma solução candidata será aceita apenas se for viável e melhorar a melhor solução conhecida. A variante inicial atuará nas variáveis binárias, mantendo quantidades reotimizáveis; as diferenças em relação à formulação e aos métodos descritos nas dissertações serão documentadas.

A campanha utilizará apenas instâncias sintéticas do gerador existente, com um conjunto reduzido de configurações definido nos pilotos, sem estudo fatorial de dimensões, capacidades e janelas. Desenvolvimento, validação e teste serão separados por instância-base. Para cada instância e semente, será preservado o primeiro checkpoint que satisfaça o critério de estagnação, antes da comparação dos controladores. A regra de seleção não dependerá do ganho posterior da LLM. Instâncias, prompts, parâmetros e critérios serão congelados antes do teste.

### 5.2. Decisões da LLM e hipótese

O gatilho será uma rodada completa de FO sem melhoria acima de uma tolerância definida nos pilotos; isso não certifica ótimo local ou global. Cada execução a partir do checkpoint permitirá uma única decisão de recuperação, seguida de continuação do FO. O controlador receberá descrição do problema, catálogo, orçamento restante e indicadores já registrados de objetivo, progresso e viabilidade. A condição com histórico acrescentará tentativas anteriores, tempos e ganhos. A resposta conterá apenas a identificação de uma ação do catálogo fixo, com parâmetros previamente definidos, como deslocar ou ampliar uma janela temporal ou reotimizar um grupo de cartões.

A LLM não gerará código executável nem validará soluções. Uma rotina verificará a resposta; escolhas inválidas ou consultas malsucedidas acionarão uma política convencional de contingência. O solver executará a ação, o verificador avaliará a solução e os indicadores serão atualizados. O tempo dessas etapas será contabilizado. Será usada uma única versão de LLM, com configuração fixa, sem treinamento ou ajuste fino. Chamadas terão limite de tempo e tentativas; falhas serão registradas e permanecerão na avaliação.

**Hipótese testável:** em checkpoints com margem de melhoria demonstrada por uma solução viável melhor e orçamento suficiente para consulta e execução, a LLM informada pelo estado e pelo histórico produzirá, em média, soluções viáveis melhores que o controlador convencional escolhido na validação, sob tempo total equivalente. Será adotado um único orçamento de recuperação, definido na validação e congelado antes do teste. Uma execução de referência com tempo limitado buscará comprovar margem de melhoria, sem revelar sua solução aos controladores. Casos sem margem demonstrada serão relatados separadamente; não será exigida certificação de ótimo. Se não houver casos suficientes com margem demonstrada, a hipótese será considerada não avaliada adequadamente, sem presumir vantagem ou ampliar seletivamente a amostra.

### 5.3. Comparações, métricas e análise

Ao detectar estagnação, serão comparadas cinco estratégias: (i) continuar o Fix-and-Optimize sem ação adicional de recuperação; (ii) aplicar uma ação predefinida, independentemente do estado da busca; (iii) selecionar aleatoriamente uma ação do catálogo; (iv) selecionar uma ação por um mecanismo adaptativo convencional, baseado no desempenho observado das ações; e (v) selecionar uma ação por LLM, a partir das informações fornecidas sobre a busca. As estratégias de intervenção compartilharão o mesmo catálogo de ações e serão avaliadas sob orçamento total de tempo equivalente. Serão mantidos os mesmos indicadores disponíveis, detector e condições iniciais. O comparador principal será o melhor controlador convencional na validação, selecionado antes do teste; os demais resultados também serão apresentados. Será consolidada uma única regra adaptativa simples, usando o histórico anterior ao checkpoint para equilibrar ações pouco utilizadas e ações de melhor desempenho observado; sua configuração será fixada na validação.

As estratégias partirão de cópias do mesmo checkpoint, com orçamento total de recuperação igual, incluindo preparação dos indicadores, seleção, inferência, tentativas, validação e solver. O custo comum de RF e FO até o checkpoint será informado separadamente. Serão usadas sementes pareadas e repetições por instância, em quantidade fixada nos pilotos. A medida principal será a qualidade final da melhor solução viável. Medidas secundárias serão proporção de episódios com melhoria acima da tolerância, tempo até a primeira melhoria, respostas inválidas, tokens e custo monetário. Episódios sem recuperação serão contabilizados como tais; não receberão tempo fictício de recuperação.

Será realizada uma única ablação: a LLM com estado e histórico versus a mesma LLM apenas com estado atual. Assim, serão seis condições por checkpoint: quatro convencionais e duas versões de informação para a LLM. Catálogo, instruções e orçamento serão mantidos, contabilizando a diferença de custo das mensagens. A análise principal terá dois contrastes predefinidos: LLM com histórico versus o comparador convencional selecionado na validação; e LLM com versus sem histórico. Diferenças pareadas serão agregadas por instância, com intervalos de confiança e tamanhos de efeito; as demais comparações serão descritivas. Justificativas textuais não serão usadas como evidência do raciocínio interno da LLM.

Os pilotos existentes abrangem 14 instâncias distintas e quatro escolhas mediadas pela conversa, sem integração automática. Não demonstraram vantagem da LLM: três checkpoints mediados já eram ótimos, e no quarto não foi comprovada margem de melhoria. Tampouco houve igualdade estrita de tempo total. Esses resultados orientam o desenho de novos casos e não constituem confirmação da hipótese.

### 5.4. Plano de trabalho e limites

Este estudo terá duração de três meses e integrará uma agenda mais ampla de doutorado sobre informação e controle da busca por LLMs. O recorte será avaliar o efeito do estado e do histórico na seleção de ações de recuperação em FO, no domínio de cartões, aproveitando o protótipo existente. Serão mantidos um modelo de LLM, um catálogo fixo, um orçamento de recuperação e seis condições experimentais, com amostra e repetições delimitadas no primeiro mês. Estudos posteriores poderão investigar o momento das intervenções, outros modelos e a transferência entre domínios, conforme as evidências deste estudo.

O cronograma, contado a partir do início do estudo, será: (i) mês 1, consolidar a revisão e a pergunta, conferir o modelo, o verificador e as heurísticas existentes, integrar a LLM, consolidar os comparadores e executar pilotos; ao final, fixar instâncias, métricas, critérios de recuperação, orçamento, repetições e protocolo de teste; (ii) mês 2, executar as comparações e a ablação do histórico nas instâncias reservadas, registrando qualidade, viabilidade, tempo total e custos; (iii) mês 3, analisar os resultados e casos de falha, realizar verificações adicionais justificadas e redigir o relatório, disponibilizando código e dados compartilháveis. Leitura e escrita acompanharão os três meses. O resultado esperado será uma avaliação experimental delimitada, com benefícios, limites e próximos passos, inclusive se não houver vantagem da LLM.

A infraestrutura inicial utiliza Python e HiGHS. Os pilotos definirão uma campanha compatível com os recursos e o prazo, sem pressupor financiamento de API ou disponibilidade de GPU. O estudo não dependerá de dados reais nem de integração em produção. Serão registrados versões, prompts, sementes, respostas, latência e resultados. Representatividade dos dados, variação dos modelos e sensibilidade aos prompts serão limitações explícitas. A quantidade de instâncias e repetições será fixada antes do teste, preservando as comparações e a ablação principal; conclusões mais amplas dependerão dos estudos subsequentes.

## 6. Uso de Inteligência Artificial

[Espaço reservado à declaração pessoal do autor, conforme o modelo da disciplina. Substituir antes da entrega.]

## Referências


AMARAL, João Victor Duda do. Métodos de Solução para um Problema de Planejamento da Produção e Distribuição de Cartões. Dissertação de mestrado, ICMC, Universidade de São Paulo, 2025. Disponibilizada em 2026. DOI: https://doi.org/10.11606/D.55.2025.tde-29062026-134959.

CHENG, Yuqing et al. CIPHEUR: LLM-Guided Structural Search Control for Conflict-Graph Optimization. Preprint, arXiv:2610.16158, 2026. Disponível em: https://arxiv.org/abs/2610.16158.

DA ROS, Francesca; SOPRANO, Michael; DI GASPERO, Luca; ROITERO, Kevin. Large Language Models for Combinatorial Optimization: A Systematic Review. ACM Computing Surveys, v. 58, n. 11, artigo 272, 2026. DOI: https://doi.org/10.1145/3801961.

KREMPSER, Eduardo; FIALHO, Álvaro; BARBOSA, Helio J. C. Adaptive Operator Selection at the Hyper-level. In: Parallel Problem Solving from Nature — PPSN XII. LNCS, v. 7492, p. 378–387, 2012. Disponível em: https://www.cmap.polytechnique.fr/~nikolaus.hansen/proceedings/2012/PPSN/papers/7492/74920378.pdf.

LIU, Fei et al. Evolution of Heuristics: Towards Efficient Automatic Algorithm Design Using Large Language Model. In: International Conference on Machine Learning. PMLR, v. 235, p. 32201–32223, 2024. Disponível em: https://proceedings.mlr.press/v235/liu24bs.html.

PINTO, Lucas Thomaz Januario. Modelos Matemáticos para Redução de Custos com Manufatura e Distribuição de Cartões de Crédito. Dissertação de mestrado, Instituto de Ciências Matemáticas e de Computação, Universidade de São Paulo, São Carlos, 2022. Versão revisada consultada de 2023. DOI: https://doi.org/10.11606/D.55.2022.tde-04042023-100559.

RAOOFI, Mehdi; MAHEUT, Julien; TONELLI, Flavio. Representing Search State to a Large Language Model: A Structured Telemetry Interface for Runtime Control of Adaptive Large Neighbourhood Search. Systems, v. 14, n. 10, artigo 1200, 2026. Disponível em: https://www.mdpi.com/2079-8954/14/10/1200.


YANG, Xianliang et al. HeurAgenix: Leveraging LLMs for Solving Complex Combinatorial Optimization Challenges. Preprint, arXiv:2506.15196, versão 2, 2025. Disponível em: https://arxiv.org/abs/2506.15196.

YE, Haoran et al. ReEvo: Large Language Models as Hyper-Heuristics with Reflective Evolution. In: Advances in Neural Information Processing Systems, v. 37, 2024. Disponível em: https://proceedings.neurips.cc/paper_files/paper/2024/hash/4ced59d480e07d290b6f29fc8798f195-Abstract.html.

YI, Honghui et al. LHC-CMOEA: Event-Triggered LLM-Guided Hybrid Co-Evolution for Constrained Multi-Objective Optimization. IEEE Access, v. 14, p. 124211–124226, 2026. DOI: https://doi.org/10.1109/ACCESS.2026.3722750.

YE, Huigen; XU, Hua; YAN, An; CHENG, Yaoyang. Large Language Model-driven Large Neighborhood Search for Large-Scale MILP Problems. ICML, PMLR, v. 267, p. 72131–72180, 2025. Disponível em: https://proceedings.mlr.press/v267/ye25j.html.
