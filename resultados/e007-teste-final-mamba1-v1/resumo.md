# Teste final, leitura adicional só para o Mamba-1: E007

Uso 2 do teste final, em 2026-12-06T18:14:40.184898-03:00. Seleção: `e007-selecao-pos-teste-v1.json`.

Natureza: exploratória e descritiva; leitura adicional do teste final só para o Mamba-1, posterior a todos os resultados (nota de 06/12/2026 no adendo pós-teste); não muda H1, H2 nem H3. Desvio declarado da decisão 5 do pré-registro e da seção 1 do adendo de 02/12; registro em `planejamento/adendo-pos-teste-2026-12-02.md (nota de 06/12/2026, 18h10)`.

Só o Mamba-1 foi simulado. As linhas das outras famílias são as de 29/11 (`resultados/e007-teste-final-v1`), refeitas das previsões gravadas e conferidas com as publicadas (45 valores).

RMSE da trajetória de 50 passos contra a medição, em mV. Redes: média das sementes.

| Família | Membros | RMSE [mV] | Leitura |
|---|---:|---:|---|
| persistencia | 1 | 7.510e+01 | 29/11 |
| arx | 1 | 8.885e+00 | 29/11 |
| narx_completo | 1 | 3.333e+00 | 29/11 |
| frols | 1 | 6.586e-01 | 29/11 |
| narx_se | 1 | 4.736e-01 | 29/11 |
| mamba3 | 5 | 2.923e+00 | 29/11 |
| gru | 5 | 1.066e+00 | 29/11 |
| mamba1 | 5 | 2.015e+00 | 06/12 (adicional) |

Mamba-1: intervalo de 95 % de 6.374e-01 a 3.127e+00 mV; por semente: 1: 1.741e+00, 2: 2.176e+00, 3: 2.086e+00, 4: 1.919e+00, 5: 2.155e+00; NRMSE médio de 3.78 %; 0 membro(s) divergente(s).

Diferenças pareadas de RMSE (a − b), em mV, intervalo de 95 % (bootstrap de 10000 reamostragens de trajetórias e sementes, semente 20261129):

| a | b | a − b [mV] | Intervalo [mV] | Veredito |
|---|---|---:|---|---|
| mamba1 | narx_se | 1.542e+00 | 2.868e-01 a 2.539e+00 | b_menor |
| mamba3 | mamba1 | 9.081e-01 | 6.174e-01 a 1.279e+00 | b_menor |
| gru | mamba1 | -9.498e-01 | -1.518e+00 a -2.543e-01 | a_menor |
