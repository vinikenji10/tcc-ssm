# Tradicionais v2: E007 (completo)

Escolha pela validação (50 passos, contra a medição). Melhor tradicional: **narx_se**. Tempo total de relógio: 44.1 s (3 processo(s) x 2 thread(s) de BLAS).

| Família | Escolhido | Variante | Parâmetros | RMSE validação [m] | Candidatos | Descartados | Tempo somado [s] | Pico de memória [GiB] |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ARX | ARX(16,32) [medido] | medido | 49 | 3.718830e-03 | 70 | 4 | 1.8 | 0.11 |
| NARX completo | NARX(2,2) grau 4 [medido] | medido | 70 | 3.170055e-03 | 42 | 16 | 69.4 | 3.38 |
| FROLS | FROLS 30 termos (dic. 10,3) [medido] | medido | 30 | 4.723679e-04 | 90 | 14 | 36.1 | 2.72 |
| NARX-SE | NARX-SE 30 termos (dic. 10,3) [medido] | medido | 30 | 3.099120e-04 | 2 | 0 | 2.3 | 0.16 |
