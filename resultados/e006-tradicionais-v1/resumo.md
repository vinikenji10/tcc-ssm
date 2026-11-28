# Tradicionais v2: E006 (completo)

Escolha pela validação (50 passos, contra a medição). Melhor tradicional: **narx_se**. Tempo total de relógio: 75.3 s (3 processo(s) x 2 thread(s) de BLAS).

| Família | Escolhido | Variante | Parâmetros | RMSE validação [m] | Candidatos | Descartados | Tempo somado [s] | Pico de memória [GiB] |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ARX | ARX(32,32) [medido] | medido | 65 | 1.008675e-01 | 98 | 0 | 3.2 | 0.11 |
| NARX completo | NARX(10,10) grau 3 [medido] | medido | 1771 | 2.736124e-02 | 42 | 1 | 159.3 | 2.83 |
| FROLS | FROLS 25 termos (dic. 10,3) [medido] | medido | 25 | 2.552347e-02 | 90 | 0 | 39.8 | 2.27 |
| NARX-SE | NARX-SE 25 termos (dic. 10,3) [janela] | janela | 25 | 1.988049e-02 | 2 | 0 | 1.2 | 0.13 |
