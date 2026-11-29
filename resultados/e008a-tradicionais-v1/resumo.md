# Tradicionais v2: E008a (completo)

Escolha pela validação (50 passos, contra a medição). Melhor tradicional: **narx_se**. Tempo total de relógio: 67.4 s (3 processo(s) x 2 thread(s) de BLAS).

| Família | Escolhido | Variante | Parâmetros | RMSE validação [m] | Candidatos | Descartados | Tempo somado [s] | Pico de memória [GiB] |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ARX | ARX(32,24) [medido] | medido | 57 | 5.485212e-02 | 98 | 0 | 3.3 | 0.11 |
| NARX completo | NARX(12,12) grau 2 [medido] | medido | 325 | 5.551011e-02 | 42 | 1 | 138.4 | 2.83 |
| FROLS | FROLS 25 termos (dic. 10,3) [medido] | medido | 25 | 4.645227e-02 | 90 | 0 | 37.3 | 2.27 |
| NARX-SE | NARX-SE 25 termos (dic. 10,3) [medido] | medido | 25 | 4.334282e-02 | 2 | 0 | 1.2 | 0.13 |
