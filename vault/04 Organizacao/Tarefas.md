---
tipo: tarefas
status: atualizado
atualizado: 2026-11-28
tags: [tcc, grupo, tarefas]
---

# Tarefas

## A3 (entrega em 07/12, apresentação em 08/12), situação em 28/11

Responsável de todas: **a combinar**. As tarefas marcadas "assistente" já têm trabalho em andamento com apoio do assistente; o grupo ainda deve revisar o resultado. Ordem aproximada no tempo. Veja [[Cronograma]] e [[Estado atual]].

### Execução dos ensaios

- [ ] **Decidir a Emenda 3** (rodar ou não o E008a/E008b no domingo): decisão de Vinicius. Opções em [[Decisoes e propostas]]. Se aprovada, precisa estar em commit antes de gerar qualquer dado do E008.
- [ ] Acompanhar a fila da GPU (`resultados/fila-a3-v2/estado.jsonl`) e os tradicionais na CPU; conferir cada `execucao.json`. Assistente, com conferência do grupo.
- [ ] Congelar as seleções de [[E005 - Duffing v2]], [[E006 - Duffing com ruido v2]] e [[E007 - Silverbox]] e fazer o commit (portão G4), **antes** de qualquer leitura do teste.
- [ ] Ler o teste final, uma vez por cenário (portão G5). Nenhum agente de desenvolvimento lê `teste-final/`.
- [ ] Medir o custo ([[E010 - Custo computacional]]) com a máquina livre. Assistente (script em preparo).
- [ ] Encerrar os experimentos no fim de domingo 29/11, salvo emenda aprovada.
- [ ] Autorizar (ou não) o `push` do commit `fbc1d9a` e do ramo `a3-ensaios`. Só Vinicius.

### Revisão

- [ ] **Revisar o código e os ensaios da A3:** `protocolo_v2.py`, `tradicionais_v2.py`, `treino_neural_v2.py`, `dados_silverbox.py`, `congelar_selecao_v2.py`, `avaliar_teste_final.py`. As pendências de revisão do E001 ao E004 continuam abertas (abaixo).
- [ ] Revisão independente do código de leitura do teste final: em andamento com apoio do assistente; o grupo lê o parecer.
- [ ] Ler o pré-registro e as Emendas 1 e 2 (`planejamento/pre-registro-a3.md`). Só Vinicius os aprovou; os outros integrantes e o orientador ainda não os viram. Dizer se o orientador precisa vê-los.
- [ ] Revisar [[E011 - Kernels oficiais]] e decidir se a frase sugerida entra no relatório.

### Relatório e apresentação

- [ ] Redigir o relatório 3: rascunho do método em andamento (`relatorio-3/`, sem números), com apoio do assistente; resultados só depois do G5.
- [ ] Figuras e tabelas por script, só recarregando resultados gravados. Assistente.
- [ ] **Revisão do relatório em 04/12:** versão completa para o grupo e o orientador (do plano; não combinado). Correções em 05 e 06/12.
- [ ] Conferir cada número do texto contra os arquivos de `resultados/` (revisor independente).
- [ ] Validar a redação final da tese, a declaração de uso de assistente de IA e as referências efetivamente consultadas (citar só o que o grupo consultou).
- [ ] Revisar o roteiro [[Apresentacao A3]], dividir a fala e **ensaiar sem o assistente**, com cronômetro e perguntas.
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

- [ ] Fixar as grades de todas as famílias antes de rodar (atrasos até 16, grau até 4), sem conhecimento da planta. Feito no pré-registro de 21/11 (`planejamento/pre-registro-a3.md`).
- [ ] Estimar o estado inicial de ARX/NARX com a mesma janela de 256 medições. Código pronto (variante `janela`); ensaios em execução.
- [ ] NARX por erro de simulação e com seleção de termos (FROLS); GRU como referência neural. Código pronto; ensaios em execução.
- [ ] Treino mais longo da rede e perda de vários passos. Código pronto; ensaios em execução.
- [ ] Conjunto de teste novo, reservado; intervalos por bootstrap. Dados gerados em 28/11; teste não lido.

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

