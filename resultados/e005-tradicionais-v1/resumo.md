# Tradicionais v2: E005 (completo)

Escolha pela validação (50 passos, contra a medição). Melhor tradicional: **narx_completo**. Tempo total de relógio: 69.5 s (3 processo(s) x 2 thread(s) de BLAS).

| Família | Escolhido | Variante | Parâmetros | RMSE validação [m] | Candidatos | Descartados | Tempo somado [s] | Pico de memória [GiB] |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ARX | ARX(32,8) [medido] | medido | 41 | 8.789224e-02 | 70 | 0 | 1.9 | 0.10 |
| NARX completo | NARX(8,8) grau 3 [medido] | medido | 969 | 2.541950e-10 | 42 | 14 | 152.3 | 2.83 |
| FROLS | FROLS 15 termos (dic. 6,4) [medido] | medido | 15 | 1.160665e-05 | 72 | 0 | 30.0 | 2.27 |
| NARX-SE | NARX-SE 15 termos (dic. 6,4) [medido] | medido | 15 | 8.629007e-06 | 2 | 0 | 0.6 | 0.10 |
