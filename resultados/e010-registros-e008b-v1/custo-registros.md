# Custo computacional (E010): registros de execução

Gerado em 2026-11-29T16:50:45.388125-03:00. Cenário: E008b.

## Leitura do pré-registro

H2 mede o custo pelo **tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, redes na GPU e tradicionais na CPU**. Esta é a leitura "relógio". Como os tradicionais rodam em vários processos ao mesmo tempo e as redes em até 3 treinos ao mesmo tempo, o relógio não é igual ao tempo somado das tarefas; as duas leituras são relatadas, e só a do relógio é a do pré-registro. Este arquivo não decide H2: falta o RMSE do teste.

## Tradicionais (CPU)

Execução inteira: relógio 113,66 s (113,7 s), 3 processos x 2 threads de BLAS, 30 tarefas, tempo somado das famílias 4,4 min.

| Família | Candidatos | Tarefas | Relógio da família | Tempo somado das tarefas | Maior tarefa |
|---|---:|---:|---:|---:|---:|
| ARX | 50 | 5 | 1,03 s | 1,14 s | 320,11 ms |
| NARX completo | 42 | 21 | 81,01 s | 3,2 min | 62,90 s |
| FROLS | 90 | 3 | 56,79 s | 40,93 s | 17,01 s |
| NARX-SE (melhor) | 2 | 1 | 30,44 s | 30,44 s | 30,44 s |

O relógio da família vai do primeiro início ao último fim das suas tarefas; as famílias dividem os mesmos processos e se sobrepõem no tempo, então esses relógios não se somam (melhor tradicional: narx_se).

## Redes (GPU)

| Rede | Treinos (etapa 1 + 2) | Relógio completo | Relógio até a etapa 1 (estim.) | Relógio até a etapa 2 (estim.) | Tempo somado dos treinos | Treinos ao mesmo tempo | Dispositivo |
|---|---:|---:|---:|---:|---:|---:|---|
| Mamba-3 | 15 (12 + 3) | 2,89 h | 2,45 h | 2,89 h | 8,18 h | 3 | cuda (NVIDIA GeForce RTX 4060) |
| GRU | 15 (12 + 3) | 29,9 min | 20,9 min | 29,8 min | 1,47 h | 3 | cuda (NVIDIA GeForce RTX 4060) |

O tempo somado é a soma dos `segundos_total` de todos os treinos; com treinos simultâneos na mesma GPU, cada um conta o seu tempo de parede, e a soma passa do tempo de GPU exclusivo. O relógio por etapa é estimado pelos carimbos `concluido_em` (só com uma invocação).

## Razões Mamba-3 / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 91,5 (não) | 91,4 (não) | 77,6 (não) |
| ARX | 10.055,2 (sim) | 10.048,4 (sim) | 8.531,1 (sim) |
| NARX completo | 128,3 (sim) | 128,2 (sim) | 108,9 (sim) |
| FROLS | 183,0 (sim) | 182,9 (sim) | 155,3 (sim) |
| NARX-SE (melhor) | 341,5 (sim) | 341,2 (sim) | 289,7 (sim) |

## Razões Mamba-3 / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 112,4 (sim) | 112,4 (sim) | 99,3 (não) |
| ARX | 25.853,7 (sim) | 25.853,7 (sim) | 22.833,2 (sim) |
| NARX completo | 155,4 (sim) | 155,4 (sim) | 137,3 (sim) |
| FROLS | 719,6 (sim) | 719,6 (sim) | 635,5 (sim) |
| NARX-SE (melhor) | 967,6 (sim) | 967,6 (sim) | 854,5 (sim) |

## Razões GRU / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 15,8 (não) | 15,8 (não) | 11,0 (não) |
| ARX | 1.733,3 (sim) | 1.732,1 (sim) | 1.211,1 (sim) |
| NARX completo | 22,1 (não) | 22,1 (não) | 15,5 (não) |
| FROLS | 31,6 (não) | 31,5 (não) | 22,0 (não) |
| NARX-SE (melhor) | 58,9 (não) | 58,8 (não) | 41,1 (não) |

## Razões GRU / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 20,1 (não) | 20,1 (não) | 14,0 (não) |
| ARX | 4.630,8 (sim) | 4.630,8 (sim) | 3.223,0 (sim) |
| NARX completo | 27,8 (não) | 27,8 (não) | 19,4 (não) |
| FROLS | 128,9 (sim) | 128,9 (sim) | 89,7 (não) |
| NARX-SE (melhor) | 173,3 (sim) | 173,3 (sim) | 120,6 (sim) |

## Parte do custo de H2 (Mamba-3, relógio do procedimento completo)

- contra todas as famílias tradicionais: razão 91,5; não atinge 100.
- contra a família do melhor tradicional: razão 341,5; atinge 100.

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
