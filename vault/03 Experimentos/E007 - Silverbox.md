---
tipo: experimento
id: E007
status: teste-lido
data_inicio: 2026-11-21
atualizado: 2026-11-29
tags: [tcc, experimento, silverbox, dados-reais, protocolo-v2, h3]
---

# E007 — Silverbox (dados reais)

**Situação em 29/11/2026, noite:** **teste final lido uma vez** das 16h52 às 17h01 (fila v4, código 0, "Leitura 1, nenhum uso anterior"), depois do portão G4 (`4d8c7a7`); resultados no commit local `82aab45` (sem push). **H3 não sustentada neste cenário; H1 sustentada.** Seleção congelada às 06h29 de 29/11 (`0a5cde4`). Preparado com apoio do assistente; o grupo ainda deve revisar. Vereditos de todos os cenários em [[Resultados e vereditos]].

- **Identificador:** E007.
- **Data e responsável:** download e montagem em 21/11/2026, com apoio do assistente (download autorizado por Vinicius). Responsável do grupo: a combinar.
- **Situação:** teste lido (29/11, 16h52 a 17h01); H3 não sustentada, H1 sustentada.
- **Pergunta:** num circuito real que implementa um oscilador de Duffing, o Mamba-3 supera o melhor método tradicional e a GRU?
- **Hipótese que atende:** **camada B: H3, confirmatório** (98,33 %; e H1, com a medição como referência do erro). **Camada A: descritivo** (comparação com a literatura).
- **Protocolo de referência:** [[Protocolo comum]], protocolo v2, com a divisão própria do Silverbox.
- **Mudança em relação aos ensaios simulados:** dados reais, com ruído e dinâmica que a planta ideal não tem; sem saída sem ruído (a referência é a medição); divisão em segmentos dentro do registro.

## Desenho resumido (pré-registro, seção 3.3, Emendas 1 e 2)

| Item | Valor |
|---|---|
| Fonte | benchmark Silverbox (Wigren e Schoukens, ECC 2013); arquivo `SNLS80mV.mat`, `V1` = entrada, `V2` = saída; fs ≈ 610,35 Hz. Levantamento: `planejamento/levantamento-silverbox-2026-11-21.md` |
| Arquivos | `SilverboxFiles.zip`, 5.793.999 bytes, SHA-256 `2398dda5…592d8c`; `SNLS80mV.mat`, 2.097.520 bytes, SHA-256 `5c7413a5…8477ed4` (completos em `planejamento/registro-silverbox-2026-11-21.md`) |
| Onde ficam os dados | `dados-externos/silverbox/` e `dados-externos/silverbox/e007`, **fora do Git** (a página do benchmark não declara licença); só o script e os hashes entram no repositório |
| Treino e validação | segmentos de 2.048 amostras dentro de `[40650:105712]`: 24 de treino (realizações 1 a 6) e 4 de validação (realização 7); nenhum cruza a folga entre realizações |
| Teste, camada B (H3) | 28 segmentos (9 de multisseno e 19 da flecha completa), 3.052 origens, com o protocolo do E005 (256 medições, 50 passos); bootstrap por segmento |
| Teste, camada A (literatura) | simulação livre dos três testes oficiais inteiros (multisseno, flecha completa, flecha sem extrapolação), com 50 medições iniciais; RMSE em mV |
| Grupos de amplitude | janela "dentro" ou "fora" da faixa de |y| do treino; descritivo, sem bootstrap |
| Limite declarado | segmentos vizinhos do mesmo registro não são independentes; o intervalo tende a ser otimista (Emenda 2, item 9) |

## Situação em 29/11

| Etapa | Situação |
|---|---|
| Download, conversão e conferência estrutural | feitos em 21/11 (`planejamento/registro-silverbox-2026-11-21.md`). Índices oficiais conferem com o arquivo; nada foi corrigido |
| Sanidade na validação | ARX na realização 7 (simulação livre, 50 medições iniciais): 5,6 a 7,3 mV nas ordens com 2 a 4 atrasos de saída, mesma ordem de grandeza dos 6,95 mV publicados no multisseno. É validação, não teste |
| Cenário montado | `dados-externos/silverbox/e007` (fora do Git) |
| Tradicionais (CPU) | concluídos em 28/11: 44,1 s de relógio para a grade inteira (`resultados/e007-tradicionais-v1`) |
| GRU (GPU) | concluída às 02h22 de 29/11, em 26 min, código 0 (15 treinos): `resultados/e007-gru-v1` |
| Mamba-3 (GPU) | concluído às 06h29 de 29/11, em 4 h 07 min, código 0 (15 treinos): `resultados/e007-mamba3-v1`. Os 9 treinos de vários passos foram até o máximo de 300 épocas (cerca de 70 min cada) |
| Seleção congelada | 06h29 de 29/11, código 0: `resultados/e007-selecao-v1.json`, 7 famílias, melhor tradicional NARX-SE, H3 confirmatório a 98,33 %. Em commit (`0a5cde4`) |
| Custo ([[E010 - Custo computacional]]) | registros e medição dedicada feitos em 29/11; descritivos neste cenário |
| Teste final | **lido uma vez** em 29/11, das 16h52 às 17h01 (fila v4, código 0): `resultados/e007-teste-final-v1`; commit `82aab45` |

## Escolhas na validação (observado; não decidem H3 nem H1)

RMSE da simulação de 50 passos contra a medição, na validação (4 segmentos da realização 7), em **volts**. Nas redes, média das 5 sementes. O campo da seleção se chama `rmse_trajetoria_m` e o log escreve "m": é rótulo fixo do código; no Silverbox a saída é em volts. Fontes: `resultados/e007-selecao-v1.json` e `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.

| Família | Escolha | Nota de validação |
|---|---|---:|
| Persistência | referência, não compete | 7,69 × 10⁻² |
| ARX | ARX(16,32), `medido`, 49 parâmetros | 3,72 × 10⁻³ |
| NARX completo | NARX(2,2) grau 4, `medido`, 70 parâmetros | 3,17 × 10⁻³ |
| FROLS | 30 termos (dicionário 10,3), `medido` | 4,72 × 10⁻⁴ |
| **NARX-SE (melhor tradicional, decisão 2)** | 30 termos (dicionário 10,3), `medido` | 3,10 × 10⁻⁴ |
| GRU | `lr3e-3-one_step` | 3,61 × 10⁻⁴ |
| Mamba-3 | `lr1e-2-multi_step` | 1,511 × 10⁻³ |

- **Mamba-3:** sementes 1 e 2 com 1,454 × 10⁻³ V em média; sementes 3, 4 e 5 com 1,435 × 10⁻³, 1,732 × 10⁻³ e 1,481 × 10⁻³ V.
- **Taxa na borda:** a taxa escolhida do Mamba-3 (1 × 10⁻²) está na borda da grade. Pelo pré-registro, isso é registrado como limitação, sem extensão da grade.
- A seleção registra que só `avaliar_teste_final.py` mudou depois da execução dos tradicionais.
- Custo registrado (descritivo aqui): razão de relógio Mamba-3/tradicional de 336,6 contra a execução tradicional inteira (`resultados/e010-registros-e007-v1`).

A comparação do ARX com os números oficiais (6,95 / 14,2 / 6,58 mV, citados no levantamento, seção 7) só acontece na leitura única do teste, como verificação do carregador (Emenda 1, item 1).

## Onde estarão os resultados

`resultados/e007-tradicionais-v1`, `resultados/e007-gru-v1`, `resultados/e007-mamba3-v1`; seleção em `resultados/e007-selecao-v1.json`; custo em `resultados/e010-registros-e007-v1` e `resultados/e010-medicoes-e007-v1`; teste final em `resultados/e007-teste-final-v1` (nomes do roteiro de 28/11). O arquivo de dados não entra no Git.

## Resultado (teste final, observado)

Leitura 1, em 29/11/2026 às 16h52; nenhum uso anterior. Fonte: `resultados/e007-teste-final-v1/resumo.md`.

**Camada B (H3 e H1):** RMSE de 50 passos contra a medição, 28 segmentos, 3.052 origens, em **mV**; intervalos de 95 % por bootstrap por segmento.

| Família | RMSE no teste [mV] | Intervalo de 95 % [mV] |
|---|---:|---|
| Persistência (não compete) | 75,1 | 65,4 a 84,2 |
| ARX | 8,89 | 5,61 a 11,76 |
| NARX completo | 3,33 | 2,82 a 3,84 |
| FROLS | 0,659 | 0,479 a 0,837 |
| **NARX-SE (melhor tradicional)** | 0,474 | 0,347 a 0,603 |
| GRU | 1,07 | 0,382 a 1,67 |
| Mamba-3 | 2,92 | 1,64 a 4,10 |

- **H3 neste cenário: não sustentada** (98,33 %). Mamba-3 − NARX-SE = +2,45 mV [1,16; 3,75]; Mamba-3 − GRU = +1,86 mV [1,13; 2,66]. O Mamba-3 é pior que os dois.
- **H1: sustentada.** NRMSE médio do Mamba-3 contra a medição de 5,49 % (sementes de 4,96 a 5,95 %), sem valor não finito.
- **Descritivo (95 %):** GRU − NARX-SE = +0,59 mV [0,03; 1,08]; Mamba-3 e NARX completo equivalentes (−0,41 mV [−1,28; 0,38]).

**Camada A (descritivo):** simulação livre dos três testes oficiais, 50 medições iniciais, RMSE a partir da amostra 51, em mV.

| Família | Multisseno | Flecha completa | Flecha sem extrapolação |
|---|---:|---:|---:|
| Persistência | 99,29 | 53,53 | 43,06 |
| ARX | 7,15 | 14,87 | 6,67 |
| NARX completo | 4,35 | 4,67 | 3,36 |
| FROLS | 0,612 | 0,940 | 0,520 |
| **NARX-SE** | **0,337** | **0,640** | **0,375** |
| GRU | 0,434 | 1,746 | 0,403 |
| Mamba-3 | 2,976 | 6,920 | 3,450 |

- **Conferência do carregador (Emenda 1, item 1):** ARX com 7,15 / 14,87 / 6,67 mV, contra 6,95 / 14,2 / 6,58 mV citados no levantamento (seção 7). Mesma ordem de grandeza; o ARX daqui não é o mesmo modelo do artigo.
- **Grupos de amplitude (camada B, descritivo):** 2.988 janelas dentro e 64 fora da faixa do treino. Dentro / fora, em mV: NARX-SE 0,37 / 2,05; FROLS 0,51 / 2,90; GRU 0,42 / 6,78; Mamba-3 1,91 / 15,35; NARX completo 3,14 / 8,42; ARX 5,84 / 46,6.

## Interpretação e limites

**Leitura:** no circuito real, o NARX por erro de simulação é o melhor nas duas camadas e nos três testes oficiais; a GRU fica perto dele, e o Mamba-3 erra de seis a onze vezes mais que o NARX-SE. Fora da faixa de amplitude do treino, o erro das redes cresce mais que o dos polinômios esparsos, FROLS e NARX-SE (só 64 janelas; descritivo).

Limites: um único conjunto real; intervalo otimista por dependência entre segmentos; taxa do Mamba-3 na borda da grade; o grupo ainda precisa conferir a citação do benchmark e só citar números de artigos efetivamente consultados.

## Próximo passo

Conferir os números do relatório 3 contra `resultados/e007-teste-final-v1`. Vereditos de todos os cenários em [[Resultados e vereditos]].
