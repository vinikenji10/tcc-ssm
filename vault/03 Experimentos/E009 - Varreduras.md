---
tipo: experimento
id: E009
status: cortado-pela-regra
atualizado: 2026-11-28
tags: [tcc, experimento, varredura, ruido, dados, protocolo-v2]
---

# E009 — varreduras de ruído e de quantidade de dados

**Situação em 28/11/2026:** configurações dos três pontos novos de ruído prontas; **nenhum dado novo gerado e nenhum modelo ajustado**. Pela seção 11 do pré-registro, o ensaio está **cortado** (o prazo de quarta 25/11 venceu sem os blocos 1 a 4 fechados) e a proposta de Emenda 3 não o recoloca. Preparado com apoio do assistente; o grupo ainda deve revisar.

- **Identificador:** E009.
- **Data e responsável:** configurações de 21/11/2026, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** não executado; cortado pela regra.
- **Pergunta:** como o resultado muda com o nível de ruído e com a quantidade de dados de treino? Curvas em vez de um ponto só.
- **Hipótese que atende:** **descritivo**; não decide H1, H2 nem H3 (o NRMSE é só relatado).
- **Protocolo de referência:** [[Protocolo comum]], protocolo v2.
- **Mudança em relação ao E006:** repetir o E006 com outros ruídos e com menos trajetórias de treino.

## Desenho resumido (pré-registro, seções 3.4 e 7)

| Varredura | Pontos | Dados |
|---|---|---|
| Ruído | desvio de 0; 0,005; 0,01; 0,02; 0,04 m | semente 20261121. Os pontos 0 e 0,02 m **são o [[E005 - Duffing v2]] e o [[E006 - Duffing com ruido v2]]**, sem nova execução; os três novos teriam pastas de dados e teste final próprios |
| Quantidade de treino | 2, 5, 10 e 20 trajetórias | dados do E006, as primeiras n trajetórias de treino (aninhadas); o ponto 20 é o E006 |

Grade reduzida: ARX completo; FROLS só no dicionário escolhido no E006; NARX-SE a partir do FROLS; GRU e Mamba-3 com a configuração escolhida no E006, sementes 1, 2 e 3. Configurações: `experimentos/config-duffing-ruido-0005-v2.json`, `-001-` e `-004-`.

## Situação em 28/11

| Etapa | Situação |
|---|---|
| Configurações dos três pontos novos | prontas (commit `17b585d`) |
| Dados e modelos dos pontos novos | **não gerados, não rodados** |
| Pontos 0 e 0,02 m | são o E005 e o E006, em andamento |
| Varredura de dados | os modelos de 2, 5 e 10 trajetórias teriam de entrar na seleção congelada do E006 **antes** de o teste do E006 ser lido; como não foram treinados, não entram |
| Regra de corte | venceu em 25/11 |

## Onde estarão os resultados

Não haverá pasta própria, a menos que o grupo decida o contrário. O que existir nos pontos 0 e 0,02 m está nas notas [[E005 - Duffing v2]] e [[E006 - Duffing com ruido v2]]. No relatório, a limitação "um único nível de ruído e uma única quantidade de dados" volta a valer.

## Resultado

**Pendente (ensaio cortado).** Não preencher com os pontos do E005 e do E006 como se fossem uma curva.

## Interpretação e limites

Sem resultado. Os dois pontos de ruído já existentes não formam uma varredura.

## Próximo passo

Declarar o corte no relatório. Atualizar [[Estado atual]] e [[Tarefas]].
