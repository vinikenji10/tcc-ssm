# Teste final, leitura adicional só para o Mamba-1: E008a

Uso 2 do teste final, em 2026-12-06T18:14:55.590680-03:00. Seleção: `e008a-selecao-pos-teste-v1.json`.

Natureza: exploratória e descritiva; leitura adicional do teste final só para o Mamba-1, posterior a todos os resultados (nota de 06/12/2026 no adendo pós-teste); não muda H1, H2 nem H3. Desvio declarado da decisão 5 do pré-registro e da seção 1 do adendo de 02/12; registro em `planejamento/adendo-pos-teste-2026-12-02.md (nota de 06/12/2026, 18h10)`.

Só o Mamba-1 foi simulado. As linhas das outras famílias são as de 29/11 (`resultados/e008a-teste-final-v1`), refeitas das previsões gravadas e conferidas com as publicadas (45 valores).

RMSE da trajetória de 50 passos contra a medição, em m. Redes: média das sementes.

| Família | Membros | RMSE [m] | Leitura |
|---|---:|---:|---|
| persistencia | 1 | 4.940e-01 | 29/11 |
| arx | 1 | 5.814e-02 | 29/11 |
| narx_completo | 1 | 5.920e-02 | 29/11 |
| frols | 1 | 4.741e-02 | 29/11 |
| narx_se | 1 | 4.564e-02 | 29/11 |
| mamba3 | 5 | 3.578e-02 | 29/11 |
| gru | 5 | 2.685e-02 | 29/11 |
| mamba1 | 5 | 3.045e-02 | 06/12 (adicional) |

Mamba-1: intervalo de 95 % de 2.988e-02 a 3.110e-02 m; por semente: 1: 3.112e-02, 2: 2.995e-02, 3: 3.074e-02, 4: 3.027e-02, 5: 3.015e-02; NRMSE médio de 8.38 %; 0 membro(s) divergente(s).

Contra a saída sem ruído: 1.750e-02 m (1.662e-02 a 1.846e-02); NRMSE médio de 4.83 %.

Diferenças pareadas de RMSE (a − b), em m, intervalo de 95 % (bootstrap de 10000 reamostragens de trajetórias e sementes, semente 20261129):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba1 | narx_se | -1.520e-02 | -1.637e-02 a -1.421e-02 | a_menor |
| mamba3 | mamba1 | 5.338e-03 | 3.545e-03 a 7.156e-03 | b_menor |
| gru | mamba1 | -3.601e-03 | -4.170e-03 a -3.098e-03 | a_menor |
