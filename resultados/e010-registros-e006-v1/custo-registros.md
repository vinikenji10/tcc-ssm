# Custo computacional (E010): registros de execução

Gerado em 2026-11-29T06:31:13.941183-03:00. Cenário: E006.

## Leitura do pré-registro

H2 mede o custo pelo **tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, redes na GPU e tradicionais na CPU**. Esta é a leitura "relógio". Como os tradicionais rodam em vários processos ao mesmo tempo e as redes em até 3 treinos ao mesmo tempo, o relógio não é igual ao tempo somado das tarefas; as duas leituras são relatadas, e só a do relógio é a do pré-registro. Este arquivo não decide H2: falta o RMSE do teste.

## Tradicionais (CPU)

Execução inteira: relógio 75,31 s (75,3 s), 3 processos x 2 threads de BLAS, 37 tarefas, tempo somado das famílias 3,4 min.

| Família | Candidatos | Tarefas | Relógio da família | Tempo somado das tarefas | Maior tarefa |
|---|---:|---:|---:|---:|---:|
| ARX | 98 | 12 | 3,54 s | 3,24 s | 755,73 ms |
| NARX completo | 42 | 21 | 70,71 s | 2,7 min | 59,97 s |
| FROLS | 90 | 3 | 50,45 s | 39,84 s | 16,86 s |
| NARX-SE (melhor) | 2 | 1 | 1,17 s | 1,17 s | 1,17 s |

O relógio da família vai do primeiro início ao último fim das suas tarefas; as famílias dividem os mesmos processos e se sobrepõem no tempo, então esses relógios não se somam (melhor tradicional: narx_se).

## Redes (GPU)

| Rede | Treinos (etapa 1 + 2) | Relógio completo | Relógio até a etapa 1 (estim.) | Relógio até a etapa 2 (estim.) | Tempo somado dos treinos | Treinos ao mesmo tempo | Dispositivo |
|---|---:|---:|---:|---:|---:|---:|---|
| Mamba-3 | 15 (12 + 3) | 3,16 h | 2,65 h | 3,16 h | 8,94 h | 3 | cuda (NVIDIA GeForce RTX 4060) |
| GRU | 15 (12 + 3) | 21,0 min | 19,6 min | 21,0 min | 1,02 h | 3 | cuda (NVIDIA GeForce RTX 4060) |

O tempo somado é a soma dos `segundos_total` de todos os treinos; com treinos simultâneos na mesma GPU, cada um conta o seu tempo de parede, e a soma passa do tempo de GPU exclusivo. O relógio por etapa é estimado pelos carimbos `concluido_em` (só com uma invocação).

## Razões Mamba-3 / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 151,0 (sim) | 150,9 (sim) | 126,8 (sim) |
| ARX | 3.210,5 (sim) | 3.208,2 (sim) | 2.696,5 (sim) |
| NARX completo | 160,8 (sim) | 160,7 (sim) | 135,1 (sim) |
| FROLS | 225,4 (sim) | 225,2 (sim) | 189,3 (sim) |
| NARX-SE (melhor) | 9.704,4 (sim) | 9.697,4 (sim) | 8.150,6 (sim) |

## Razões Mamba-3 / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 158,1 (sim) | 158,1 (sim) | 137,5 (sim) |
| ARX | 9.921,3 (sim) | 9.921,3 (sim) | 8.631,1 (sim) |
| NARX completo | 202,0 (sim) | 202,0 (sim) | 175,8 (sim) |
| FROLS | 807,5 (sim) | 807,5 (sim) | 702,5 (sim) |
| NARX-SE (melhor) | 27.455,3 (sim) | 27.455,3 (sim) | 23.884,9 (sim) |

## Razões GRU / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 16,8 (não) | 16,7 (não) | 15,6 (não) |
| ARX | 356,4 (sim) | 356,1 (sim) | 332,3 (sim) |
| NARX completo | 17,9 (não) | 17,8 (não) | 16,6 (não) |
| FROLS | 25,0 (não) | 25,0 (não) | 23,3 (não) |
| NARX-SE (melhor) | 1.077,4 (sim) | 1.076,4 (sim) | 1.004,4 (sim) |

## Razões GRU / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 18,0 (não) | 18,0 (não) | 16,9 (não) |
| ARX | 1.127,5 (sim) | 1.127,5 (sim) | 1.063,6 (sim) |
| NARX completo | 23,0 (não) | 23,0 (não) | 21,7 (não) |
| FROLS | 91,8 (não) | 91,8 (não) | 86,6 (não) |
| NARX-SE (melhor) | 3.120,2 (sim) | 3.120,2 (sim) | 2.943,3 (sim) |

## Parte do custo de H2 (Mamba-3, relógio do procedimento completo)

- contra todas as famílias tradicionais: razão 151,0; atinge 100.
- contra a família do melhor tradicional: razão 9.704,4; atinge 100.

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
