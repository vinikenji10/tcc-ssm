---
tipo: experimento
id: E005
status: teste-lido
data_inicio: 2026-11-28
atualizado: 2026-11-29
tags: [tcc, experimento, duffing, protocolo-v2, h2]
---

# E005 — Duffing sem ruído, no protocolo v2

**Situação em 29/11/2026, noite:** **teste final lido uma vez** às 16h51 (fila v4, código 0, "Leitura 1, nenhum uso anterior"), depois do portão G4 (`4d8c7a7`); resultados no commit local `82aab45` (sem push). **H2 sustentada; H1 sustentada.** Seleção congelada às 01h56 de 29/11 (`0a5cde4`). Preparado e executado com apoio do assistente; o grupo ainda deve revisar o código e o pré-registro. Vereditos de todos os cenários em [[Resultados e vereditos]].

- **Identificador:** E005.
- **Data e responsável:** dados gerados em 28/11/2026 às 18h10, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** teste lido (29/11, 16h51); H2 e H1 sustentadas.
- **Pergunta:** numa planta cuja classe de modelos tradicionais é a certa (polinômio) e sem ruído, o melhor método tradicional é mais exato e muito mais barato que o Mamba-3?
- **Hipótese que atende:** **H2, confirmatório** (o melhor tradicional tem RMSE menor que o Mamba-3 e custo de ajuste ao menos 100 vezes menor). O custo vem do [[E010 - Custo computacional]], com a definição da Emenda 3 (item 6): relógio do procedimento completo de escolha do Mamba-3 contra o relógio da execução tradicional inteira do E005. Também entra em H1 (NRMSE de 50 passos do Mamba-3 ≤ 10 %). Para **H3 é descritivo** (95 %, como está na seleção congelada).
- **Protocolo de referência:** [[Protocolo comum]], parte do protocolo v2 (`planejamento/pre-registro-a3.md`).
- **Mudança em relação ao [[E003 - Duffing]]:** dados novos com semente nova; teste final reservado e lido uma única vez; 20 trajetórias de teste (eram 5); tradicionais fortes (ARX, NARX completo, FROLS, NARX por erro de simulação, com estado inicial `medido` ou `janela`); GRU como segunda rede; Mamba-3 com perda de um passo e de vários passos; cinco sementes; intervalos por bootstrap.

## Desenho resumido (do pré-registro, seção 3.1)

| Item | Valor |
|---|---|
| Planta | `m p'' + c p' + k p + k3 p³ = u`; m = 1 kg, c = 0,4 N·s/m, k = 4 N/m, k3 = 20 N/m³; amostragem de 0,05 s; RK4 com 10 subpassos, segurador de ordem zero |
| Excitação | APRBS: patamares de 5 a 40 amostras, amplitude uniforme em ±2 N |
| Dados | 20 trajetórias de treino, 5 de validação e 20 de teste final, de 2.048 entradas; semente 20261121 |
| Ruído | nenhum |
| Origens | `t = 256`, a cada 16 amostras, 50 passos: 545 na validação e 2.180 no teste |
| Contrato | cada modelo recebe 256 medições e 256 entradas passadas, mais as 50 entradas futuras; nenhuma medição posterior à origem |
| Escolha | RMSE da trajetória de 50 passos na validação, igual para todas as famílias |
| Tradicionais | grades do pré-registro, seções 5.1 a 5.4; teto de 2.000 termos (decisão 1) |
| Redes | Mamba-3 (34.949 parâmetros no E004) e GRU (35.087); 6 configurações (3 taxas × 2 perdas); sementes 1 e 2 na busca e 3, 4 e 5 na configuração escolhida (decisão 4) |
| Incerteza | bootstrap por trajetória, 10.000 reamostragens, semente 20261129 |

- **Dados e separação dos conjuntos:** divisão por trajetória antes de qualquer janela. O teste final fica em `teste-final/`, dentro da pasta de dados, e só é aberto por `avaliar_teste_final.py`, depois da seleção congelada e em commit (portão G4).
- **Implementação e commit:** código no commit local `fbc1d9a` (ramo `a3-ensaios`, ainda sem push); pré-registro no commit `7370a66`; seleção congelada no commit `0a5cde4`.
- **Hardware e regime:** PC com RTX 4060 de 8 GB; tradicionais na CPU e redes na GPU ao mesmo tempo; até 3 treinos simultâneos dentro de cada tarefa da fila.
- **Critério de escolha na validação:** RMSE de 50 passos; desempate pelo menor número de parâmetros.

## Situação em 29/11

| Etapa | Situação |
|---|---|
| Dados | gerados uma vez, 28/11 às 18h10: `resultados/e005-dados-v1` (manifesto com SHA-256) |
| Tradicionais (CPU) | concluídos em 28/11: 69,5 s de relógio para a grade inteira (`resultados/e005-tradicionais-v1`) |
| GRU (GPU) | concluída às 22h47 de 28/11, em 31 min, código 0 (15 treinos): `resultados/e005-gru-v1` |
| Mamba-3 (GPU) | concluído às 01h56 de 29/11, em 3 h 09 min, código 0 (15 treinos): `resultados/e005-mamba3-v1` |
| Seleção congelada | 01h56 de 29/11, código 0: `resultados/e005-selecao-v1.json`, 7 famílias, melhor tradicional NARX completo, H3 descritivo a 95 %. Em commit (`0a5cde4`) |
| Custo ([[E010 - Custo computacional]]) | registros e medição dedicada feitos em 29/11 às 06h31 |
| Teste final | **lido uma vez** em 29/11 às 16h51 (fila v4, código 0): `resultados/e005-teste-final-v1`; commit `82aab45` |

## Escolhas na validação (observado; não decidem H2 nem H1)

RMSE da simulação de 50 passos contra a medição, na validação (545 origens), em metros. Nas redes, média das 5 sementes. Fontes: `resultados/e005-selecao-v1.json` e `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.

| Família | Escolha | Nota de validação |
|---|---|---:|
| Persistência | referência, não compete | 0,383 |
| ARX | ARX(32,8), `medido`, 41 parâmetros | 8,79 × 10⁻² |
| **NARX completo (melhor tradicional, decisão 2)** | NARX(8,8) grau 3, `medido`, 969 parâmetros | 2,54 × 10⁻¹⁰ |
| FROLS | 15 termos (dicionário 6,4), `medido` | 1,16 × 10⁻⁵ |
| NARX-SE | 15 termos (dicionário 6,4), `medido` | 8,63 × 10⁻⁶ |
| GRU | `lr3e-3-multi_step` | 9,91 × 10⁻⁴ |
| Mamba-3 | `lr1e-2-one_step` | 1,746 × 10⁻² |

- **Mamba-3:** as sementes 1 e 2 deram 7,56 × 10⁻³ m em média; as sementes 3, 4 e 5 foram bem piores (0,0140, 0,0243 e 0,0339 m), e as duas últimas pararam pela validação nas épocas 130 e 180. Os 6 treinos de vários passos foram até o máximo de 300 épocas (cerca de 1 h cada). Sensibilidade à semente; descritivo.
- **Taxa na borda:** a taxa escolhida do Mamba-3 (1 × 10⁻²) está na borda da grade. Pelo pré-registro, isso é registrado como limitação, sem extensão da grade.
- No E005 (sem ruído, classe polinomial certa), o NARX completo de grau 3 fica no nível do arredondamento numérico, como no E003.
- A seleção registra que só `avaliar_teste_final.py` mudou depois da execução dos tradicionais (as correções da revisão do código de leitura).

**Custo registrado (E010, parte do H2):** razão de relógio Mamba-3/tradicional de **163,0** contra a execução tradicional inteira (o critério da Emenda 3, item 6) e de 177,6 contra só o NARX completo (descritiva). As duas passam de 100. A definição foi aprovada quando os dois números já eram conhecidos (veja [[Decisoes e propostas]]). Com o RMSE do teste (abaixo), **H2 ficou sustentada**.

## Onde estarão os resultados

- Execuções: `resultados/e005-tradicionais-v1`, `resultados/e005-gru-v1` e `resultados/e005-mamba3-v1`.
- Registro da fila: `resultados/fila-a3-v2/estado.jsonl` e os logs de cada tarefa (os logs dos tradicionais ficaram em `resultados/fila-a3-v1/`).
- Seleção congelada: `resultados/e005-selecao-v1.json`. Custo: `resultados/e010-registros-e005-v1` e `resultados/e010-medicoes-e005-v1`. Teste final: `resultados/e005-teste-final-v1` (nomes do roteiro de 28/11, `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`).

## Resultado (teste final, observado)

Leitura 1, em 29/11/2026 às 16h51; nenhum uso anterior. RMSE da trajetória de 50 passos contra a medição (igual à saída sem ruído), 2.180 origens; intervalos de 95 % por bootstrap. Fonte: `resultados/e005-teste-final-v1/resumo.md`.

| Família | RMSE no teste [m] | Intervalo de 95 % [m] |
|---|---:|---|
| Persistência (não compete) | 0,369 | 0,360 a 0,378 |
| ARX | 7,96 × 10⁻² | 7,44 × 10⁻² a 8,56 × 10⁻² |
| **NARX completo (melhor tradicional)** | 1,26 × 10⁻⁹ | 1,38 × 10⁻¹⁰ a 2,17 × 10⁻⁹ |
| FROLS | 1,45 × 10⁻⁵ | 9,68 × 10⁻⁶ a 2,07 × 10⁻⁵ |
| NARX-SE | 1,05 × 10⁻⁵ | 6,27 × 10⁻⁶ a 1,57 × 10⁻⁵ |
| GRU | 1,46 × 10⁻³ | 7,46 × 10⁻⁴ a 2,37 × 10⁻³ |
| Mamba-3 | 1,69 × 10⁻² | 8,28 × 10⁻³ a 2,64 × 10⁻² |

- **H2: sustentada.** Mamba-3 − NARX completo = 1,69 × 10⁻² m, intervalo de 95 % [8,28 × 10⁻³; 2,64 × 10⁻²] m, acima de zero; razão de custo de relógio de 163,0 (critério ≥ 100; Emenda 3, item 6).
- **H1: sustentada.** NRMSE médio do Mamba-3 de 6,12 % (limiar 10 %), sem valor não finito; por semente: 3,66 / 2,45 / 4,86 / 8,21 / 11,40 %. A semente 5 passou de 10 %; o critério é a média (`h1.json`).
- **H3 (descritivo, 95 %):** não sustentada; Mamba-3 − GRU = 1,55 × 10⁻² m [7,30 × 10⁻³; 2,45 × 10⁻²].
- Nenhuma família divergiu.

## Interpretação e limites

**Leitura:** na planta polinomial sem ruído, o NARX completo de grau 3 fica no nível do arredondamento, como no E003, e a vantagem dos tradicionais é de várias ordens de grandeza, com custo 163 vezes menor. A GRU também fica uma ordem de grandeza à frente do Mamba-3. As sementes 3 a 5 do Mamba-3, piores na validação, aparecem de novo no teste (NRMSE de 4,9 a 11,4 %): sensibilidade à semente.

Limites: uma planta simulada, polinomial por construção; a classe NARX contém a estrutura certa, o que favorece os tradicionais; o tempo de relógio do custo sofre influência da carga do PC (as redes rodaram com 3 treinos ao mesmo tempo e os tradicionais na CPU em paralelo); taxa do Mamba-3 na borda da grade; a definição do custo foi aprovada com os tempos já conhecidos.

## Próximo passo

Conferir os números do relatório 3 contra `resultados/e005-teste-final-v1`. Vereditos de todos os cenários em [[Resultados e vereditos]].
