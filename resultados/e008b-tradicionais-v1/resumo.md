# Tradicionais v2: E008b (completo)

Escolha pela validação (50 passos, contra a medição). Melhor tradicional: **narx_se**. Tempo total de relógio: 113.7 s (3 processo(s) x 2 thread(s) de BLAS).

| Família | Escolhido | Variante | Parâmetros | RMSE validação [m] | Candidatos | Descartados | Tempo somado [s] | Pico de memória [GiB] |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ARX | ARX(8,4) [medido] | medido | 13 | 3.521309e-02 | 50 | 0 | 1.1 | 0.08 |
| NARX completo | NARX(10,10) grau 3 [medido] | medido | 1771 | 2.302927e-02 | 42 | 1 | 189.5 | 2.83 |
| FROLS | FROLS 50 termos (dic. 10,3) [medido] | medido | 50 | 2.242202e-02 | 90 | 0 | 40.9 | 2.27 |
| NARX-SE | NARX-SE 50 termos (dic. 10,3) [medido] | medido | 50 | 2.050661e-02 | 2 | 0 | 30.4 | 0.24 |
