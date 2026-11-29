---
tipo: resultados
status: teste-lido
atualizado: 2026-11-29
tags: [tcc, a3, resultados, h1, h2, h3]
---

# Resultados e vereditos da A3

**Teste final lido em domingo 29/11/2026, entre 16h51 e 17h02**, uma leitura por cenário (fila v4, `resultados/fila-a3-v4/`), todas com código 0 e registro "Leitura 1 do teste final" e "Nenhum uso anterior do teste final". Antes disso, todas as seleções estavam congeladas e em commit (portão G4, `4d8c7a7`, 16h50). Resultados no commit do portão G5 (`82aab45`, 17h07) e registros de uso no `8dc35bd` (17h07). **Tudo local, sem push.** Lido e registrado com apoio do assistente; o grupo e o orientador ainda não viram.

Os vereditos saem dos critérios do pré-registro (`planejamento/pre-registro-a3.md`, seção das hipóteses; decisão 3; Emenda 3, itens 4 e 6). Nenhum critério foi mudado depois da leitura.

> [!danger] Vereditos (observado, critérios pré-registrados)
> - **H1: sustentada.** NRMSE médio do Mamba-3 abaixo de 10 % nos quatro cenários em que H1 vale, sem valor não finito.
> - **H2: sustentada** (E005). O NARX completo erra menos que o Mamba-3, com intervalo acima de zero, e a razão de custo de relógio é 163 (critério ≥ 100).
> - **H3: não sustentada em nenhum dos três cenários confirmatórios** (E006, E007 camada B, E008a; intervalos de 98,33 %). **A hipótese principal do trabalho é refutada nos termos pré-registrados.** O Mamba-3 perde para a GRU nos três e para o NARX-SE no E006 e no E007; no E008a vence o NARX-SE, mas perde para a GRU.

## Critérios (do pré-registro)

- **H1:** em cada cenário, NRMSE da trajetória de 50 passos do Mamba-3 no teste ≤ 10 % (média das 5 sementes), sem valor não finito em nenhuma semente. Referência do erro: saída sem ruído nos simulados; a medição no Silverbox. Vale para E005, E006, E007 e E008a.
- **H2 (E005):** o melhor tradicional tem RMSE menor que o Mamba-3 (intervalo da diferença rede − tradicional acima de zero) e custo de ajuste ao menos 100 vezes menor (Emenda 3, item 6: relógio do Mamba-3 contra a execução tradicional inteira do E005).
- **H3:** sustentada num cenário confirmatório se o Mamba-3 tiver RMSE menor que o melhor tradicional **e** que a GRU, com as duas diferenças de intervalo abaixo de zero, a 98,33 % (Bonferroni sobre três cenários). Sustentada no trabalho se valer em pelo menos um cenário. E005, E007 camada A e E008b são descritivos.

## H1 (observado)

NRMSE de 50 passos do Mamba-3 no teste, média das 5 sementes. Fonte: `resultados/e00N-teste-final-v1/h1.json`.

| Cenário | NRMSE médio | Por semente | Valores não finitos | Veredito |
|---|---:|---|---|---|
| [[E005 - Duffing v2]] | 6,12 % | 3,66 / 2,45 / 4,86 / 8,21 / 11,40 % | nenhum | sustentada |
| [[E006 - Duffing com ruido v2]] | 4,14 % | 4,33 / 3,76 / 4,18 / 3,58 / 4,86 % | nenhum | sustentada |
| [[E007 - Silverbox]] | 5,49 % | 5,61 / 5,38 / 4,96 / 5,95 / 5,55 % | nenhum | sustentada |
| [[E008 - Saturacao e atrito]] (E008a) | 7,06 % | 7,73 / 6,02 / 6,48 / 7,96 / 7,12 % | nenhum | sustentada |
| E008b (só relatado) | 10,49 % | 9,96 / 13,38 / 7,91 / 11,08 / 10,11 % | nenhum | H1 não se aplica |

No E005, a semente 5 passou de 10 % (11,4 %); o critério é a média, que fica em 6,12 %.

## H2 (observado, E005)

| Item | Valor | Critério |
|---|---|---|
| RMSE no teste, NARX completo (melhor tradicional) | 1,258 × 10⁻⁹ m | - |
| RMSE no teste, Mamba-3 | 1,693 × 10⁻² m | - |
| Diferença Mamba-3 − NARX completo | 1,693 × 10⁻² m, intervalo de 95 % [8,28 × 10⁻³; 2,64 × 10⁻²] m | acima de zero: sim |
| Razão de custo de relógio (Mamba-3 / execução tradicional inteira) | 163,0 | ≥ 100: sim |

Fontes: `resultados/e005-teste-final-v1/resumo.md` e `intervalos-bootstrap.json`; `resultados/e010-registros-e005-v1/custo-registros.md`. Ressalva já registrada: a definição do custo (Emenda 3, item 6) foi aprovada quando 163,0 e 177,6 já eram conhecidos; as duas leituras passam de 100 (veja [[Decisoes e propostas]]).

## H3 (observado, confirmatórios a 98,33 %)

Diferença Mamba-3 − competidor no RMSE de 50 passos do teste, contra a medição. Negativo = Mamba-3 melhor. Fonte: campo `h3` de `resultados/e00N-teste-final-v1/intervalos-bootstrap.json`.

| Cenário | Contra o melhor tradicional (NARX-SE) | Contra a GRU | H3 no cenário |
|---|---|---|---|
| E006 | +2,95 × 10⁻³ m [2,24 × 10⁻³; 4,30 × 10⁻³]: Mamba-3 pior | +2,52 × 10⁻³ m [1,86 × 10⁻³; 3,47 × 10⁻³]: Mamba-3 pior | não sustentada |
| E007 camada B | +2,45 mV [1,16; 3,75]: Mamba-3 pior | +1,86 mV [1,13; 2,66]: Mamba-3 pior | não sustentada |
| E008a | −9,86 × 10⁻³ m [−1,23 × 10⁻²; −7,61 × 10⁻³]: Mamba-3 melhor | +8,94 × 10⁻³ m [6,83 × 10⁻³; 1,11 × 10⁻²]: Mamba-3 pior | não sustentada |

## RMSE no teste por cenário (observado)

RMSE de 50 passos contra a medição; nas redes, as 5 sementes. Intervalos de 95 % nos arquivos `resumo.md`.

| Família | E005 [m] | E006 [m] | E007 [mV] | E008a [m] | E008b [m] |
|---|---:|---:|---:|---:|---:|
| Persistência (não compete) | 0,369 | 0,370 | 75,1 | 0,494 | 0,212 |
| ARX | 7,96 × 10⁻² | 9,62 × 10⁻² | 8,89 | 5,81 × 10⁻² | 3,63 × 10⁻² |
| NARX completo | 1,26 × 10⁻⁹ | divergiu | 3,33 | 5,92 × 10⁻² | divergiu |
| FROLS | 1,45 × 10⁻⁵ | 2,55 × 10⁻² | 0,659 | 4,74 × 10⁻² | divergiu |
| NARX-SE | 1,05 × 10⁻⁵ | 2,01 × 10⁻² | 0,474 | 4,56 × 10⁻² | divergiu |
| GRU | 1,46 × 10⁻³ | 2,05 × 10⁻² | 1,07 | 2,69 × 10⁻² | 1,21 × 10⁻² |
| Mamba-3 | 1,69 × 10⁻² | 2,31 × 10⁻² | 2,92 | 3,58 × 10⁻² | 1,96 × 10⁻² |

"Divergiu": a simulação do modelo escolhido na validação explodiu no teste (RMSE infinito). Nenhuma semente das duas redes divergiu em nenhum cenário.

## Descritivo (observado; não decide hipótese)

- **GRU à frente do Mamba-3 nos cinco cenários.** No E005 (95 %): Mamba-3 − GRU de 1,55 × 10⁻² m [7,30 × 10⁻³; 2,45 × 10⁻²]; no E008b (95 %): 7,56 × 10⁻³ m [5,63 × 10⁻³; 9,69 × 10⁻³].
- **GRU à frente do melhor tradicional no E008a e no E008b.** No E008b, o melhor tradicional da validação (NARX-SE) divergiu no teste.
- **NARX-SE à frente das duas redes no E006 e no E007.**
- **Divergências no teste:** NARX completo no E006; FROLS, NARX completo e NARX-SE no E008b (multisseno).
- **E007 camada A** (simulação livre dos três testes oficiais, 50 medições iniciais, em mV; multisseno / flecha completa / flecha sem extrapolação): NARX-SE 0,337 / 0,640 / 0,375 (o melhor nos três); GRU 0,434 / 1,746 / 0,403; Mamba-3 2,976 / 6,920 / 3,450. ARX 7,15 / 14,87 / 6,67, contra 6,95 / 14,2 / 6,58 publicados (conferência do carregador, Emenda 1, item 1).
- **E007, grupos de amplitude** (2.988 janelas dentro e 64 fora da faixa do treino): Mamba-3 1,91 e 15,35 mV; GRU 0,42 e 6,78 mV; NARX-SE 0,37 e 2,05 mV.

## Leitura (interpretação; não é critério)

- A tese de que o Mamba-3 identifica melhor que os tradicionais **e** que uma rede recorrente de mesmo porte **não se confirmou** nestes ensaios. Pelo pré-registro, isso é uma refutação de H3, sem reescrever a hipótese.
- A derrota mais estável é para a GRU (35.087 parâmetros, porte parecido com o do Mamba-3), nos cinco cenários. O que se pode afirmar é sobre esta configuração (um bloco, seis configurações por grade, cinco sementes, este orçamento), não sobre SSMs em geral.
- Onde o polinômio não tem a estrutura certa (E008a e E008b), as redes passam os tradicionais, como a pergunta do E008 previa; mas quem mais ganha é a GRU.
- Com ruído (E006) e no circuito real (E007), o NARX por erro de simulação fica à frente das duas redes.
- O Mamba-3 identifica as plantas dentro do limiar de H1 (4 a 7 % de NRMSE), com sensibilidade à semente no E005.
- As redes não divergiram em nenhum cenário; três famílias tradicionais divergiram no E008b e uma no E006. É um ponto de robustez das redes, descritivo.

## Limites

Um PC e uma GPU; grades fixas no pré-registro, com taxas na borda (Mamba-3 no E005, no E007 e no E008a; GRU no E006 e no E008b); um único nível de ruído (E009 cortado); um conjunto real, com intervalos otimistas por dependência entre segmentos; E008b só descritivo; Bonferroni sobre três cenários. O grupo e o orientador ainda não revisaram o código, o pré-registro nem as emendas.

## Onde estão

- Leituras: `resultados/e005-teste-final-v1` a `resultados/e008b-teste-final-v1` (`resumo.md`, `h1.json`, `intervalos-bootstrap.json`); fila em `resultados/fila-a3-v4/`.
- Figuras e tabelas, geradas por script a partir desses arquivos: `relatorio-3/figuras/` (por exemplo `h3-diferencas-pareadas`, `rmse-teste-por-familia`, `rmse-por-horizonte`) e `relatorio-3/tabelas/` (`tabela-h1.tex`, `tabela-h2.tex`, `tabela-h3.tex`, `tabela-rmse-teste-E00N.tex`, `tabela-e007-camada-a.tex`).
- Notas dos ensaios: [[E005 - Duffing v2]], [[E006 - Duffing com ruido v2]], [[E007 - Silverbox]], [[E008 - Saturacao e atrito]], [[E010 - Custo computacional]]. Estado: [[Estado atual]].
