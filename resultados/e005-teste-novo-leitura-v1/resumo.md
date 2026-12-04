# Teste novo pós-teste: E005

Natureza: exploratória pós-teste; não muda H1–H3.

Leitura 1 do teste novo (semente 20261202), em 2026-12-04T12:10:10.409820-03:00. Seleção congelada: `e005-selecao-pos-teste-v1.json`. Melhor tradicional congelado: `narx_completo`.
Nenhum uso anterior do teste novo.

## Protocolo: 20 trajetórias, 109 origens por trajetória, horizontes 1, 10, 50

RMSE da trajetória de 50 passos, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Papel | Membros | RMSE (medição) | Intervalo | RMSE (sem ruído) | Divergência |
|---|---|---:|---:|---|---:|---|
| persistencia | persistencia | 1 | 3.734e-01 | 3.635e-01 a 3.833e-01 | — | 0 membro(s) |
| arx | tradicional | 1 | 8.290e-02 | 7.776e-02 a 8.817e-02 | — | 0 membro(s) |
| narx_completo | tradicional | 1 | 4.841e-10 | 1.599e-10 a 7.989e-10 | — | 0 membro(s) |
| frols | tradicional | 1 | 1.206e-05 | 1.050e-05 a 1.382e-05 | — | 0 membro(s) |
| narx_se | tradicional | 1 | 8.488e-06 | 7.017e-06 a 1.006e-05 | — | 0 membro(s) |
| mamba3 | rede | 5 | 1.708e-02 | 8.679e-03 a 2.712e-02 | — | 0 membro(s) |
| gru | rede | 5 | 1.055e-03 | 8.132e-04 a 1.348e-03 | — | 0 membro(s) |
| mamba1 | rede | 5 | 1.228e-02 | 2.417e-03 a 3.141e-02 | — | 0 membro(s) |

Comparações (95%, contra a medição):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_completo | 1.708e-02 | 8.679e-03 a 2.712e-02 | b_menor (H3) |
| gru | narx_completo | 1.055e-03 | 8.132e-04 a 1.348e-03 | b_menor |
| mamba1 | narx_completo | 1.228e-02 | 2.417e-03 a 3.141e-02 | b_menor |
| mamba3 | gru | 1.603e-02 | 7.686e-03 a 2.600e-02 | b_menor (H3) |
| mamba3 | mamba1 | 4.802e-03 | -1.668e-02 a 2.114e-02 | equivalentes |
| gru | mamba1 | -1.123e-02 | -3.035e-02 a -1.512e-03 | a_menor |

## Horizonte longo (descritivo): 100 origens por trajetória

RMSE da trajetória contra a medição até cada horizonte (em passos), em m (média entre as sementes; divergência nos 200 passos vale infinito em todos os horizontes).

| Família | 1 | 10 | 50 | 100 | 200 | Ponto final em 200 |
|---|---:|---:|---:|---:|---:|---:|
| persistencia | 3.234e-02 | 1.920e-01 | 3.716e-01 | 3.824e-01 | 3.878e-01 | 3.960e-01 |
| arx | 9.793e-06 | 7.255e-03 | 8.040e-02 | 1.051e-01 | 1.242e-01 | 1.442e-01 |
| narx_completo | 6.113e-11 | 1.046e-10 | 1.832e-10 | 2.408e-10 | 4.601e-10 | 7.811e-10 |
| frols | 3.805e-07 | 4.044e-06 | 1.103e-05 | 1.508e-05 | 1.934e-05 | 2.405e-05 |
| narx_se | 7.539e-07 | 4.540e-06 | 7.527e-06 | 8.970e-06 | 1.103e-05 | 1.342e-05 |
| mamba3 | 9.490e-04 | 6.091e-03 | 1.582e-02 | 2.154e-02 | 2.816e-02 | 3.604e-02 |
| gru | 4.701e-04 | 6.662e-04 | 8.957e-04 | 1.090e-03 | 1.367e-03 | 1.799e-03 |
| mamba1 | 8.785e-03 | 9.583e-03 | 1.196e-02 | 1.353e-02 | 1.501e-02 | 1.649e-02 |

## Replicação das famílias originais (descritiva; não muda H1–H3)

- H1 (mamba3, referência: medida (igual à saída sem ruído: cenário sem ruído)): NRMSE médio de 6.17 % contra o limiar de 10 %; satisfeito.
- Regra do H3 (confiança 0.9500): não satisfeita; vereditos {'narx_completo': 'b_menor', 'gru': 'b_menor'}.
- H2 (sem custo): mamba3 − narx_completo = 1.708e-02 m, intervalo de 95%: 8.538e-03 a 2.716e-02; sinal positivo (tradicional melhor); veredito b_menor.
