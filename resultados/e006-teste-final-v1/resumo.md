# Teste final: E006

Leitura 1 do teste final, em 2026-11-29T16:51:10.714353-03:00. Seleção congelada: `e006-selecao-v1.json`.
Nenhum uso anterior do teste final.

RMSE da trajetória de 50 passos contra a medição, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Membros | RMSE [m] | Intervalo [m] | Divergência |
|---|---:|---:|---|---|
| arx | 1 | 9.624e-02 | 8.936e-02 a 1.050e-01 | 0 membro(s) |
| frols | 1 | 2.546e-02 | 2.515e-02 a 2.578e-02 | 0 membro(s) |
| gru | 5 | 2.053e-02 | 2.015e-02 a 2.106e-02 | 0 membro(s) |
| mamba3 | 5 | 2.305e-02 | 2.240e-02 a 2.409e-02 | 0 membro(s) |
| narx_completo | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | 1 membro(s) |
| narx_se | 1 | 2.010e-02 | 1.993e-02 a 2.027e-02 | 0 membro(s) |
| persistencia | 1 | 3.705e-01 | 3.616e-01 a 3.786e-01 | 0 membro(s) |

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | 2.950e-03 | 2.338e-03 a 3.953e-03 | b_menor (pré-registrada) |
| mamba3 | gru | 2.525e-03 | 1.989e-03 a 3.238e-03 | b_menor (pré-registrada) |
| arx | frols | 7.078e-02 | 6.401e-02 a 7.933e-02 | b_menor |
| arx | gru | 7.571e-02 | 6.909e-02 a 8.398e-02 | b_menor |
| arx | mamba3 | 7.319e-02 | 6.672e-02 a 8.121e-02 | b_menor |
| arx | narx_completo | −infinito | −infinito a −infinito | a_menor |
| arx | narx_se | 7.614e-02 | 6.930e-02 a 8.484e-02 | b_menor |
| arx | persistencia | -2.742e-01 | -2.840e-01 a -2.643e-01 | a_menor |
| frols | gru | 4.930e-03 | 4.539e-03 a 5.260e-03 | b_menor |
| frols | mamba3 | 2.406e-03 | 1.503e-03 a 3.023e-03 | b_menor |
| frols | narx_completo | −infinito | −infinito a −infinito | a_menor |
| frols | narx_se | 5.356e-03 | 5.115e-03 a 5.618e-03 | b_menor |
| frols | persistencia | -3.450e-01 | -3.531e-01 a -3.362e-01 | a_menor |
| gru | narx_completo | −infinito | −infinito a −infinito | a_menor |
| gru | narx_se | 4.257e-04 | 1.290e-04 a 9.251e-04 | b_menor |
| gru | persistencia | -3.499e-01 | -3.581e-01 a -3.411e-01 | a_menor |
| mamba3 | narx_completo | −infinito | −infinito a −infinito | a_menor |
| mamba3 | persistencia | -3.474e-01 | -3.555e-01 a -3.388e-01 | a_menor |
| narx_completo | narx_se | infinito (divergência) | infinito (divergência) a infinito (divergência) | b_menor |
| narx_completo | persistencia | infinito (divergência) | infinito (divergência) a infinito (divergência) | b_menor |
| narx_se | persistencia | -3.504e-01 | -3.585e-01 a -3.415e-01 | a_menor |

H3 neste cenário (confirmatório, confiança 0.9833): não sustentada; vereditos {'narx_se': 'b_menor', 'gru': 'b_menor'}.

H1 (mamba3, referência: sem_ruido): NRMSE médio de 4.14 % contra o limiar de 10 %; sustentada.
