---
tipo: registro-de-decisoes
status: atualizado
atualizado: 2026-11-28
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

Texto completo no fim de `planejamento/pre-registro-a3.md`. Ambas foram escritas pelo orquestrador, com apoio do assistente, **antes de gerar qualquer dado de cenário e de ler qualquer teste final**. Situação: valem para a execução; não foram vistas pelo grupo nem pelo orientador.

- **Emenda 1 (21/11/2026, commit `17b585d`):** o Silverbox é conferido só pela estrutura do arquivo e por um ARX na validação (a comparação com os números publicados fica para a leitura única do teste); dados do Silverbox fora do Git; ruído do E008 calculado por excitação (0,025 m e 0,011 m); `plantas_v2.py` entra nos hashes da seleção congelada.
- **Emenda 2 (21/11/2026, commit `fbc1d9a`):** orçamento de tempo medido (tradicionais e redes), tetos de tempo por treino de 90 e 120 min, estado inicial `janela` rejeita passos não finitos, segmentação e camada A do Silverbox, regras do NARX por erro de simulação e conformidade do código com o pré-registro (14 itens).

## A3: decisão pendente de Vinicius - Emenda 3 (proposta)

> [!warning] Proposta, não decisão
> Escrita em 28/11/2026 pelo orquestrador, com apoio do assistente, em `planejamento/proposta-emenda-3-2026-11-28.md` (ainda sem commit). **Não aplicada.** Só vale se Vinicius a aprovar e se estiver em commit antes de gerar qualquer dado do E008. Não foi vista pelo grupo nem pelo orientador.

**Problema.** As regras de corte da seção 11 ligam o escopo a datas: 25/11 (corta E009 e E011), 27/11 (corta E008) e fim de domingo 29/11 (encerra tudo). Entre 21/11 e 28/11 nada rodou, e as datas venceram por esse atraso, não por algo observado nos dados. Pela letra, o [[E008 - Saturacao e atrito]] e o [[E009 - Varreduras]] estão cortados. O E011 já estava concluído em 21/11.

**Conta de tempo (estimativa a partir da Emenda 2, não é resultado).** Cerca de 5 h por cenário na fila da GPU: E006 e E005 terminam por volta da noite de sábado e da madrugada de domingo, o E007 por volta da manhã de domingo; sobram cerca de 14 h até o fim de domingo; o E008a e o E008b, em sequência, terminariam por volta das 14h30 e das 19h30 de domingo, com folga de poucas horas. A conta será refeita com os tempos reais do E006.

| Opção | O que roda | Efeito em H3 |
|---|---|---|
| A (a proposta recomenda) | E008a e E008b no domingo, depois do E007; E009 continua cortado; encerramento dos treinos em dom 29/11, 23h59 | Três cenários confirmatórios, como pré-registrado. Se o E008b não terminar, ele sai; se o E008a não terminar, sai e vira limitação |
| B | Só o E008a | Igual a A; perde o cenário descritivo do multisseno |
| C | Nada além de E005, E006 e E007 (a letra da seção 11) | Dois cenários confirmatórios; "o polinômio sem a estrutura certa" vira limitação, justamente onde as famílias se separariam |

Em todas as opções, segundo a proposta: o Bonferroni continua com 3 cenários (98,33 %), mesmo se o E008a sair; a análise de sensibilidade da Emenda 2 (item 5) não roda; e o teste final só é lido depois de todas as seleções congeladas e em commit (portão G4), o que, na opção A, empurra a leitura para a noite de domingo ou a segunda 30/11 e encurta a semana de redação.

**Quem decide:** Vinicius. Ao decidir, registrar aqui a data e a opção, e usar [[Decisao]] se quiser uma nota própria.
