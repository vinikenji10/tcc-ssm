# Teste final: E008a

Leitura 1 do teste final, em 2026-11-29T17:01:41.940834-03:00. Seleção congelada: `e008a-selecao-v1.json`.
Nenhum uso anterior do teste final.

RMSE da trajetória de 50 passos contra a medição, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Membros | RMSE [m] | Intervalo [m] | Divergência |
|---|---:|---:|---|---|
| arx | 1 | 5.814e-02 | 5.634e-02 a 6.006e-02 | 0 membro(s) |
| frols | 1 | 4.741e-02 | 4.642e-02 a 4.842e-02 | 0 membro(s) |
| gru | 5 | 2.685e-02 | 2.645e-02 a 2.728e-02 | 0 membro(s) |
| mamba3 | 5 | 3.578e-02 | 3.397e-02 a 3.766e-02 | 0 membro(s) |
| narx_completo | 1 | 5.920e-02 | 5.717e-02 a 6.133e-02 | 0 membro(s) |
| narx_se | 1 | 4.564e-02 | 4.457e-02 a 4.703e-02 | 0 membro(s) |
| persistencia | 1 | 4.940e-01 | 4.688e-01 a 5.178e-01 | 0 membro(s) |

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | -9.861e-03 | -1.189e-02 a -7.947e-03 | a_menor (pré-registrada) |
| mamba3 | gru | 8.939e-03 | 7.159e-03 a 1.073e-02 | b_menor (pré-registrada) |
| arx | frols | 1.073e-02 | 9.513e-03 a 1.191e-02 | b_menor |
| arx | gru | 3.129e-02 | 2.963e-02 a 3.298e-02 | b_menor |
| arx | mamba3 | 2.235e-02 | 2.009e-02 a 2.472e-02 | b_menor |
| arx | narx_completo | -1.066e-03 | -1.411e-03 a -7.186e-04 | a_menor |
| arx | narx_se | 1.249e-02 | 1.118e-02 a 1.374e-02 | b_menor |
| arx | persistencia | -4.358e-01 | -4.587e-01 a -4.117e-01 | a_menor |
| frols | gru | 2.056e-02 | 1.966e-02 a 2.144e-02 | b_menor |
| frols | mamba3 | 1.162e-02 | 9.783e-03 a 1.353e-02 | b_menor |
| frols | narx_completo | -1.180e-02 | -1.314e-02 a -1.041e-02 | a_menor |
| frols | narx_se | 1.763e-03 | 9.831e-04 a 2.462e-03 | b_menor |
| frols | persistencia | -4.465e-01 | -4.699e-01 a -4.219e-01 | a_menor |
| gru | narx_completo | -3.236e-02 | -3.424e-02 a -3.050e-02 | a_menor |
| gru | narx_se | -1.880e-02 | -1.992e-02 a -1.784e-02 | a_menor |
| gru | persistencia | -4.671e-01 | -4.909e-01 a -4.421e-01 | a_menor |
| mamba3 | narx_completo | -2.342e-02 | -2.591e-02 a -2.102e-02 | a_menor |
| mamba3 | persistencia | -4.582e-01 | -4.820e-01 a -4.332e-01 | a_menor |
| narx_completo | narx_se | 1.356e-02 | 1.204e-02 a 1.499e-02 | b_menor |
| narx_completo | persistencia | -4.348e-01 | -4.575e-01 a -4.109e-01 | a_menor |
| narx_se | persistencia | -4.483e-01 | -4.719e-01 a -4.233e-01 | a_menor |

H3 neste cenário (confirmatório, confiança 0.9833): não sustentada; vereditos {'narx_se': 'a_menor', 'gru': 'b_menor'}.

H1 (mamba3, referência: sem_ruido): NRMSE médio de 7.06 % contra o limiar de 10 %; sustentada.
