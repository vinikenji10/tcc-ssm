---
tipo: experimento
id: E008
status: cortado-pela-regra-decisao-pendente
atualizado: 2026-11-28
tags: [tcc, experimento, saturacao, atrito, nao-polinomial, protocolo-v2, h3]
---

# E008 — saturação e atrito (não linearidade não polinomial)

**Situação em 28/11/2026:** planta, configurações e testes prontos; **nenhum dado gerado e nenhum modelo ajustado**. Pela letra da seção 11 do pré-registro, o ensaio está **cortado** (o prazo de sexta 27/11 venceu). Se ele roda ou não depende de uma emenda que Vinicius ainda não decidiu: veja [[Decisoes e propostas]]. Preparado com apoio do assistente; o grupo ainda deve revisar.

- **Identificador:** E008, com duas excitações: **E008a** (APRBS) e **E008b** (multisseno).
- **Data e responsável:** planta e configurações de 21/11/2026, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** não executado; cortado pela regra, decisão pendente.
- **Pergunta:** quando a não linearidade não é polinomial, o polinômio do NARX perde a vantagem de ter "a estrutura certa" e o Mamba-3 passa a vencer?
- **Hipótese que atende:** **E008a: H3, confirmatório** (e H1). **E008b: descritivo.**
- **Protocolo de referência:** [[Protocolo comum]], protocolo v2.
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

- **Dados e separação dos conjuntos:** como no [[E005 - Duffing v2]].
- **Implementação e commit:** `experimentos/plantas_v2.py`, `experimentos/test_plantas_v2.py` (16 testes) e as duas configurações `config-saturacao-atrito-aprbs-v2.json` e `config-saturacao-atrito-multisseno-v2.json`, nos commits `17b585d` (Emenda 1) e `fbc1d9a`.
- **Critério de escolha na validação:** o do E005.

## Situação em 28/11

| Etapa | Situação |
|---|---|
| Planta, excitação, configurações, 16 testes | prontos e commitados |
| Dados | **não gerados** |
| Tradicionais e redes | **não rodados**; fora da fila da GPU |
| Regra de corte (seção 11) | venceu em 27/11; pela letra, E008 cortado |
| Decisão | pendente: Emenda 3, como **proposta** em [[Decisoes e propostas]] |

## Onde estarão os resultados

Se a Emenda 3 for aprovada: `resultados/e008a-dados-v1` e `resultados/e008b-dados-v1` e as pastas `resultados/e008a-*` e `resultados/e008b-*` do roteiro (`planejamento/proposta-emenda-3-2026-11-28.md`). Se não for, o E008 vira limitação declarada no relatório.

## Resultado

**Pendente (ensaio não executado).** Se rodar, preencher só depois da leitura única do teste.

## Interpretação e limites

Sem resultado. Se o ensaio for cortado, o cenário "o polinômio não tem a estrutura certa" fica sem teste e a tese enfraquece justamente onde as famílias se separariam; isso entra como limitação.

## Próximo passo

Decisão de Vinicius sobre a Emenda 3. Atualizar [[Estado atual]], [[Tarefas]] e [[Diario]].
