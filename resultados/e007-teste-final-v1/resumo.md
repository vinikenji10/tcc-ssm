# Teste final: E007

Leitura 1 do teste final, em 2026-11-29T16:52:26.080858-03:00. Seleção congelada: `e007-selecao-v1.json`.
Nenhum uso anterior do teste final.

RMSE da trajetória de 50 passos contra a medição, em mV; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Membros | RMSE [mV] | Intervalo [mV] | Divergência |
|---|---:|---:|---|---|
| arx | 1 | 8.885e+00 | 5.614e+00 a 1.176e+01 | 0 membro(s) |
| frols | 1 | 6.586e-01 | 4.789e-01 a 8.367e-01 | 0 membro(s) |
| gru | 5 | 1.066e+00 | 3.815e-01 a 1.672e+00 | 0 membro(s) |
| mamba3 | 5 | 2.923e+00 | 1.641e+00 a 4.095e+00 | 0 membro(s) |
| narx_completo | 1 | 3.333e+00 | 2.821e+00 a 3.838e+00 | 0 membro(s) |
| narx_se | 1 | 4.736e-01 | 3.474e-01 a 6.029e-01 | 0 membro(s) |
| persistencia | 1 | 7.510e+01 | 6.542e+01 a 8.419e+01 | 0 membro(s) |

| a | b | a − b [mV] | Intervalo [mV] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | 2.450e+00 | 1.290e+00 a 3.492e+00 | b_menor (pré-registrada) |
| mamba3 | gru | 1.858e+00 | 1.236e+00 a 2.511e+00 | b_menor (pré-registrada) |
| arx | frols | 8.227e+00 | 5.138e+00 a 1.093e+01 | b_menor |
| arx | gru | 7.820e+00 | 5.231e+00 a 1.025e+01 | b_menor |
| arx | mamba3 | 5.962e+00 | 3.971e+00 a 7.813e+00 | b_menor |
| arx | narx_completo | 5.552e+00 | 2.719e+00 a 7.964e+00 | b_menor |
| arx | narx_se | 8.412e+00 | 5.267e+00 a 1.117e+01 | b_menor |
| arx | persistencia | -6.621e+01 | -7.313e+01 a -5.876e+01 | a_menor |
| frols | gru | -4.070e-01 | -8.596e-01 a 9.410e-02 | equivalentes |
| frols | mamba3 | -2.265e+00 | -3.262e+00 a -1.157e+00 | a_menor |
| frols | narx_completo | -2.675e+00 | -3.021e+00 a -2.309e+00 | a_menor |
| frols | narx_se | 1.850e-01 | 1.292e-01 a 2.363e-01 | b_menor |
| frols | persistencia | -7.444e+01 | -8.340e+01 a -6.491e+01 | a_menor |
| gru | narx_completo | -2.268e+00 | -2.744e+00 a -1.844e+00 | a_menor |
| gru | narx_se | 5.920e-01 | 3.342e-02 a 1.084e+00 | b_menor |
| gru | persistencia | -7.403e+01 | -8.281e+01 a -6.477e+01 | a_menor |
| mamba3 | narx_completo | -4.097e-01 | -1.280e+00 a 3.754e-01 | equivalentes |
| mamba3 | persistencia | -7.218e+01 | -8.043e+01 a -6.341e+01 | a_menor |
| narx_completo | narx_se | 2.859e+00 | 2.447e+00 a 3.249e+00 | b_menor |
| narx_completo | persistencia | -7.177e+01 | -8.035e+01 a -6.260e+01 | a_menor |
| narx_se | persistencia | -7.463e+01 | -8.362e+01 a -6.504e+01 | a_menor |

H3 neste cenário (confirmatório, confiança 0.9833): não sustentada; vereditos {'narx_se': 'b_menor', 'gru': 'b_menor'}.

H1 (mamba3, referência: medida): NRMSE médio de 5.49 % contra o limiar de 10 %; sustentada.

## Camada A: simulação livre, 50 medições iniciais, RMSE a partir da amostra 51, em mV

| Família | multisseno | flecha_completa | flecha_sem_extrapolacao |
|---|---:|---:|---:|
| persistencia | 99.286 | 53.525 | 43.064 |
| arx | 7.152 | 14.867 | 6.666 |
| narx_completo | 4.345 | 4.666 | 3.357 |
| frols | 0.612 | 0.940 | 0.520 |
| narx_se | 0.337 | 0.640 | 0.375 |
| mamba3 | 2.976 | 6.920 | 3.450 |
| gru | 0.434 | 1.746 | 0.403 |

## Grupos de amplitude (camada B, descritivo): 2988 janelas dentro e 64 fora da faixa do treino

| Família | Dentro [mV] | Fora [mV] |
|---|---:|---:|
| persistencia | 7.274e+01 | 1.480e+02 |
| arx | 5.842e+00 | 4.660e+01 |
| narx_completo | 3.135e+00 | 8.419e+00 |
| frols | 5.127e-01 | 2.901e+00 |
| narx_se | 3.725e-01 | 2.054e+00 |
| mamba3 | 1.914e+00 | 1.535e+01 |
| gru | 4.185e-01 | 6.777e+00 |
