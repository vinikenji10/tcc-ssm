# Latência de um passo: E007

Natureza: exploratória pós-teste; não muda H1–H3. A latência só vale medida com a GPU livre (sem treinos nem outras filas) e com a máquina sem carga; os tempos dependem do PC, das versões e das threads registradas aqui.

Janela da validação (trajetória 0, origem 256); lote 1; mediana de 30 repetições depois de 3 de aquecimento.

| Família | Dispositivo | Tempo inicial t(K=1) [ms] | Latência marginal [ms/passo] | step [ms] |
|---|---|---:|---:|---:|
| persistencia | cpu | 0.0040 | 0.0002 | — |
| arx | cpu | 0.0102 | 0.0045 | — |
| narx_completo | cpu | 0.0164 | 0.0109 | — |
| frols | cpu | 0.0142 | 0.0091 | — |
| narx_se | cpu | 0.0142 | 0.0089 | — |
| mamba3 | cuda | 2.1477 | 1.7974 | 1.3567 |
| mamba3 | cpu | 2.0417 | 0.4999 | 0.4493 |
| gru | cuda | 2.3961 | 0.2023 | 0.3301 |
| gru | cpu | 3.9264 | 0.0655 | 0.0474 |
| mamba1 | cuda | 22.8858 | 0.7609 | 0.5893 |
| mamba1 | cpu | 9.4588 | 0.2625 | 0.2299 |
| mamba3_600ep | cuda | 3.6412 | 1.7092 | 1.4254 |
| mamba3_600ep | cpu | 2.0084 | 0.4829 | 0.4576 |
| gru_600ep | cuda | 2.3569 | 0.1746 | 0.1673 |
| gru_600ep | cpu | 3.9536 | 0.0631 | 0.0577 |
