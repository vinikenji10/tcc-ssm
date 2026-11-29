# Custo computacional (E010): registros de execução

Gerado em 2026-11-29T13:28:11.139351-03:00. Cenário: E008a.

## Leitura do pré-registro

H2 mede o custo pelo **tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, redes na GPU e tradicionais na CPU**. Esta é a leitura "relógio". Como os tradicionais rodam em vários processos ao mesmo tempo e as redes em até 3 treinos ao mesmo tempo, o relógio não é igual ao tempo somado das tarefas; as duas leituras são relatadas, e só a do relógio é a do pré-registro. Este arquivo não decide H2: falta o RMSE do teste.

## Tradicionais (CPU)

Execução inteira: relógio 67,44 s (67,4 s), 3 processos x 2 threads de BLAS, 37 tarefas, tempo somado das famílias 3,0 min.

| Família | Candidatos | Tarefas | Relógio da família | Tempo somado das tarefas | Maior tarefa |
|---|---:|---:|---:|---:|---:|
| ARX | 98 | 12 | 3,63 s | 3,27 s | 728,86 ms |
| NARX completo | 42 | 21 | 62,47 s | 2,3 min | 49,96 s |
| FROLS | 90 | 3 | 42,30 s | 37,27 s | 15,95 s |
| NARX-SE (melhor) | 2 | 1 | 1,18 s | 1,18 s | 1,18 s |

O relógio da família vai do primeiro início ao último fim das suas tarefas; as famílias dividem os mesmos processos e se sobrepõem no tempo, então esses relógios não se somam (melhor tradicional: narx_se).

## Redes (GPU)

| Rede | Treinos (etapa 1 + 2) | Relógio completo | Relógio até a etapa 1 (estim.) | Relógio até a etapa 2 (estim.) | Tempo somado dos treinos | Treinos ao mesmo tempo | Dispositivo |
|---|---:|---:|---:|---:|---:|---:|---|
| Mamba-3 | 15 (12 + 3) | 3,07 h | 2,66 h | 3,07 h | 8,44 h | 3 | cuda (NVIDIA GeForce RTX 4060) |
| GRU | 15 (12 + 3) | 24,6 min | 22,9 min | 24,6 min | 1,19 h | 3 | cuda (NVIDIA GeForce RTX 4060) |

O tempo somado é a soma dos `segundos_total` de todos os treinos; com treinos simultâneos na mesma GPU, cada um conta o seu tempo de parede, e a soma passa do tempo de GPU exclusivo. O relógio por etapa é estimado pelos carimbos `concluido_em` (só com uma invocação).

## Razões Mamba-3 / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 163,9 (sim) | 163,8 (sim) | 142,1 (sim) |
| ARX | 3.043,2 (sim) | 3.041,2 (sim) | 2.639,3 (sim) |
| NARX completo | 176,9 (sim) | 176,8 (sim) | 153,4 (sim) |
| FROLS | 261,3 (sim) | 261,1 (sim) | 226,6 (sim) |
| NARX-SE (melhor) | 9.331,9 (sim) | 9.325,6 (sim) | 8.093,3 (sim) |

## Razões Mamba-3 / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 168,7 (sim) | 168,7 (sim) | 152,7 (sim) |
| ARX | 9.282,9 (sim) | 9.282,9 (sim) | 8.398,9 (sim) |
| NARX completo | 219,6 (sim) | 219,6 (sim) | 198,7 (sim) |
| FROLS | 815,4 (sim) | 815,4 (sim) | 737,7 (sim) |
| NARX-SE (melhor) | 25.664,0 (sim) | 25.664,0 (sim) | 23.220,2 (sim) |

## Razões GRU / tradicional: relógio (leitura do pré-registro)

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 21,9 (não) | 21,9 (não) | 20,3 (não) |
| ARX | 406,5 (sim) | 406,2 (sim) | 377,6 (sim) |
| NARX completo | 23,6 (não) | 23,6 (não) | 21,9 (não) |
| FROLS | 34,9 (não) | 34,9 (não) | 32,4 (não) |
| NARX-SE (melhor) | 1.246,5 (sim) | 1.245,6 (sim) | 1.157,9 (sim) |

## Razões GRU / tradicional: tempo somado

Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.

| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |
|---|---:|---:|---:|
| Todas as famílias tradicionais | 23,8 (não) | 23,8 (não) | 22,2 (não) |
| ARX | 1.311,8 (sim) | 1.311,8 (sim) | 1.223,4 (sim) |
| NARX completo | 31,0 (não) | 31,0 (não) | 28,9 (não) |
| FROLS | 115,2 (sim) | 115,2 (sim) | 107,5 (sim) |
| NARX-SE (melhor) | 3.626,6 (sim) | 3.626,6 (sim) | 3.382,2 (sim) |

## Parte do custo de H2 (Mamba-3, relógio do procedimento completo)

- contra todas as famílias tradicionais: razão 163,9; atinge 100.
- contra a família do melhor tradicional: razão 9.331,9; atinge 100.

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
