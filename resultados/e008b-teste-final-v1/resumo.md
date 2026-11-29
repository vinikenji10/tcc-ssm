# Teste final: E008b

Leitura 1 do teste final, em 2026-11-29T17:02:14.683440-03:00. Seleção congelada: `e008b-selecao-v1.json`.
Nenhum uso anterior do teste final.

RMSE da trajetória de 50 passos contra a medição, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Membros | RMSE [m] | Intervalo [m] | Divergência |
|---|---:|---:|---|---|
| arx | 1 | 3.633e-02 | 3.526e-02 a 3.750e-02 | 0 membro(s) |
| frols | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | 1 membro(s) |
| gru | 5 | 1.207e-02 | 1.185e-02 a 1.238e-02 | 0 membro(s) |
| mamba3 | 5 | 1.962e-02 | 1.766e-02 a 2.180e-02 | 0 membro(s) |
| narx_completo | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | 1 membro(s) |
| narx_se | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | 1 membro(s) |
| persistencia | 1 | 2.120e-01 | 2.061e-01 a 2.183e-01 | 0 membro(s) |

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | −infinito | −infinito a −infinito | a_menor (pré-registrada) |
| mamba3 | gru | 7.557e-03 | 5.626e-03 a 9.694e-03 | b_menor (pré-registrada) |
| arx | frols | −infinito | −infinito a −infinito | a_menor |
| arx | gru | 2.426e-02 | 2.329e-02 a 2.534e-02 | b_menor |
| arx | mamba3 | 1.671e-02 | 1.448e-02 a 1.881e-02 | b_menor |
| arx | narx_completo | −infinito | −infinito a −infinito | a_menor |
| arx | narx_se | −infinito | −infinito a −infinito | a_menor |
| arx | persistencia | -1.757e-01 | -1.813e-01 a -1.702e-01 | a_menor |
| frols | gru | infinito (divergência) | infinito (divergência) a infinito (divergência) | b_menor |
| frols | mamba3 | infinito (divergência) | infinito (divergência) a infinito (divergência) | b_menor |
| frols | narx_completo | indefinido | indefinido | indeterminado |
| frols | narx_se | indefinido | indefinido | indeterminado |
| frols | persistencia | infinito (divergência) | infinito (divergência) a infinito (divergência) | b_menor |
| gru | narx_completo | −infinito | −infinito a −infinito | a_menor |
| gru | narx_se | −infinito | −infinito a −infinito | a_menor |
| gru | persistencia | -2.000e-01 | -2.062e-01 a -1.941e-01 | a_menor |
| mamba3 | narx_completo | −infinito | −infinito a −infinito | a_menor |
| mamba3 | persistencia | -1.924e-01 | -1.987e-01 a -1.863e-01 | a_menor |
| narx_completo | narx_se | indefinido | indefinido | indeterminado |
| narx_completo | persistencia | infinito (divergência) | infinito (divergência) a infinito (divergência) | b_menor |
| narx_se | persistencia | infinito (divergência) | infinito (divergência) a infinito (divergência) | b_menor |

H3 neste cenário (descritivo, confiança 0.9500): não sustentada; vereditos {'narx_se': 'a_menor', 'gru': 'b_menor'}.

H1 (mamba3, referência: sem_ruido): NRMSE médio de 10.49 % contra o limiar de 10 %; não sustentada (só relatado; H1 não se aplica a este cenário).
