---
tipo: experimento
id: E006
status: teste-lido
data_inicio: 2026-11-28
atualizado: 2026-11-29
tags: [tcc, experimento, duffing, ruido, protocolo-v2, h3]
---

# E006 — Duffing com ruído, no protocolo v2

**Situação em 29/11/2026, noite:** **teste final lido uma vez** às 16h51 (fila v4, código 0, "Leitura 1, nenhum uso anterior"), depois do portão G4 (`4d8c7a7`); resultados no commit local `82aab45` (sem push). **H3 não sustentada neste cenário; H1 sustentada.** Seleção congelada às 22h16 de 28/11 (`0a5cde4`). Preparado e executado com apoio do assistente; o grupo ainda deve revisar. Vereditos de todos os cenários em [[Resultados e vereditos]].

- **Identificador:** E006.
- **Data e responsável:** dados gerados em 28/11/2026 às 18h10, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** teste lido (29/11, 16h51); H3 não sustentada, H1 sustentada.
- **Pergunta:** com ruído de medição, o Mamba-3 vence o melhor método tradicional **e** a GRU? É a pergunta que o [[E004 - Duffing com ruido]] deixou em aberto, depois do artefato de grade.
- **Hipótese que atende:** **H3, confirmatório** (Mamba-3 com RMSE menor que o melhor tradicional e que a GRU, as duas diferenças com intervalo de 98,33 %, sem o zero). Também entra em H1. Serviria de base para a varredura de ruído e de dados do [[E009 - Varreduras]], que continua cortada (Emenda 3, item 3).
- **Protocolo de referência:** [[Protocolo comum]], parte do protocolo v2.
- **Mudança em relação ao E004:** as mesmas da [[E005 - Duffing v2]] (dados novos, 20 trajetórias de teste reservadas e lidas uma vez, tradicionais fortes que corrigem o viés do erro de equação, GRU, treino longo e de vários passos, cinco sementes, bootstrap). Mesmo ruído: gaussiano branco de 0,02 m.

## Desenho resumido (do pré-registro, seção 3.1)

| Item | Valor |
|---|---|
| Planta e excitação | as do [[E005 - Duffing v2]] |
| Dados | 20/5/20 trajetórias de 2.048 entradas; semente 20261121 (as mesmas forças e posições sem ruído do E005) |
| Ruído de medição | gaussiano branco, desvio de 0,02 m, somado à posição medida em todos os conjuntos |
| Métrica de decisão | RMSE de 50 passos contra a **medição**. O mesmo cálculo contra a saída sem ruído é relatado ao lado e não decide |
| H1 | NRMSE de 50 passos contra a saída sem ruído, no teste |
| Famílias | ARX, NARX completo, FROLS, NARX por erro de simulação, GRU, Mamba-3 (persistência só como referência) |
| Intervalos de H3 | 98,33 % (Bonferroni sobre E006, E007 e E008a; decisão 3, mantida pela Emenda 3, item 4) |

Demais itens (origens, contrato, escolha na validação, sementes, grades): como no [[E005 - Duffing v2]].

- **Dados e separação dos conjuntos:** divisão por trajetória; teste final reservado em `teste-final/`.
- **Implementação e commit:** commit local `fbc1d9a` (sem push); pré-registro em `7370a66`; seleção congelada no commit `0a5cde4`.
- **Hardware e regime:** RTX 4060 (redes) e CPU (tradicionais), ao mesmo tempo.

## Situação em 29/11

| Etapa | Situação |
|---|---|
| Dados | gerados uma vez, 28/11 às 18h10: `resultados/e006-dados-v1` |
| Tradicionais (CPU) | concluídos em 28/11: 75,3 s de relógio para a grade inteira (`resultados/e006-tradicionais-v1`) |
| GRU (GPU) | concluída às 19h06 de 28/11, em 21 min, código 0 (15 treinos): `resultados/e006-gru-v2`. A pasta `e006-gru-v1` é o registro da largada falha da fila v1 (veja o [[Diario]]) |
| Mamba-3 (GPU) | concluído às 22h16 de 28/11, em 3 h 10 min, código 0 (15 treinos; a parada pela validação encurtou os treinos): `resultados/e006-mamba3-v1` |
| Seleção congelada | 22h16 de 28/11, código 0: `resultados/e006-selecao-v1.json`, 7 famílias, melhor tradicional NARX-SE, H3 confirmatório a 98,33 %. Em commit (`0a5cde4`) |
| Custo ([[E010 - Custo computacional]]) | registros e medição dedicada feitos em 29/11; descritivos neste cenário |
| Teste final | **lido uma vez** em 29/11 às 16h51 (fila v4, código 0): `resultados/e006-teste-final-v1`; commit `82aab45` |

## Escolhas na validação (observado; não decidem H3 nem H1)

RMSE da simulação de 50 passos contra a medição (com ruído), na validação, em metros. Nas redes, média das 5 sementes. Fontes: `resultados/e006-selecao-v1.json` e `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.

| Família | Escolha | Nota de validação |
|---|---|---:|
| Persistência | referência, não compete | 0,384 |
| ARX | ARX(32,32), `medido`, 65 parâmetros | 1,01 × 10⁻¹ |
| NARX completo | NARX(10,10) grau 3, `medido`, 1.771 parâmetros | 2,74 × 10⁻² |
| FROLS | 25 termos (dicionário 10,3), `medido` | 2,55 × 10⁻² |
| **NARX-SE (melhor tradicional, decisão 2)** | 25 termos (dicionário 10,3), `janela` | 1,99 × 10⁻² |
| GRU | `lr1e-3-one_step` | 2,016 × 10⁻² |
| Mamba-3 | `lr3e-3-one_step` | 2,301 × 10⁻² |

- A nota é contra a medição, cujo ruído tem desvio de 0,02 m. O NARX-SE e a GRU ficam perto desse valor. Descritivo.
- **Taxa na borda:** a taxa escolhida da GRU (1 × 10⁻³) está na borda da grade. Pelo pré-registro, isso é registrado como limitação, sem extensão da grade.
- A seleção registra que só `avaliar_teste_final.py` mudou depois das execuções (tradicionais, GRU e Mamba-3): são as correções da revisão do código de leitura.
- Custo registrado (descritivo aqui): razão de relógio Mamba-3/tradicional de 151,0 contra a execução tradicional inteira (`resultados/e010-registros-e006-v1`).

## Onde estarão os resultados

Execuções nas pastas acima; registro da fila em `resultados/fila-a3-v2/estado.jsonl`; seleção congelada em `resultados/e006-selecao-v1.json`; custo em `resultados/e010-registros-e006-v1` e `resultados/e010-medicoes-e006-v1`; teste final em `resultados/e006-teste-final-v1` (nomes do roteiro de 28/11).

## Resultado (teste final, observado)

Leitura 1, em 29/11/2026 às 16h51; nenhum uso anterior. RMSE da trajetória de 50 passos contra a **medição**; intervalos de 95 % por bootstrap. Fonte: `resultados/e006-teste-final-v1/resumo.md`.

| Família | RMSE no teste [m] | Intervalo de 95 % [m] |
|---|---:|---|
| Persistência (não compete) | 0,370 | 0,362 a 0,379 |
| ARX | 9,62 × 10⁻² | 8,94 × 10⁻² a 0,105 |
| NARX completo | **divergiu** (RMSE infinito) | - |
| FROLS | 2,55 × 10⁻² | 2,52 × 10⁻² a 2,58 × 10⁻² |
| **NARX-SE (melhor tradicional)** | 2,010 × 10⁻² | 1,993 × 10⁻² a 2,027 × 10⁻² |
| GRU | 2,053 × 10⁻² | 2,015 × 10⁻² a 2,106 × 10⁻² |
| Mamba-3 | 2,305 × 10⁻² | 2,240 × 10⁻² a 2,409 × 10⁻² |

- **H3 neste cenário: não sustentada** (98,33 %). Mamba-3 − NARX-SE = +2,95 × 10⁻³ m [2,24 × 10⁻³; 4,30 × 10⁻³]; Mamba-3 − GRU = +2,52 × 10⁻³ m [1,86 × 10⁻³; 3,47 × 10⁻³]. O Mamba-3 é pior que os dois, com os dois intervalos acima de zero. Não é equivalência: é derrota.
- **H1: sustentada.** NRMSE médio do Mamba-3 contra a saída sem ruído de 4,14 % (sementes de 3,58 a 4,86 %), sem valor não finito.
- **Descritivo (95 %):** GRU − NARX-SE = +4,26 × 10⁻⁴ m [1,29 × 10⁻⁴; 9,25 × 10⁻⁴]: o NARX-SE fica à frente também da GRU. O NARX completo, segundo pior tradicional na validação (2,74 × 10⁻² m), divergiu no teste.

## Interpretação e limites

**Leitura:** com ruído de 0,02 m, o NARX por erro de simulação fica no nível do ruído e à frente das duas redes; a GRU fica perto dele e o Mamba-3 atrás de ambos. A pergunta que o E004 deixou em aberto fecha contra a rede, neste nível de ruído. A divergência do NARX completo no teste, depois de uma validação normal, sugere a fragilidade do ajuste por erro de equação com ruído (descritivo).

Limites: um único nível de ruído (as varreduras do E009 estão cortadas); o diagnóstico posterior do E004 era conhecido ao fixar o teto de 2.000 termos, o que favorece os tradicionais (ressalva da decisão 1); taxa da GRU na borda da grade.

## Próximo passo

Conferir os números do relatório 3 contra `resultados/e006-teste-final-v1`. Vereditos de todos os cenários em [[Resultados e vereditos]].
