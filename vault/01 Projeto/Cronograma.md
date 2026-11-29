---
tipo: planejamento
status: proposto
atualizado: 2026-11-29
tags: [tcc, cronograma]
---

# Cronograma

## Prazos da disciplina

| Avaliação | Relatório | Apresentação |
|---|---|---|
| A1 | 14/09/2026 até 20h | 15/09, remota, 10 min + 5 min de perguntas |
| A2 | **26/10/2026 até 20h** | **27/10**, remota, a partir das 8h, 10 min + 5 min de perguntas |
| A3 | **07/12 até 20h**, inferido dos mesmos procedimentos; confirmar no Moodle | **08/12**, presencial, a partir das 9h, 15 min + 5 min de perguntas |

Fonte: orientações da disciplina fornecidas na conversa. Consultar o Moodle para o link, horário individual e alterações oficiais. A entrega deve ser feita no Moodle e encaminhada ao orientador. Após cada apresentação, solicitar ao orientador o envio da nota à banca.

A média é $(A_1+A_2+2A_3)/4$. Cada avaliação combina a nota da banca e a do orientador.

## Plano até A2

> [!info] Revisão em 17/10
> O grupo não avançou desde A1 além da base de 12/10. O cronograma dia a dia até 27/10 foi revisto em `planejamento/revisao-plano-2026-10-17.md`, na raiz do repositório. A tabela abaixo é a versão de 12/10.

| Data | Entrega pretendida | Situação em 12/10 |
|---|---|---|
| 11–13/10 | Recorte, protocolo e responsabilidades | Plano elaborado; discussão do grupo/orientador pendente |
| Até 14/10 | Ambiente Mamba-3 validado | Máquinas identificadas; execução pendente |
| 14–16/10 | Dados, ARX e primeiros gráficos | Base antecipada e executada em 12/10 |
| 17–20/10 | Treinamento da rede pequena | Pendente |
| 21–22/10 | Avaliação no teste e tabela final da fase | Pendente para a rede |
| 23–24/10 | Relatório e roteiro de 10 minutos | Estruturas disponíveis; redação final pendente |
| 25/10 | Revisão do grupo e retorno do orientador | Pendente |
| 26/10 | Entrega até 20h | Pendente |
| 27/10 | Apresentação e registro do feedback | Pendente |

Se a rede não produzir previsões até 20/10, fechar a fase com o que foi efetivamente realizado e um diagnóstico do bloqueio. Não ampliar o experimento nessa semana.

## Novembro e dezembro (versão de 12/10 e 26/10, superada)

> [!info] Revisão em 26/10 (superada em 21/11 pelo plano da A3, abaixo)
> Com a nova tese, o cronograma de novembro está no relatório 2, seção 5: referências tradicionais mais fortes (NARX por erro de simulação, FROLS, NARMAX), não linearidade não polinomial, varredura de ruído e de dados, benchmark Silverbox e custo computacional. A tabela abaixo é a versão de 12/10.

| Período | Resultado a perseguir |
|---|---|
| 28/10–08/11 | Incorporar feedback; consolidar execução; completar Mamba-2 se viável |
| 09–15/11 | Estudar uma extensão de robustez ou não linearidade |
| 16–22/11 | Implementar MPC de referência e avaliar integração da rede |
| 23–29/11 | Comparar controle e custo total; encerrar novos experimentos |
| 30/11–06/12 | Relatório final, revisão e ensaios |

Veja [[Tarefas]], [[Relatorio 2]] e [[Apresentacao 2]].


## Calendário da A3 (plano de 21/11/2026) e situação em 29/11

Fonte: `planejamento/plano-a3-2026-11-21.md`, seção 6, e `planejamento/pre-registro-a3.md`, seção 11 e Emenda 3. O plano é **proposta preparada com apoio do assistente**; Vinicius aprovou o arranjo e o pré-registro em 21/11 e a Emenda 3 em 29/11, mas nada foi combinado com o grupo nem com o orientador. A coluna da direita é a situação **observada** em sábado 28/11/2026, no fim da tarde, atualizada em domingo 29/11, à noite, depois da leitura do teste final.

> [!warning] Atraso de uma semana
> Entre 21/11 e 28/11 nada rodou: o código da Onda 2 e a Emenda 2 estavam prontos, mas sem commit, e a fila da GPU só começou às 18h11 de 28/11. Os ensaios previstos para 23 a 27/11 não foram feitos nessas datas.

| Dia (plano) | Trabalho | Portão | Situação (28/11; atualizada em 29/11) |
|---|---|---|---|
| Sáb 21/11 | Ondas 0 e 1: ambiente e protocolo v2 com pré-registro | G0; G1 depende de aprovação | **Feito em 21/11.** G0 passou; pré-registro aprovado por Vinicius e em commit (`7370a66`). Emenda 1 no mesmo dia (`17b585d`). Também saiu o E011, que o plano previa para 28 e 29/11 |
| Dom 22/11 | Onda 2: modelos (tradicionais, redes, Silverbox, planta nova) | G2 | **Código pronto em 21/11** (adiantado). **G2 só conferido e commitado em 28/11** (162 testes OK; commit `fbc1d9a`, sem push): uma semana depois do previsto |
| Seg 23 e ter 24/11 | Onda 3: E005 e E006 | G3 | **Não feito nas datas.** Dados gerados em 28/11 às 18h10; fila iniciada às 18h11. Treinos concluídos e seleções congeladas em 29/11 (E006 às 22h16 de 28/11, E005 às 01h56). Atraso de cinco dias |
| Qua 25/11 | **Ponto de corte 1** | - | **Venceu** sem os blocos 1 a 4 fechados: pela letra, E009 cortado (o E011 já estava concluído). **Corte do E009 mantido pela Emenda 3** (29/11) |
| Qua 25 a sex 27/11 | Onda 4: Silverbox, saturação e atrito, varreduras | G4 | Silverbox: seleção congelada às 06h29 de 29/11. E008: dados às 09h54 de 29/11; seleções do E008a às 13h26 e do E008b às 16h49. **G4 em commit às 16h50 de 29/11** (`4d8c7a7`). E009: cortado |
| Sex 27/11 | **Ponto de corte 2** | - | **Venceu** sem o Silverbox fechado: pela letra, E008 cortado. **Emenda 3 aprovada por Vinicius em 29/11, por volta das 9h50, na opção A** (commit `9c23ccf`): o corte do E008 não se aplica |
| Sáb 28 e dom 29/11 | Onda 5: teste final, custo, kernels. **Encerrar experimentos no fim de domingo** | G5 | **Feito em 29/11.** Fila v3 vazia às 16h49, todas as tarefas com código 0, antes de 23h59. **Teste final lido uma vez por cenário, das 16h51 às 17h02** (fila v4); G5 em commit às 17h07 (`82aab45`, `8dc35bd`), sem push. H1 e H2 sustentadas; **H3 não sustentada** (veja [[Resultados e vereditos]]). Custo do E010 em todos os cenários. E011 concluído |
| Seg 30/11 a qui 03/12 | Redação e figuras | - | **Seg 30/11:** o prazo das leituras ficou livre (leituras feitas em 29/11). Figuras e tabelas geradas por script (`relatorio-3/figuras/`, `relatorio-3/tabelas/`); resultados do relatório 3 em redação, com apoio do assistente. Compilar no Overleaf (não há LaTeX no PC) |
| Sex 04/12 | Versão completa para o grupo e o orientador | - | A fazer |
| Sáb 05 e dom 06/12 | Revisão, correções e ensaio | G6 (humano) | A fazer |
| Seg 07/12 | Entrega até 20h, no Moodle e ao orientador | - | **Confirmar no Moodle** (data inferida) |
| Ter 08/12 | Apresentação presencial, 15 min + 5 min | - | **Confirmar no Moodle**. Roteiro-rascunho em [[Apresentacao A3]], a refazer com os vereditos |

Com a Emenda 3 aprovada (29/11, opção A), as leituras do teste final ficaram para depois do congelamento do E008 em commit (item 5; veja [[Decisoes e propostas]]). Foram feitas no próprio domingo 29/11, e a segunda 30/11 ficou para a redação.

Veja [[Estado atual]] e [[Tarefas]].
