---
tipo: experimento
id: E008
status: teste-lido
data_inicio: 2026-11-29
atualizado: 2026-11-29
tags: [tcc, experimento, saturacao, atrito, nao-polinomial, protocolo-v2, h3]
---

# E008 — saturação e atrito (não linearidade não polinomial)

**Situação em 29/11/2026, noite:** os dois cenários terminaram antes do limite de 23h59 e o **teste final foi lido uma vez em cada um** (E008a às 17h01, E008b às 17h02; fila v4, código 0, "Leitura 1, nenhum uso anterior"), depois do portão G4 (`4d8c7a7`); resultados no commit local `82aab45` (sem push). **E008a: H3 não sustentada (o Mamba-3 vence o NARX-SE, mas perde para a GRU); H1 sustentada.** E008b: descritivo. A Emenda 3 (opção A, `9c23ccf`) tirou o corte do E008. Preparado e executado com apoio do assistente; o grupo ainda deve revisar. Vereditos de todos os cenários em [[Resultados e vereditos]].

- **Identificador:** E008, com duas excitações: **E008a** (APRBS) e **E008b** (multisseno).
- **Data e responsável:** planta e configurações de 21/11/2026; dados gerados em 29/11/2026 às 09h54, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** E008a e E008b com seleção congelada (13h26 e 16h49 de 29/11) e teste lido (17h01 e 17h02).
- **Pergunta:** quando a não linearidade não é polinomial, o polinômio do NARX perde a vantagem de ter "a estrutura certa" e o Mamba-3 passa a vencer?
- **Hipótese que atende:** **E008a: H3, confirmatório** (e H1), com intervalos de 98,33 % (Bonferroni sobre três cenários, mantido pela Emenda 3, item 4). **E008b: descritivo.**
- **Protocolo de referência:** [[Protocolo comum]], protocolo v2, com a Emenda 3 (veja [[Decisoes e propostas]]).
- **Mudança em relação ao [[E006 - Duffing com ruido v2]]:** outra planta (sem termo cúbico), com saturação da entrada e atrito de Coulomb suavizado; E008b troca a excitação por multisseno.

## Desenho resumido (pré-registro, seção 3.2, e Emenda 1)

| Item | Valor |
|---|---|
| Planta | `m p'' = sat(u) − c p' − k p − Fc·tanh(p'/vε)`; `sat(u) = clip(u, −1,5 N, 1,5 N)`; m = 1 kg, c = 0,4 N·s/m, k = 4 N/m, Fc = 0,3 N, vε = 0,01 m/s; amostragem de 0,05 s; RK4 com 20 subpassos |
| E008a | APRBS do E005; semente de dados 20261122; ruído gaussiano branco de 0,025 m |
| E008b | multisseno de fase aleatória, harmônicos até cerca de 2 Hz, RMS igual ao da APRBS (2/√3 N); semente 20261123; ruído de 0,011 m |
| Ruído | 0,07 vezes o desvio-padrão da posição sem ruído do treino, calculado só com o treino, antes de qualquer ajuste (Emenda 1, item 3) |
| Dados | 20/5/20 trajetórias de 2.048 entradas em cada excitação |
| Hash da planta | `experimentos/plantas_v2.py` entra nos hashes da seleção congelada (Emenda 1, item 4) |

Convergência dos subpassos (`planejamento/registro-plantas-v2-2026-11-21.md`, seção 3): no E008a, com 20 subpassos o erro máximo de posição contra a referência de 640 subpassos é 5,7 × 10⁻⁷ m (com 10 subpassos seria 1,9 × 10⁻⁵ m).

- **Dados e separação dos conjuntos:** como no [[E005 - Duffing v2]]. O teste final fica em `teste-final/`, dentro da pasta de dados de cada cenário, e só é aberto por `avaliar_teste_final.py`, depois da seleção congelada e em commit.
- **Implementação e commit:** `experimentos/plantas_v2.py`, `experimentos/test_plantas_v2.py` (16 testes) e as duas configurações `config-saturacao-atrito-aprbs-v2.json` e `config-saturacao-atrito-multisseno-v2.json`, nos commits `17b585d` (Emenda 1) e `fbc1d9a`. Emenda 3 no commit `9c23ccf`.
- **Critério de escolha na validação:** o do E005.

## Situação em 29/11, noite

| Etapa | Situação |
|---|---|
| Planta, excitação, configurações, 16 testes | prontos e commitados |
| Regra de corte (seção 11) | **não se aplica** ao E008 (Emenda 3, item 1, aprovada às 9h50) |
| Dados | gerados **uma única vez** às 09h54, depois do commit da emenda (09h54m08s): `resultados/e008a-dados-v1` e `resultados/e008b-dados-v1` |
| Fila v3 | iniciada às 09h54 (`resultados/fila-a3-v3/fila.txt`; estado em `estado.jsonl`). Ordem: tradicionais do E008a e do E008b (CPU); GRU, Mamba-3 e congelamento do E008a; o mesmo do E008b |
| Tradicionais (CPU) | E008a concluído às 09h56 (68 s, código 0); E008b concluído às 09h57 (114 s, código 0) |
| E008a, GRU e Mamba-3 (GPU) | GRU concluída às 10h22 (25 min, 1.477 s, código 0); Mamba-3 concluído às 13h26 (3 h 04 min, 11.052 s, código 0) |
| E008a, seleção congelada | às 13h26 (`resultados/e008a-selecao-v1.json`, criada 13h26m44s); commit local `6c2e4f0` às 13h27 (sem push) |
| E008b, GRU e Mamba-3 (GPU) | GRU concluída às 13h56 (29,9 min, código 0); Mamba-3 concluído às 16h49 (2 h 53 min, código 0) |
| E008b, seleção congelada | às 16h49 (`resultados/e008b-selecao-v1.json`, código 0); **fila v3 vazia às 16h49**, antes do limite de 23h59; commit local `4d8c7a7` às 16h50 (portão G4) |
| Teste final | **lido uma vez** em cada cenário: E008a às 17h01, E008b às 17h02 (fila v4, código 0); `resultados/e008a-teste-final-v1` e `resultados/e008b-teste-final-v1`; commit `82aab45` |

## Escolhas na validação do E008a (observado, 29/11)

Nota de validação: RMSE da trajetória de 50 passos contra a medição, em m; redes, média das 5 sementes. Fonte: `resultados/e008a-selecao-v1.json` (conferida igual aos `selecao-validacao.json` de `e008a-tradicionais-v1`, `e008a-gru-v1` e `e008a-mamba3-v1`).

| Família | Escolha | Nota de validação [m] |
|---|---|---:|
| Persistência | (relatada, não compete) | 0,499087 |
| ARX | ARX(32,24), `medido` (na borda da grade estendida) | 5,4852 × 10⁻² |
| NARX completo | NARX(12,12) grau 2, `medido` (posto 291 em 325 colunas) | 5,5510 × 10⁻² |
| FROLS | 25 termos, dicionário (10,3), `medido` | 4,6452 × 10⁻² |
| NARX-SE | 25 termos, dicionário (10,3), `medido` — **melhor tradicional** | 4,3343 × 10⁻² |
| GRU | `lr3e-3-one_step` | 2,6343 × 10⁻² |
| Mamba-3 | `lr1e-3-one_step` (ponta de baixo da grade de taxa 1e-3/3e-3/1e-2) | 3,4432 × 10⁻² |

- **GRU, por semente:** 2,6099; 2,6247; 2,6450; 2,6511; 2,6405 (× 10⁻² m). Relógio de 25 min (1.477 s).
- **Mamba-3, por semente:** 3,5572; 3,2354; 3,2940; 3,6844; 3,4451 (× 10⁻² m). Nota da etapa 1 (sementes 1 e 2): 3,3963 × 10⁻² m. A semente 3 foi até o máximo de 1.000 épocas (melhor ponto na época 980); as outras pararam pela validação. Relógio de 3 h 04 min (11.052 s).
- **Seleção congelada:** melhor tradicional NARX-SE; H3 confirmatório, com 98,33 %; competidores do Mamba-3: o melhor tradicional e a GRU.
- **Leitura:** na validação, o E008a é o primeiro cenário em que as duas redes ficam abaixo do melhor tradicional (GRU < Mamba-3 < NARX-SE). **Isso é validação, não decide H3**: H3 no E008a só se lê no teste final, com as duas diferenças pareadas e intervalos de 98,33 %.
- **Ocorrências:** ARX na borda da grade estendida (borda 16, uma extensão, escolha na ordem 32); NARX completo com posto incompleto; 1 dos 42 candidatos do NARX completo descartado por divergência na validação; taxa do Mamba-3 na borda; os 12 treinos de vários passos foram até 300 épocas. Nenhum treino no teto de tempo, nenhuma perda não finita.
- **Custo (E010, só registros, descritivo):** tradicionais 67,44 s de relógio (3 processos × 2 threads); GRU 24,6 min; Mamba-3 3,07 h; razão Mamba-3/execução tradicional inteira de 163,9. O critério do H2 só vale no E005 (Emenda 3, item 6); no E008a o custo é só descritivo (`resultados/e010-registros-e008a-v1/custo-registros.md`).
- **Registros:** `resultados/fila-a3-v3/e008a-gru.log`, `e008a-mamba3.log`, `congelar-e008a.log`; commit local `6c2e4f0`.

## Escolhas na validação do E008b (observado, 29/11; descritivo)

Fonte: `resultados/e008b-selecao-v1.json`. Mesma nota de validação do E008a, em m.

| Família | Escolha | Nota de validação [m] |
|---|---|---:|
| Persistência | (relatada, não compete) | 0,207 |
| ARX | ARX(8,4), `medido` | 3,52 × 10⁻² |
| NARX completo | NARX(10,10) grau 3, `medido` | 2,30 × 10⁻² |
| FROLS | 50 termos, dicionário (10,3), `medido` | 2,24 × 10⁻² |
| NARX-SE | 50 termos, dicionário (10,3), `medido` — **melhor tradicional** | 2,05 × 10⁻² |
| GRU | `lr1e-2-multi_step` (taxa na borda da grade) | 1,178 × 10⁻² |
| Mamba-3 | `lr3e-3-one_step` | 1,880 × 10⁻² |

H3 descritivo a 95 %. Custo (E010, descritivo): tradicionais 113,7 s, GRU 29,9 min, Mamba-3 2,89 h; razão Mamba-3/execução tradicional inteira de 91,5 (`resultados/e010-registros-e008b-v1/custo-registros.md`).

## Onde estarão os resultados

- Dados: `resultados/e008a-dados-v1` e `resultados/e008b-dados-v1` (manifesto com SHA-256).
- Execuções: `resultados/e008a-tradicionais-v1`, `resultados/e008a-gru-v1`, `resultados/e008a-mamba3-v1`, e o mesmo com `e008b`.
- Registro da fila: `resultados/fila-a3-v3/estado.jsonl` e os logs de cada tarefa.
- Seleções congeladas: `resultados/e008a-selecao-v1.json` e `resultados/e008b-selecao-v1.json`. Teste final: `resultados/e008a-teste-final-v1` e `resultados/e008b-teste-final-v1`, no mesmo padrão do E005 ao E007.

## Resultado (teste final, observado)

Leitura 1 em cada cenário, em 29/11/2026 (E008a às 17h01, E008b às 17h02); nenhum uso anterior. RMSE da trajetória de 50 passos contra a medição, em m; intervalos de 95 % por bootstrap. Fontes: `resultados/e008a-teste-final-v1/resumo.md` e `resultados/e008b-teste-final-v1/resumo.md`.

| Família | E008a [m] | Intervalo de 95 % | E008b [m] | Intervalo de 95 % |
|---|---:|---|---:|---|
| Persistência (não compete) | 0,494 | 0,469 a 0,518 | 0,212 | 0,206 a 0,218 |
| ARX | 5,81 × 10⁻² | 5,63 a 6,01 × 10⁻² | 3,63 × 10⁻² | 3,53 a 3,75 × 10⁻² |
| NARX completo | 5,92 × 10⁻² | 5,72 a 6,13 × 10⁻² | **divergiu** | - |
| FROLS | 4,74 × 10⁻² | 4,64 a 4,84 × 10⁻² | **divergiu** | - |
| NARX-SE (melhor tradicional) | 4,56 × 10⁻² | 4,46 a 4,70 × 10⁻² | **divergiu** | - |
| GRU | 2,69 × 10⁻² | 2,65 a 2,73 × 10⁻² | 1,21 × 10⁻² | 1,19 a 1,24 × 10⁻² |
| Mamba-3 | 3,58 × 10⁻² | 3,40 a 3,77 × 10⁻² | 1,96 × 10⁻² | 1,77 a 2,18 × 10⁻² |

**E008a (confirmatório):**
- **H3 neste cenário: não sustentada** (98,33 %). Mamba-3 − NARX-SE = −9,86 × 10⁻³ m [−1,23 × 10⁻²; −7,61 × 10⁻³]: **o Mamba-3 vence o melhor tradicional**. Mamba-3 − GRU = +8,94 × 10⁻³ m [6,83 × 10⁻³; 1,11 × 10⁻²]: **perde para a GRU**. H3 exige as duas vitórias.
- **H1: sustentada.** NRMSE médio do Mamba-3 contra a saída sem ruído de 7,06 % (sementes de 6,02 a 7,96 %), sem valor não finito.
- **Descritivo:** a GRU fica à frente do NARX-SE (−1,88 × 10⁻² m [−1,99 × 10⁻²; −1,78 × 10⁻²], 95 %). A ordem da validação (GRU < Mamba-3 < NARX-SE) se manteve no teste.

**E008b (descritivo, 95 %):**
- FROLS, NARX completo e NARX-SE **divergiram** no teste; o ARX é o único tradicional com erro finito. O veredito "Mamba-3 melhor que o NARX-SE" vem da divergência do NARX-SE, não de uma diferença finita.
- Mamba-3 − GRU = +7,56 × 10⁻³ m [5,63 × 10⁻³; 9,69 × 10⁻³]: a GRU fica à frente.
- NRMSE médio do Mamba-3 de 10,49 % (só relatado; H1 não se aplica ao E008b).

## Interpretação e limites

**Leitura:** é o único cenário confirmatório em que o Mamba-3 passa o melhor tradicional, como a pergunta do E008 previa para uma não linearidade não polinomial; mas a GRU, de porte parecido, passa os dois. Pelo critério pré-registrado, isso não sustenta H3. No multisseno, os três polinômios escolhidos na validação divergiram no teste, enquanto as redes não divergiram em nenhuma semente: robustez das redes nesta excitação, descritiva.

Limites: uma planta simulada; o E008b é só descritivo; taxa do Mamba-3 na borda no E008a e da GRU na borda no E008b; Bonferroni sobre três cenários.

## Próximo passo

Conferir os números do relatório 3 contra `resultados/e008a-teste-final-v1` e `resultados/e008b-teste-final-v1`. Vereditos de todos os cenários em [[Resultados e vereditos]].
