---
tipo: diario
status: atualizado
atualizado: 2026-11-29
tags: [tcc, acompanhamento]
---

# Diário do projeto

## 14/09/2026 — relatório anterior

Entregue o relatório 1 com pesquisa introdutória de S4, Mamba, HiPPO e complexidade. O documento não registrava implementações ou experimentos. Fonte: [[Relatorio 1.pdf]].

## 11/10/2026 — plano para a segunda avaliação

Elaborado o plano de identificação e previsão com massa–mola–amortecedor, ARX e proposta de Mamba-3. Detectada a necessidade de antecipar as primeiras previsões para a entrega de 26/10. Veja [[Cronograma]].

## 12/10/2026 — primeira execução local

Implementados simulador, geração dos dados, persistência, ARX e avaliação. Oito verificações passaram. Executado [[E001 - Referencias lineares]], com ARX de ordem 2 escolhido pela validação. O código e os registros foram preparados com apoio do assistente; o grupo ainda deve revisar seu funcionamento e interpretação.

## 12/10/2026 — infraestrutura identificada e documentação compartilhada

Confirmado localmente o MacBook Air M5 com 16 GB. Informado pelo usuário o PC com RTX 4060 de 8 GB, Ryzen 5 7600X e 32 GB DDR5. O modelo neural ainda não foi executado em nenhuma das máquinas. Criado o vault para acompanhamento do grupo.

## 17/10/2026 - revisão do plano para A2

Constatado que o grupo não avançou desde A1, além da base de 12/10, ainda não revisada. Revistos o cronograma até 27/10, a divisão em três frentes e o caminho do Mamba-3: referência em PyTorch dos autores no Mac, com verificação na RTX 4060 se houver tempo. O HuggingFace não é necessário para o experimento. Veja `planejamento/revisao-plano-2026-10-17.md`.

## 17/10/2026 - bloco Mamba-3 em PyTorch

Montado o bloco Mamba-3 SISO em PyTorch puro a partir das funções de referência dos autores, com apoio do assistente. Verificados na CPU e na GPU do Mac: formatos dos parâmetros iguais aos do módulo oficial, gradientes finitos, causalidade e equivalência entre recorrência e sequência, em nível de precisão de float32. O grupo ainda deve revisar o código. Veja [[E002 - Mamba-3]].

## 17/10/2026 - primeira execução do E002

Treinada a rede com um bloco Mamba-3 nos dados do E001, com apoio do assistente. Três taxas de aprendizado × três sementes, escolha pela simulação de 50 passos na validação, teste nas mesmas 545 origens do ARX. Resultado em 50 passos: (1,16 ± 0,10) × 10⁻² m, contra 0,684 m da persistência e 1,1 × 10⁻¹³ m do ARX. Veja [[E002 - Mamba-3]].

## 26/10/2026 - nova tese, E003 e E004

O grupo conversou com o orientador e reorientou o TCC: identificação por SSMs comparada a métodos tradicionais, sem o MPC como objetivo. Veja [[Decisao 2026-10 - Tese identificacao vs tradicionais]]. Para isso, foram executados com apoio do assistente:

- [[E003 - Duffing]]: mola cúbica, sem ruído. ARX 8,9 cm, NARX polinomial 5,5 × 10⁻⁹ m, Mamba-3 (1,53 ± 0,61) cm em 50 passos.
- [[E004 - Duffing com ruido]]: ruído de 2 cm. ARX 10,2 cm, NARX 14,5 cm, Mamba-3 (1,54 ± 0,28) cm, medidos contra a posição sem ruído.

O NARX foi ajustado da forma mais simples, sem as correções tradicionais para ruído. Relatório 2 redigido em LaTeX (`relatorio-2/`).

## 26/10/2026 - revisão do relatório 2

Revisão metodológica, feita pelo assistente e por um revisor independente. Não foram encontrados bugs nem vazamento de dados, mas sim erros de interpretação, todos corrigidos no relatório e nas notas:
- A vantagem da rede no E004 era artefato da grade do NARX: com 10 atrasos, o NARX chega a 1,9 cm. O diagnóstico está em `resultados/diagnostico-e004-v1/`.
- O NARX não "contém" o Duffing; ele o aproxima com quatro atrasos.
- Comparações entre plantas passaram a usar NRMSE.
- A tese ganhou limiares, a exigência de uma GRU como referência e grades definidas antes de ver os dados. H3 está em aberto.
- O título passou a ser "Identificação de Sistemas Dinâmicos com Modelos de Espaço de Estados Estruturados (SSMs): comparação com métodos tradicionais de identificação".

Para próximas entradas, registrar data, o que mudou, resultado verificável e próximo passo. Conversas com orientador devem ter uma nota própria baseada em [[Reuniao]].


## 21/11/2026 - plano da A3 e Ondas 0, 1 e 2

Com apoio do assistente. Fontes: `planejamento/plano-a3-2026-11-21.md`, os registros `planejamento/registro-*-2026-11-21.md` e o histórico do Git (ramo `a3-ensaios`). O repositório não tinha commits desde 26/10; o plano foi escrito para comprimir três semanas de atraso em nove dias de experimentos. Vinicius aprovou o arranjo paralelo (várias sessões do assistente, arquivos disjuntos). Nada foi combinado com o grupo nem com o orientador.

**Observado:**
- **Onda 0 (ambiente, portão G0):** `.venv` no Windows com Python 3.13 e PyTorch 2.14.1+cu132; testes passam; o E001 reproduz dentro da precisão numérica (não bit a bit); a rede treina em CUDA com erro de validação na faixa do E002. Ressalvas registradas: rodar com `PYTHONUTF8=1`, hashes com CRLF, `check_against_reference` falha no PC. Registro: `planejamento/registro-ambiente-pc-2026-11-21.md`. Commit `4c2c88c`.
- **E011 (kernels oficiais):** comparação concluída em cerca de 30 min no WSL2, com diferença de 0,19 % a 0,38 % na saída. Veja [[E011 - Kernels oficiais]].
- **Onda 1 (protocolo v2 e pré-registro, portão G1):** `protocolo_v2.py` e `avaliar_teste_final.py` com 26 testes; pré-registro com cenários, sementes, grades, critérios e a regra de uso único do teste. **Vinicius aprovou o pré-registro com as cinco recomendações** (commit `7370a66`). Levantamento do Silverbox (só leitura). Veja [[Decisoes e propostas]].
- **Emenda 1** (antes de qualquer dado de cenário; commit `17b585d`): conferência do carregador do Silverbox sem ler números de teste, dados do Silverbox fora do Git, ruído por cenário do E008. Acompanham a planta com saturação e atrito, a excitação por multisseno, 16 testes e as configurações do E008 e do E009.
- **Onda 2 (modelos):** tradicionais fortes (ARX, NARX completo, FROLS, NARX por erro de simulação, estado inicial `medido` ou `janela`), GRU e Mamba-3 no mesmo laço de treino, carregador e cenário do Silverbox (download autorizado por Vinicius; índices oficiais conferem), congelamento da seleção e leitura do teste final. Medidas de tempo em dados temporários, semente 4242, fora do pré-registro. Revisão independente do código: sem vazamento de dados nem desalinhamento temporal; os achados de conformidade foram corrigidos.
- **Emenda 2** (escrita depois das medidas de tempo, antes de qualquer dado de cenário simulado): orçamento dos tradicionais e das redes, teto de tempo por treino de 90 e 120 min, segmentação e camada A do Silverbox, regras do NARX por erro de simulação e conformidade do código.
- **Fim do dia:** o código da Onda 2 e a Emenda 2 ficaram prontos, **mas sem commit**.

**Ficou para depois:** os ensaios. Pelo plano, o G2 era em 22/11 e os ensaios de 23/11 em diante.

## 28/11/2026 - portão G2, dados dos cenários e início da fila

Com apoio do assistente. Desde 21/11 nada tinha rodado: a semana de 23 a 27/11 passou sem execução e os dois pontos de corte do pré-registro (25/11 e 27/11) venceram.

**Observado:**
- **18h:** suíte completa com 162 testes OK (1 pulado, o de treino longo). Ensaio curto de ponta a ponta pela linha de comando, em dados temporários com a semente 4242 (fora do pré-registro): OK.
- **18h10:** commit local `fbc1d9a` "Portão G2: modelos v2, Silverbox, congelamento e Emenda 2" (sem push). Logo depois, os dados do E005 e do E006 foram gerados **uma única vez**, em `resultados/e005-dados-v1` e `resultados/e006-dados-v1` (semente 20261121). Pelos horários dos arquivos, o commit (18h10m29s) veio antes dos dados (18h10m37s), de modo que a Emenda 2 já estava em commit. O cenário do E007 já estava montado em `dados-externos/silverbox/e007`, fora do Git.
- **18h11:** fila da GPU iniciada (`experimentos/fila_execucoes.py`, registros em `resultados/fila-a3-v1/`). Uma tarefa por vez, com até 3 treinos ao mesmo tempo: E006 GRU, E006 Mamba-3, E005 GRU, E005 Mamba-3, E007 GRU, E007 Mamba-3. Tradicionais na CPU ao mesmo tempo, para E006, E005 e E007.
- **18h11 a 18h45, falha na largada:** os 3 primeiros treinos da GRU do E006 caíram ao iniciar, porque o executor passou caminhos relativos aos processos de treino (`--saida` relativo). O executor ficou parado em vez de sair (defeito em `run_jobs`, registrado no roteiro e não corrigido, para não mudar código de modelo já registrado pelos treinos). Nenhum treino rodou. Às 18h45 a fila foi refeita como **v2**, com caminhos absolutos (`resultados/fila-a3-v2/`); a GRU do E006 passou a gravar em `resultados/e006-gru-v2`. A pasta `resultados/e006-gru-v1` fica como registro da largada falha. Atraso de cerca de 35 min.
- **18h50:** revisão independente do código que lê o teste final: a GRU seria lida em TF32 (a validação foi em FP32) e a divergência não valia infinito na camada A do Silverbox; mais três ajustes de procedimento. Corrigido só no código de leitura (`avaliar_teste_final.py`, `congelar_selecao_v2.py`), com testes; código de modelo intacto. Commit local `997e23a`. Detalhes em `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.
- **Estimativa (não é resultado):** cerca de 5 h por cenário, a partir das medidas da Emenda 2; fim do E007 por volta da manhã de domingo 29/11.
- **Regras de corte:** pela letra da seção 11, o [[E009 - Varreduras]] e o [[E008 - Saturacao e atrito]] estão cortados, e o experimento encerra no fim de domingo 29/11. O E011 já estava concluído. *(Em 29/11, a Emenda 3 retirou o corte do E008 e manteve o do E009.)*
- **Nenhum teste final foi lido.** Ele só é lido depois de todas as seleções congeladas e em commit (portão G4).
- **Em andamento, com apoio do assistente:** revisão independente do código de leitura do teste; rascunho do relatório 3 (`relatorio-3/`, só método, sem números); scripts de custo ([[E010 - Custo computacional]]) e de figuras; proposta de Emenda 3 (`planejamento/proposta-emenda-3-2026-11-28.md`); roteiro-rascunho da [[Apresentacao A3]].

**Decisão pendente de Vinicius:** escrever ou não a Emenda 3 para rodar o E008a e o E008b no domingo, quando a GPU ficar livre. Veja [[Decisoes e propostas]]. *(Decidida em 29/11, por volta das 9h50: opção A; veja o registro de 29/11 de manhã.)*

**Próximo passo:** acompanhar a fila, congelar as seleções e, só depois do commit, ler o teste uma vez por cenário. Notas dos ensaios: [[E005 - Duffing v2]], [[E006 - Duffing com ruido v2]], [[E007 - Silverbox]]. Estado: [[Estado atual]]; tarefas: [[Tarefas]].

## 29/11/2026 - fim dos treinos e seleções congeladas

Com apoio do assistente. A fila v2 rodou a noite inteira sem falha.

**Observado:**
- **22h16 de 28/11:** Mamba-3 do E006 concluído (3 h 10 min) e seleção do E006 congelada (`resultados/e006-selecao-v1.json`). Melhor tradicional: NARX-SE.
- **22h47:** GRU do E005 concluída (31 min).
- **01h56:** Mamba-3 do E005 concluído (3 h 09 min) e seleção do E005 congelada. Melhor tradicional: NARX completo, com nota de validação de 2,5 × 10⁻¹⁰ m, muito abaixo das redes (GRU 9,9 × 10⁻⁴ m, Mamba-3 1,7 × 10⁻² m). No Mamba-3, as sementes 3 a 5 foram bem piores que as duas primeiras.
- **02h22:** GRU do E007 concluída (26 min), com 3,61 × 10⁻⁴ V, perto do NARX-SE (3,10 × 10⁻⁴ V).
- **06h29:** Mamba-3 do E007 concluído (4 h 07 min), com 1,51 × 10⁻³ V, e seleção do E007 congelada. **Fila vazia.**
- **06h30:** commit local `0a5cde4` com as três seleções, as pastas das redes e os registros da fila (sem push). Custo registrado do E010 para os três cenários (`resultados/e010-registros-e00N-v1`): no E005, a razão de relógio Mamba-3/tradicional é de 163 contra a execução tradicional inteira e de 178 contra só o NARX completo. Medição dedicada do custo iniciada com a GPU livre.
- **Nenhum teste final foi lido.** Todos os números acima são de validação e não decidem as hipóteses.

**Decisão pendente de Vinicius:** a Emenda 3. Com a opção A, o E008a e o E008b ainda cabem no domingo (cerca de 4 h de GPU cada, pelos tempos desta noite; encerramento às 23h59), e a leitura dos testes fica para depois do congelamento do E008. Sem o E008, os testes do E005, do E006 e do E007 podem ser lidos já. Veja [[Decisoes e propostas]]. *(Decidida às 9h50: opção A; veja abaixo.)*

## 29/11/2026 (manhã) - Emenda 3 aprovada e início do E008

Com apoio do assistente.

**Observado:**
- **Por volta das 9h50:** Vinicius aprovou a Emenda 3 na **opção A**. O texto que vale está no fim de `planejamento/pre-registro-a3.md`, seção "Emenda 3 - 29/11/2026". Na aprovação, nenhum teste final tinha sido lido e nenhum dado do E008 ou do E009 existia.
- **09h54m08s:** commit local `9c23ccf` "Emenda 3: E008a e E008b rodam no domingo; custo do H2" (sem push).
- **09h54:** dados do E008a e do E008b gerados **uma única vez**, depois do commit da emenda (`resultados/e008a-dados-v1`, `resultados/e008b-dados-v1`).
- **09h54m52s:** fila v3 iniciada (`resultados/fila-a3-v3/fila.txt`, estado em `resultados/fila-a3-v3/estado.jsonl`). Ordem: tradicionais do E008a e do E008b (CPU); depois GRU, Mamba-3 e congelamento do E008a; depois o mesmo do E008b.
- **09h56:** tradicionais do E008a concluídos (68 s, código 0); os do E008b começaram em seguida.
- **Nenhum teste final foi lido.**

**O que a emenda muda:** o E008a e o E008b rodam no domingo, depois do E007; o encerramento dos treinos continua às 23h59 de domingo (o E008b sai antes do E008a se não couber); o E009 continua cortado; o Bonferroni continua sobre três cenários (98,33 %); as leituras do teste vão até segunda 30/11, depois de todas as seleções congeladas e em commit, inclusive as do E008; o custo do H2 é o relógio do Mamba-3 no E005 contra a execução tradicional inteira do E005, com razão ≥ 100; a análise de sensibilidade não roda. **Ressalva:** na aprovação, já se sabia que as duas leituras do custo do E005 davam 163,0 e 177,6. Veja [[Decisoes e propostas]].

**Estimativa (não é resultado):** pelos tempos da noite anterior na GPU (cerca de 3 h 30 min a 4 h para os cenários simulados, E005 e E006, e 4 h 30 min no Silverbox), a fila v3 do E008, que é simulado, termina entre 17h e 18h de domingo.

**Próximo passo:** acompanhar a fila v3; fazer o commit das seleções do E008 (portão G4); depois, a leitura única do teste de cada cenário (E005, E006, E007, E008a, E008b). Notas: [[E008 - Saturacao e atrito]], [[E009 - Varreduras]], [[Estado atual]], [[Tarefas]].

## 29/11/2026 (tarde) - seleção do E008a congelada

Com apoio do assistente. A fila v3 seguiu sem falha.

**Observado:**
- **09h57:** tradicionais do E008b concluídos (114 s, código 0). GRU do E008a iniciada.
- **10h22:** GRU do E008a concluída (25 min, 1.477 s, código 0). Escolhida `lr3e-3-one_step`, com nota de validação (média das 5 sementes) de 2,6343 × 10⁻² m; sementes de 2,6099 a 2,6511 × 10⁻² m. Mamba-3 do E008a iniciado.
- **13h26:** Mamba-3 do E008a concluído (3 h 04 min, 11.052 s, código 0). Escolhida `lr1e-3-one_step`, na ponta de baixo da grade de taxa (1e-3, 3e-3, 1e-2), com nota de 3,4432 × 10⁻² m (etapa 1, sementes 1 e 2: 3,3963 × 10⁻² m); sementes de 3,2354 a 3,6844 × 10⁻² m; a semente 3 foi até o máximo de épocas, as outras pararam pela validação.
- **13h26:** seleção do E008a congelada (`resultados/e008a-selecao-v1.json`, criada às 13h26m44s): melhor tradicional NARX-SE 25 termos (10,3), `medido`, com 4,3343 × 10⁻² m; FROLS 4,6452 × 10⁻²; ARX(32,24) 5,4852 × 10⁻²; NARX(12,12) grau 2 5,5510 × 10⁻²; persistência 0,499 m (relatada, não compete). H3 confirmatório, com 98,33 %; competidores do Mamba-3: o melhor tradicional e a GRU.
- **13h27:** commit local `6c2e4f0` "Seleção do E008a congelada; redes do E008a na validação" (sem push).
- **13h26:** GRU do E008b iniciada; depois vêm o Mamba-3 e o congelamento do E008b.
- Custo registrado do E010 no E008a (`resultados/e010-registros-e008a-v1`): tradicionais 67,44 s de relógio, GRU 24,6 min, Mamba-3 3,07 h; razão Mamba-3/tradicionais inteiros de 163,9. Só descritivo: o critério do H2 vale só no E005 (Emenda 3, item 6).
- **Nenhum teste final foi lido.**

**Leitura (validação):** no E008a, as duas redes ficam abaixo do melhor tradicional (GRU < Mamba-3 < NARX-SE), o que não aconteceu no E005, no E006 nem no E007. É número de validação: **não decide H3**, que só se lê no teste final.

**Estimativa (não é resultado):** com os tempos do E008a, o E008b termina perto das 17h a 18h; o limite é 23h59 de domingo (se não terminar, o E008b sai inteiro).

**Próximo passo:** acompanhar o E008b; commit da seleção do E008b (portão G4); depois, a leitura única do teste de cada cenário. Relatório 3 atualizado com a validação do E008a (sem commit). Notas: [[E008 - Saturacao e atrito]], [[Estado atual]].

## 29/11/2026 (noite) - teste final lido

Com apoio do assistente. Os vereditos saem dos critérios do pré-registro, sem mudança depois da leitura.

**Observado:**
- **13h56:** GRU do E008b concluída (29,9 min, código 0): `lr1e-2-multi_step` (taxa na borda), 1,178 × 10⁻² m na validação.
- **16h49:** Mamba-3 do E008b concluído (2 h 53 min, código 0): `lr3e-3-one_step`, 1,880 × 10⁻² m. Seleção do E008b congelada: melhor tradicional NARX-SE, 2,05 × 10⁻² m; H3 descritivo a 95 %. **Fila v3 vazia às 16h49**, todas as tarefas com código 0, antes do limite de 23h59.
- **16h50:** commit local `4d8c7a7`, portão G4 (todas as seleções em commit).
- **16h51 a 17h02:** fila v4 (`resultados/fila-a3-v4/`), uma leitura do teste por cenário, todas com código 0 e "Leitura 1, nenhum uso anterior".
- **17h07:** commit local `82aab45` (portão G5) e `8dc35bd` (registros de uso). **Sem push.**
- **H1 sustentada:** NRMSE médio do Mamba-3 de 6,12 % (E005), 4,14 % (E006), 5,49 % (E007) e 7,06 % (E008a), limiar 10 %, sem valor não finito. E008b com 10,49 %, só relatado. No E005, uma semente passou de 10 % (11,4 %); o critério é a média.
- **H2 sustentada (E005):** NARX completo 1,26 × 10⁻⁹ m contra Mamba-3 1,69 × 10⁻² m; diferença com intervalo de 95 % [8,3 × 10⁻³; 2,6 × 10⁻²] m; razão de custo de relógio 163 (critério ≥ 100).
- **H3 não sustentada em nenhum confirmatório (98,33 %):** no E006 e no E007, o Mamba-3 fica atrás do NARX-SE e da GRU; no E008a, à frente do NARX-SE (−9,86 × 10⁻³ m, [−1,23 × 10⁻²; −7,6 × 10⁻³]) e atrás da GRU (+8,94 × 10⁻³ m, [6,8 × 10⁻³; 1,11 × 10⁻²]). **A hipótese principal é refutada nos termos pré-registrados.**
- **Descritivo:** GRU à frente do Mamba-3 nos cinco cenários; GRU à frente do melhor tradicional no E008a e no E008b; NARX-SE à frente das redes no E006 e no E007. No teste, o NARX completo divergiu no E006; FROLS, NARX completo e NARX-SE divergiram no E008b. E007 camada A: NARX-SE o melhor nos três testes oficiais (0,337 / 0,640 / 0,375 mV); GRU 0,434 / 1,746 / 0,403; Mamba-3 2,976 / 6,920 / 3,450.
- Figuras e tabelas geradas por script em `relatorio-3/figuras/` e `relatorio-3/tabelas/`. Resultados do relatório 3 em redação, com apoio do assistente.

**Leitura:** o Mamba-3 identifica as plantas dentro do limiar de H1, mas não vence a GRU de porte parecido em nenhum cenário. A vitória sobre o NARX-SE no E008a, onde o polinômio não tem a estrutura certa, não basta para H3. Vale para esta configuração e este orçamento, não para SSMs em geral. Tabelas e limites em [[Resultados e vereditos]].

**Próximo passo:** revisar o relatório 3 com os resultados; compilar no Overleaf (não há LaTeX no PC); Vinicius autorizar ou não o push do ramo `a3-ensaios`; preparar a [[Apresentacao A3]] de 08/12; entrega final em 07/12 até 20h. Notas: [[Estado atual]], [[Tarefas]].
