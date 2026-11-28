# Piloto de intervenção pelo modelo desta conversa

> Atualização documental — 26/11/2026. Este é o primeiro piloto mediado (semente 45), preservado como controle sem margem de melhoria. As sementes 46–48 foram avaliadas posteriormente e estão no relatório geral. Nenhuma nova otimização foi executada nesta atualização documental. [Relatório consolidado](../../../reports/relatorio-experimentos.md).

Data: 26/11/2026. Instância sintética nova, semente 45: três gráficas, quatro cartões, quatro regiões, três operadores, três serviços, seis dias e atraso máximo de dois dias. Não houve chamada a API externa: o assistente desta conversa leu o pedido estruturado e escolheu uma ação; o Python executou a decisão registrada. O identificador exato do snapshot do modelo e os tokens não estão disponíveis neste mecanismo.

## Procedimento

RF recebeu até 20 segundos, blocos de três períodos. O código prevê fallback explícito para resolução direta caso RF falhe; consulte `protocolo.json` para a origem efetivamente usada. FO inicial: até 15 segundos, oito rodadas, blocos de dois períodos e um segundo por subproblema. A primeira rodada completa não apresentou melhora e disparou o gatilho operacional. Um dos subproblemas terminou por tempo; portanto, esse gatilho isolado não certificava ótimo local.

O pedido foi emitido com objetivo 207.193,7772. A escolha foi `periodos_2_3`: janela deslocada para cruzar a fronteira entre os blocos 1–2 e 3–4, mantendo 44 binárias livres. A justificativa e o instante de registro estão em `decisao.json`. A decisão foi registrada antes de executar os comparadores e antes da referência direta posterior. O assistente conhecia resultados de pilotos anteriores; trata-se de desenvolvimento exploratório, não teste cego.

Os quatro ramos partiram do mesmo checkpoint e receberam até três segundos de otimização, com até um segundo por subproblema. O ramo da conversa teve uma seleção externa única; a escolha foi inserida como callback validado contra o catálogo. Não houve tentativa de outras ações pela LLM após observar seu resultado.

## Resultados

| Política | Ação | Ganho (R$) | Etapa externa (s) | Ramo de otimização (s) | Total registrado (s) |
|---|---|---:|---:|---:|---:|
| llm_conversa | periodos_2_3 | 0.0000 | 12.158 | 3.012 | 15.170 |
| sem_intervencao | — | 0.0000 | 0.000 | 3.100 | 3.100 |
| aleatoria | cartoes_3_4 | 0.0000 | 0.000 | 3.050 | 3.050 |
| adaptativa | periodos_4_6 | 0.0000 | 0.000 | 3.027 | 3.027 |

Todas as soluções finais foram validadas. Não houve recuperação em nenhum ramo.

## Diagnóstico posterior

Após registrar todos os resultados, o modelo completo foi resolvido com tolerância relativa solicitada igual a zero e limite de dez segundos. Em aproximadamente 2,24 segundos, retornou objetivo e limite superior iguais a 207.193,7772, dentro da precisão numérica. O registro está em `referencia_direta_posterior.json`. Assim, o checkpoint já era ótimo para a formulação implementada: não existia melhoria disponível. Essa referência não estava disponível ao seletor quando tomou a decisão.

O resultado não demonstra capacidade de destravar uma solução subótima nem permite concluir que uma política é superior. Mostra que o mecanismo de entrega do resumo, escolha externa, validação do identificador e execução funcionou. Para avaliar recuperação, será necessário reservar instâncias/checkpoints com margem de melhoria demonstrada, definindo esse critério antes da seleção das ações e mantendo também casos sem margem como controles.

## Tempos e limites de interpretação

Os 12,16 segundos da etapa externa medem o intervalo de parede entre emissão do pedido e gravação da decisão. Incluem comunicação com ferramentas e orquestração desta conversa; não são latência isolada do modelo. O tempo entre gravação e retomada do ramo e a reconstrução do modelo não entram nessa soma. Preparação da solução inicial e detecção são etapas comuns e estão registradas separadamente. Tempos internos de escolha das políticas programáticas já estão incluídos nos seus ramos.

O teto de otimização após a decisão foi igual, mas o tempo total não foi equalizado. Logo, esta tabela não sustenta comparação de eficiência sob orçamento global igual. Custo financeiro e tokens não foram medidos; ausência desses valores não significa custo zero. Nenhuma credencial foi configurada. O estado da instância, o checkpoint e os resultados são reproduzíveis a partir dos arquivos; a decisão via conversa não constitui uma API autônoma nem um snapshot reproduzível do modelo.

## Artefatos

`instancia.json`, `inicial_rf.json`, `checkpoint.json`, `pedido.json`, `protocolo.json`, `decisao.json`, um arquivo por ramo, `referencia_direta_posterior.json` e `resumo.csv`. A geração e retomada estão implementadas em `../../src/conversation_pilot.py`. Na pasta de heurísticas: `python3 src/conversation_pilot.py preparar nova_pasta`; após uma decisão externa registrada com `action_id` e `recorded_unix`, `python3 src/conversation_pilot.py executar nova_pasta`. Não sobrescreve arquivos. A escolha externa deve ser efetivamente realizada e seu horário registrado, sem simular uma chamada de LLM.
