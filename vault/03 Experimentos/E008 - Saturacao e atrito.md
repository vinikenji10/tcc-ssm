---
tipo: experimento
id: E008
status: em-execucao
data_inicio: 2026-11-29
atualizado: 2026-11-29
tags: [tcc, experimento, saturacao, atrito, nao-polinomial, protocolo-v2, h3]
---

# E008 — saturação e atrito (não linearidade não polinomial)

**Situação em 29/11/2026, por volta das 10h:** o E008 **deixou de estar cortado**. A Emenda 3 foi aprovada por Vinicius às 9h50, na opção A (commit local `9c23ccf`, sem push). Os dados do E008a e do E008b foram gerados às 09h54, depois do commit, e os dois cenários estão **rodando na fila v3** da GPU. **Sem resultado; nenhum teste final foi lido.** Preparado e executado com apoio do assistente; o grupo ainda deve revisar.

- **Identificador:** E008, com duas excitações: **E008a** (APRBS) e **E008b** (multisseno).
- **Data e responsável:** planta e configurações de 21/11/2026; dados gerados em 29/11/2026 às 09h54, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** em execução (fila v3 iniciada às 09h54 de 29/11).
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

## Situação em 29/11, por volta das 10h

| Etapa | Situação |
|---|---|
| Planta, excitação, configurações, 16 testes | prontos e commitados |
| Regra de corte (seção 11) | **não se aplica** ao E008 (Emenda 3, item 1, aprovada às 9h50) |
| Dados | gerados **uma única vez** às 09h54, depois do commit da emenda (09h54m08s): `resultados/e008a-dados-v1` e `resultados/e008b-dados-v1` |
| Fila v3 | iniciada às 09h54 (`resultados/fila-a3-v3/fila.txt`; estado em `estado.jsonl`). Ordem: tradicionais do E008a e do E008b (CPU); GRU, Mamba-3 e congelamento do E008a; o mesmo do E008b |
| Tradicionais (CPU) | E008a concluído às 09h56 (68 s, código 0); E008b começou às 09h56 |
| GRU e Mamba-3 (GPU) | na fila |
| Seleção congelada | pendente (tarefas `congelar-e008a` e `congelar-e008b` na fila); depois, commit (portão G4) |
| Teste final | **não lido** |

**Estimativa (não é resultado):** pelos tempos da noite anterior na GPU, cerca de 3 h 30 min a 4 h para os cenários simulados (E005, E006) e 4 h 30 min no Silverbox. O E008 é simulado; a fila terminaria entre 17h e 18h de domingo. O encerramento dos treinos é às 23h59 de domingo 29/11 (Emenda 3, item 2): se não couber, o E008b sai antes do E008a.

## O que falta

1. Terminar a fila v3 e conferir cada `execucao.json` e o código de saída de cada tarefa.
2. Congelar as seleções do E008a e do E008b e fazer o commit (portão G4), junto das do E005 ao E007, que já estão em commit (`0a5cde4`).
3. **Só então** ler o teste final, uma vez por cenário, até segunda 30/11 (Emenda 3, item 5): E005, E006, E007, E008a e E008b.
4. Preencher o resultado abaixo e atualizar [[Estado atual]], [[Tarefas]] e [[Diario]].

## Onde estarão os resultados

- Dados: `resultados/e008a-dados-v1` e `resultados/e008b-dados-v1` (manifesto com SHA-256).
- Execuções: `resultados/e008a-tradicionais-v1`, `resultados/e008a-gru-v1`, `resultados/e008a-mamba3-v1`, e o mesmo com `e008b`.
- Registro da fila: `resultados/fila-a3-v3/estado.jsonl` e os logs de cada tarefa.
- Seleções congeladas: `resultados/e008a-selecao-v1.json` e `resultados/e008b-selecao-v1.json`. Teste final: `resultados/e008a-teste-final-v1` e `resultados/e008b-teste-final-v1`, no mesmo padrão do E005 ao E007.

## Resultado

**Pendente.** Preencher só depois da leitura única do teste. No E008a: RMSE por família com intervalos, as duas diferenças pareadas de H3 (98,33 %) e H1. No E008b: tabela descritiva. Se a rede não vencer, registrar como equivalência ou derrota, sem reescrever a hipótese.

## Interpretação e limites

Sem resultado. Limites já conhecidos: uma planta simulada; o E008b é só descritivo. Se o E008a não terminar até 23h59 de domingo, ele sai e o cenário "o polinômio não tem a estrutura certa" vira limitação declarada no relatório, justamente onde as famílias se separariam.

## Próximo passo

Acompanhar a fila v3; congelar e fazer o commit das seleções (G4); depois, a leitura única do teste. Atualizar [[Estado atual]], [[Tarefas]] e [[Diario]].
