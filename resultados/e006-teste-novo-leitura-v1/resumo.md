# Teste novo pós-teste: E006

Natureza: exploratória pós-teste; não muda H1–H3.

Leitura 1 do teste novo (semente 20261202), em 2026-12-04T12:12:04.213454-03:00. Seleção congelada: `e006-selecao-pos-teste-v1.json`. Melhor tradicional congelado: `narx_se`.
Nenhum uso anterior do teste novo.

## Protocolo: 20 trajetórias, 109 origens por trajetória, horizontes 1, 10, 50

RMSE da trajetória de 50 passos, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Papel | Membros | RMSE (medição) | Intervalo | RMSE (sem ruído) | Divergência |
|---|---|---:|---:|---|---:|---|
| persistencia | persistencia | 1 | 3.747e-01 | 3.651e-01 a 3.844e-01 | 3.740e-01 | 0 membro(s) |
| arx | tradicional | 1 | 9.756e-02 | 9.166e-02 a 1.038e-01 | 9.546e-02 | 0 membro(s) |
| narx_completo | tradicional | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | infinito (divergência) | 1 membro(s) |
| frols | tradicional | 1 | 2.557e-02 | 2.519e-02 a 2.599e-02 | 1.585e-02 | 0 membro(s) |
| narx_se | tradicional | 1 | 2.015e-02 | 1.999e-02 a 2.032e-02 | 2.235e-03 | 0 membro(s) |
| mamba3 | rede | 5 | 2.310e-02 | 2.257e-02 a 2.362e-02 | 1.140e-02 | 0 membro(s) |
| gru | rede | 5 | 2.041e-02 | 2.021e-02 a 2.063e-02 | 3.849e-03 | 0 membro(s) |
| mamba1 | rede | 5 | 2.209e-02 | 2.172e-02 a 2.250e-02 | 9.289e-03 | 0 membro(s) |
| mamba3_600ep | rede | 5 | 2.316e-02 | 2.247e-02 a 2.395e-02 | 1.158e-02 | 0 membro(s) |
| gru_600ep | rede | 5 | 2.071e-02 | 2.041e-02 a 2.105e-02 | 5.075e-03 | 0 membro(s) |

Comparações (95%, contra a medição):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | 2.951e-03 | 2.484e-03 a 3.405e-03 | b_menor (H3) |
| gru | narx_se | 2.652e-04 | 1.540e-04 a 3.967e-04 | b_menor |
| mamba1 | narx_se | 1.943e-03 | 1.630e-03 a 2.307e-03 | b_menor |
| mamba3_600ep | narx_se | 3.017e-03 | 2.362e-03 a 3.761e-03 | b_menor |
| gru_600ep | narx_se | 5.638e-04 | 3.228e-04 a 8.506e-04 | b_menor |
| mamba3 | gru | 2.686e-03 | 2.246e-03 a 3.109e-03 | b_menor (H3) |
| mamba3 | mamba1 | 1.008e-03 | 5.525e-04 a 1.432e-03 | b_menor |
| mamba3 | mamba3_600ep | -6.572e-05 | -7.883e-04 a 6.225e-04 | equivalentes |
| mamba3 | gru_600ep | 2.387e-03 | 1.911e-03 a 2.858e-03 | b_menor |
| gru | mamba1 | -1.678e-03 | -2.010e-03 a -1.387e-03 | a_menor |
| gru | mamba3_600ep | -2.752e-03 | -3.479e-03 a -2.113e-03 | a_menor |
| gru | gru_600ep | -2.986e-04 | -5.856e-04 a -5.054e-05 | a_menor |
| mamba1 | mamba3_600ep | -1.074e-03 | -1.778e-03 a -4.197e-04 | a_menor |
| mamba1 | gru_600ep | 1.380e-03 | 1.012e-03 a 1.774e-03 | b_menor |
| mamba3_600ep | gru_600ep | 2.453e-03 | 1.768e-03 a 3.203e-03 | b_menor |

Comparações na confiança do H3 (0.9833, contra a medição):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | 2.951e-03 | 2.377e-03 a 3.497e-03 | b_menor (H3) |
| gru | narx_se | 2.652e-04 | 1.374e-04 a 4.273e-04 | b_menor |
| mamba1 | narx_se | 1.943e-03 | 1.580e-03 a 2.396e-03 | b_menor |
| mamba3_600ep | narx_se | 3.017e-03 | 2.259e-03 a 3.952e-03 | b_menor |
| gru_600ep | narx_se | 5.638e-04 | 2.916e-04 a 9.269e-04 | b_menor |
| mamba3 | gru | 2.686e-03 | 2.152e-03 a 3.194e-03 | b_menor (H3) |
| mamba3 | mamba1 | 1.008e-03 | 4.450e-04 a 1.516e-03 | b_menor |
| mamba3 | mamba3_600ep | -6.572e-05 | -9.705e-04 a 7.602e-04 | equivalentes |
| mamba3 | gru_600ep | 2.387e-03 | 1.790e-03 a 2.949e-03 | b_menor |
| gru | mamba1 | -1.678e-03 | -2.089e-03 a -1.336e-03 | a_menor |
| gru | mamba3_600ep | -2.752e-03 | -3.647e-03 a -2.011e-03 | a_menor |
| gru | gru_600ep | -2.986e-04 | -6.478e-04 a -1.251e-05 | a_menor |
| mamba1 | mamba3_600ep | -1.074e-03 | -1.947e-03 a -2.935e-04 | a_menor |
| mamba1 | gru_600ep | 1.380e-03 | 9.355e-04 a 1.853e-03 | b_menor |
| mamba3_600ep | gru_600ep | 2.453e-03 | 1.658e-03 a 3.377e-03 | b_menor |

## Horizonte longo (descritivo): 100 origens por trajetória

RMSE da trajetória contra a medição até cada horizonte (em passos), em m (média entre as sementes; divergência nos 200 passos vale infinito em todos os horizontes).

| Família | 1 | 10 | 50 | 100 | 200 | Ponto final em 200 |
|---|---:|---:|---:|---:|---:|---:|
| persistencia | 4.333e-02 | 1.942e-01 | 3.728e-01 | 3.836e-01 | 3.891e-01 | 3.971e-01 |
| arx | 2.633e-02 | 5.034e-02 | 9.453e-02 | 1.129e-01 | 1.281e-01 | 1.449e-01 |
| narx_completo | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) |
| frols | 2.310e-02 | 2.579e-02 | 2.551e-02 | 2.670e-02 | 2.912e-02 | 3.329e-02 |
| narx_se | 2.035e-02 | 2.017e-02 | 2.015e-02 | 2.015e-02 | 2.014e-02 | 2.103e-02 |
| mamba3 | 2.139e-02 | 2.200e-02 | 2.288e-02 | 2.390e-02 | 2.559e-02 | 2.894e-02 |
| gru | 2.046e-02 | 2.038e-02 | 2.037e-02 | 2.039e-02 | 2.043e-02 | 2.151e-02 |
| mamba1 | 2.295e-02 | 2.216e-02 | 2.196e-02 | 2.208e-02 | 2.263e-02 | 2.444e-02 |
| mamba3_600ep | 2.257e-02 | 2.260e-02 | 2.297e-02 | 2.351e-02 | 2.435e-02 | 2.672e-02 |
| gru_600ep | 2.063e-02 | 2.064e-02 | 2.065e-02 | 2.070e-02 | 2.081e-02 | 2.194e-02 |

## Replicação das famílias originais (descritiva; não muda H1–H3)

- H1 (mamba3, referência: sem_ruido): NRMSE médio de 4.12 % contra o limiar de 10 %; satisfeito.
- Regra do H3 (confiança 0.9833): não satisfeita; vereditos {'narx_se': 'b_menor', 'gru': 'b_menor'}.
