# Teste final: E005

Leitura 1 do teste final, em 2026-11-29T16:51:44.959197-03:00. Seleção congelada: `e005-selecao-v1.json`.
Nenhum uso anterior do teste final.

RMSE da trajetória de 50 passos contra a medição, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Membros | RMSE [m] | Intervalo [m] | Divergência |
|---|---:|---:|---|---|
| arx | 1 | 7.958e-02 | 7.442e-02 a 8.557e-02 | 0 membro(s) |
| frols | 1 | 1.447e-05 | 9.682e-06 a 2.065e-05 | 0 membro(s) |
| gru | 5 | 1.460e-03 | 7.464e-04 a 2.366e-03 | 0 membro(s) |
| mamba3 | 5 | 1.693e-02 | 8.284e-03 a 2.642e-02 | 0 membro(s) |
| narx_completo | 1 | 1.258e-09 | 1.384e-10 a 2.168e-09 | 0 membro(s) |
| narx_se | 1 | 1.054e-05 | 6.270e-06 a 1.568e-05 | 0 membro(s) |
| persistencia | 1 | 3.691e-01 | 3.602e-01 a 3.775e-01 | 0 membro(s) |

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_completo | 1.693e-02 | 8.284e-03 a 2.642e-02 | b_menor (pré-registrada) |
| mamba3 | gru | 1.547e-02 | 7.303e-03 a 2.455e-02 | b_menor (pré-registrada) |
| arx | frols | 7.956e-02 | 7.441e-02 a 8.555e-02 | b_menor |
| arx | gru | 7.812e-02 | 7.361e-02 a 8.343e-02 | b_menor |
| arx | mamba3 | 6.264e-02 | 5.392e-02 a 7.086e-02 | b_menor |
| arx | narx_completo | 7.958e-02 | 7.442e-02 a 8.557e-02 | b_menor |
| arx | narx_se | 7.957e-02 | 7.441e-02 a 8.556e-02 | b_menor |
| arx | persistencia | -2.896e-01 | -2.984e-01 a -2.808e-01 | a_menor |
| frols | gru | -1.446e-03 | -2.344e-03 a -7.368e-04 | a_menor |
| frols | mamba3 | -1.692e-02 | -2.640e-02 a -8.274e-03 | a_menor |
| frols | narx_completo | 1.447e-05 | 9.682e-06 a 2.065e-05 | b_menor |
| frols | narx_se | 3.930e-06 | 3.162e-06 a 5.027e-06 | b_menor |
| frols | persistencia | -3.691e-01 | -3.775e-01 a -3.602e-01 | a_menor |
| gru | narx_completo | 1.460e-03 | 7.464e-04 a 2.366e-03 | b_menor |
| gru | narx_se | 1.450e-03 | 7.399e-04 a 2.349e-03 | b_menor |
| gru | persistencia | -3.677e-01 | -3.761e-01 a -3.589e-01 | a_menor |
| mamba3 | narx_se | 1.692e-02 | 8.277e-03 a 2.641e-02 | b_menor |
| mamba3 | persistencia | -3.522e-01 | -3.640e-01 a -3.401e-01 | a_menor |
| narx_completo | narx_se | -1.054e-05 | -1.568e-05 a -6.270e-06 | a_menor |
| narx_completo | persistencia | -3.691e-01 | -3.775e-01 a -3.602e-01 | a_menor |
| narx_se | persistencia | -3.691e-01 | -3.775e-01 a -3.602e-01 | a_menor |

H3 neste cenário (descritivo, confiança 0.9500): não sustentada; vereditos {'narx_completo': 'b_menor', 'gru': 'b_menor'}.

H1 (mamba3, referência: medida (igual à saída sem ruído: cenário sem ruído)): NRMSE médio de 6.12 % contra o limiar de 10 %; sustentada.
