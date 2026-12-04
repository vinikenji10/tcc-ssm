# Latência de um passo: E006

Natureza: exploratória pós-teste; não muda H1–H3. A latência só vale medida com a GPU livre (sem treinos nem outras filas) e com a máquina sem carga; os tempos dependem do PC, das versões e das threads registradas aqui.

Janela da validação (trajetória 0, origem 256); lote 1; mediana de 30 repetições depois de 3 de aquecimento.

| Família | Dispositivo | Tempo inicial t(K=1) [ms] | Latência marginal [ms/passo] | step [ms] |
|---|---|---:|---:|---:|
| persistencia | cpu | 0.0041 | 0.0003 | — |
| arx | cpu | 0.0105 | 0.0047 | — |
| narx_completo | cpu | 0.0189 | 0.0133 | — |
| frols | cpu | 0.0147 | 0.0090 | — |
| narx_se | cpu | 14.1599 | 0.0087 | — |
| mamba3 | cuda | 2.3085 | 1.7447 | 1.3782 |
| mamba3 | cpu | 1.9772 | 0.5030 | 0.4437 |
| gru | cuda | 2.2429 | 0.2676 | 0.1674 |
| gru | cpu | 3.9190 | 0.0660 | 0.0470 |
| mamba1 | cuda | 30.8482 | 0.7190 | 0.8159 |
| mamba1 | cpu | 10.7873 | 0.2696 | 0.2363 |
| mamba3_600ep | cuda | 3.6769 | 1.7282 | 1.8260 |
| mamba3_600ep | cpu | 1.9642 | 0.4946 | 0.4623 |
| gru_600ep | cuda | 2.3737 | 0.1741 | 0.1667 |
| gru_600ep | cpu | 3.9685 | 0.0634 | 0.0473 |
