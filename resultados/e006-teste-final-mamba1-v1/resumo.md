# Teste final, leitura adicional só para o Mamba-1: E006

Uso 2 do teste final, em 2026-12-06T18:14:23.860374-03:00. Seleção: `e006-selecao-pos-teste-v1.json`.

Natureza: exploratória e descritiva; leitura adicional do teste final só para o Mamba-1, posterior a todos os resultados (nota de 06/12/2026 no adendo pós-teste); não muda H1, H2 nem H3. Desvio declarado da decisão 5 do pré-registro e da seção 1 do adendo de 02/12; registro em `planejamento/adendo-pos-teste-2026-12-02.md (nota de 06/12/2026, 18h10)`.

Só o Mamba-1 foi simulado. As linhas das outras famílias são as de 29/11 (`resultados/e006-teste-final-v1`), refeitas das previsões gravadas e conferidas com as publicadas (45 valores).

RMSE da trajetória de 50 passos contra a medição, em m. Redes: média das sementes.

| Família | Membros | RMSE [m] | Leitura |
|---|---:|---:|---|
| persistencia | 1 | 3.705e-01 | 29/11 |
| arx | 1 | 9.624e-02 | 29/11 |
| narx_completo | 1 | infinito (divergência) | 29/11 |
| frols | 1 | 2.546e-02 | 29/11 |
| narx_se | 1 | 2.010e-02 | 29/11 |
| mamba3 | 5 | 2.305e-02 | 29/11 |
| gru | 5 | 2.053e-02 | 29/11 |
| mamba1 | 5 | 2.225e-02 | 06/12 (adicional) |

Mamba-1: intervalo de 95 % de 2.175e-02 a 2.295e-02 m; por semente: 1: 2.181e-02, 2: 2.284e-02, 3: 2.222e-02, 4: 2.229e-02, 5: 2.207e-02; NRMSE médio de 8.02 %; 0 membro(s) divergente(s).

Contra a saída sem ruído: 9.752e-03 m (8.702e-03 a 1.123e-02); NRMSE médio de 3.52 %.

Diferenças pareadas de RMSE (a − b), em m, intervalo de 95 % (bootstrap de 10000 reamostragens de trajetórias e sementes, semente 20261129):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba1 | narx_se | 2.146e-03 | 1.705e-03 a 2.831e-03 | b_menor |
| mamba3 | mamba1 | 8.039e-04 | 1.751e-04 a 1.528e-03 | b_menor |
| gru | mamba1 | -1.721e-03 | -2.097e-03 a -1.401e-03 | a_menor |
