# Custo computacional (E010): medição dedicada

Gerado em 2026-11-29T06:31:26.581672-03:00. Dados: `resultados\e005-dados-v1` (só desenvolvimento; o teste final não é aberto).

Ambiente: Python 3.13.5, NumPy 2.5.4, SciPy 1.18.1, PyTorch 2.14.1+cu132; threads: {'OMP_NUM_THREADS': '2', 'MKL_NUM_THREADS': None, 'OPENBLAS_NUM_THREADS': '2', 'CUDA_VISIBLE_DEVICES': None}; threads do PyTorch: 2; GPU: NVIDIA GeForce RTX 4060.

Carga do sistema no início: CPU 2,7 %; GPU [{'gpu': 'NVIDIA GeForce RTX 4060', 'utilizacao_percentual': 14.0, 'memoria_usada_MiB': 1845.0, 'memoria_total_MiB': 8188.0}].

## Tradicionais: reajuste do candidato escolhido (CPU) e simulação

Mediana de 3 reajustes e de 5 simulações (depois de aquecimento).

| Família | Modelo | Ajuste (mediana) | Simulação do lote (mediana) | Por origem | Origens |
|---|---|---:|---:|---:|---:|
| ARX | ARX(32,8) [medido] | 24,20 ms | 1,86 ms | 0,003 ms | 545 |
| NARX completo | NARX(8,8) grau 3 [medido] | 1,96 s | 54,73 ms | 0,100 ms | 545 |
| FROLS | FROLS 15 termos (dic. 6,4) [medido] | 3,04 s | 1,96 ms | 0,004 ms | 545 |
| NARX-SE | NARX-SE 15 termos (dic. 6,4) [medido] | 3,28 s | 1,75 ms | 0,003 ms | 545 |

## Redes: simulação do lote

| Rede | Dispositivo | Simulação do lote (mediana) | Por origem | Origens |
|---|---|---:|---:|---:|
| Mamba-3 | cpu | 1,56 s | 2,859 ms | 545 |
| Mamba-3 | cuda | 1,18 s | 2,173 ms | 545 |
| GRU | cpu | 282,87 ms | 0,519 ms | 545 |
| GRU | cuda | 41,33 ms | 0,076 ms | 545 |

O tempo de ajuste das redes é o de treino e vem dos registros (`registros`), não desta medição.
