# Custo computacional (E010): registros de execução

Gerado em 2026-11-29T06:31:14.421665-03:00. Cenário: E007.

## Leitura do pré-registro

H2 mede o custo pelo **tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, redes na GPU e tradicionais na CPU**. Esta é a leitura "relógio". Como os tradicionais rodam em vários processos ao mesmo tempo e as redes em até 3 treinos ao mesmo tempo, o relógio não é igual ao tempo somado das tarefas; as duas leituras são relatadas, e só a do relógio é a do pré-registro. Este arquivo não decide H2: falta o RMSE do teste.

## Tradicionais (CPU)

Execução inteira: relógio 44,07 s (44,1 s), 3 processos x 2 threads de BLAS, 35 tarefas, tempo somado das famílias 109,62 s.

| Família | Candidatos | Tarefas | Relógio da família | Tempo somado das tarefas | Maior tarefa |
|---|---:|---:|---:|---:|---:|
| ARX | 70 | 10 | 3,06 s | 1,83 s | 282,12 ms |
| NARX completo | 42 | 21 | 39,57 s | 69,42 s | 17,10 s |
| FROLS | 90 | 3 | 32,86 s | 36,07 s | 14,95 s |
| NARX-SE (melhor) | 2 | 1 | 2,29 s | 2,29 s | 2,29 s |

O relógio da família vai do primeiro início ao último fim das suas tarefas; as famílias dividem os mesmos processos e se sobrepõem no tempo, então esses relógios não se somam (melhor tradicional: narx_se).

## Redes (GPU)

| Rede | Treinos (etapa 1 + 2) | Relógio completo | Relógio até a etapa 1 (estim.) | Relógio até a etapa 2 (estim.) | Tempo somado dos treinos | Treinos ao mesmo tempo | Dispositivo |
|---|---:|---:|---:|---:|---:|---:|---|
| Mamba-3 | 15 (12 + 3) | 4,12 h | 2,96 h | 4,12 h | 12,22 h | 3 | cuda (NVIDIA GeForce RTX 4060) |
| GRU | 15 (12 + 3) | 25,9 min | 24,0 min | 25,9 min | 1,27 h | 3 | cuda (NVIDIA GeForce RTX 4060) |

O tempo somado é a soma dos `segundos_total` de todos os treinos; com treinos simultâneos na mesma GPU, cada um conta o seu tempo de parede, e a soma passa do tempo de GPU exclusivo. O relógio por etapa é estimado pelos carimbos `concluido_em` (só com uma invocação).

## Razões Mamba-3 / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 336,6 (sim) | 336,5 (sim) | 241,6 (sim) |
| ARX | 4.841,9 (sim) | 4.839,8 (sim) | 3.475,5 (sim) |
| NARX completo | 375,0 (sim) | 374,8 (sim) | 269,1 (sim) |
| FROLS | 451,5 (sim) | 451,3 (sim) | 324,1 (sim) |
| NARX-SE (melhor) | 6.480,3 (sim) | 6.477,5 (sim) | 4.651,5 (sim) |

## Razões Mamba-3 / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 401,3 (sim) | 401,3 (sim) | 287,2 (sim) |
| ARX | 24.016,1 (sim) | 24.016,1 (sim) | 17.186,1 (sim) |
| NARX completo | 633,6 (sim) | 633,6 (sim) | 453,4 (sim) |
| FROLS | 1.219,4 (sim) | 1.219,4 (sim) | 872,6 (sim) |
| NARX-SE (melhor) | 19.212,6 (sim) | 19.212,6 (sim) | 13.748,7 (sim) |

## Razões GRU / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 35,3 (não) | 35,3 (não) | 32,7 (não) |
| ARX | 508,0 (sim) | 507,7 (sim) | 470,5 (sim) |
| NARX completo | 39,3 (não) | 39,3 (não) | 36,4 (não) |
| FROLS | 47,4 (não) | 47,3 (não) | 43,9 (não) |
| NARX-SE (melhor) | 679,9 (sim) | 679,4 (sim) | 629,7 (sim) |

## Razões GRU / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 41,6 (não) | 41,6 (não) | 38,8 (não) |
| ARX | 2.489,5 (sim) | 2.489,5 (sim) | 2.323,4 (sim) |
| NARX completo | 65,7 (não) | 65,7 (não) | 61,3 (não) |
| FROLS | 126,4 (sim) | 126,4 (sim) | 118,0 (sim) |
| NARX-SE (melhor) | 1.991,5 (sim) | 1.991,5 (sim) | 1.858,7 (sim) |

## Parte do custo de H2 (Mamba-3, relógio do procedimento completo)

- contra todas as famílias tradicionais: razão 336,6; atinge 100.
- contra a família do melhor tradicional: razão 6.480,3; atinge 100.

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
