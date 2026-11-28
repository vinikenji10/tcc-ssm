---
tipo: experimento
id: E006
status: em-execucao
data_inicio: 2026-11-28
atualizado: 2026-11-28
tags: [tcc, experimento, duffing, ruido, protocolo-v2, h3]
---

# E006 — Duffing com ruído, no protocolo v2

**Situação em 28/11/2026:** dados gerados, tradicionais em andamento na CPU e primeira tarefa da fila da GPU (GRU) iniciada às 18h11; **sem resultado**. Nenhum teste final foi lido. Preparado e executado com apoio do assistente; o grupo ainda deve revisar.

- **Identificador:** E006.
- **Data e responsável:** dados gerados em 28/11/2026 às 18h10, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** em execução.
- **Pergunta:** com ruído de medição, o Mamba-3 vence o melhor método tradicional **e** a GRU? É a pergunta que o [[E004 - Duffing com ruido]] deixou em aberto, depois do artefato de grade.
- **Hipótese que atende:** **H3, confirmatório** (Mamba-3 com RMSE menor que o melhor tradicional e que a GRU, as duas diferenças com intervalo de 98,33 %, sem o zero). Também entra em H1. Serve de base para a varredura de ruído e de dados do [[E009 - Varreduras]] (hoje cortada).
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
| Intervalos de H3 | 98,33 % (Bonferroni sobre E006, E007 e E008a; decisão 3) |

Demais itens (origens, contrato, escolha na validação, sementes, grades): como no [[E005 - Duffing v2]].

- **Dados e separação dos conjuntos:** divisão por trajetória; teste final reservado em `teste-final/`.
- **Implementação e commit:** commit local `fbc1d9a` (sem push); pré-registro em `7370a66`.
- **Hardware e regime:** RTX 4060 (redes) e CPU (tradicionais), ao mesmo tempo.

## Situação em 28/11

| Etapa | Situação |
|---|---|
| Dados | gerados uma vez, 18h10: `resultados/e006-dados-v1` |
| Tradicionais (CPU) | iniciados às 18h11: `resultados/e006-tradicionais-v1` |
| GRU (GPU) | primeira tarefa da fila, iniciada às 18h11: `resultados/e006-gru-v2` |
| Mamba-3 (GPU) | segunda tarefa da fila: `resultados/e006-mamba3-v1`. Estimativa de cerca de 5 h por cenário, a partir das medidas da Emenda 2 (não é resultado) |
| Seleção congelada | pendente |
| Teste final | **não lido** |

## Onde estarão os resultados

Execuções nas pastas acima; registro da fila em `resultados/fila-a3-v2/estado.jsonl`; seleção congelada em `resultados/e006-selecao-v1.json` e teste final em `resultados/e006-teste-final-v1` (nomes do roteiro de 28/11).

## Resultado

**Pendente.** Preencher depois da leitura única do teste final: RMSE por família com intervalos, as duas diferenças pareadas de H3 (98,33 %), H1 e as figuras. Se a rede não vencer, registrar como equivalência ou derrota, sem reescrever a hipótese.

## Interpretação e limites

Pendente. Limites já conhecidos: um único nível de ruído neste ensaio (as varreduras do E009 estão cortadas); o diagnóstico posterior do E004 era conhecido ao fixar o teto de 2.000 termos, o que favorece os tradicionais (ressalva da decisão 1).

## Próximo passo

Aguardar a fila, congelar a seleção, ler o teste uma vez. Atualizar [[Estado atual]], [[Tarefas]] e [[Diario]].
