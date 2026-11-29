---
tipo: registro-de-decisoes
status: atualizado
atualizado: 2026-11-29
tags: [tcc, grupo, decisoes]
---

# Decisões e propostas

Esta nota distingue escolhas locais do experimento, propostas de escopo e acordos confirmados. Não há registro de aprovação do orientador sobre o recorte experimental específico.

| Item | Situação | Fonte ou consequência |
|---|---|---|
| Avaliar SSMs para identificação e posteriormente MPC | Objetivo registrado no relatório anterior | [[Relatorio 1.pdf]] |
| Estudar Mamba-3 | Interesse explícito do usuário | [[E002 - Mamba-3]] |
| Massa–mola–amortecedor linear como primeiro caso | Escolha do experimento exploratório local; discutir com grupo/orientador | [[E001 - Referencias lineares]] |
| Separar conjuntos por trajetória e evitar saídas futuras | Regra implementada nas referências | [[Protocolo comum]] |
| ARX(2,2) | Resultado da seleção na validação do E001 | Não escolhido pelo teste |
| Priorizar identificação em outubro e MPC em novembro | Substituída em 26/10 pela decisão da tese | [[Cronograma]] |
| Priorizar PC/RTX para treinamento | Proposta técnica; compatibilidade pendente | [[Infraestrutura]] |
| Criar GitHub na conta vinikenji10 e vault para o grupo | Solicitação explícita do usuário | [[Como colaborar]] |
| Repositório público, sem depender de APIs para os experimentos | Solicitação explícita do usuário após confirmar execução local | Simulação e treinamento local não exigem chaves de API |
| Distribuição de responsabilidades | Pendente | [[Tarefas]] |
| Tese: identificação por SSMs comparada a métodos tradicionais; MPC deixa de ser objetivo | Acordada com o orientador (relato de Vinicius, registrada em 26/10) | [[Decisao 2026-10 - Tese identificacao vs tradicionais]] |
| Referência tradicional não linear: NARX polinomial escolhido na validação | Escolha do E003 | [[E003 - Duffing]] |

## Perguntas para a próxima conversa com o orientador

1. O sistema linear proposto é adequado como primeiro caso de verificação?
2. A segunda entrega pode priorizar identificação e previsão, deixando MPC para novembro?
3. Qual extensão tem maior valor para o semestre: ruído, não linearidade ou comparação entre versões?
4. Que nível de evidência de controle é esperado na entrega final?

Registrar respostas datadas usando [[Reuniao]]. Para uma escolha específica, usar [[Decisao]].

## A3: decisões do pré-registro (aprovadas por Vinicius em 21/11/2026)

Fonte: `planejamento/pre-registro-a3.md` (na raiz do repositório), tabela "Decisões que dependem de Vinicius"; commit `7370a66`. **Situação:** aprovadas por Vinicius em 21/11/2026, com as cinco recomendações. Os outros integrantes e o orientador ainda não viram; **não são acordos do grupo**. Preparadas com apoio do assistente.

| # | Decisão | O que vale |
|---|---|---|
| 1 | Teto de termos do NARX completo e do dicionário do FROLS | **2.000 termos** (no máximo um parâmetro a cada 20 amostras). Favorece os tradicionais; o NARX(10) de grau 3, que empatou com a rede no E004, entra na grade |
| 2 | Quem é "o melhor método tradicional" em H3 | **O de menor nota na validação** entre ARX, NARX completo, FROLS e NARX por erro de simulação. Todas as famílias aparecem nas tabelas do teste |
| 3 | Correção por vários cenários em H3 | **Bonferroni sobre os três cenários confirmatórios** (E006, E007 camada B e E008a): intervalos de 98,33 % na decisão; tabelas descritivas a 95 % |
| 4 | Sementes das redes | **Duas etapas:** as 6 configurações com as sementes 1 e 2; a escolhida ganha as sementes 3, 4 e 5. São 15 treinos por família e cenário, e o teste usa 5 sementes |
| 5 | Uso único do teste final | **Uma leitura por cenário.** Segunda leitura só por falha técnica antes de existirem métricas, com justificativa no registro de uso e citada no relatório |

## A3: emendas ao pré-registro

Texto completo no fim de `planejamento/pre-registro-a3.md`. Todas foram escritas pelo orquestrador, com apoio do assistente, **antes de ler qualquer teste final**. As Emendas 1 e 2 vieram antes de qualquer dado de cenário; a Emenda 3, depois dos treinos do E005 ao E007 e antes de qualquer dado do E008. Situação: valem para a execução; não foram vistas pelo grupo nem pelo orientador.

- **Emenda 1 (21/11/2026, commit `17b585d`):** o Silverbox é conferido só pela estrutura do arquivo e por um ARX na validação (a comparação com os números publicados fica para a leitura única do teste); dados do Silverbox fora do Git; ruído do E008 calculado por excitação (0,025 m e 0,011 m); `plantas_v2.py` entra nos hashes da seleção congelada.
- **Emenda 2 (21/11/2026, commit `fbc1d9a`):** orçamento de tempo medido (tradicionais e redes), tetos de tempo por treino de 90 e 120 min, estado inicial `janela` rejeita passos não finitos, segmentação e camada A do Silverbox, regras do NARX por erro de simulação e conformidade do código com o pré-registro (14 itens).
- **Emenda 3 (29/11/2026, commit `9c23ccf`):** o E008a e o E008b rodam no domingo; o E009 continua cortado; custo do H2 definido. Detalhes na seção abaixo.

## A3: teste final lido e vereditos (29/11/2026)

> [!danger] Vereditos pelos critérios pré-registrados
> Teste lido uma vez por cenário em 29/11, das 16h51 às 17h02, depois do portão G4 (`4d8c7a7`); commits `82aab45` e `8dc35bd`, sem push. **H1 sustentada; H2 sustentada; H3 não sustentada em nenhum dos três cenários confirmatórios (98,33 %): a hipótese principal é refutada nos termos pré-registrados.** Tabelas em [[Resultados e vereditos]].

- **Nenhum critério mudou depois da leitura.** Os vereditos usam as hipóteses do pré-registro, a decisão 3 (Bonferroni, 98,33 %) e a Emenda 3 (itens 4 e 6), todos em commit antes do teste. Não há emenda posterior. Proposta: qualquer análise nova a partir daqui entra no relatório marcada como exploratória.
- **Ressalva do item 6 (abaixo), agora com o veredito:** H2 ficou sustentada com 163,0; contra só o NARX completo seria 177,6. As duas passam de 100, de modo que o veredito não depende do denominador. Proposta mantida: declarar isso no relatório.
- **Continua com Vinicius:** a autorização do push do ramo `a3-ensaios`. Os outros integrantes e o orientador ainda não viram o pré-registro, as emendas nem os vereditos.

## A3: Emenda 3 - aprovada por Vinicius em 29/11/2026 (opção A)

> [!success] Decisão tomada
> **Aprovada por Vinicius em domingo 29/11/2026, por volta das 9h50, na opção A.** O texto que vale está no fim de `planejamento/pre-registro-a3.md`, seção "Emenda 3 - 29/11/2026". Commit local `9c23ccf` (09h54m08s), **sem push**. Na aprovação, nenhum teste final tinha sido lido e nenhum dado do E008 ou do E009 existia. Os treinos do E005, do E006 e do E007 já tinham terminado, com as três seleções congeladas e em commit (`0a5cde4`), só com a validação. Decisão de Vinicius; não foi vista pelo grupo nem pelo orientador.

**O que muda (itens da emenda):**

| # | O que vale |
|---|---|
| 1 | O corte do [[E008 - Saturacao e atrito]] por data não se aplica. O E008a e o E008b rodam na fila da GPU depois do E007, nesta ordem |
| 2 | O encerramento dos treinos continua no domingo 29/11, 23h59. Cenário com treino que não terminar até lá sai inteiro; o E008b sai antes do E008a |
| 3 | O corte do [[E009 - Varreduras]] por data continua valendo |
| 4 | O Bonferroni continua sobre três cenários (98,33 %), qualquer que seja o número de cenários confirmatórios que chegue ao teste |
| 5 | As leituras do teste final podem ir até segunda 30/11, **depois de todas as seleções congeladas e em commit** (portão G4), inclusive as do E008a e do E008b que couberem no prazo |
| 6 | Custo do H2 (esclarece a seção 8): relógio do procedimento completo de escolha do Mamba-3 no E005, dividido pelo relógio da execução tradicional inteira do E005 (as quatro famílias); critério: razão ≥ 100. A razão contra só a família do melhor tradicional, os tempos somados e a medição dedicada são descritivos |
| 7 | A análise de sensibilidade (Emenda 2, item 5) não roda |

> [!warning] Ressalva do item 6
> A proposta do item 6 foi escrita às 18h45 de 28/11, antes de qualquer tempo do Mamba-3 em dado de cenário. **Na aprovação, os tempos do E005 já eram conhecidos:** razão de 163,0 contra a execução tradicional inteira e de 177,6 contra só o NARX completo (`resultados/e010-registros-e005-v1/custo-registros.md`). As duas passam de 100, de modo que a escolha do denominador não muda o lado do critério. Proposta: declarar isso no relatório.

**Depois da aprovação (observado):** os dados do E008a e do E008b foram gerados uma única vez às 09h54, depois do commit da emenda (`resultados/e008a-dados-v1`, `resultados/e008b-dados-v1`). A fila v3 começou às 09h54 (`resultados/fila-a3-v3/`) e ficou vazia às 16h49, todas as tarefas com código 0. Veja [[E008 - Saturacao e atrito]] e o [[Diario]].

### Histórico: a proposta de 28/11/2026

> [!info] Registro da proposta, superada pela decisão acima
> Escrita em 28/11/2026 pelo orquestrador, com apoio do assistente, em `planejamento/proposta-emenda-3-2026-11-28.md`. Na época, **não aplicada**: só valeria se Vinicius a aprovasse e se estivesse em commit antes de gerar qualquer dado do E008. As duas condições foram cumpridas em 29/11. A conta de tempo abaixo é a de 28/11 e foi refeita com os tempos reais da noite.

**Problema.** As regras de corte da seção 11 ligam o escopo a datas: 25/11 (corta E009 e E011), 27/11 (corta E008) e fim de domingo 29/11 (encerra tudo). Entre 21/11 e 28/11 nada rodou, e as datas venceram por esse atraso, não por algo observado nos dados. Pela letra, o [[E008 - Saturacao e atrito]] e o [[E009 - Varreduras]] estão cortados. O E011 já estava concluído em 21/11.

**Conta de tempo (estimativa a partir da Emenda 2, não é resultado).** Cerca de 5 h por cenário na fila da GPU: E006 e E005 terminam por volta da noite de sábado e da madrugada de domingo, o E007 por volta da manhã de domingo; sobram cerca de 14 h até o fim de domingo; o E008a e o E008b, em sequência, terminariam por volta das 14h30 e das 19h30 de domingo, com folga de poucas horas. A conta será refeita com os tempos reais do E006. *(Refeita em 29/11 com os tempos reais da noite de 28 para 29/11: cerca de 3 h 30 min a 4 h para os cenários simulados, E005 e E006, e 4 h 30 min no Silverbox.)*

| Opção | O que roda | Efeito em H3 |
|---|---|---|
| A (a proposta recomenda) | E008a e E008b no domingo, depois do E007; E009 continua cortado; encerramento dos treinos em dom 29/11, 23h59 | Três cenários confirmatórios, como pré-registrado. Se o E008b não terminar, ele sai; se o E008a não terminar, sai e vira limitação |
| B | Só o E008a | Igual a A; perde o cenário descritivo do multisseno |
| C | Nada além de E005, E006 e E007 (a letra da seção 11) | Dois cenários confirmatórios; "o polinômio sem a estrutura certa" vira limitação, justamente onde as famílias se separariam |

Em todas as opções, segundo a proposta: o Bonferroni continua com 3 cenários (98,33 %), mesmo se o E008a sair; a análise de sensibilidade da Emenda 2 (item 5) não roda; e o teste final só é lido depois de todas as seleções congeladas e em commit (portão G4), o que, na opção A, empurra a leitura para a noite de domingo ou a segunda 30/11 e encurta a semana de redação.

**Quem decidiu:** Vinicius, em 29/11/2026, por volta das 9h50, na opção A (registro no início desta seção). Uma nota própria com [[Decisao]] é opcional.
