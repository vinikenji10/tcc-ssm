# Mamba-1 em PyTorch contra o código oficial

`experimentos/mamba1_referencia.py` (`Mamba1Block`, `Mamba1Regressor`) contra `mamba_ssm.modules.mamba_simple.Mamba` do commit fixado. Gerado por `experimentos/comparar_mamba1_oficial.py`; os números completos estão em `execucao.json` e `tempo-pc.json`. Só pesos e dados aleatórios.

## Comparação com o módulo oficial (WSL2, RTX 4060)

Execução de 2026-12-02T17:33:40-03:00; `state-spaces/mamba@e9594ce1c732d97440f0332fdc43170a2294dbfa`; mamba_ssm 2.3.2.post1, torch 2.14.1+cu130, Triton 3.8.0. Bloco: d_model 64, d_state 21, d_conv 4, expand 2 (34.560 parâmetros no bloco). Pesos aleatórios da inicialização oficial (sementes 0, 1, 2), entrada normal padrão, lote 8, comprimentos 256 e 512.

Como o oficial foi chamado:
- `selective_scan_fn` em `mamba_simple` trocado por `selective_scan_ref` (a extensão `selective_scan_cuda` não foi compilada); `causal_conv1d` não instalado (o oficial usa `nn.Conv1d`); `use_fast_path=False`.
- float64: o código oficial força float32 em A, D, `delta_bias` e em toda a varredura. Para comparar em float64, ele rodou com `Tensor.float()` devolvendo o próprio tensor float64 (o texto do código não muda). A linha "sem promoção" mostra o oficial como está.

Código copiado idêntico ao do pacote: `selective_scan_ref` sim; `Mamba.step` sim (indentação reduzida). Mesmos nomes e formatos no `state_dict`: sim. Mesma semente, mesmos pesos iniciais: sim.

### forward e gradientes (pior caso entre sementes e comprimentos)

| Comparação | saída máx. abs. | saída rel_l2 | grad. entrada máx. abs. | grad. entrada rel_l2 | grad. parâmetros, pior rel_l2 |
|---|---:|---:|---:|---:|---:|
| oficial × nosso, float32 | 0,0e+00 | 0,0e+00 | 0,0e+00 | 0,0e+00 | 0,0e+00 |
| oficial × nosso, float64 | 0,0e+00 | 0,0e+00 | 0,0e+00 | 0,0e+00 | 0,0e+00 |
| oficial sem promoção (float32 forçado) × nosso float64 | 1,6e-08 | 3,6e-08 | 1,4e-08 | 3,6e-08 | 9,6e-07 |
| nosso float32 × nosso float64 (arredondamento do float32) | 1,6e-07 | 3,0e-07 | 1,6e-07 | 3,5e-07 | 1,2e-06 |

Oficial em float32 chamado duas vezes: máx. |Δ| = 0,0e+00. Diferença zero quer dizer que os dois lados fazem as mesmas operações, na mesma ordem, com os mesmos kernels do PyTorch; a linha "sem promoção" e a coluna do Triton, abaixo, mostram que a comparação enxerga diferenças de arredondamento quando elas existem.

### step (256 amostras de aquecimento e 50 passos, pior caso entre sementes)

| Precisão | aquecimento: saída / conv_state / ssm_state (máx. abs.) | 50 passos, oficial em PyTorch: saída / ssm_state final | 50 passos, oficial com Triton: saída / ssm_state final |
|---|---|---|---|
| float32 | 0,0e+00 / 0,0e+00 / 0,0e+00 | 0,0e+00 / 0,0e+00 | 6,0e-08 / 6,3e-08 |
| float64 | 0,0e+00 / 0,0e+00 / 0,0e+00 | 0,0e+00 / 0,0e+00 | 1,6e-08 / 6,2e-08 |

Com o Triton, as diferenças em float64 têm o tamanho do arredondamento do float32: o kernel `selective_state_update` converte as entradas para float32 (`.to(tl.float32)` em mamba_ssm/ops/triton/selective_state_update.py).

Nossos passos contra o nosso `forward` na sequência inteira: máx. |Δ| = 1,3e-07 (float32), 1,1e-16 (float64).

## Tempo por época no PC (RTX 4060, Windows)

Medida de 2026-12-02T17:31:17-03:00: `treino_neural_v2.train_run` com dados aleatórios na memória (20 trajetórias de 2.048), 1 processo, 2 threads, determinismo ligado, taxa 3e-3, só treino; mediana de 5 épocas depois de uma de aquecimento.

| Rede, perda | Atualizações por época | s/época (agora) | Mamba-3 agora | Mamba-3, registro de 21/11 | Razão Mamba-1 / Mamba-3 agora | Pico de memória CUDA (alocada / reservada) |
|---|---:|---:|---:|---:|---:|---:|
| Mamba-1, um passo | 9 | 1,469 | 1,363 | 1,235 | 1,08 | 1172 / 1688 MiB |
| Mamba-1, vários passos | 18 | 4,119 | 8,242 | 6,720 | 0,50 | 619 / 902 MiB |

Estado da máquina antes e depois de cada medida (nvidia-smi: uso da GPU e memória ocupada; processos python de outros programas na GPU; carga da CPU e processos python na máquina, contando os 2 desta medida):

- mamba1, one_step: antes: GPU 29 %, 1221 MiB, 0 python alheio(s) na GPU, CPU 23.0 %, 4 python; depois: GPU 36 %, 3452 MiB, 1 python alheio(s) na GPU, CPU 26.0 %, 12 python.
- mamba1, multi_step: antes: GPU 30 %, 4008 MiB, 4 python alheio(s) na GPU, CPU 100.0 %, 12 python; depois: GPU 23 %, 3722 MiB, 1 python alheio(s) na GPU, CPU 76.0 %, 12 python.
- mamba3, one_step: antes: GPU 5 %, 3722 MiB, 1 python alheio(s) na GPU, CPU 69.0 %, 12 python; depois: GPU 33 %, 3324 MiB, 1 python alheio(s) na GPU, CPU 27.0 %, 12 python.
- mamba3, multi_step: antes: GPU 0 %, 3324 MiB, 1 python alheio(s) na GPU, CPU 18.0 %, 12 python; depois: GPU 19 %, 3340 MiB, 1 python alheio(s) na GPU, CPU 21.0 %, 10 python.

## Desvios em relação ao oficial

- Precisão: o oficial força float32 em A, D, `delta_bias` e na varredura; o nosso segue a precisão dos parâmetros. Em float32 (o treino) as contas são as mesmas.
- `step` devolve estados novos em vez de escrever neles (`copy_`), para o gradiente atravessar a realimentação; `forward` devolve o estado final e aceita um estado inicial.
- A varredura é sequencial em PyTorch (a de `selective_scan_ref`), não o kernel CUDA dos autores.
