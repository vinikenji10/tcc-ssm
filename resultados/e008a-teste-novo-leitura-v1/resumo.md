# Teste novo pós-teste: E008a

Natureza: exploratória pós-teste; não muda H1–H3.

Leitura 1 do teste novo (semente 20261203), em 2026-12-04T12:15:01.827576-03:00. Seleção congelada: `e008a-selecao-pos-teste-v1.json`. Melhor tradicional congelado: `narx_se`.
Nenhum uso anterior do teste novo.

## Protocolo: 20 trajetórias, 109 origens por trajetória, horizontes 1, 10, 50

RMSE da trajetória de 50 passos, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Papel | Membros | RMSE (medição) | Intervalo | RMSE (sem ruído) | Divergência |
|---|---|---:|---:|---|---:|---|
| persistencia | persistencia | 1 | 4.996e-01 | 4.750e-01 a 5.228e-01 | 4.990e-01 | 0 membro(s) |
| arx | tradicional | 1 | 5.465e-02 | 5.301e-02 a 5.624e-02 | 4.855e-02 | 0 membro(s) |
| narx_completo | tradicional | 1 | 5.558e-02 | 5.389e-02 a 5.721e-02 | 4.961e-02 | 0 membro(s) |
| frols | tradicional | 1 | 4.642e-02 | 4.508e-02 a 4.779e-02 | 3.901e-02 | 0 membro(s) |
| narx_se | tradicional | 1 | 4.400e-02 | 4.244e-02 a 4.566e-02 | 3.608e-02 | 0 membro(s) |
| mamba3 | rede | 5 | 3.548e-02 | 3.365e-02 a 3.726e-02 | 2.515e-02 | 0 membro(s) |
| gru | rede | 5 | 2.683e-02 | 2.649e-02 a 2.717e-02 | 9.448e-03 | 0 membro(s) |
| mamba1 | rede | 5 | 3.029e-02 | 2.973e-02 a 3.088e-02 | 1.705e-02 | 0 membro(s) |

Comparações (95%, contra a medição):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | -8.522e-03 | -1.063e-02 a -6.430e-03 | a_menor (H3) |
| gru | narx_se | -1.717e-02 | -1.877e-02 a -1.569e-02 | a_menor |
| mamba1 | narx_se | -1.371e-02 | -1.523e-02 a -1.234e-02 | a_menor |
| mamba3 | gru | 8.645e-03 | 6.856e-03 a 1.039e-02 | b_menor (H3) |
| mamba3 | mamba1 | 5.192e-03 | 3.377e-03 a 6.939e-03 | b_menor |
| gru | mamba1 | -3.454e-03 | -4.028e-03 a -2.927e-03 | a_menor |

Comparações na confiança do H3 (0.9833, contra a medição):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | -8.522e-03 | -1.108e-02 a -6.042e-03 | a_menor (H3) |
| gru | narx_se | -1.717e-02 | -1.920e-02 a -1.541e-02 | a_menor |
| mamba1 | narx_se | -1.371e-02 | -1.560e-02 a -1.205e-02 | a_menor |
| mamba3 | gru | 8.645e-03 | 6.510e-03 a 1.075e-02 | b_menor (H3) |
| mamba3 | mamba1 | 5.192e-03 | 3.008e-03 a 7.343e-03 | b_menor |
| gru | mamba1 | -3.454e-03 | -4.153e-03 a -2.819e-03 | a_menor |

## Horizonte longo (descritivo): 100 origens por trajetória

RMSE da trajetória contra a medição até cada horizonte (em passos), em m (média entre as sementes; divergência nos 200 passos vale infinito em todos os horizontes).

| Família | 1 | 10 | 50 | 100 | 200 | Ponto final em 200 |
|---|---:|---:|---:|---:|---:|---:|
| persistencia | 4.701e-02 | 1.850e-01 | 5.027e-01 | 5.008e-01 | 5.108e-01 | 5.151e-01 |
| arx | 2.885e-02 | 3.520e-02 | 5.479e-02 | 6.170e-02 | 6.618e-02 | 7.057e-02 |
| narx_completo | 2.948e-02 | 3.671e-02 | 5.580e-02 | 6.249e-02 | 6.692e-02 | 7.125e-02 |
| frols | 2.947e-02 | 3.619e-02 | 4.679e-02 | 5.199e-02 | 5.575e-02 | 5.944e-02 |
| narx_se | 3.046e-02 | 3.630e-02 | 4.427e-02 | 4.766e-02 | 5.011e-02 | 5.205e-02 |
| mamba3 | 2.835e-02 | 3.085e-02 | 3.543e-02 | 3.727e-02 | 3.869e-02 | 4.036e-02 |
| gru | 2.639e-02 | 2.647e-02 | 2.683e-02 | 2.706e-02 | 2.730e-02 | 2.781e-02 |
| mamba1 | 2.764e-02 | 2.868e-02 | 3.030e-02 | 3.096e-02 | 3.156e-02 | 3.220e-02 |

## Replicação das famílias originais (descritiva; não muda H1–H3)

- H1 (mamba3, referência: sem_ruido): NRMSE médio de 6.86 % contra o limiar de 10 %; satisfeito.
- Regra do H3 (confiança 0.9833): não satisfeita; vereditos {'narx_se': 'a_menor', 'gru': 'b_menor'}.
