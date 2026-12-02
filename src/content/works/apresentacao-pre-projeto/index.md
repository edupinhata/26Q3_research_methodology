---
title: "Apresentação — orientação de heurísticas por LLMs"
description: "Pré-projeto em dez slides: recuperação de Fix-and-Optimize, contribuição do histórico e avaliação sob tempo total equivalente."
publishedAt: "2026-12-02"
tags: ["pré-projeto", "presentation", "otimização-combinatória", "LLM"]
draft: false
revisions:
  - date: "2026-12-02"
    description: "Publicação da apresentação revisada do pré-projeto."
type: "presentation"
status: "completed"
dueAt: "2026-12-09T23:59:00-03:00"
courseWeek: 13
featured: true
aiUsage: "IA auxiliou na organização, redação, adaptação da figura de Amaral e diagramação em LaTeX. O autor revisou o conteúdo, as referências e as decisões da proposta."
artifact: "/documents/works/apresentacao-pre-projeto.pdf"
sourcePdf: "apresentacao.pdf"
---

## Slides do pré-projeto

[Abrir a apresentação em PDF](../../documents/works/apresentacao-pre-projeto.pdf) · 10 slides, com roteiro previsto para dez minutos.

Quando vale consultar uma LLM para orientar uma heurística? A apresentação investiga essa questão no dimensionamento de lotes e na distribuição de cartões, com Relax-and-Fix na construção da solução inicial e Fix-and-Optimize no refinamento.

## Da literatura ao experimento

Os slides conectam o problema, ilustrado por uma adaptação da figura de Amaral, aos trabalhos sobre orientação da busca por LLMs. O recorte proposto é avaliar se acrescentar o histórico ao estado da busca melhora a escolha de uma ação de recuperação o suficiente para compensar o tempo da consulta.

A avaliação compara controladores convencionais e uma LLM com e sem histórico, partindo do mesmo checkpoint, com catálogo comum às intervenções e orçamento total de recuperação equivalente. Os pilotos são apresentados como preparação do experimento, sem demonstração de vantagem da LLM.

## Plano de pesquisa

O estudo de três meses integra uma agenda mais ampla de doutorado. Seus resultados orientarão os próximos estudos e a atualização dos modelos e métodos, mantendo fixa a configuração de cada campanha experimental.

O material está concluído para apresentação; isso não significa que a defesa já ocorreu. A data de 9 de dezembro corresponde ao fim da janela regular das bancas informada pela disciplina, não a um agendamento individual confirmado.

Consulte também a [apresentação do Survey](../apresentacao-survey-review/), que contextualiza os usos de LLMs em otimização combinatória.
