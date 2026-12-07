---
title: "Apresentação — orientação de heurísticas por LLMs"
description: "Pré-projeto em 17 slides: orientação por LLM, exemplos de RF/FO e avaliação da recuperação sob tempo total equivalente."
publishedAt: "2026-12-02"
tags: ["pré-projeto", "presentation", "otimização-combinatória", "LLM"]
draft: false
revisions:
  - date: "2026-12-07"
    description: "Versão interativa em Reveal.js com tabelas de RF/FO e fluxograma navegável; PDF preservado para comparação."
  - date: "2026-12-02"
    description: "Publicação da apresentação revisada do pré-projeto."
type: "presentation"
status: "completed"
dueAt: "2026-12-09T23:59:00-03:00"
courseWeek: 13
featured: true
aiUsage: "IA auxiliou na organização, redação, adaptação da figura de Amaral e diagramação em LaTeX e adaptação interativa em Reveal.js. O autor revisou o conteúdo, as referências e as decisões da proposta."
artifact: "/documents/works/apresentacao-pre-projeto.pdf"
sourcePdf: "apresentacao.pdf"
---

## Slides do pré-projeto

[Abrir a versão interativa em Reveal.js](../../slides/pre-projeto/) · [Abrir o PDF para comparação](../../documents/works/apresentacao-pre-projeto.pdf)

As duas versões mantêm o conteúdo e a sequência de 17 slides, com nove minutos de fala planejada e um minuto de margem para uma exposição de até dez minutos.

Quando vale consultar uma LLM para orientar uma heurística? A apresentação investiga essa questão no dimensionamento de lotes e na distribuição de cartões, com Relax-and-Fix na construção da solução inicial e Fix-and-Optimize no refinamento.

Na versão interativa, avance pelos dias na tabela de Relax-and-Fix, mova o bloco liberado em Fix-and-Optimize e percorra as etapas do fluxograma. O quadro das quatro condições convencionais abre um painel de explicação. As interações são didáticas: não executam um solver nem consultam uma LLM. O roteiro de fala está nas notas do apresentador.

## Da literatura ao experimento

A apresentação começa pelos usos e resultados de LLMs na orientação de heurísticas. Depois, uma adaptação da figura de Amaral e tabelas de um exemplo simplificado explicam o problema, RF e FO. O recorte proposto avalia o efeito da seleção por LLM e da inclusão do histórico sobre a recuperação de estagnação, considerando qualidade e custos.

A avaliação compara controladores convencionais e uma LLM com e sem histórico, partindo do mesmo checkpoint, com catálogo comum às intervenções e orçamento total de recuperação equivalente. A hipótese e o fluxograma distinguem a avaliação planejada dos resultados já obtidos; os pilotos não demonstram vantagem da LLM.

## Plano de pesquisa

O estudo de três meses integra uma agenda mais ampla de doutorado. Seus resultados orientarão os próximos estudos e a atualização dos modelos e métodos, mantendo fixa a configuração de cada campanha experimental.

O material está concluído para apresentação; isso não significa que a defesa já ocorreu. A data de 9 de dezembro corresponde ao fim da janela regular das bancas informada pela disciplina, não a um agendamento individual confirmado.

Consulte também a [apresentação do Survey](../apresentacao-survey-review/), que contextualiza os usos de LLMs em otimização combinatória.
