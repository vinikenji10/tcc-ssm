# Custo computacional (E010): registros de execução

Gerado em 2026-11-29T06:31:13.449342-03:00. Cenário: E005.

## Leitura do pré-registro

H2 mede o custo pelo **tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, redes na GPU e tradicionais na CPU**. Esta é a leitura "relógio". Como os tradicionais rodam em vários processos ao mesmo tempo e as redes em até 3 treinos ao mesmo tempo, o relógio não é igual ao tempo somado das tarefas; as duas leituras são relatadas, e só a do relógio é a do pré-registro. Este arquivo não decide H2: falta o RMSE do teste.

## Tradicionais (CPU)

Execução inteira: relógio 69,53 s (69,5 s), 3 processos x 2 threads de BLAS, 32 tarefas, tempo somado das famílias 3,1 min.

| Família | Candidatos | Tarefas | Relógio da família | Tempo somado das tarefas | Maior tarefa |
|---|---:|---:|---:|---:|---:|
| ARX | 70 | 7 | 2,61 s | 1,92 s | 476,04 ms |
| NARX completo (melhor) | 42 | 21 | 63,84 s | 2,5 min | 51,69 s |
| FROLS | 72 | 3 | 42,73 s | 30,00 s | 12,48 s |
| NARX-SE | 2 | 1 | 598,68 ms | 598,68 ms | 598,68 ms |

O relógio da família vai do primeiro início ao último fim das suas tarefas; as famílias dividem os mesmos processos e se sobrepõem no tempo, então esses relógios não se somam (melhor tradicional: narx_completo).

## Redes (GPU)

| Rede | Treinos (etapa 1 + 2) | Relógio completo | Relógio até a etapa 1 (estim.) | Relógio até a etapa 2 (estim.) | Tempo somado dos treinos | Treinos ao mesmo tempo | Dispositivo |
|---|---:|---:|---:|---:|---:|---:|---|
| Mamba-3 | 15 (12 + 3) | 3,15 h | 2,89 h | 3,15 h | 8,96 h | 3 | cuda (NVIDIA GeForce RTX 4060) |
| GRU | 15 (12 + 3) | 31,4 min | 22,3 min | 31,4 min | 1,53 h | 3 | cuda (NVIDIA GeForce RTX 4060) |

O tempo somado é a soma dos `segundos_total` de todos os treinos; com treinos simultâneos na mesma GPU, cada um conta o seu tempo de parede, e a soma passa do tempo de GPU exclusivo. O relógio por etapa é estimado pelos carimbos `concluido_em` (só com uma invocação).

## Razões Mamba-3 / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 163,0 (sim) | 162,9 (sim) | 149,8 (sim) |
| ARX | 4.348,4 (sim) | 4.345,5 (sim) | 3.995,6 (sim) |
| NARX completo (melhor) | 177,6 (sim) | 177,5 (sim) | 163,2 (sim) |
| FROLS | 265,3 (sim) | 265,2 (sim) | 243,8 (sim) |
| NARX-SE | 18.935,8 (sim) | 18.923,0 (sim) | 17.399,3 (sim) |

## Razões Mamba-3 / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 174,4 (sim) | 174,4 (sim) | 163,4 (sim) |
| ARX | 16.832,1 (sim) | 16.832,1 (sim) | 15.765,0 (sim) |
| NARX completo (melhor) | 211,6 (sim) | 211,6 (sim) | 198,2 (sim) |
| FROLS | 1.074,9 (sim) | 1.074,9 (sim) | 1.006,7 (sim) |
| NARX-SE | 53.853,5 (sim) | 53.853,5 (sim) | 50.439,2 (sim) |

## Razões GRU / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 27,1 (não) | 27,1 (não) | 19,3 (não) |
| ARX | 722,3 (sim) | 721,8 (sim) | 514,2 (sim) |
| NARX completo (melhor) | 29,5 (não) | 29,5 (não) | 21,0 (não) |
| FROLS | 44,1 (não) | 44,0 (não) | 31,4 (não) |
| NARX-SE | 3.145,4 (sim) | 3.143,3 (sim) | 2.239,3 (sim) |

## Razões GRU / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 29,9 (não) | 29,9 (não) | 21,2 (não) |
| ARX | 2.883,1 (sim) | 2.883,1 (sim) | 2.042,7 (sim) |
| NARX completo (melhor) | 36,3 (não) | 36,3 (não) | 25,7 (não) |
| FROLS | 184,1 (sim) | 184,1 (sim) | 130,4 (sim) |
| NARX-SE | 9.224,3 (sim) | 9.224,3 (sim) | 6.535,5 (sim) |

## Parte do custo de H2 (Mamba-3, relógio do procedimento completo)

- contra todas as famílias tradicionais: razão 163,0; atinge 100.
- contra a família do melhor tradicional: razão 177,6; atinge 100.

Parte do custo de H2. H2 também exige o RMSE do teste (rede − tradicional acima de zero), que este script não lê.

## Origem dos campos

- Tradicionais, relógio da execução: execucao.json: total_relogio_s (do início ao fim da execução, todas as famílias, com carga dos dados, grade, borda e validação).
- Tradicionais, relógio da família: selecao-validacao.json: familias.<f>.tempo.segundos_relogio_do_primeiro_inicio_ao_ultimo_fim.
- Tradicionais, tempo somado: selecao-validacao.json: familias.<f>.tempo.segundos_somados.
- Mamba-3, relogio_s: execucao.json: soma de invocacoes[].segundos (relógio de cada invocação do executor, da leitura dos dados à gravação da seleção, sem pausas entre invocações).
- Mamba-3, relogio_primeiro_inicio_ao_ultimo_fim_s: execucao.json: de (invocacoes[0].inicio_fim - segundos) até o maior invocacoes[].inicio_fim.
- Mamba-3, somado_s: execucao.json: segundos_gpu_somados (soma de segundos_total de todos os treinos; com treinos simultâneos, cada um em tempo de parede).
- Mamba-3, etapa_1.somado_s: selecao-validacao.json: soma de candidatos[].sementes[].segundos_total.
- Mamba-3, etapa_2.somado_s: selecao-validacao.json: soma de etapa_2[].sementes[].segundos_total.
- Mamba-3, relogio_estimado_s: do início da invocação (inicio_fim - segundos) até o maior concluido_em de treinos/<config>/semente<k>/treino.json do conjunto de treinos da etapa; estimativa, só com uma invocação.
- GRU, relogio_s: execucao.json: soma de invocacoes[].segundos (relógio de cada invocação do executor, da leitura dos dados à gravação da seleção, sem pausas entre invocações).
- GRU, relogio_primeiro_inicio_ao_ultimo_fim_s: execucao.json: de (invocacoes[0].inicio_fim - segundos) até o maior invocacoes[].inicio_fim.
- GRU, somado_s: execucao.json: segundos_gpu_somados (soma de segundos_total de todos os treinos; com treinos simultâneos, cada um em tempo de parede).
- GRU, etapa_1.somado_s: selecao-validacao.json: soma de candidatos[].sementes[].segundos_total.
- GRU, etapa_2.somado_s: selecao-validacao.json: soma de etapa_2[].sementes[].segundos_total.
- GRU, relogio_estimado_s: do início da invocação (inicio_fim - segundos) até o maior concluido_em de treinos/<config>/semente<k>/treino.json do conjunto de treinos da etapa; estimativa, só com uma invocação.
