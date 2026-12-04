# Teste novo pós-teste: E008b

Natureza: exploratória pós-teste; não muda H1–H3.

Leitura 1 do teste novo (semente 20261204), em 2026-12-04T12:16:51.206650-03:00. Seleção congelada: `e008b-selecao-pos-teste-v1.json`. Melhor tradicional congelado: `narx_se`.
Nenhum uso anterior do teste novo.

## Protocolo: 20 trajetórias, 109 origens por trajetória, horizontes 1, 10, 50

RMSE da trajetória de 50 passos, em m; intervalo de 95% por bootstrap (10000 reamostragens de trajetórias e sementes).

| Família | Papel | Membros | RMSE (medição) | Intervalo | RMSE (sem ruído) | Divergência |
|---|---|---:|---:|---|---:|---|
| persistencia | persistencia | 1 | 2.121e-01 | 2.071e-01 a 2.169e-01 | 2.119e-01 | 0 membro(s) |
| arx | tradicional | 1 | 3.636e-02 | 3.506e-02 a 3.759e-02 | 3.473e-02 | 0 membro(s) |
| narx_completo | tradicional | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | infinito (divergência) | 1 membro(s) |
| frols | tradicional | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | infinito (divergência) | 1 membro(s) |
| narx_se | tradicional | 1 | infinito (divergência) | infinito (divergência) a infinito (divergência) | infinito (divergência) | 1 membro(s) |
| mamba3 | rede | 5 | 2.050e-02 | 1.849e-02 a 2.256e-02 | 1.736e-02 | 0 membro(s) |
| gru | rede | 5 | 1.232e-02 | 1.205e-02 a 1.260e-02 | 5.654e-03 | 0 membro(s) |
| mamba1 | rede | 5 | 1.701e-02 | 1.610e-02 a 1.799e-02 | 1.305e-02 | 0 membro(s) |

Comparações (95%, contra a medição):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba3 | narx_se | −infinito | −infinito a −infinito | a_menor (H3) |
| gru | narx_se | −infinito | −infinito a −infinito | a_menor |
| mamba1 | narx_se | −infinito | −infinito a −infinito | a_menor |
| mamba3 | gru | 8.188e-03 | 6.212e-03 a 1.021e-02 | b_menor (H3) |
| mamba3 | mamba1 | 3.490e-03 | 1.376e-03 a 5.682e-03 | b_menor |
| gru | mamba1 | -4.698e-03 | -5.598e-03 a -3.898e-03 | a_menor |

## Horizonte longo (descritivo): 100 origens por trajetória

RMSE da trajetória contra a medição até cada horizonte (em passos), em m (média entre as sementes; divergência nos 200 passos vale infinito em todos os horizontes).

| Família | 1 | 10 | 50 | 100 | 200 | Ponto final em 200 |
|---|---:|---:|---:|---:|---:|---:|
| persistencia | 2.177e-02 | 8.714e-02 | 2.126e-01 | 2.126e-01 | 2.154e-01 | 2.169e-01 |
| arx | 1.414e-02 | 2.142e-02 | 3.670e-02 | 4.067e-02 | 4.239e-02 | 4.410e-02 |
| narx_completo | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) |
| frols | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) |
| narx_se | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) | infinito (divergência) |
| mamba3 | 1.324e-02 | 1.612e-02 | 2.057e-02 | 2.168e-02 | 2.222e-02 | 2.288e-02 |
| gru | 1.196e-02 | 1.205e-02 | 1.234e-02 | 1.244e-02 | 1.245e-02 | 1.259e-02 |
| mamba1 | 1.293e-02 | 1.471e-02 | 1.705e-02 | 1.778e-02 | 1.818e-02 | 1.882e-02 |

## Replicação das famílias originais (descritiva; não muda H1–H3)

- H1 (mamba3, referência: sem_ruido): NRMSE médio de 11.33 % contra o limiar de 10 %; não satisfeito (no original, H1 só relatado neste cenário).
- Regra do H3 (confiança 0.9500): não satisfeita; vereditos {'narx_se': 'a_menor', 'gru': 'b_menor'}.
