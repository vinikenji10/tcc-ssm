---
tipo: indice
status: atualizado
atualizado: 2026-11-29
tags: [tcc, inicio]
---

# TCC — comece aqui

Investigamos modelos de espaço de estados estruturados para **identificar sistemas dinâmicos a partir de dados** e, depois, avaliar seu uso em controle preditivo.

> [!info] Estado atual (29/11/2026, noite)
> Estamos na reta final da A3 (entrega em 07/12 até 20h, apresentação em 08/12, **confirmar no Moodle**). Os treinos de todos os cenários terminaram em 29/11 (o último às 16h49) e **o teste final foi lido uma vez por cenário, das 16h51 às 17h02**, depois de todas as seleções em commit. Pelos critérios pré-registrados: **H1 sustentada, H2 sustentada, H3 não sustentada em nenhum cenário confirmatório: a hipótese principal é refutada.** O Mamba-3 perde para a GRU em todos os cenários e para o NARX-SE com ruído e no Silverbox. Tudo local, sem push. Veja [[Resultados e vereditos]], [[Estado atual]] e [[Cronograma]].
>
> Histórico até 26/10:
> Temos uma base experimental executada: sistema massa–mola–amortecedor, referências persistência e ARX, dados independentes e gráficos. Em 17/10, uma rede com Mamba-3 foi treinada e avaliada no mesmo protocolo ([[E002 - Mamba-3]]). Em 26/10, a tese passou a ser **identificação por SSMs comparada a métodos tradicionais** ([[Decisao 2026-10 - Tese identificacao vs tradicionais]]), e foram executados [[E003 - Duffing]] e [[E004 - Duffing com ruido]]. O MPC deixou de ser objetivo. Depois da revisão de 26/10, a vantagem da rede sobre o NARX com ruído ficou em aberto (artefato de grade).

## Rota de leitura para o grupo

1. [[Visao geral]] — qual é a pergunta do TCC e o recorte proposto.
2. [[Estado atual]] — o que existe e o que ainda falta.
3. [[Resultados e vereditos]] — o teste final da A3 e os vereditos de H1, H2 e H3.
4. [[E001 - Referencias lineares]] e [[E002 - Mamba-3]] — experimentos, resultados e interpretação.
5. [[Previsao e simulacao]] — a distinção que orienta nossa avaliação.
6. [[Tarefas]] e [[Cronograma]] — o próximo trabalho e os prazos.
7. [[E005 - Duffing v2]] a [[E011 - Kernels oficiais]] — os ensaios da A3, no protocolo v2, com o teste final lido em 29/11 (E009 cortado).
8. [[Apresentacao A3]] — rascunho do roteiro de 08/12.

## Navegação

| Projeto | Estudo | Experimentos | Grupo e entregas |
|---|---|---|---|
| [[Visao geral]] | [[Identificacao de sistemas]] | [[Protocolo comum]] | [[Como colaborar]] |
| [[Estado atual]] | [[SSMs e Mamba]] | [[E001 - Referencias lineares]] | [[Decisoes e propostas]] |
| [[Cronograma]] | [[Previsao e simulacao]] | [[E002 - Mamba-3]] | [[Diario]] |
| [[Resultados e vereditos]] |  | [[E003 - Duffing]] e [[E004 - Duffing com ruido]] |  |
|  |  | [[E005 - Duffing v2]] e [[E006 - Duffing com ruido v2]] |  |
|  |  | [[E007 - Silverbox]] e [[E008 - Saturacao e atrito]] |  |
|  |  | [[E009 - Varreduras]] e [[E010 - Custo computacional]] |  |
|  |  | [[E011 - Kernels oficiais]] |  |
|  | [[Leituras]] | [[Infraestrutura]] | [[Relatorio 2]], [[Apresentacao 2]] e [[Apresentacao A3]] |

## Resultados em uma figura

![[E002-simulacao-50-passos.png]]

A curva ARX coincide com a saída real nesta planta linear sem ruído, como esperado num cenário ideal de ordem adequada. As três redes Mamba-3 (uma por semente) acompanham a dinâmica e se afastam alguns centímetros perto do fim dos 50 passos. Em média, erram 1,2 cm nessas simulações; a persistência erra 68 cm.

## Como manter este vault útil

- Resultados medidos entram em uma nota de experimento, com configuração e arquivos de evidência.
- Escolhas ainda não discutidas aparecem como propostas; acordos do grupo e do orientador entram em [[Decisoes e propostas]].
- Cada nova execução recebe um identificador e uma pasta de resultados própria.
- Atualizem [[Estado atual]] e [[Tarefas]] quando uma entrega mudar de estágio.

Modelos de notas: [[Registro de experimento]], [[Reuniao]] e [[Decisao]].

