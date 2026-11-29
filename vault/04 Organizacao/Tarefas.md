---
tipo: tarefas
status: atualizado
atualizado: 2026-11-29
tags: [tcc, grupo, tarefas]
---

# Tarefas

## A3 (entrega em 07/12, apresentação em 08/12), situação em 29/11

Responsável de todas: **a combinar**. As tarefas marcadas "assistente" já têm trabalho em andamento com apoio do assistente; o grupo ainda deve revisar o resultado. Ordem aproximada no tempo. Veja [[Cronograma]] e [[Estado atual]].

### Execução dos ensaios

- [x] **Decidir a Emenda 3:** aprovada por Vinicius em 29/11, por volta das 9h50, na opção A; em commit (`9c23ccf`) antes de gerar qualquer dado do E008. Veja [[Decisoes e propostas]].
- [x] Fila v2 (E005, E006 e E007): concluída às 06h29 de 29/11, todas as tarefas com código 0.
- [x] Fila v3 do [[E008 - Saturacao e atrito]]: vazia às 16h49 de 29/11, todas as tarefas com código 0. O grupo ainda deve conferir os `execucao.json`.
- [x] Congelar as seleções de [[E005 - Duffing v2]], [[E006 - Duffing com ruido v2]] e [[E007 - Silverbox]] e fazer o commit (`0a5cde4`).
- [x] Commit das seleções do E008a (`6c2e4f0`) e do E008b (`4d8c7a7`, 16h50 de 29/11), fechando o portão G4 antes de qualquer leitura do teste.
- [x] Ler o teste final, uma vez por cenário (portão G5): feito em 29/11, das 16h51 às 17h02 (fila v4, código 0, "Leitura 1, nenhum uso anterior"); commits `82aab45` e `8dc35bd`. Vereditos em [[Resultados e vereditos]].
- [x] Custo ([[E010 - Custo computacional]]) do E005, do E006 e do E007: registros e medição dedicada feitos em 29/11 (commit `125f239`). No E005, razão de 163,0 pela definição da Emenda 3 (item 6). Registros do E008a e do E008b também feitos.
- [x] Juntar o custo ao RMSE do teste do E005 no veredito de H2: **H2 sustentada**.
- [x] Encerrar os treinos às 23h59 de domingo 29/11 (Emenda 3, item 2): terminaram às 16h49; nenhum cenário saiu.
- [ ] Autorizar (ou não) o `push` do ramo `a3-ensaios`, com os commits locais (de `fbc1d9a` em diante; o mais recente é `8dc35bd`). Só Vinicius.

### Revisão

- [ ] **Revisar o código e os ensaios da A3:** `protocolo_v2.py`, `tradicionais_v2.py`, `treino_neural_v2.py`, `dados_silverbox.py`, `congelar_selecao_v2.py`, `avaliar_teste_final.py`. As pendências de revisão do E001 ao E004 continuam abertas (abaixo).
- [x] Revisão independente do código de leitura do teste final, com apoio do assistente: duas revisões em 28/11 (18h50 e 19h30), correções só no código de leitura e no congelamento, commits `997e23a` e `719a8ad`. Detalhes em `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.
- [ ] O grupo ler o parecer das duas revisões do código de leitura.
- [ ] Ler o pré-registro e as Emendas 1, 2 e 3 (`planejamento/pre-registro-a3.md`). Só Vinicius os aprovou; os outros integrantes e o orientador ainda não os viram. Dizer se o orientador precisa vê-los.
- [ ] Revisar [[E011 - Kernels oficiais]] e decidir se a frase sugerida entra no relatório.

### Relatório e apresentação

- [ ] Redigir o relatório 3: resultados em redação em `relatorio-3/relatorio-3.tex`, com apoio do assistente, a partir das leituras de 29/11. Depois, **revisar o relatório 3 com os resultados**, incluindo a refutação de H3 sem suavizar.
- [x] Figuras e tabelas por script, só recarregando resultados gravados (`relatorio-3/figuras/`, `relatorio-3/tabelas/`). Assistente.
- [ ] Compilar o relatório no Overleaf (não há LaTeX instalado no PC).
- [ ] **Revisão do relatório em 04/12:** versão completa para o grupo e o orientador (do plano; não combinado). Correções em 05 e 06/12.
- [ ] Conferir cada número do texto contra os arquivos de `resultados/` (revisor independente).
- [ ] Validar a redação final da tese, a declaração de uso de assistente de IA e as referências efetivamente consultadas (citar só o que o grupo consultou).
- [ ] Revisar o roteiro [[Apresentacao A3]] com os vereditos, dividir a fala e **ensaiar sem o assistente**, com cronômetro e perguntas.
- [ ] Entregar até **20h de 07/12**, no Moodle e ao orientador.

### Só o grupo pode fazer (plano, seção 8)

- [ ] **Confirmar no Moodle** a data e o horário de 07/12 e de 08/12 (hoje inferidos), o horário individual e o local da apresentação.
- [ ] Registrar o retorno de 27/10 (banca e orientador), se houve, com [[Reuniao]]. O vault não tem esse registro.
- [ ] Aprovar o que exige aprovação humana: o G1 já foi aprovado por Vinicius; o G6 é a revisão do grupo e do orientador.
- [ ] Depois da apresentação: registrar o retorno da banca e pedir ao orientador o envio da nota.

## Concluído nesta base

- [x] Analisar o relatório anterior e elaborar o plano para A2.
- [x] Implementar a planta linear, dados independentes, persistência e ARX.
- [x] Executar o primeiro experimento e as oito verificações.
- [x] Guardar resultados, figuras e configuração.
- [x] Criar o vault de acompanhamento do grupo.

## Próxima prioridade

Cronograma e divisão revistos em 17/10: `planejamento/revisao-plano-2026-10-17.md`, na raiz do repositório.

- [ ] Grupo revisar [[E001 - Referencias lineares]] e compreender o protocolo.
- [ ] Discutir o recorte com o orientador.
- [ ] Confirmar sistema operacional e acesso ao PC.
- [x] Validar passagem direta e gradientes do Mamba-3 na implementação escolhida (17/10, PyTorch no Mac).
- [x] Treinar a rede Mamba-3 nos dados do E001 e avaliar nas mesmas origens (17/10, `resultados/mamba3-v1`).
- [ ] Grupo revisar [[E002 - Mamba-3]]: código, protocolo e interpretação.
- [x] Discutir o recorte com o orientador: nova tese em [[Decisao 2026-10 - Tese identificacao vs tradicionais]].
- [x] Executar [[E003 - Duffing]] e [[E004 - Duffing com ruido]] (26/10).
- [x] Redigir o [[Relatorio 2]] em LaTeX (`relatorio-2/`), 26/10.
- [ ] Grupo revisar o relatório 2, a redação da tese e a declaração de uso de assistente de IA; enviar até 20h de 26/10.
- [ ] Ensaiar a [[Apresentacao 2]] (27/10).
- [ ] Grupo revisar E003, E004, `experimento_duffing.py` e `diagnostico_e004.py`.
- [ ] Confirmar se as referências de Ljung e Billings ficam no relatório: citar só o que o grupo consultou.

## Próximos ensaios (cronograma do relatório 2) — superado em 21/11/2026 pelo plano da A3

- [x] Fixar as grades de todas as famílias antes de rodar (atrasos até 16, grau até 4), sem conhecimento da planta. Feito no pré-registro de 21/11 (`planejamento/pre-registro-a3.md`).
- [x] Estimar o estado inicial de ARX/NARX com a mesma janela de 256 medições. Variante `janela` rodada no E005, no E006 e no E007; foi a escolhida do NARX-SE no E006.
- [x] NARX por erro de simulação e com seleção de termos (FROLS); GRU como referência neural. Rodados no E005, no E006, no E007 e no E008 (seleções congeladas em 29/11).
- [x] Treino mais longo da rede e perda de vários passos. Rodados no E005, no E006, no E007 e no E008.
- [x] Conjunto de teste novo, reservado; intervalos por bootstrap. Teste lido uma vez por cenário em 29/11 (16h51 a 17h02), depois do G4.

## Frentes propostas, responsáveis a combinar

| Frente | Entrega | Responsável |
|---|---|---|
| Dados e referência | Entender simulador, revisar dados e ARX | A definir pelo grupo |
| Modelo neural | Ambiente, implementação, treinamento e diagnóstico | A definir pelo grupo |
| Avaliação e relatório | Métricas, figuras, integração da redação e apresentação | A definir pelo grupo |

Todos devem entender o alinhamento temporal e a diferença entre previsão e simulação. A divisão proposta não atribui responsabilidades aos integrantes sem acordo.

## Extensões depois do principal

- [ ] Comparação com Mamba-2.
- [ ] Uma rodada de ruído ou não linearidade.
- [ ] Estudo de custo computacional sob regime validado.
- [ ] Integração com MPC de referência em novembro, se viável.

Atualizar [[Estado atual]] e [[Diario]] quando uma tarefa mudar de estágio.

