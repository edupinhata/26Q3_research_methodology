# Primeiro experimento com instâncias maiores — 26/11/2026

> Atualização documental — 26/11/2026. Esta página registra a campanha inicial de escala. Experimentos posteriores de estagnação e seleção pela conversa estão consolidados no relatório geral; não mudam os resultados históricos abaixo. [Relatório consolidado](../../../reports/relatorio-experimentos.md).

Quatro instâncias sintéticas, sementes 42 e 43 em duas dimensões: 4 gráficas, 6 cartões/6 regiões ou 8 cartões/8 regiões, 3 operadores, 3 serviços e 10 dias. Atraso máximo de 2 dias. Demais parâmetros do gerador original preservados. Não foi feita seleção de instâncias por viabilidade ou facilidade.

## Protocolo

Execuções sequenciais no mesmo ambiente. RF com blocos de 3 períodos, até 10 s no total (2,5 s por partição); FO com blocos de 5, até 10 s. Resolução direta com até 20 s. Mesmo teto nominal total, não necessariamente mesmo tempo efetivamente consumido. Tolerância relativa de 0,001. Construção do modelo medida separadamente; os tempos observados podem ultrapassar os limites nominais do solver por sobrecarga e processamento de saída. Não são testes estatísticos, nem reprodução do estudo de Amaral.

## Resultado da primeira rodada

| Cartões/regiões | Semente | Variáveis | RF | FO | Resolução direta |
|---|---|---:|---|---|---|
| 6/6 | 42 | 21.969 | Sem solução inteira no primeiro bloco | Não executado | Viável, ótimo dentro da tolerância |
| 6/6 | 43 | 24.408 | Sem solução inteira no primeiro bloco | Não executado | Viável, ótimo dentro da tolerância |
| 8/8 | 42 | 39.006 | Sem solução inteira no primeiro bloco | Não executado | Tempo esgotado sem solução viável |
| 8/8 | 43 | 39.642 | Sem solução inteira no primeiro bloco | Não executado | Tempo esgotado sem solução viável |

Falha por tempo **não demonstra inviabilidade**. Aqui RF manteve variáveis de quantidade inteiras e relaxou apenas binárias futuras, conforme a variante documentada no README da implementação. A dificuldade do primeiro subproblema precisa ser considerada ao alocar tempo. Sem solução inicial, FO não pode começar; não há substituição silenciosa por uma solução do solver direto.

Os valores financeiros, limites e tempos estão em `resumo.json`; cada arquivo `_resultado.json` inclui registros dos subproblemas e a solução quando encontrada. Valores monetários são função objetivo de maximização, não custos a minimizar.

## Rodada diagnóstica adicional

`calibracao_seed42_30_30_60.json` repete apenas o caso 6/6, semente 42, com RF até 30 s, FO até 30 s e direto até 60 s. Serve para avaliar sensibilidade ao orçamento; não deve ser misturado com a primeira rodada como se os orçamentos fossem iguais.

## Reproduzir

Na pasta `heuristics`:

```sh
python3 src/larger_instances_experiment.py --gerador ../instance-generator --saida nova_rodada
python3 src/solve.py results/large/g4_m6_c6_o3_t10_r2_seed42.json --saida nova_calibracao.json --tempo-rf 30 --tempo-fo 30 --tempo-direto 60 --bloco-rf 3 --bloco-fo 5
```

Tempos e resultados sob limite podem variar por carga da máquina e versões. Os arquivos de saída existentes não são sobrescritos.

Uma segunda calibração, `calibracao_seed42_bloco5_60_30.json`, usa o mesmo caso com blocos RF de 5 períodos, até 60 s para RF e 30 s para FO. É diagnóstico conjunto de partição e orçamento, sem comparador direto de 90 s; não permite atribuir a diferença isoladamente a um dos dois fatores.

### Resultado das calibrações

Com RF 30 s/blocos de 3, a primeira partição foi resolvida, mas a segunda terminou sem solução inteira. Com RF 60 s/blocos de 5, obteve-se uma solução validada com objetivo 687923.7728, em 10.300 s. FO elevou o objetivo para 687941.0000, em 18.471 s, também validado. Isso demonstra funcionamento nesta escala e sensibilidade à configuração; não superioridade frente ao solver direto, que já encontrou 687941,8312 com orçamento menor na primeira rodada.
