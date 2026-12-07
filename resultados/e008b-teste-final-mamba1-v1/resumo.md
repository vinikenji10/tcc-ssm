# Teste final, leitura adicional só para o Mamba-1: E008b

Uso 2 do teste final, em 2026-12-06T18:15:08.974747-03:00. Seleção: `e008b-selecao-pos-teste-v1.json`.

Natureza: exploratória e descritiva; leitura adicional do teste final só para o Mamba-1, posterior a todos os resultados (nota de 06/12/2026 no adendo pós-teste); não muda H1, H2 nem H3. Desvio declarado da decisão 5 do pré-registro e da seção 1 do adendo de 02/12; registro em `planejamento/adendo-pos-teste-2026-12-02.md (nota de 06/12/2026, 18h10)`.

Só o Mamba-1 foi simulado. As linhas das outras famílias são as de 29/11 (`resultados/e008b-teste-final-v1`), refeitas das previsões gravadas e conferidas com as publicadas (45 valores).

RMSE da trajetória de 50 passos contra a medição, em m. Redes: média das sementes.

| Família | Membros | RMSE [m] | Leitura |
|---|---:|---:|---|
| persistencia | 1 | 2.120e-01 | 29/11 |
| arx | 1 | 3.633e-02 | 29/11 |
| narx_completo | 1 | infinito (divergência) | 29/11 |
| frols | 1 | infinito (divergência) | 29/11 |
| narx_se | 1 | infinito (divergência) | 29/11 |
| mamba3 | 5 | 1.962e-02 | 29/11 |
| gru | 5 | 1.207e-02 | 29/11 |
| mamba1 | 5 | 1.627e-02 | 06/12 (adicional) |

Mamba-1: intervalo de 95 % de 1.534e-02 a 1.709e-02 m; por semente: 1: 1.651e-02, 2: 1.515e-02, 3: 1.691e-02, 4: 1.708e-02, 5: 1.568e-02; NRMSE médio de 10.49 %; 0 membro(s) divergente(s).

Contra a saída sem ruído: 1.203e-02 m (1.075e-02 a 1.311e-02); NRMSE médio de 7.77 %.

Diferenças pareadas de RMSE (a − b), em m, intervalo de 95 % (bootstrap de 10000 reamostragens de trajetórias e sementes, semente 20261129):

| a | b | a − b [m] | Intervalo [m] | Veredito |
|---|---|---:|---|---|
| mamba1 | narx_se | −infinito | −infinito a −infinito | a_menor |
| mamba3 | mamba1 | 3.353e-03 | 1.303e-03 a 5.612e-03 | b_menor |
| gru | mamba1 | -4.204e-03 | -4.895e-03 a -3.388e-03 | a_menor |
