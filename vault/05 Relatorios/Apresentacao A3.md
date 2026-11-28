---
tipo: apresentacao
status: rascunho-do-assistente
data: 2026-12-08
atualizado: 2026-11-28
tags: [tcc, apresentacao, a3]
---

# Apresentação A3

> [!warning] Rascunho do assistente, para o grupo revisar
> Escrito em 28/11/2026 com apoio do assistente, **antes de qualquer resultado do teste final**. Não foi combinado com o grupo nem com o orientador. A estrutura vale para qualquer desfecho de H1, H2 e H3, inclusive o de a tese ser refutada. Os números entram depois do portão G5, tirados das notas dos ensaios e dos arquivos de `resultados/`.

Apresentação **presencial em 08/12/2026**, a partir das 9h, de **15 minutos mais 5 de perguntas** (data e horário vêm do cronograma da disciplina; **confirmar no Moodle**, junto com o horário individual). Veja [[Cronograma]].

## Roteiro de 15 minutos

| # | Slide | Mensagem | Tempo | Fonte |
|---|---|---|---:|---|
| 1 | Problema e pergunta | Identificar sistemas dinâmicos com SSMs (Mamba-3) e comparar com métodos tradicionais: vale a pena? | 1 min | [[Visao geral]], [[Decisao 2026-10 - Tese identificacao vs tradicionais]] |
| 2 | O que mudou desde a A2 | As críticas do relatório 2 (grades na borda, três sementes, teste reutilizado, sem GRU, sem intervalos) e o que foi feito | 1 min | [[Relatorio 2]], [[E004 - Duffing com ruido]] |
| 3 | Cenários | Duffing sem e com ruído, Silverbox (dados reais) e, se rodou, saturação e atrito. Dizer o que ficou de fora e por quê | 2 min | [[E005 - Duffing v2]], [[E006 - Duffing com ruido v2]], [[E007 - Silverbox]], [[E008 - Saturacao e atrito]] |
| 4 | Famílias comparadas | ARX, NARX completo, FROLS, NARX por erro de simulação; GRU e Mamba-3 com parâmetros próximos | 2 min | [[Protocolo comum]] |
| 5 | Protocolo | Contrato único (256 medições, 50 passos), escolha só na validação, pré-registro em commit, teste final lido uma vez | 2 min | [[Protocolo comum]], [[Decisoes e propostas]] |
| 6 | Hipóteses e critérios | H1, H2 e H3 como foram escritas antes dos ensaios; equivalência quando o intervalo contém o zero | 1 min | pré-registro, seção 8 |
| 7 | Resultados | Tabela e figura por cenário, com intervalos; veredito de cada hipótese, inclusive "refutada" ou "equivalente" | 3 min | notas dos ensaios (campo Resultado) |
| 8 | Custo e fidelidade | Custo de ajuste por família (E010) e comparação com os kernels oficiais (E011) | 1,5 min | [[E010 - Custo computacional]], [[E011 - Kernels oficiais]] |
| 9 | Limitações | Um PC, uma planta real, intervalo otimista no Silverbox, ensaios cortados, teto de termos que favorece os tradicionais, uso de assistente | 1 min | notas dos ensaios |
| 10 | Conclusão e próximos passos | O que a evidência sustenta e o que não sustenta; MPC e Mamba-2 como trabalho futuro | 0,5 min | [[Estado atual]] |

Soma: 15 minutos. O slide 7 é o que mais pode crescer; se faltar tempo, cortar o slide 2 antes de cortar resultados.

## Material para cada slide (a preparar)

- Figuras: uma por cenário, geradas por `experimentos/figuras_relatorio_3.py` a partir de resultados gravados (script em preparo, com apoio do assistente). Reaproveitar as de `Anexos/` só para recordar o E001 e o E002.
- Tabelas: copiadas das notas dos ensaios, **depois** da leitura única do teste.
- Não mostrar nenhum número que não esteja em uma nota de ensaio ou em `resultados/`.

## Perguntas que o grupo deve saber responder sem o assistente

- Que informação está disponível na origem de cada previsão? Como garantimos que medição futura não entra no modelo?
- Por que o teste final só foi lido uma vez e depois de congelar as escolhas? O que o pré-registro fixou e o que mudou por emenda?
- O que é o NARX por erro de simulação e por que o NARX do E004 falhou com ruído?
- Por que comparar contra a medição e não contra a saída sem ruído?
- Qual é "o melhor tradicional" em H3 e por que o teto de 2.000 termos?
- Por que cinco sementes, e por que a busca usa só duas?
- O que o E011 mostra e o que não mostra sobre a nossa implementação do Mamba-3?
- O que o Silverbox acrescenta às plantas simuladas, e por que o intervalo é otimista?
- O que foi cortado e como isso limita a conclusão?
- Qual foi o papel do assistente de IA e o que o grupo revisou?

## Antes de 08/12

- [ ] Dividir a fala entre os integrantes (a combinar).
- [ ] Montar os slides com os números do G5.
- [ ] Ensaiar com cronômetro, em voz alta, sem o assistente, e depois ensaiar as perguntas.
- [ ] Confirmar no Moodle data, horário individual e local.
- [ ] Depois da apresentação: registrar o retorno da banca e pedir ao orientador o envio da nota.

Veja [[Tarefas]] e [[Apresentacao 2]] (formato da apresentação anterior).
