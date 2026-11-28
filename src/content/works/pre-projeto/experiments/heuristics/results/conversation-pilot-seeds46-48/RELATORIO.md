# Novas instâncias: piloto de seleção pela conversa

> Atualização documental — 26/11/2026. As três instâncias permanecem registradas, sem seleção por sucesso. O relatório geral reúne esta rodada, o primeiro piloto e os testes convencionais; o CSV geral das recuperações contém todos os 22 ramos. [Relatório consolidado](../../../reports/relatorio-experimentos.md).

26/11/2026. Três instâncias novas, sementes 46, 47 e 48; três gráficas, cinco cartões, cinco regiões, três operadores, três serviços, oito dias e atraso máximo de dois dias. Mesmos parâmetros sintéticos anteriores. Todas as instâncias e todos os resultados foram preservados, inclusive ausência de melhora.

RF: até 15 segundos, blocos de três períodos. Quando necessário, fallback direto explícito com até dez segundos; a origem da solução está em cada `protocolo.json`. FO até o gatilho: até dez segundos, seis rodadas, blocos de dois períodos e 0,7 segundo por subproblema. Os três casos atingiram o gatilho na primeira rodada, mas vários subproblemas terminaram por tempo. Trata-se de estagnação operacional, não certificado de ótimo local.

O assistente leu os três pedidos estruturados e registrou todas as decisões antes de executar qualquer comparador ou referência posterior. Escolhas: períodos 2–3 para a semente 46, 4–5 para 47 e 4–5 para 48. A justificativa foi explorar fronteiras dos blocos mantendo o número de binárias livres, sem aumentar subproblemas já limitados por tempo. O histórico era insuficiente para garantir que essas janelas fossem promissoras; as escolhas são hipóteses heurísticas.

Cada ramo partiu do mesmo checkpoint e recebeu três segundos de otimização, com até um segundo por subproblema. Políticas: modelo desta conversa, continuação sem intervenção, aleatória com semente 42 e regra adaptativa. Uma única intervenção por ramo, sem novas decisões da LLM após observar resultados.

## Resultados

| Semente | Política | Ação | Ganho total (R$) | Recuperou? | Ramo (s) | Etapa externa (s) |
|---|---|---|---:|---|---:|---:|
| 46 | llm_conversa | periodos_2_3 | 0.0000 | Não | 3.019 | 19.849 |
| 46 | sem_intervencao | — | 0.0000 | Não | 3.044 | 0.000 |
| 46 | aleatoria | periodos_4_5 | 0.0000 | Não | 3.010 | 0.000 |
| 46 | adaptativa | periodos_6_8 | 0.0000 | Não | 3.132 | 0.000 |
| 47 | llm_conversa | periodos_4_5 | -0.0000 | Não | 3.118 | 19.848 |
| 47 | sem_intervencao | — | -0.0000 | Não | 3.671 | 0.000 |
| 47 | aleatoria | periodos_4_5 | -0.0000 | Não | 3.121 | 0.000 |
| 47 | adaptativa | periodos_6_8 | -0.0000 | Não | 3.134 | 0.000 |
| 48 | llm_conversa | periodos_4_5 | -0.0000 | Não | 3.256 | 19.848 |
| 48 | sem_intervencao | — | -0.0000 | Não | 3.130 | 0.000 |
| 48 | aleatoria | periodos_4_5 | -0.0000 | Não | 3.252 | 0.000 |
| 48 | adaptativa | periodos_6_8 | -0.0000 | Não | 3.002 | 0.000 |

## Referência posterior

O solver direto foi executado apenas depois das decisões e comparadores, com até dez segundos e tolerância relativa solicitada zero.

| Semente | Objetivo no gatilho | Direto | Limite superior global | Status | Tempo (s) |
|---|---:|---:|---:|---|---:|
| 46 | 343817.3118 | 343817.3118 | 343820.5217 | limite | 10.008 |
| 47 | 320585.4685 | 320585.4685 | 320585.4685 | otimo_tolerancia | 1.573 |
| 48 | 389882.3500 | 389882.3500 | 389882.3500 | otimo_tolerancia | 1.749 |

## Conclusão desta rodada

Nenhuma das 12 execuções de recuperação apresentou ganho significativo; todas preservaram soluções válidas. Diferenças de magnitude 1e-10 são ruído numérico, não perda ou melhoria real. Nas sementes 47 e 48, a referência posterior confirmou que o checkpoint já era ótimo dentro da precisão numérica. Na semente 46, o solver encontrou o mesmo valor do checkpoint e terminou por tempo com limite superior aproximadamente R$ 3,21 maior; esse intervalo não prova que exista uma solução melhor.

Esses casos não fornecem evidência de vantagem da LLM nem teste conclusivo de recuperação de soluções subótimas. O gerador e a configuração atuais frequentemente chegam ao ótimo ou muito perto dele antes da intervenção. Esse comportamento deve orientar uma seleção prospectiva de cenários com margem conhecida, sem apagar os resultados negativos desta rodada.

## Interpretação e limitações

Um limite superior igual ao checkpoint, dentro da precisão numérica, indica ausência de melhoria disponível para a formulação implementada. Um limite superior maior não prova que exista solução melhor: pode representar apenas folga do certificado. Um incumbent direto estritamente melhor demonstra margem de melhoria. Status de tempo esgotado sem solução não prova inviabilidade.

Os tempos externos são intervalos de parede entre emissão dos pedidos em lote e registro das decisões; incluem ferramentas e orquestração. São intervalos sobrepostos do mesmo lote, não três medições independentes de inferência. Não devem ser somados para estimar custo de LLM. A espera entre gravação da escolha e execução de cada ramo não integra esses números. O teto de otimização após a decisão é igual, mas o tempo total não foi equalizado; não há comparação justa de eficiência global. Tempos de preparação e referência são registrados separadamente.

Todas as chamadas programáticas à LLM são inexistentes: o modelo da conversa escolheu ações e o código executou callbacks com decisões previamente registradas. Modelo/snapshot exato, tokens e custo financeiro não estão disponíveis. O assistente conhecia pilotos anteriores, portanto este é desenvolvimento exploratório, não avaliação cega ou teste reservado. Há uma execução por política/caso e uma semente de seleção; sem inferência estatística.

Os resultados devem orientar a próxima etapa: distinguir falta de tempo para resolver subproblemas de ausência de ganho local, avaliar warm start em interface que o suporte e construir uma coleção de validação com margem de melhoria conhecida antes de comparar políticas. Nenhuma seleção adicional foi feita para obter resultado favorável.

## Arquivos

Cada pasta `seed*` contém a instância, obtenção inicial, checkpoint, pedido, protocolo, decisão, quatro ramos e referência posterior. `resumo.csv` contém os 12 resultados consolidados. Scripts de preparação e execução acompanham o lote; utilizam os módulos da pasta de heurísticas e preservam a escolha externa em arquivo, sem simular chamada de API.
