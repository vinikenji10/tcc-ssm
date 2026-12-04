# Latência de um passo: E005

Natureza: exploratória pós-teste; não muda H1–H3. A latência só vale medida com a GPU livre (sem treinos nem outras filas) e com a máquina sem carga; os tempos dependem do PC, das versões e das threads registradas aqui.

Janela da validação (trajetória 0, origem 256); lote 1; mediana de 30 repetições depois de 3 de aquecimento.

| Família | Dispositivo | Tempo inicial t(K=1) [ms] | Latência marginal [ms/passo] | step [ms] |
|---|---|---:|---:|---:|
| persistencia | cpu | 0.0048 | 0.0003 | — |
| arx | cpu | 0.0214 | 0.0044 | — |
| narx_completo | cpu | 0.0174 | 0.0111 | — |
| frols | cpu | 0.0146 | 0.0089 | — |
| narx_se | cpu | 0.0138 | 0.0091 | — |
| mamba3 | cuda | 2.1300 | 1.7465 | 1.3406 |
| mamba3 | cpu | 2.1049 | 0.4978 | 0.4460 |
| gru | cuda | 2.3537 | 0.1945 | 0.2403 |
| gru | cpu | 4.6858 | 0.0620 | 0.0472 |
| mamba1 | cuda | 31.0064 | 0.7370 | 0.6064 |
| mamba1 | cpu | 9.6685 | 0.2646 | 0.2285 |
