# Registro das redes v2 (Mamba-3 e GRU) - 21/11/2026

**Natureza:** registro de implementação e de medida de tempo, feito com apoio do assistente, para a seção 6 do pré-registro (`planejamento/pre-registro-a3.md`). Nada foi commitado. Nenhum dado oficial de cenário foi gerado, e nenhuma semente de dados do pré-registro foi usada. Nada em `teste-final/` foi lido.

## O que existe

| Arquivo | Conteúdo |
|---|---|
| `experimentos/treino_neural_v2.py` | `GRURegressor` (seção 6.2), `free_run` (aquecimento + simulação livre, a mesma no treino, na validação e no teste), as duas perdas (`prepare_training_data`), `train_run` (laço de treino), `NetworkModel` (contrato v2), checkpoint e adaptador `treino_neural_v2:load_member` |
| `experimentos/experimento_neural_v2.py` | Executor de linha de comando: busca em duas etapas de sementes (seção 6.4) ou varredura (seção 7), um processo por treino, retomável |
| `experimentos/test_treino_neural_v2.py` | 22 testes (2 só com CUDA) |

`Mamba3Regressor` é importado de `experimento_mamba3.py` sem alteração. Nenhum arquivo do protocolo foi editado.

### Como chamar

```bash
PYTHONUTF8=1 .venv/Scripts/python.exe experimentos/experimento_neural_v2.py --dados <pasta do cenário> --familia mamba3 --saida resultados/<pasta nova>
#   --smoke                      duas épocas, avaliação a cada época (só testa o fluxo)
#   --retomar                    continua na mesma --saida; treinos com treino.json não rodam de novo
#   --varredura --taxa 0.003 --perda multi_step [--trajetorias-treino 5]    E009: sementes 1 a 3
#   --paralelo 3 --threads 2 --device cuda   (padrões)
```

Saídas em `--saida`:
- `plano.json`: o que define a execução. `--retomar` recusa se mudou algo: argumentos, hashes dos dados, hashes do código ou valores da seção 6.
- `treinos/<lr…-perda>/semente<k>/`: `modelo.pt` (melhor ponto de validação), `curvas.csv`, `log.txt` e `treino.json`. `treino.json` é gravado por último e marca o treino como concluído.
- `selecao-validacao.json`: os 6 candidatos com as sementes 1 e 2, as notas, os descartes e as tentativas da etapa 2. Traz também a escolha e `entrada_familia`, a entrada pronta para `freeze_selection` (adaptador, escolha, nota e 5 membros). A nota é recalculada pelo adaptador, a partir dos checkpoints, com `validation_score`, e conferida contra o valor gravado no treino. Nos smokes em CUDA e na CPU, a diferença foi 0,0.
- `execucao.json`: versões, GPU, opções de determinismo, hashes do código e dos dados, tempo de cada treino e invocações.

Para congelar a seleção do cenário, o orquestrador precisa de duas coisas:
- a entrada com os caminhos relativos à pasta da seleção: `experimento_neural_v2.family_entry(pasta_da_execucao, pasta_da_selecao)`;
- `freeze_selection(..., code_files=sorted(set(DEFAULT_CODE_FILES) | set(treino_neural_v2.NETWORK_CODE_FILES)))`. Os `DEFAULT_CODE_FILES` do protocolo não incluem o código das redes. `resolve_adapter` diz que o hash do módulo do adaptador deve estar na seleção.

O adaptador escolhe o dispositivo pela variável `TCC_DEVICE`; sem ela, usa `cuda` se houver.

## Verificações

- `PYTHONUTF8=1 .venv/Scripts/python.exe -m unittest discover -s experimentos -p "test_treino_neural_v2.py" -v`: 22 testes, OK (71 s; os 2 de CUDA rodaram).
- Suíte inteira (`-p "test_*.py"`): 89 testes, OK (125 s), às 15h; repetida às 16h20, com os testes novos das outras sessões: 126 testes, OK (140 s).
- `--smoke --device cuda` de ponta a ponta no conjunto de medida (abaixo): GRU em 41 s, Mamba-3 em 2 min 12 s. Em cada família, 15 treinos, escolha e entrada de família, com a nota recalculada igual à do treino.

O que os testes cobrem:
- A simulação do adaptador é igual bit a bit à de `experimento_mamba3.simulate` com 128 origens (mesmo formato de tensor). Com outro tamanho de lote, coincide até o arredondamento em float32.
- Saída em float64.
- Medições posteriores à origem trocadas por `NaN` não mudam a previsão, nas duas redes.
- A composição do lote (permutação e subconjuntos de 1, 3, 5 e 129 linhas) não muda nada, bit a bit, na CPU e em CUDA.
- Perda de vários passos: o gradiente com a realimentação difere do gradiente com a realimentação destacada e é finito, nas duas redes. Há 28 origens de treino por trajetória de 2.048 entradas (256, 320, …, 1.984), 560 com 20 trajetórias e 18 lotes. A perda é igual ao erro calculado pelo adaptador.
- Contagens: 34.949 (Mamba-3) e 35.087 (GRU) com `sum(p.numel())`, como no pré-registro; o estado da GRU fica em 106.
- Laço de treino:
  - a parada ocorre após 10 avaliações sem melhora;
  - as avaliações caem nas épocas 10, 20 e 30;
  - avaliações divergentes não dão ponto válido;
  - o teto de tempo funciona com um relógio falso;
  - a mesma semente dá o mesmo resultado, e uma semente diferente dá outro.
- Um checkpoint gravado e recarregado (direto ou por `build_members`) dá as mesmas previsões e a mesma nota de validação.
- Executor em `--smoke` (GRU, CPU):
  - a entrada é aceita por `freeze_selection` e reconstruída por `load_frozen_selection` + `build_members`, com as 5 sementes;
  - a nota recalculada é igual à gravada;
  - `--retomar` roda só o treino que faltava e chega aos mesmos pesos;
  - pasta existente e plano diferente são recusados;
  - a varredura com 1 e com 3 processos dá pesos iguais bit a bit.
- CUDA: dois treinos com a mesma semente dão pesos iguais bit a bit (GRU de vários passos; Mamba-3 de um passo e de vários passos), e o adaptador em CUDA fica a até 1e-4 relativo da CPU.

Determinismo: `torch.use_deterministic_algorithms(True)`, cuDNN determinístico e sem `benchmark`, TF32 desligado, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, 2 threads por processo. Na medida abaixo, a semente 1 sozinha e a semente 1 entre três processos deram perdas de treino e RMSE de validação idênticos, época a época, nas quatro combinações de rede e perda.

## Medida de tempo

**Dados:** pasta temporária, fora do repositório, gerada por `protocolo_v2.generate_dataset` a partir de `config-duffing-ruido-v2.json`. Duffing com ruído de 0,02 m, semente **4242** (fora do pré-registro), 20 trajetórias de treino e 5 de validação de 2.048 entradas, e 1 de teste, que não foi lida. Taxa de 3e-3, valores da seção 6.3. Nas medidas curtas, só `max_epochs` mudou (30 épocas; 20 no Mamba-3 de vários passos), e a avaliação continuou a cada 10 épocas. Script: `medir_tempo.py`, um invólucro de `train_run` no scratchpad da sessão.

**Estado da máquina:**
- GPU: antes de cada lote, `nvidia-smi` mostrava 2 % a 17 % de uso (desktop) e nenhum `python` no WSL.
- Testes da outra sessão: a primeira tentativa foi adiada porque outra sessão rodava a suíte inteira, que inclui testes curtos de CUDA. As medidas começaram às 15h27, depois que ela terminou.
- CPU: a carga **não estava livre**. Média de 72 % a 99 % durante as medidas curtas e de 76 % no treino completo (até 4 processos `python` de outras sessões). Os tempos abaixo valem para a CPU compartilhada com os tradicionais, que é o regime real da semana.

### Tempo por época, só treino (mediana sem a 1ª época), e por avaliação

| Rede, perda | Atualizações por época | 1 processo [s/época] | 3 ao mesmo tempo [s/época, por processo] | Avaliação, 545 origens, 1 / 3 proc. [s] | Vazão com 3 | Pico de memória CUDA (alocada / reservada) |
|---|---:|---:|---:|---:|---:|---:|
| GRU, um passo | 9 | 0,050 | 0,148 | 0,09 / 0,26 | 1,0× | 301 / 544 MiB |
| GRU, vários passos | 18 | 0,950 | 1,77 | 0,10 / 0,18 | 1,6× | 300 / 406 MiB |
| Mamba-3, um passo | 9 | 1,235 | 2,13 | 1,42 / 2,2 | 1,74× | 446 / 544 MiB |
| Mamba-3, vários passos | 18 | 6,97 (curta) / 6,72 (completa) | 11,45 | 1,24 / 1,8 | 1,83× | 409 / 508 MiB |

Com três processos do Mamba-3 de vários passos, o `nvidia-smi` mostrou cerca de 95 % de uso e 3,5 a 3,7 GB ocupados, contando o desktop. Com um processo, mostrou cerca de 33 %.

### Treino completo de vários passos do Mamba-3 (taxa 3e-3, semente 1, sozinho na GPU)

- **300 épocas em 2.075 s (34,6 min).** Situação: `máximo de épocas`. **A parada pela validação não atuou.** A validação ainda melhorava no fim: melhor RMSE de 50 passos de 2,493e-2 m, na própria época 300.
- Curva de validação (RMSE de 50 passos, m): 9,30e-2 (época 10), 4,34e-2 (100), 2,87e-2 (200), 2,52e-2 (260), 2,49e-2 (300). A maior sequência sem melhora foi de 3 avaliações (épocas 120 a 140, com melhora na 150). A paciência de 10 ficou longe.
- Leitura: para o Mamba-3 de vários passos, o orçamento deve supor as 300 épocas inteiras. Não medi em que época a parada atua no treino de um passo com 1.000 épocas.

### Contra as estimativas da seção 10 (por treino, sozinho na GPU, sem parada pela validação)

| Item | Estimativa do pré-registro | Medido aqui |
|---|---|---|
| Mamba-3, um passo, 1.000 épocas | 1,2 a 1,3 s/época com avaliação; ~21 min | 1,235 s/época + 1,42 s a cada 10 épocas = 1,38 s/época; **~23 min** |
| Mamba-3, vários passos, 300 épocas | 0,36 s por atualização, 6,5 s/época; ~32 min | 6,72 a 6,97 s/época (0,37 a 0,39 s por atualização); **34,6 min medidos** |
| GRU, um passo, 1.000 épocas | 1 a 3 min | 0,059 s/época com avaliação; **~1,0 min** |
| GRU, vários passos, 300 épocas | 0,036 s por atualização; ~4 min | 0,95 s/época (0,053 s por atualização); **~4,8 min** |
| 3 ao mesmo tempo | vazão 1,68× (Mamba-3, um passo); vários passos não medido | Mamba-3: 1,74× (um passo) e **1,83× (vários passos)**; GRU: 1,6× (vários passos) e 1,0× (um passo) |

Tempo de parede de um treino com 3 processos ao mesmo tempo, comparado ao teto (primeira rodada: 60 e 90 min; desde a Emenda 2, item 4: 90 e 120 min):

| Treino | Tempo de parede | Teto | Folga |
|---|---:|---:|---:|
| Mamba-3, vários passos | 300 × 11,6 s ≈ **58 min** | 90 → 120 min | 1,55× → 2,1× |
| Mamba-3, um passo | 1.000 × 2,35 s ≈ **39 min** | 60 → 90 min | 1,5× → 2,3× |

O teto é "cerca de 3 vezes o tempo de um treino sozinho". Com os números medidos, ele dá 2,6 vezes (90/34,6) e 2,6 vezes (60/23).

A avaliação do adaptador é cerca de 2 vezes mais lenta que a do E002: 1,42 s contra 0,69 s. A causa são os blocos fixos de 128 linhas com enchimento, que tornam o resultado independente da composição do lote. No treino de um passo do Mamba-3, isso custa cerca de 0,07 s/época (5 %).

### Extrapolação para os 186 treinos (seção 10), pior caso sem parada pela validação

Em sequência:

| Bloco | Conta | Medido | Pré-registro |
|---|---|---:|---:|
| Mamba-3, um cenário | 6 × 23 + 6 × 34,6 + 3 × 34,6 min (escolha de vários passos) | **7,5 h** | ~7 h |
| GRU, um cenário | 6 × 1,0 + 6 × 4,8 + 3 × 4,8 min | **0,8 h** | < 1 h |
| Cinco cenários (150 treinos) | 5 × 8,3 h | **41,5 h** | ~40 h |
| E009 (36 treinos, configuração do E006 de vários passos) | 18 × 34,6 + 18 × 4,8 min, se todos os pontos tivessem 20 trajetórias | **11,8 h** | ~11 h |
| E009, conta real | os pontos de 2, 5 e 10 trajetórias custam proporcionalmente menos | **~7,6 h** | - |
| **Total (186)** | | **~49 a 53 h** | ~50 h |

Com 3 processos ao mesmo tempo, no regime do executor:

| Bloco | Conta | Tempo |
|---|---|---:|
| Mamba-3, um cenário | etapa 1 = (6 × 39 + 6 × 58) / 3 ≈ 3,2 h; etapa 2 = uma rodada de 3, ≈ 1 h | **~4,2 h** |
| GRU, um cenário | | **~0,55 h** |
| Cinco cenários | | **~24 h** |
| E009 | | **~3 a 6 h** |
| **Total** | | **~27 a 30 h de GPU** |

Isso cabe na janela de 120 h (seg 23/11 a sex 27/11) com folga de cerca de 4 vezes, sem contar a parada pela validação, que, pelo treino completo acima, não ajuda nos vários passos.

Ressalvas da conta:
- **Silverbox (E007):** o número de segmentos de treino não é 20, e o tempo por época cresce na proporção dos exemplos de treino. Conferir quando o carregador existir.
- **Duas famílias ao mesmo tempo:** o executor roda uma família por vez, até 3 processos. Dois executores ao mesmo tempo passariam de 3 processos na GPU, e a medida de G0 mostra que 5 não ganham vazão.

## Decisões de implementação e pontos ambíguos do pré-registro

Em todos os casos, implementei a leitura mais literal; nenhum valor da seção 6 foi mudado.

1. **"Lotes de 32".** Implementado como lotes de exatamente 32, o último com o resto: no um passo, 8 × 32 + 4; nos vários passos, 17 × 32 + 16. Já a perda de um passo é "a do E002", que usava `np.array_split` em ⌈N/32⌉ lotes quase iguais, de 28 ou 29 e de 31 ou 32. O número de atualizações por época é o mesmo (9 e 18); muda o tamanho do último lote. Se o orquestrador preferir a do E002, a mudança é uma linha em `batches_for_epoch`.
2. **Avaliação só a cada 10 épocas, inclusive no teto de tempo.** O E002 também avaliava ao bater o teto. Aqui, o treino fica com o melhor ponto das avaliações já feitas. Um treino que batesse o teto antes da época 10 ficaria sem ponto válido; pelos tempos medidos, isso não acontece.
3. **Perda de treino não finita** não está prevista. O treino para, como no E002, fica com o melhor ponto até ali e é registrado como `perda não finita`. Se isso ocorrer antes da primeira avaliação, conta como "sem ponto válido".
4. **Avaliação divergente conta como "sem melhora"** para a paciência de 10. Não há melhor ponto inicial; a primeira avaliação válida sempre melhora.
5. **Nota da família escolhida.** Pela seção 1, a nota de uma família com sementes é a média do RMSE entre elas. A seção 6.4 escolhe pela média das sementes 1 e 2. Grava-se `nota_validacao.rmse_trajetoria_m` = média das 5 sementes no melhor ponto, recalculada pelo adaptador, e também `nota_etapa_1_sementes_1_2`.
6. **Ordem da grade para o desempate** ("o primeiro na ordem da grade"): taxa por fora e perda por dentro (lr1e-3 um passo, lr1e-3 vários passos, …), lendo "3 taxas × 2 perdas". Usa-se `select_candidate`, com a tolerância de `1e-12` m. Na etapa 2, a "seguinte" é a de menor nota entre as que restam.
7. **Varredura de dados do E009 (2, 5 e 10 trajetórias).** "Normalização só com o treino" foi lida como as n trajetórias do ponto. O limite de divergência da validação (10 × max |y| do treino) também vem das n trajetórias. Já `avaliar_teste_final.py` calcula o limite de divergência do teste com o desenvolvimento inteiro do E006, e lá esses modelos entram como famílias extras. Isso só afeta a marca de divergência no teste, não as métricas, mas é uma inconsistência a decidir.
8. **Varredura com uma semente sem ponto válido.** A seção 7 não diz o que fazer. Implementado: o ponto fica sem entrada de família, com o motivo registrado.
9. **Teto de tempo e paralelismo.** O teto conta tempo de parede por treino. Com 3 processos, um Mamba-3 de vários passos leva ~58 min do teto, que era de 90 min (folga de 1,55×, com a CPU compartilhada com os tradicionais). Resolvido pela Emenda 2, item 4: tetos de 90 e 120 min.
10. **Parada pela validação no Mamba-3 de vários passos:** no treino completo medido, ela não atuou (melhor ponto na época 300). Não é inviável, mas a seção 10 não deve contar com ela.

## Patches sugeridos em arquivos que não são meus (não aplicados)

- `protocolo_v2.py`: nenhum é necessário. É opcional acrescentar a `DEFAULT_CODE_FILES` os arquivos de `NETWORK_CODE_FILES`; hoje, quem congela passa `code_files` à mão.
- `avaliar_teste_final.py`: nenhum. Para o ponto 7, uma saída seria gravar o limite de divergência por família na entrada congelada, mas isso muda o protocolo e fica para o orquestrador.

## Segunda rodada (Emenda 2) - 21/11/2026, noite

Pedido do orquestrador: aplicar os itens 4, 5, 7 e 10 da Emenda 2. Mesmas regras da primeira rodada. Dados só sintéticos, em pastas temporárias: Duffing com a semente 4242, e um conjunto no formato do Silverbox com a semente 4243. Nada em `dados-externos/` nem em `teste-final/` foi lido.

### Item 4: tetos de 90 min (um passo) e 120 min (vários passos)

- `PRE_REGISTERED["losses"][...]["max_minutes"]` passou a valer 90 e 120. O teto continua em tempo de parede, medido por `perf_counter` desde o início do treino, com as avaliações incluídas.
- `plano.json` grava os tetos em `redes.losses.<perda>.max_minutes`; cada `treino.json` grava o seu em `treino.max_minutes`.
- Testes: `test_time_caps_of_amendment_2` e `test_plan_records_the_time_caps`.
- Como os valores entram no hash do código e no plano, uma execução começada antes desta mudança não é retomada com `--retomar`: a recusa é de propósito.

### Item 5: análise de sensibilidade (descritiva, desligada por padrão)

```bash
PYTHONUTF8=1 .venv/Scripts/python.exe experimentos/experimento_neural_v2.py --dados <E006> --familia mamba3 --saida resultados/<nova> --sensibilidade --taxa <a escolhida no E006 para vários passos>
```

- Configuração: perda de vários passos, 600 épocas, taxa dada (precisa estar na grade), sementes 1 a 5. A parada pela validação, a avaliação a cada 10 épocas e o teto de 120 min continuam os da perda de vários passos.
- O executor recusa `--sensibilidade` sem `--taxa`, com `--perda one_step`, com `--trajetorias-treino` e junto com `--varredura`.
- Marcação de descritiva: `plano.json`, `selecao-validacao.json` e `execucao.json` gravam `"modo": "sensibilidade"` e `"natureza": "DESCRITIVA (Emenda 2, item 5) ... não entra em H3"`. `selecao-validacao.json` tem também um `aviso` com o mesmo texto. A escolha da entrada de família traz `natureza` e `max_epocas: 600`. Os treinos ficam em `treinos/sensibilidade-600ep-lr…-multi_step/`. O console avisa no início.
- Em contrapartida, as execuções normais gravam `"natureza": "confirmatória (pré-registro, seção 6.4)"` (busca) ou `"descritiva (E009, …)"` (varredura).
- Teste: `test_sensitivity_mode_is_labelled_descriptive`. Confere o plano com 600 épocas, as recusas e uma execução `--smoke --sensibilidade` de ponta a ponta.

### Item 7: H qualquer e K longo (camada A do Silverbox)

O adaptador já aceitava qualquer H e K: `time_aligned_pairs` com H pares e `free_run` com K − 1 passos. Não precisou de mudança de código; acrescentei os testes.
- `test_history_of_50_pairs_matches_experimento_mamba3`: com H = 50 e K = 250, o adaptador é igual bit a bit a `experimento_mamba3.simulate` (128 origens), nas duas redes. O teste com `NaN` depois da origem também passa com H = 50 e K = 540.
- `test_long_horizon_matches_the_simulation_in_pieces`, na CPU, com H = 50 e K = 540 numa origem:
  - as 50 primeiras previsões são iguais bit a bit às de uma chamada com K = 50;
  - a trajetória fechada (aquecimento e depois os pares (u, ŷ) realimentados) passada pela rede em pedaços de 100 amostras, com o estado levado adiante, repete cada previsão até o arredondamento em float32.

Medida em `cuda` (RTX 4060), H = 50, uma origem, K = 40.500, pesos iniciais com sementes 1 a 5, entradas sintéticas em volts. Script `medir_simulacao_longa.py`, no scratchpad da sessão. CPU entre 26 % e 57 % de carga, GPU sem outro processo.

| Rede | Tempo por membro (5 sementes) [s] | Pico de memória CUDA | Mesma trajetória em pedaços de 1.024 | Duas chamadas iguais |
|---|---:|---:|---|---|
| GRU | 7,5 a 7,7 (0,19 ms por passo) | 92 a 105 MiB | diferença máxima de 0 V | sim, bit a bit |
| Mamba-3 | 69 a 80,5 (1,7 a 2,0 ms por passo) | 98 MiB | diferença máxima de 4,2e-7 V, com saída de até 0,092 V | sim, bit a bit |

- Com K = 2.000, os tempos foram 0,4 s (GRU) e 3,2 s (Mamba-3) por membro. O tempo cresce linearmente com K e a memória fica pequena: 40.500 previsões por linha, em blocos de 128 linhas.
- **Camada A completa, estimativa:** cinco membros × (multisseno, 21.688 amostras, K ≈ 21.638; flecha completa, 40.475 amostras, K ≈ 40.425; a flecha sem extrapolação sai da mesma simulação). Dá cerca de 9 a 10 min para o Mamba-3 e cerca de 1 min para a GRU, em sequência.
- **Cinco sementes no mesmo lote, sem mudar o resultado: não.** As sementes têm pesos diferentes. Juntá-las num lote exige empilhar os pesos (`torch.func.stack_module_state` + `vmap`):
  - na GRU, o `vmap` falha na `nn.GRU` do cuDNN ("Cannot access data pointer of Tensor that doesn't have storage");
  - no Mamba-3, o `vmap` roda, mas o resultado muda (diferença máxima de 9,1e-7, em unidades normalizadas, em 200 passos), porque os kernels são outros.
- Recomendação: simular membro a membro, como `evaluate_members` já faz. O custo de ~10 min por cenário não justifica mudar o resultado.

### Formato do Silverbox (conjunto sintético)

**Conjunto:** 24 trajetórias de treino e 4 de validação, com 2.047 entradas e 2.048 saídas. É o Duffing do protocolo com a semente 4243, reescalado para volts (desvio da saída do treino de 0,0550 V e da entrada de 0,11 V). A configuração gravada é a de `config-silverbox-v2.json`, marcada como sintética. Script `gerar_silverbox_sintetico.py`, no scratchpad.

| Perda | Exemplos por trajetória | Exemplos por época (24 trajetórias) | Atualizações por época (lotes de 32) |
|---|---:|---:|---:|
| Um passo (janelas de 512, passo de 128) | 12, uma a menos que com 2.048 entradas | 288 | 9 (todos com 32) |
| Vários passos (origens de 256 a 1.984, a cada 64) | 28 | 672 | 21 |
| Validação (origens a cada 16) | 109 | 436 | - |

- `--smoke --device cuda` rodou de ponta a ponta nas duas famílias, com escolha e entrada de família, e a nota recalculada igual à do treino (diferença de 0,0).
- **Para refazer a conta do E007:** o tempo por época cresce com o número de atualizações. Mamba-3 de vários passos: 21/18 de 6,72 s ≈ 7,8 s/época sozinho, ≈ 39 min em 300 épocas, ≈ 67 min com 3 processos (13,4 s/época), dentro dos 120 min. O um passo tem as mesmas 9 atualizações da Duffing, então ~23 min. GRU de vários passos: ≈ 1,1 s/época, ≈ 5,5 min. A validação tem 436 origens em vez de 545, um pouco mais rápida.
- Os tempos de época dos smokes (2 épocas, 3 processos, a primeira época com a carga inicial) não servem para a conta.
- Detalhe cosmético: as mensagens do console e as chaves herdadas do protocolo (`rmse_trajetoria_m`, `melhor_rmse_validacao_m`) dizem "m"; no Silverbox, os valores estão em volts.

### Item 10: varredura de dados

Confirmado, sem mudança de código. Com `--trajetorias-treino n`:
- `train_run` calcula a normalização com as n primeiras trajetórias de treino (`training_subset`);
- a avaliação de validação recebe o desenvolvimento reduzido às n trajetórias, então o limite de divergência (`divergence_limit`, 10 × max |y| do treino) também vem delas;
- a validação continua inteira;
- a conferência final da nota (`build_family_entry`) usa o mesmo subconjunto, e o checkpoint grava a normalização e `trajetorias_treino`, conferidas pelo adaptador.

No teste, o limite é o de `avaliar_teste_final.py`, com o desenvolvimento inteiro do E006, como diz o item 10. Teste: `test_data_sweep_uses_the_statistics_of_its_own_trajectories`. Ele espiona `validation_score` e confere a normalização e o `treino_y` recebidos com n = 1.

### Verificação da segunda rodada

- `test_treino_neural_v2.py`: 28 testes, OK (96 s).
- Suíte inteira: 148 testes, **1 erro, que não é das redes**, e 1 pulado. O erro está em `setUpClass` de `test_congelar_selecao_v2.SimulatedScenarioChecks`, arquivo de outra sessão em edição, alterado às 17h49:
  - o teste chama `experimento_tradicionais_v2.run(..., train_episodes=2)` fora do modo de varredura, e esse executor recusa com "--trajetorias-treino só vale no modo de varredura";
  - o pulado é `LongNeuralChecks`, que usa o meu executor e exige `TCC_TESTES_LONGOS=1`.

  Todos os outros testes passam.

### Problemas e pontos para o orquestrador

1. **Sensibilidade e teto de 120 min.** Com 600 épocas, um Mamba-3 de vários passos leva ≈ 69 min sozinho. Com 3 processos ao mesmo tempo, leva ≈ 600 × 11,6 s ≈ **116 min**, a 3 % do teto de 120. Com a CPU ocupada pelos tradicionais, é provável que alguns treinos parem por `limite de tempo`. A Emenda 2 não diz se o teto da sensibilidade escala com as épocas. Implementei a leitura literal (120 min). Saídas sem mudar código: rodar a sensibilidade com `--paralelo 1` (5 × 69 min ≈ 5,8 h) ou `--paralelo 2`; a outra saída é uma emenda com teto proporcional (240 min).
2. **Sensibilidade e uso único do teste do E006.** O item 5 diz "se sobrar janela de GPU depois de todos os cenários". Se o teste do E006 já tiver sido lido, a avaliação da sensibilidade no teste seria uma segunda leitura. Para evitar isso, os modelos da sensibilidade teriam de entrar como famílias extras na seleção congelada do E006 antes da leitura, como os da varredura de dados do E009.
3. **Cinco sementes num único lote:** não, sem mudar o resultado (acima). Membro a membro custa ~10 min por cenário no Mamba-3.
