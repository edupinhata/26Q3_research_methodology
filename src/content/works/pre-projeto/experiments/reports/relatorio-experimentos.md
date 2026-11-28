# Avaliação computacional preliminar de Relax-and-Fix e Fix-and-Optimize no planejamento integrado da produção e distribuição de cartões

**Relatório técnico de experimentos — 26 de novembro de 2026**  
**Situação:** relatório consolidado atualizado em 26/11/2026, incluindo FO iterativo e pilotos mediados pela conversa. Documento de apoio ao pré-projeto.

## Resumo

Este relatório apresenta uma implementação independente de um modelo de planejamento integrado da produção e distribuição de cartões e de duas matheurísticas: Relax-and-Fix (RF) e Fix-and-Optimize (FO). A campanha inicial reuniu dez instâncias sintéticas e doze execuções, incluindo duas calibrações. A extensão avaliou seis checkpoints em 22 ramos de recuperação, acrescentando quatro instâncias novas (quatorze distintas no conjunto) e quatro escolhas pelo modelo desta conversa. A estratégia combinada utiliza RF para obter uma solução viável e, condicionada ao sucesso dessa etapa, aplica FO para refinamento. A resolução direta do modelo inteiro misto com HiGHS foi empregada como referência. Nas seis instâncias pequenas, cinco admitiram soluções verificadas e uma foi classificada como inviável pelo solver direto. Nas quatro instâncias maiores, RF não produziu solução viável sob o orçamento inicial. Uma calibração conjunta do tamanho das partições e do orçamento permitiu resolver um caso maior e melhorar sua solução com FO. A resolução direta permaneceu mais rápida e ligeiramente superior nesse caso. Nos quatro casos mediados pela conversa, nenhuma política obteve melhora significativa; três checkpoints já eram ótimos e um permaneceu com pequena incerteza do limite. Os resultados demonstram funcionamento e sensibilidade à configuração, sem estabelecer superioridade, reprodução dos trabalhos originais ou benefício de LLM.

**Palavras-chave:** planejamento da produção; distribuição de cartões; programação inteira mista; Relax-and-Fix; Fix-and-Optimize.

## 1. Objetivo e delimitação

O experimento teve por objetivo construir uma base computacional verificável para investigar métodos de solução do problema discutido por Pinto (2022) e Amaral (2025). Na campanha inicial, implementaram-se geração sintética, formulação operacional e RF–FO, sem LLM. A extensão implementou FO iterativo, detector de estagnação, comparadores e quatro intervenções pelo modelo da conversa. Não houve API automática, ajuste fino ou treinamento. As seções 2 a 5.4 descrevem a campanha inicial; as seções 5.5 a 5.7 apresentam a extensão.

O estudo é exploratório. Os dados originais e o código dos autores não foram utilizados; as instâncias resultam de um gerador próprio, inspirado nas descrições das dissertações. As diferenças de formulação e implementação são explicitadas para evitar que os resultados sejam interpretados como uma reprodução experimental desses trabalhos.

## 2. Problema e formulação implementada

O modelo considera gráficas, tipos de cartões, regiões, operadores logísticos, serviços e períodos. As decisões abrangem produção, estoque, ativação da produção, seleção de operadores e atendimento da demanda dentro de janelas de entrega. A função objetivo maximiza o resultado operacional:

\[
f = R - C_{\mathrm{produção}} - C_{\mathrm{estoque}} - C_{\mathrm{frete}} - P_{\mathrm{atraso}}.
\]

Assim, valores maiores são preferíveis. O resultado não deve ser denominado simplesmente “custo”: o atendimento pode variar entre limites mínimos e máximos e a receita depende do serviço escolhido.

Produção, estoque e atendimento por serviço são inteiros; preparação e ativação de operadores são binários. Os fluxos de distribuição são contínuos, conforme o domínio apresentado por Amaral. As restrições implementadas contemplam capacidade diária, lotes mínimos, balanço de estoque, demanda mínima e máxima, entrega completa por coorte e serviço, janela temporal, fração mínima de atendimento pontual e contratação mínima de operadores com volume mínimo. O estoque inicial é zero; não são permitidas entregas antecipadas nem entregas após o último período do horizonte.

Foram adotadas as seguintes interpretações operacionais: (i) ligação entre entrega e atendimento por serviço, fortalecendo a ligação agregada da equação (3.13) de Amaral; (ii) ligação superior entre fluxo e ativação do operador, impedindo entregas por operadores inativos; (iii) ativação da produção indexada por período; (iv) uso da capacidade da gráfica como limite superior de produção; e (v) representação das janelas por criação apenas dos fluxos temporalmente permitidos. Essas escolhas precisam ser confrontadas com a implementação dos autores antes de qualquer alegação de equivalência. A validação computacional verifica o modelo implementado, não sua identidade com o modelo original.

## 3. Geração das instâncias

A demanda foi gerada por distribuição normal para cada par cartão–região, censurada em zero e arredondada para unidades inteiras. A demanda mínima corresponde ao arredondamento para cima de 80% da demanda máxima. A forma geral segue Pinto, mas as médias e os desvios são sintéticos, pois não se dispõe da tabela completa de parâmetros privados. A Tabela 1 explicita os principais parâmetros utilizados.

**Tabela 1 — Parâmetros do gerador e sua origem.**

| Elemento | Configuração | Origem |
| --- | --- | --- |
| Média da demanda | Uniforme entre 10 e 80 por cartão/região/dia | Hipótese experimental |
| Desvio padrão | Média × coeficiente uniforme entre 0,2 e 0,8 | Hipótese experimental |
| Demanda mínima | Q = ceil(0,8 D) | Regra inspirada em Pinto; fração e discretização próprias |
| Receita-base | Uniforme entre R$ 38,50 e R$ 55,00 | Pinto, algoritmo 3 |
| Multiplicadores da receita | 1; 1,07; 1,18 | Pinto, algoritmo 3 |
| Produção e estoque | U(3;10) e U(0,2;1), respectivamente | Hipóteses experimentais |
| Frete | Base U(3;8), fatores 1; 1,6; 2,5 | Hipótese experimental |
| Capacidade total | 1,25 × demanda diária média, distribuída entre gráficas | Hipótese experimental |
| Lote mínimo | 10% da demanda diária média do cartão; mínimo 1 | Interpretação própria do índice temporal |
| Nível de serviço e perda diária | K = 0,9; Z = 0,02 | Hipóteses experimentais |
| Operadores mínimos e volume mínimo | F = 1; VO = 1 | Hipóteses experimentais |
| Compatibilidade e rotas | Probabilidades iniciais 0,8 e 0,7, com reparação de cobertura | Hipóteses experimentais |

As receitas e os custos monetários foram arredondados a centavos na geração. As densidades finais da rede podem superar as probabilidades iniciais, devido à reparação da conectividade. Essa reparação não garante viabilidade conjunta com capacidade, lotes e operadores. As calibrações descritas por Amaral não foram reproduzidas numericamente.

A coleção contém seis instâncias pequenas, com três gráficas, três cartões, três regiões, três operadores, três serviços e cinco dias; as sementes são 42, 43 e 44, cada uma com atraso máximo de zero ou dois dias. Dentro de cada par, somente o atraso permitido muda. As quatro instâncias maiores têm quatro gráficas, três operadores, três serviços, dez dias e atraso máximo de dois dias; combinam seis ou oito cartões/regiões com sementes 42 e 43. O reaproveitamento de uma semente entre dimensões diferentes não constitui pareamento da demanda.

**Tabela 2 — Dimensões dos modelos gerados.**

| ID | Cartões/regiões | Dias | Atraso | Variáveis | Binárias | Restrições |
| --- | --- | --- | --- | --- | --- | --- |
| P42-0 | 3/3 | 5 | 0 | 780 | 70 | 420 |
| P42-2 | 3/3 | 5 | 2 | 1.515 | 70 | 420 |
| P43-0 | 3/3 | 5 | 0 | 1.275 | 85 | 465 |
| P43-2 | 3/3 | 5 | 2 | 2.640 | 85 | 465 |
| P44-0 | 3/3 | 5 | 0 | 780 | 75 | 435 |
| P44-2 | 3/3 | 5 | 2 | 1.494 | 75 | 435 |
| M6-42 | 6/6 | 10 | 2 | 21.969 | 360 | 2.800 |
| M6-43 | 6/6 | 10 | 2 | 24.408 | 390 | 2.890 |
| M8-42 | 8/8 | 10 | 2 | 39.006 | 480 | 4.520 |
| M8-43 | 8/8 | 10 | 2 | 39.642 | 530 | 4.670 |

Os identificadores P indicam semente e atraso, por exemplo P42-2; os identificadores M indicam dimensão e semente, por exemplo M6-42. C1 e C2, usados adiante, repetem M6-42. As contagens de variáveis são anteriores às reduções internas do presolve do solver.

## 4. Métodos de resolução

### 4.1. Estratégia combinada

As heurísticas foram executadas sequencialmente, e não como dois algoritmos independentes iniciados do zero. RF procura construir uma solução viável; quando há uma solução que satisfaz todas as restrições e os domínios do modelo completo, ela é utilizada como entrada de FO. Se RF falha, FO não é executado. Nenhuma solução da resolução direta é transferida silenciosamente para FO.

Em RF, as variáveis binárias são divididas em blocos temporais disjuntos e percorridas em ordem crescente. As binárias de blocos futuros são relaxadas no intervalo [0,1]; as do bloco corrente mantêm integralidade, e suas decisões são fixadas após a obtenção de uma solução do subproblema. Variáveis de quantidade permanecem inteiras e reotimizáveis. Uma solução de subproblema com binárias fracionárias fora do bloco não é aceita como solução final. RF pode retornar um candidato completamente viável encontrado antes do último bloco, caso exista.

Em FO, as binárias fora do bloco corrente são fixadas aos valores da solução vigente, enquanto as do bloco corrente são liberadas. As quantidades permanecem reotimizáveis. Uma nova solução substitui a anterior somente se for viável e melhorar a função objetivo em mais de 10⁻⁶. Os experimentos iniciais utilizaram uma passagem pelos blocos; a extensão posterior, descrita na seção 5.5, utiliza rodadas sucessivas. A interface SciPy não recebeu um warm start; a solução vigente é preservada na camada Python e define as fixações.

A opção de relaxar e fixar somente as binárias é uma variante documentada desta implementação. Os textos de referência alternam descrições envolvendo todas as variáveis e descrições focadas nas binárias; portanto, não se presume equivalência exata com a implementação de Amaral.

### 4.2. Referência e orçamento

A referência consiste em resolver diretamente o mesmo modelo inteiro misto com HiGHS, sem decomposição externa. Foi fixada tolerância relativa de 0,001, equivalente a 0,1%. A classificação “ótimo na tolerância” indica satisfação do critério de parada, não necessariamente gap zero. Uma solução heurística pode superar o incumbent da resolução direta dentro dessa tolerância.

O limite de cada subproblema corresponde ao orçamento da etapa dividido pelo número de partições, limitado também pelo tempo restante. Orçamentos não consumidos por uma etapa interrompida não são automaticamente transferidos à outra. Os limites nominais são parâmetros do solver; a sobrecarga da chamada, da validação e do processamento pode levar o tempo observado a excedê-los. Os tempos de RF e FO incluem suas verificações internas; a validação semântica final do método direto é externa ao campo de tempo da chamada direta. A construção do modelo é medida separadamente. Não há equivalência estrita entre todas as parcelas de tempo reportadas.

**Tabela 3 — Configurações experimentais e limites nominais.**

| Rodada | Casos | Bloco RF/FO | RF (s) | FO (s) | Direto (s) |
| --- | --- | --- | --- | --- | --- |
| Pequenas | P42-0 a P44-2 | 3/2 | 3 | 3 | 6 |
| Maiores | M6-42 a M8-43 | 3/5 | 10 | 10 | 20 |
| C1 | Repetição de M6-42 | 3/5 | 30 | 30 | 60 |
| C2 | Repetição de M6-42 | 5/5 | 60 | 30 | Não executado |

Nas instâncias pequenas, FO utiliza blocos de dois dias para evitar liberar todo o horizonte de cinco dias em um único subproblema. As calibrações C1 e C2 foram escolhidas após observar os resultados iniciais e não integram uma comparação planejada de configurações. C2 altera simultaneamente o tamanho dos blocos e o tempo disponível.

### 4.3. Ambiente e verificação

Os registros informam Python 3.9.6 e SciPy 1.13.1; o solver é HiGHS por meio de `scipy.optimize.milp`. Não foram registrados de maneira completa, no momento de cada execução, hardware, versão interna do HiGHS, número efetivo de threads ou carga do sistema. Não se apresentam estimativas desses dados como se fossem medições. O protocolo não incluiu repetições temporais controladas e parte da primeira rodada maior coincidiu com verificações leves da implementação, o que limita comparações finas de tempo.

A solução é conferida por uma rotina semântica que recalcula capacidade, estoque, demanda, serviços, operadores, integralidade e objetivo sem reutilizar a matriz de restrições do solver. A tolerância predominante de validação é 10⁻⁵; a comparação do objetivo aplica escala relativa. A rotina constitui uma checagem independente da montagem matricial, mas compartilha a interpretação do problema e não substitui revisão formal. Foram concluídos seis testes automatizados do gerador e sete do modelo/heurísticas, abrangendo reprodutibilidade, cobertura, ótimo conhecido, atraso, inviabilidade, candidatos adulterados e melhoria por FO. Os eixos cartão e gráfica foram testados em casos unitários; os experimentos reportados utilizaram apenas partições temporais.

## 5. Resultados

### 5.1. Instâncias pequenas

**Tabela 4 — Função objetivo e tempos observados nas instâncias pequenas. Valores de objetivo em R$; tempos em segundos.**

| ID | RF | RF→FO | Direto | t RF | t FO | t RF+FO | t direto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P42-0 | 57.924,7300 | 57.925,2300 | 57.914,5100 | 0,028 | 0,036 | 0,064 | 0,012 |
| P42-2 | 57.937,6114 | 57.937,6114 | 57.937,6114 | 0,068 | 0,072 | 0,141 | 0,033 |
| P43-0 | 60.412,7000 | 60.412,7000 | 60.412,7000 | 0,343 | 0,571 | 0,914 | 0,579 |
| P43-2 | 60.413,7298 | 60.413,7298 | 60.413,7298 | 0,415 | 0,634 | 1,049 | 0,246 |
| P44-0 | — | — | — | 0,004 | — | 0,004 | 0,003 |
| P44-2 | 71.281,7323 | 71.315,6473 | 71.315,7121 | 0,693 | 0,796 | 1,490 | 0,627 |

RF encontrou soluções verificadas em cinco dos seis casos. Em P44-0, a resolução direta classificou o modelo como inviável; a ausência de solução de RF nesse caso não foi atribuída apenas ao tempo. O tempo RF+FO dessa linha representa somente a tentativa RF, pois FO não foi executado. Os demais resultados diretos terminaram dentro da tolerância de otimalidade.

FO melhorou a solução inicial em P42-0 (R$ 0,5000) e P44-2 (R$ 33,9150); nos outros três casos viáveis, preservou o objetivo. Em P42-0, a solução combinada superou a solução direta em R$ 10,7200. Isso é compatível com a tolerância de parada: o limite superior registrado pela execução direta era R$ 57.925,2300. Não se trata de superar uma solução ótima certificada com gap zero. Em todos os cinco casos viáveis pequenos, a soma dos tempos das duas heurísticas foi superior ao tempo da chamada direta.

A viabilidade de P44-2, diante da inviabilidade de P44-0, demonstra que ampliar a janela alterou a viabilidade desse par específico. Não se generaliza esse comportamento a outras instâncias.

### 5.2. Primeira rodada com instâncias maiores

**Tabela 5 — Resultados das instâncias maiores sob os limites iniciais.**

| ID | RF | t RF (s) | FO | Objetivo direto (R$) | t direto (s) | Status direto |
| --- | --- | --- | --- | --- | --- | --- |
| M6-42 | Sem solução | 3,352 | Não executado | 687.941,8312 | 12,319 | Ótimo na tolerância |
| M6-43 | Sem solução | 4,363 | Não executado | 536.347,3180 | 12,999 | Ótimo na tolerância |
| M8-42 | Sem solução | 2,931 | Não executado | — | 20,385 | Limite sem solução |
| M8-43 | Sem solução | 2,572 | Não executado | — | 20,348 | Limite sem solução |

RF encerrou os quatro casos sem solução inteira no primeiro subproblema, cujo limite nominal era 2,5 s. Essa ocorrência não prova inviabilidade das instâncias: em M6-42 e M6-43, a resolução direta encontrou soluções verificadas e satisfez a tolerância de parada. Em M8-42 e M8-43, a resolução direta atingiu o limite de tempo sem produzir solução viável registrada. Não foi obtido certificado de inviabilidade para esses dois casos.

O aumento dimensional elevou o número de variáveis para aproximadamente 22 mil a 40 mil e expôs uma limitação da estratégia de alocação uniforme de tempo. Entretanto, esse resultado não permite atribuir a dificuldade exclusivamente ao número de variáveis, pois a rede, os dados e a estrutura combinatória também mudam entre instâncias.

### 5.3. Calibrações adicionais sobre M6-42

**Tabela 6 — Calibrações de partição e orçamento em M6-42.**

| Rodada | RF (R$) | RF→FO (R$) | t RF (s) | t FO (s) | Direto (R$) | t direto (s) |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | — | — | 13,511 | — | 687.941,8312 | 12,325 |
| C2 | 687.923,7728 | 687.941,0000 | 10,300 | 18,471 | — | — |

Em C1, o primeiro bloco de RF foi resolvido em 5,872 s, mas o segundo atingiu seu limite sem solução inteira, interrompendo a construção. Portanto, o orçamento ampliado permitiu avanço adicional, embora não tenha produzido solução completa. A resolução direta repetiu o objetivo encontrado na primeira rodada.

Em C2, os blocos de RF foram ampliados de três para cinco períodos, e o orçamento RF passou a 60 s. A construção produziu solução viável em 10,300 s. FO elevou o objetivo de R$ 687.923,7728 para R$ 687.941,0000, ganho de R$ 17,2272 (0,002504%), em mais 18,471 s. A soma das etapas foi 28,771 s; o tempo total registrado, incluindo construção e processamento adicional, foi 28,957 s.

A solução direta da rodada inicial permaneceu R$ 0,8312 acima do resultado combinado e foi obtida em 12,319 s. Não foi executada uma referência direta de 90 s para C2. A comparação descritiva com a primeira rodada mostra que não houve vantagem observada da combinação nesse caso, mas não constitui experimento controlado de superioridade. Como bloco e orçamento mudaram conjuntamente, não é possível isolar causalmente o efeito de cada alteração.

**Tabela 7 — Decomposição financeira em M6-42. Valores em R$.**

| Componente | RF — C2 | RF→FO — C2 | Direto — rodada inicial |
| --- | --- | --- | --- |
| Receita | 967.729,3200 | 967.729,3200 | 967.729,3200 |
| Produção | 118.497,2600 | 118.444,0800 | 118.465,4200 |
| Estoque | 196,4300 | 207,7700 | 219,4700 |
| Frete | 161.089,2700 | 161.111,3660 | 161.081,2700 |
| Perda por atraso | 22,5872 | 25,1040 | 21,3288 |
| Resultado operacional | 687.923,7728 | 687.941,0000 | 687.941,8312 |

A melhoria de FO em C2 decorreu de uma redução no custo de produção acompanhada por aumentos em outras parcelas, mantendo a receita. O resultado operacional agregado, e não a melhoria isolada de cada custo, determina a aceitação da solução.

### 5.4. Interpretação dos limites

Para maximização, o limite dual da resolução direta constitui um limite superior global para a formulação implementada. Limites de subproblemas de RF ou FO com decisões fixadas não foram tratados como limites globais. A Tabela 8 apresenta somente os certificados globais registrados nas chamadas diretas com solução.

**Tabela 8 — Incumbent e limite superior global da resolução direta.**

| Execução | Incumbent (R$) | Limite superior (R$) | Distância relativa (%) |
| --- | --- | --- | --- |
| P42-0 | 57.914,5100 | 57.925,2300 | 0,018510 |
| P42-2 | 57.937,6114 | 57.937,6114 | 0,000000 |
| P43-0 | 60.412,7000 | 60.412,8264 | 0,000209 |
| P43-2 | 60.413,7298 | 60.413,9765 | 0,000408 |
| P44-2 | 71.315,7121 | 71.316,4836 | 0,001082 |
| M6-42 | 687.941,8312 | 687.957,3265 | 0,002252 |
| M6-43 | 536.347,3180 | 536.370,8954 | 0,004396 |
| C1 | 687.941,8312 | 687.957,3265 | 0,002252 |

A distância relativa foi calculada como 100 × (limite superior − incumbent)/|incumbent|, com diferenças negativas de arredondamento substituídas por zero. Nenhuma distância foi atribuída a execuções sem solução. Esses valores descrevem o certificado da resolução direta, não uma comparação percentual entre métodos.

### 5.5. FO iterativo e definição operacional de estagnação

A extensão posterior acrescentou rodadas sucessivas de FO e histórico de cada tentativa. O gatilho é uma rodada completa com ganho não superior a max(1e-6, 1e-8 × max(1, |objetivo no início da rodada|)). Uma rodada interrompida pelo limite global não dispara intervenção. Completar tentativas que terminam por tempo também pode disparar o gatilho; não se infere ótimo local. O catálogo oferece janelas de dois ou três períodos, inclusive deslocadas, e grupos de cartões. Após uma seleção única, o FO convencional prossegue pelo restante do orçamento. Respostas fora do catálogo são rejeitadas e a solução viável é preservada.

Seis testes adicionais verificaram gatilho, tempo, progresso anterior, consulta única, resposta inválida e repetibilidade da política aleatória. O total de testes automatizados registrados passa a dezenove (6 do gerador, 7 do modelo/heurísticas e 6 da extensão). Não houve nova execução de otimização para escrever esta atualização.

### 5.6. Piloto convencional e piloto com LLM intermediada

O piloto convencional reutilizou P44-2 e M6-42. As três políticas partiram de checkpoints iguais por caso, com até dois segundos de recuperação e um segundo por subproblema. A regra adaptativa é uma heurística simples de ganho por tempo, preferência por ações inéditas e tamanho do bloco, não um bandit treinado. O histórico inicial só explora períodos, limitando a evidência disponível para os demais eixos.

Quatro instâncias novas usaram sementes 45 a 48. A primeira tem três gráficas, quatro cartões/regiões e seis dias; as demais têm três gráficas, cinco cartões/regiões e oito dias. Todas têm três operadores, três serviços e atraso dois. A LLM foi o assistente desta conversa: recebeu histórico estruturado e catálogo, registrou uma escolha em arquivo e o Python a executou. Não houve API automática. Foram registradas quatro decisões, não quatro chamadas de API. O modelo exato, snapshot, tokens e custo não estão disponíveis. O assistente conhecia pilotos anteriores, logo o procedimento não é cego.

No caso 45, RF recebeu 20 segundos; o detector recebeu 15 segundos e um segundo por subproblema. Nos casos 46–48, RF recebeu 15 segundos; a preparação previa fallback direto explícito de dez segundos, efetivamente usado no caso 46. O detector recebeu dez segundos e 0,7 segundo por subproblema. Todos os gatilhos desses quatro casos ocorreram na primeira rodada. As decisões foram registradas antes dos comparadores e das referências diretas posteriores.

Cada ramo mediado recebeu até três segundos de otimização após a escolha. O tempo externo da conversa foi registrado separadamente: cerca de 12,16 s no caso 45 e 19,85 s para o lote 46–48. Os três intervalos do lote são sobrepostos; não devem ser somados como inferências independentes. Incluem ferramentas e orquestração, não só inferência. Não incluem toda a espera posterior à gravação até executar cada ramo. Assim, o teto de otimização é igual, mas o tempo global não foi equalizado. A soma registrada não é uma medição completa de tempo ponta a ponta.

**Tabela 9 — Todos os ramos de recuperação. Ganhos em reais; tempos do ramo em segundos.**

| Etapa/caso | Política | Ação | Ganho imediato | Ganho total | Recuperou? | Tempo do ramo |
|---|---|---|---:|---:|---|---:|
| maior6_42 | sem_intervencao | — | 0.0000 | 0.0000 | Não | 2.173 |
| maior6_42 | aleatoria | periodos_4_5 | 0.0000 | 0.0000 | Não | 2.141 |
| maior6_42 | adaptativa | periodos_8_10 | 0.8300 | 0.8300 | Sim | 2.181 |
| pequena44 | sem_intervencao | — | 0.0000 | 0.0000 | Não | 2.011 |
| pequena44 | aleatoria | periodos_2_3 | 0.0648 | 0.0648 | Sim | 2.002 |
| pequena44 | adaptativa | periodos_3_5 | 0.0648 | 0.0648 | Sim | 2.001 |
| conversa45 | llm_conversa | periodos_2_3 | 0.0000 | 0.0000 | Não | 3.012 |
| conversa45 | sem_intervencao | — | 0.0000 | 0.0000 | Não | 3.100 |
| conversa45 | aleatoria | cartoes_3_4 | 0.0000 | 0.0000 | Não | 3.050 |
| conversa45 | adaptativa | periodos_4_6 | 0.0000 | 0.0000 | Não | 3.027 |
| conversa46 | llm_conversa | periodos_2_3 | 0.0000 | 0.0000 | Não | 3.019 |
| conversa46 | sem_intervencao | — | 0.0000 | 0.0000 | Não | 3.044 |
| conversa46 | aleatoria | periodos_4_5 | 0.0000 | 0.0000 | Não | 3.010 |
| conversa46 | adaptativa | periodos_6_8 | 0.0000 | 0.0000 | Não | 3.132 |
| conversa47 | llm_conversa | periodos_4_5 | 0.0000 | 0.0000 | Não | 3.118 |
| conversa47 | sem_intervencao | — | 0.0000 | 0.0000 | Não | 3.671 |
| conversa47 | aleatoria | periodos_4_5 | 0.0000 | 0.0000 | Não | 3.121 |
| conversa47 | adaptativa | periodos_6_8 | 0.0000 | 0.0000 | Não | 3.134 |
| conversa48 | llm_conversa | periodos_4_5 | 0.0000 | 0.0000 | Não | 3.256 |
| conversa48 | sem_intervencao | — | 0.0000 | 0.0000 | Não | 3.130 |
| conversa48 | aleatoria | periodos_4_5 | 0.0000 | 0.0000 | Não | 3.252 |
| conversa48 | adaptativa | periodos_6_8 | 0.0000 | 0.0000 | Não | 3.002 |

Todas as 22 soluções finais passaram na conferência. No piloto convencional houve melhorias de R$ 0,0648 (aleatória e adaptativa no caso pequeno) e R$ 0,83 (adaptativa no caso maior); são efeitos pequenos. Nos dezesseis ramos dos quatro casos com LLM, nenhuma política recuperou melhoria significativa. Os resíduos da ordem de 1e-10 são ruído numérico. Não houve nova escolha da LLM depois de observar seu resultado.

### 5.7. Verificação posterior da margem de melhoria

A referência direta foi executada depois dos ramos com LLM, com limite de dez segundos e tolerância relativa solicitada zero. Os resultados abaixo não foram fornecidos ao seletor antes de suas decisões.

**Tabela 10 — Checkpoints dos pilotos mediados e referência posterior.**

| Caso | Objetivo no gatilho | Incumbent direto | Limite superior global | Status | Tempo (s) |
|---|---:|---:|---:|---|---:|
| conversa45 | 207193.7772 | 207193.7772 | 207193.7772 | otimo_tolerancia | 2.243 |
| conversa46 | 343817.3118 | 343817.3118 | 343820.5217 | limite | 10.008 |
| conversa47 | 320585.4685 | 320585.4685 | 320585.4685 | otimo_tolerancia | 1.573 |
| conversa48 | 389882.3500 | 389882.3500 | 389882.3500 | otimo_tolerancia | 1.749 |

Nos casos 45, 47 e 48, objetivo e limite superior coincidem dentro da precisão numérica: não havia ganho disponível. No caso 46, a referência terminou por tempo com o mesmo valor do checkpoint e limite superior aproximadamente R$ 3,21 acima. Esse intervalo não demonstra que exista solução melhor. Portanto, os pilotos não estabeleceram recuperação de soluções subótimas pela LLM.

## 6. Discussão e limitações

Os resultados sustentam duas observações delimitadas. Primeiro, a combinação RF–FO foi implementada e produziu soluções verificadas em casos pequenos e em uma configuração maior. Segundo, o sucesso de RF depende da configuração das partições e do orçamento, podendo impedir a própria execução da fase de melhoria. Nos experimentos apresentados, isso foi um obstáculo mais imediato do que a estagnação de FO.

Não há evidência experimental de vantagem de LLM. O procedimento iterativo e o detector já estão implementados, e foram feitas quatro escolhas reais pelo assistente da conversa. Os checkpoints frequentemente já eram ótimos; os testes verificam a integração, mas não constituem uma avaliação adequada de recuperação de soluções subótimas. É necessário definir prospectivamente uma coleção com margem conhecida, usando soluções viáveis melhores como evidência, e manter controles sem margem. Folga do limite superior não prova existência de ganho.

As principais limitações são o pequeno número de instâncias, a ausência de repetições de execução sob condições controladas, os parâmetros sintéticos sem calibração empírica, as diferenças de solver e formulação em relação às dissertações e a escolha posterior das calibrações. Instâncias não resolvidas foram preservadas nas tabelas; excluir esses casos distorceria a avaliação da capacidade de produzir soluções. As duas repetições de M6-42 não são novas instâncias independentes.

Os tempos registrados não são medidas universais de desempenho. Para uma campanha comparativa, devem ser fixados hardware, threads, versões, cargas concorrentes, limites de tempo e critérios de parada. A construção do modelo, a validação e eventuais chamadas de LLM devem ter tratamento consistente no orçamento global. A solução direta com tolerância de 0,1% é uma referência computacional útil, mas não deve ser confundida com solução exata certificada em todos os casos.

## 7. Conclusão e próximos passos

A etapa produziu um gerador sintético reproduzível, um modelo integrado e uma implementação funcional de RF seguida de FO. Cinco instâncias pequenas foram resolvidas com soluções verificadas; uma foi classificada como inviável. Sob os limites iniciais, RF falhou nas quatro instâncias maiores, enquanto o solver direto resolveu duas. Uma calibração conjunta de partição e orçamento permitiu obter e melhorar uma solução de M6-42, sem superar a referência direta em qualidade ou tempo observado.

Como sequência metodológica, recomenda-se revisar as interpretações da formulação, ampliar a coleção com controles de dificuldade e viabilidade, estabelecer orçamentos homogêneos e repetir experimentos antes de avaliar superioridade. O estudo de estagnação deverá separar a obtenção da solução inicial do refinamento e medir a contribuição marginal da política de seleção de partições. A extensão acrescentou 22 ramos de recuperação, com quatro decisões mediadas pela conversa, sem demonstrar benefício da LLM. O passo seguinte é construir um protocolo com checkpoints subótimos identificados antes das intervenções, controlar a dificuldade dos subproblemas e equalizar tempo global. Esses resultados constituem uma base de implementação, não uma conclusão sobre a eficácia de LLM em otimização.

## Referências

AMARAL, João Victor Duda do. *Métodos de Solução para um Problema de Planejamento da Produção e Distribuição de Cartões*. Dissertação (Mestrado), Instituto de Ciências Matemáticas e de Computação, Universidade de São Paulo, 2025. Disponibilizada em 2026. DOI: [10.11606/D.55.2025.tde-29062026-134959](https://doi.org/10.11606/D.55.2025.tde-29062026-134959).

PINTO, Lucas Thomaz Januario. *Modelos matemáticos para redução de custos com manufatura e distribuição de cartões de crédito*. Dissertação (Mestrado), Instituto de Ciências Matemáticas e de Computação, Universidade de São Paulo, 2022. Versão revisada consultada de 2023. DOI: [10.11606/D.55.2022.tde-04042023-100559](https://doi.org/10.11606/D.55.2022.tde-04042023-100559).

SCIPY. *scipy.optimize.milp*. Documentação da interface de programação inteira mista com HiGHS. Disponível em: [documentação oficial](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html). A versão efetivamente registrada nos experimentos foi 1.13.1; a página pública pode corresponder a versão posterior.

## Apêndice A — Rastreabilidade e dados complementares

As tabelas foram derivadas dos arquivos JSON existentes, sem executar novos testes de otimização para a elaboração deste relatório. O arquivo `resultados-consolidados.csv` preserva os 35 registros método/execução da campanha inicial; `recuperacoes-consolidadas.csv` reúne os 22 ramos posteriores. São unidades experimentais diferentes e não devem ser agregadas como 57 instâncias independentes. O primeiro arquivo contém uma linha por método e execução, incluindo status, objetivo, tempos, limites, configuração e todas as parcelas financeiras disponíveis. Células vazias indicam ausência de resultado ou método não executado, e não valor zero. O manifesto `manifesto-relatorio.json` associa cada execução ao caminho e ao hash SHA-256 do registro consultado e contém hashes dos arquivos de implementação atuais. Estes últimos foram calculados na elaboração do relatório e não constituem prova de um snapshot imutável anterior às execuções.

**Tabela A1 — Arquivos de origem, relativos à pasta `experiments/` (um nível acima deste relatório).**

| ID | Registro JSON |
| --- | --- |
| P42-0 | heuristics/results/small/pequena_seed42_r0.json |
| P42-2 | heuristics/results/small/pequena_seed42_r2.json |
| P43-0 | heuristics/results/small/pequena_seed43_r0.json |
| P43-2 | heuristics/results/small/pequena_seed43_r2.json |
| P44-0 | heuristics/results/small/pequena_seed44_r0.json |
| P44-2 | heuristics/results/small/pequena_seed44_r2.json |
| M6-42 | heuristics/results/large/g4_m6_c6_o3_t10_r2_seed42_resultado.json |
| M6-43 | heuristics/results/large/g4_m6_c6_o3_t10_r2_seed43_resultado.json |
| M8-42 | heuristics/results/large/g4_m8_c8_o3_t10_r2_seed42_resultado.json |
| M8-43 | heuristics/results/large/g4_m8_c8_o3_t10_r2_seed43_resultado.json |
| C1 | heuristics/results/large/calibracao_seed42_30_30_60.json |
| C2 | heuristics/results/large/calibracao_seed42_bloco5_60_30.json |

O texto foi organizado com assistência de IA a partir dos registros computacionais. Sua utilização em entrega acadêmica requer revisão pelo pesquisador, em particular das escolhas de formulação e das interpretações bibliográficas. Este relatório não altera o rascunho do pré-projeto nem substitui a declaração de uso de IA exigida pela disciplina.

A atualização documental e os registros posteriores estão inventariados em `manifesto-atualizacao.json`, na pasta deste relatório. Os JSONs brutos dos experimentos não foram alterados para esta atualização.
