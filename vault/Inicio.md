---
tipo: indice
status: atualizado
atualizado: 2026-11-29
tags: [tcc, inicio]
---

# TCC — comece aqui

Investigamos modelos de espaço de estados estruturados para **identificar sistemas dinâmicos a partir de dados** e, depois, avaliar seu uso em controle preditivo.

> [!info] Estado atual (29/11/2026, por volta das 10h)
> Estamos na reta final da A3 (entrega em 07/12, apresentação em 08/12, **confirmar no Moodle**). O pré-registro dos novos ensaios foi aprovado por Vinicius em 21/11. Os treinos do E005, do E006 e do E007 terminaram na madrugada de 29/11, com as seleções congeladas. Em 29/11, por volta das 9h50, Vinicius aprovou a **Emenda 3** (opção A): o [[E008 - Saturacao e atrito]] está rodando na fila da GPU desde 09h54 e o [[E009 - Varreduras]] continua cortado. **Só há números de validação; nenhum teste final foi lido.** A leitura de cada cenário vem depois do congelamento do E008 em commit, até segunda 30/11. Veja [[Estado atual]], [[Cronograma]] e [[Decisoes e propostas]].
>
> Histórico até 26/10:
> Temos uma base experimental executada: sistema massa–mola–amortecedor, referências persistência e ARX, dados independentes e gráficos. Em 17/10, uma rede com Mamba-3 foi treinada e avaliada no mesmo protocolo ([[E002 - Mamba-3]]). Em 26/10, a tese passou a ser **identificação por SSMs comparada a métodos tradicionais** ([[Decisao 2026-10 - Tese identificacao vs tradicionais]]), e foram executados [[E003 - Duffing]] e [[E004 - Duffing com ruido]]. O MPC deixou de ser objetivo. Depois da revisão de 26/10, a vantagem da rede sobre o NARX com ruído ficou em aberto (artefato de grade).

## Rota de leitura para o grupo

1. [[Visao geral]] — qual é a pergunta do TCC e o recorte proposto.
2. [[Estado atual]] — o que existe e o que ainda falta.
3. [[E001 - Referencias lineares]] e [[E002 - Mamba-3]] — experimentos, resultados e interpretação.
4. [[Previsao e simulacao]] — a distinção que orienta nossa avaliação.
5. [[Tarefas]] e [[Cronograma]] — o próximo trabalho e os prazos.
6. [[E005 - Duffing v2]] a [[E011 - Kernels oficiais]] — os ensaios da A3, no protocolo v2 (ainda sem resultados, exceto o E011).
7. [[Apresentacao A3]] — rascunho do roteiro de 08/12.

## Navegação

| Projeto | Estudo | Experimentos | Grupo e entregas |
|---|---|---|---|
| [[Visao geral]] | [[Identificacao de sistemas]] | [[Protocolo comum]] | [[Como colaborar]] |
| [[Estado atual]] | [[SSMs e Mamba]] | [[E001 - Referencias lineares]] | [[Decisoes e propostas]] |
| [[Cronograma]] | [[Previsao e simulacao]] | [[E002 - Mamba-3]] | [[Diario]] |
|  |  | [[E003 - Duffing]] e [[E004 - Duffing com ruido]] |  |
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

