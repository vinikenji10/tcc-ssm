# Latência de um passo: E008a

Natureza: exploratória pós-teste; não muda H1–H3. A latência só vale medida com a GPU livre (sem treinos nem outras filas) e com a máquina sem carga; os tempos dependem do PC, das versões e das threads registradas aqui.

Janela da validação (trajetória 0, origem 256); lote 1; mediana de 30 repetições depois de 3 de aquecimento.

| Família | Dispositivo | Tempo inicial t(K=1) [ms] | Latência marginal [ms/passo] | step [ms] |
|---|---|---:|---:|---:|
| persistencia | cpu | 0.0048 | 0.0003 | — |
| arx | cpu | 0.0098 | 0.0046 | — |
| narx_completo | cpu | 0.0126 | 0.0073 | — |
| frols | cpu | 0.0141 | 0.0087 | — |
| narx_se | cpu | 0.0140 | 0.0087 | — |
| mamba3 | cuda | 2.1500 | 1.7433 | 1.3581 |
| mamba3 | cpu | 1.9618 | 0.4905 | 0.4432 |
| gru | cuda | 2.4123 | 0.1731 | 0.2231 |
| gru | cpu | 3.8951 | 0.0651 | 0.0464 |
| mamba1 | cuda | 29.6773 | 0.7372 | 0.6010 |
| mamba1 | cpu | 9.2765 | 0.2713 | 0.2292 |
