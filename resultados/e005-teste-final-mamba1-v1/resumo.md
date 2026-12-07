# Teste final, leitura adicional só para o Mamba-1: E005

Uso 2 do teste final, em 2026-12-06T18:14:10.773219-03:00. Seleção: `e005-selecao-pos-teste-v1.json`.

Natureza: exploratória e descritiva; leitura adicional do teste final só para o Mamba-1, posterior a todos os resultados (nota de 06/12/2026 no adendo pós-teste); não muda H1, H2 nem H3. Desvio declarado da decisão 5 do pré-registro e da seção 1 do adendo de 02/12; registro em `planejamento/adendo-pos-teste-2026-12-02.md (nota de 06/12/2026, 18h10)`.

Só o Mamba-1 foi simulado. As linhas das outras famílias são as de 29/11 (`resultados/e005-teste-final-v1`), refeitas das previsões gravadas e conferidas com as publicadas (45 valores).

RMSE da trajetória de 50 passos contra a medição, em m. Redes: média das sementes.

| Família | Membros | RMSE [m] | Leitura |
|---|---:|---:|---|
| persistencia | 1 | 3.691e-01 | 29/11 |
| arx | 1 | 7.958e-02 | 29/11 |
| narx_completo | 1 | 1.258e-09 | 29/11 |
| frols | 1 | 1.447e-05 | 29/11 |
| narx_se | 1 | 1.054e-05 | 29/11 |
| mamba3 | 5 | 1.693e-02 | 29/11 |
| gru | 5 | 1.460e-03 | 29/11 |
| mamba1 | 5 | 1.256e-02 | 06/12 (adicional) |

Mamba-1: intervalo de 95 % de 2.168e-03 a 3.164e-02 m; por semente: 1: 3.285e-03, 2: 3.096e-03, 3: 2.990e-03, 4: 3.121e-03, 5: 5.029e-02; NRMSE médio de 4.54 %; 0 membro(s) divergente(s).

Diferenças pareadas de RMSE (a − b), em m, intervalo de 95 % (bootstrap de 10000 reamostragens de trajetórias e sementes, semente 20261129):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba1 | narx_completo | 1.256e-02 | 2.168e-03 a 3.164e-02 | b_menor |
| mamba3 | mamba1 | 4.375e-03 | -1.671e-02 a 1.991e-02 | equivalentes |
| gru | mamba1 | -1.110e-02 | -3.020e-02 a -1.366e-03 | a_menor |
