# Custo computacional (E010): medição dedicada

Gerado em 2026-11-29T06:33:44.428459-03:00. Dados: `dados-externos\silverbox\e007` (só desenvolvimento; o teste final não é aberto).

Ambiente: Python 3.13.5, NumPy 2.5.4, SciPy 1.18.1, PyTorch 2.14.1+cu132; threads: {'OMP_NUM_THREADS': '2', 'MKL_NUM_THREADS': None, 'OPENBLAS_NUM_THREADS': '2', 'CUDA_VISIBLE_DEVICES': None}; threads do PyTorch: 2; GPU: NVIDIA GeForce RTX 4060.

Carga do sistema no início: CPU 7,2 %; GPU [{'gpu': 'NVIDIA GeForce RTX 4060', 'utilizacao_percentual': 6.0, 'memoria_usada_MiB': 1849.0, 'memoria_total_MiB': 8188.0}].

## Tradicionais: reajuste do candidato escolhido (CPU) e simulação

Mediana de 3 reajustes e de 5 simulações (depois de aquecimento).

| Família | Modelo | Ajuste (mediana) | Simulação do lote (mediana) | Por origem | Origens |
|---|---|---:|---:|---:|---:|
| ARX | ARX(16,32) [medido] | 38,11 ms | 1,54 ms | 0,004 ms | 436 |
| NARX completo | NARX(2,2) grau 4 [medido] | 86,96 ms | 1,59 ms | 0,004 ms | 436 |
| FROLS | FROLS 30 termos (dic. 10,3) [medido] | 7,84 s | 1,49 ms | 0,003 ms | 436 |
| NARX-SE | NARX-SE 30 termos (dic. 10,3) [medido] | 8,69 s | 1,54 ms | 0,004 ms | 436 |

## Redes: simulação do lote

| Rede | Dispositivo | Simulação do lote (mediana) | Por origem | Origens |
|---|---|---:|---:|---:|
| Mamba-3 | cpu | 1,23 s | 2,827 ms | 436 |
| Mamba-3 | cuda | 930,49 ms | 2,134 ms | 436 |
| GRU | cpu | 222,68 ms | 0,511 ms | 436 |
| GRU | cuda | 31,14 ms | 0,071 ms | 436 |

O tempo de ajuste das redes é o de treino e vem dos registros (`registros`), não desta medição.
