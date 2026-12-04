# Latência de um passo: E008b

Natureza: exploratória pós-teste; não muda H1–H3. A latência só vale medida com a GPU livre (sem treinos nem outras filas) e com a máquina sem carga; os tempos dependem do PC, das versões e das threads registradas aqui.

Janela da validação (trajetória 0, origem 256); lote 1; mediana de 30 repetições depois de 3 de aquecimento.

| Família | Dispositivo | Tempo inicial t(K=1) [ms] | Latência marginal [ms/passo] | step [ms] |
|---|---|---:|---:|---:|
| persistencia | cpu | 0.0039 | 0.0002 | — |
| arx | cpu | 0.0102 | 0.0044 | — |
| narx_completo | cpu | 0.0185 | 0.0127 | — |
| frols | cpu | 0.0144 | 0.0088 | — |
| narx_se | cpu | 0.0141 | 0.0088 | — |
| mamba3 | cuda | 2.1595 | 1.7272 | 1.4940 |
| mamba3 | cpu | 1.9519 | 0.4919 | 0.4316 |
| gru | cuda | 2.3912 | 0.1754 | 0.1719 |
| gru | cpu | 3.8673 | 0.0633 | 0.0610 |
| mamba1 | cuda | 29.7992 | 0.7570 | 0.8672 |
| mamba1 | cpu | 9.6215 | 0.2615 | 0.2730 |
