---
tipo: acompanhamento
status: atualizado
atualizado: 2026-11-29
tags: [tcc, acompanhamento, a3]
---

# Estado atual

Atualização de **domingo, 29/11/2026, por volta das 13h30** (a de sábado continua abaixo, como registro), a partir dos arquivos do repositório (ramo `a3-ensaios`) e das conferências do dia. O que foi **observado** vem separado do que é **estimativa** ou **proposta**. Tudo o que aparece como feito foi preparado com apoio do assistente; o grupo e o orientador ainda não revisaram o código, o pré-registro nem as emendas.

> [!warning] Resumo (domingo 29/11, por volta das 13h30)
> **A Emenda 3 foi aprovada por Vinicius às 9h50, na opção A** (commit local `9c23ccf`, sem push): o [[E008 - Saturacao e atrito]] roda hoje, o [[E009 - Varreduras]] continua cortado. Os dados do E008a e do E008b foram gerados às 09h54, depois do commit, e a **fila v3** começou às 09h54. **A seleção do E008a foi congelada às 13h26** (commit local `6c2e4f0`, sem push); o **E008b está na fila** (GRU iniciada às 13h26, Mamba-3 em seguida). As seleções do E005, do E006 e do E007 estão congeladas desde a manhã (commit `0a5cde4`). **Nenhum teste final foi lido.** A leitura de cada cenário espera o congelamento do E008b em commit (portão G4) e pode ir até segunda 30/11. **Estimativa** (não é resultado): a fila v3 termina perto das 17h a 18h de hoje; limite às 23h59. Veja [[Decisoes e propostas]].

## Pronto (observado)

| Frente | Estado | Evidência |
|---|---|---|
| Ambiente no PC (G0) | PyTorch 2.14.1+cu132, Python 3.13, RTX 4060. E001 reproduz dentro da precisão numérica; a rede treina em CUDA com erro de validação de 1,2996 × 10⁻² m (Mac: 1,3008 × 10⁻² m) | `planejamento/registro-ambiente-pc-2026-11-21.md` |
| Pré-registro (G1) | Aprovado por Vinicius em 21/11, com cinco decisões; commit `7370a66` | `planejamento/pre-registro-a3.md`; [[Decisoes e propostas]] |
| Emendas 1 e 2 | Escritas antes de gerar qualquer dado de cenário. Emenda 1 no commit `17b585d`; Emenda 2 no `fbc1d9a` | idem |
| Emenda 3 | Aprovada por Vinicius em 29/11, por volta das 9h50, na opção A, antes de qualquer dado do E008 e de qualquer leitura de teste; commit local `9c23ccf` (sem push) | fim de `planejamento/pre-registro-a3.md`; [[Decisoes e propostas]] |
| Protocolo v2 e leitura única do teste | Dados com teste reservado, contrato único, bootstrap, seleção congelada | `experimentos/protocolo_v2.py`, `avaliar_teste_final.py`, `congelar_selecao_v2.py`; [[Protocolo comum]] |
| Tradicionais fortes | ARX, NARX completo, FROLS e NARX por erro de simulação, com estado inicial `medido` ou `janela` | `planejamento/registro-tradicionais-v2-2026-11-21.md` |
| GRU e Mamba-3 no mesmo laço | GRU com 35.087 parâmetros; busca em duas etapas de sementes; teto de tempo por treino | `planejamento/registro-neural-v2-2026-11-21.md` |
| Silverbox (E007) | Baixado com autorização de Vinicius; índices oficiais conferem; 24 segmentos de treino, 4 de validação, 28 de teste; cenário montado fora do Git | `planejamento/registro-silverbox-2026-11-21.md` |
| E008 | Planta com saturação e atrito e multisseno prontos; dados do E008a e do E008b gerados em 29/11 às 09h54; E008a com seleção congelada às 13h26 (commit `6c2e4f0`); E008b rodando na fila v3 | `planejamento/registro-plantas-v2-2026-11-21.md`; `resultados/e008a-selecao-v1.json`; [[E008 - Saturacao e atrito]] |
| E009 | Configurações prontas; nada gerado; **cortado** (data de 25/11, corte mantido pela Emenda 3) | [[E009 - Varreduras]] |
| E011 (kernels oficiais) | **Concluído em 21/11**: diferença de 0,19 % a 0,38 % na saída, do tamanho da aritmética bfloat16 do kernel oficial | [[E011 - Kernels oficiais]] |
| Verificação de hoje (G2) | Suíte completa com 162 testes OK (1 pulado, o de treino longo); ensaio curto de ponta a ponta pela linha de comando em dados temporários (semente 4242, fora do pré-registro) | commit local `fbc1d9a` ("Portão G2"), **ainda sem push** |
| Dados dos cenários | E005 e E006 gerados **uma única vez** às 18h10 de 28/11 (semente 20261121); E007 já montado; E008a e E008b gerados **uma única vez** às 09h54 de 29/11, depois do commit da Emenda 3 | `resultados/e005-dados-v1`, `resultados/e006-dados-v1`, `dados-externos/silverbox/e007`, `resultados/e008a-dados-v1`, `resultados/e008b-dados-v1` |

## Escolhas na validação (observado, 29/11)

Nota de validação: RMSE da simulação de 50 passos contra a medição, média das 5 sementes nas redes. Volts no E007, metros nos outros.

| Cenário | Melhor tradicional | GRU | Mamba-3 | Tempo do Mamba-3 |
|---|---|---|---|---:|
| E005 (sem ruído) | NARX completo, 2,5 × 10⁻¹⁰ | `lr3e-3-multi_step`, 9,91 × 10⁻⁴ | `lr1e-2-one_step`, 1,746 × 10⁻² | 3 h 09 min |
| E006 (com ruído) | NARX-SE (`janela`), 1,99 × 10⁻² | `lr1e-3-one_step`, 2,016 × 10⁻² | `lr3e-3-one_step`, 2,301 × 10⁻² | 3 h 10 min |
| E007 (Silverbox) | NARX-SE, 3,10 × 10⁻⁴ | `lr3e-3-one_step`, 3,61 × 10⁻⁴ | `lr1e-2-multi_step`, 1,511 × 10⁻³ | 4 h 07 min |
| E008a (saturação e atrito, APRBS) | NARX-SE 25 termos (10,3), `medido`, 4,334 × 10⁻² | `lr3e-3-one_step`, 2,634 × 10⁻² | `lr1e-3-one_step` (ponta de baixo da grade de taxa), 3,443 × 10⁻² | 3 h 04 min |

São números de **validação**: não decidem H1, H2 nem H3. No **E008a**, as duas redes ficam abaixo do melhor tradicional (GRU < Mamba-3 < NARX-SE): é o primeiro cenário em que isso acontece na validação, mas **não decide H3**, que só se lê no teste final (98,33 %, competidores do Mamba-3: NARX-SE e GRU). Demais tradicionais do E008a: FROLS 25 termos 4,645 × 10⁻², ARX(32,24) 5,485 × 10⁻², NARX(12,12) grau 2 5,551 × 10⁻²; persistência 0,499 m (relatada, não compete). Sementes: GRU de 2,610 a 2,651 × 10⁻²; Mamba-3 de 3,235 a 3,684 × 10⁻² (a semente 3 foi até o máximo de épocas; nota da etapa 1, 3,396 × 10⁻²). Custo do E008a (E010, só registros, `resultados/e010-registros-e008a-v1/custo-registros.md`): tradicionais 67,44 s de relógio (3 processos × 2 threads), GRU 24,6 min, Mamba-3 3,07 h, razão Mamba-3/tradicionais inteiros de 163,9; descritivo, porque o critério do H2 só vale no E005 (Emenda 3, item 6). No E005, as sementes 3 a 5 do Mamba-3 foram bem piores que as duas primeiras (sensibilidade à semente; descritivo). Custo registrado do E005 (`resultados/e010-registros-e005-v1`): a razão de relógio Mamba-3/tradicional passa de 100 com qualquer denominador (163 contra a execução tradicional inteira, 178 contra só o NARX completo); H2 ainda depende do RMSE do teste. Pela Emenda 3 (item 6), o critério do H2 usa a execução tradicional inteira do E005 (razão de 163,0, critério ≥ 100); a razão contra só o NARX completo (177,6) é descritiva. Essa definição foi aprovada quando os dois números já eram conhecidos. Detalhes e horários em `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.

## Rodando no domingo (fila v3; estimativas não são resultado)

- **Fila v3 da GPU**, iniciada às 09h54 de 29/11 (`resultados/fila-a3-v3/fila.txt`, estado em `resultados/fila-a3-v3/estado.jsonl`). Ordem: tradicionais do E008a e do E008b (CPU); depois GRU, Mamba-3 e congelamento do E008a; depois o mesmo do E008b.
- **Observado às 09h56:** tradicionais do E008a concluídos (68 s, código 0); os do E008b começaram em seguida e terminaram às 09h57 (114 s, código 0).
- **Observado às 10h22:** GRU do E008a concluída (25 min, 1.477 s, código 0).
- **Observado às 13h26:** Mamba-3 do E008a concluído (3 h 04 min, 11.052 s, código 0) e seleção do E008a congelada (`resultados/e008a-selecao-v1.json`); commit local `6c2e4f0` às 13h27 (sem push). Logs em `resultados/fila-a3-v3/` (`e008a-gru.log`, `e008a-mamba3.log`, `congelar-e008a.log`). Em seguida, a GRU do E008b começou (13h26); depois vêm o Mamba-3 e o congelamento do E008b.
- **Estimativa:** com os tempos do E008a, o E008b termina perto das 17h a 18h de domingo. Encerramento dos treinos às 23h59 (Emenda 3, item 2); se o E008b não terminar, ele sai inteiro.
- **Depois da fila:** commit da seleção do E008b (portão G4) e leitura única do teste de cada cenário (E005, E006, E007, E008a, E008b).

## Rodou no sábado (registro de 28/11; estimativas não são resultado)

- **Fila da GPU**, iniciada às 18h11 (`experimentos/fila_execucoes.py`, registros em `resultados/fila-a3-v2/`; a v1 caiu na largada, veja o [[Diario]]): uma tarefa por vez, até 3 treinos ao mesmo tempo dentro de cada tarefa. Ordem: E006 GRU, E006 Mamba-3, E005 GRU, E005 Mamba-3, E007 GRU, E007 Mamba-3.
- **Tradicionais na CPU**: concluídos para E006, E005 e E007 em 44 a 75 s cada, só na validação (escolhas em `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`).
- **Atualização das 19h40 (observado):** a GRU do E006 terminou às 19h06 (21 min), com a configuração `lr1e-3-one_step` e nota de validação de 2,0158 × 10⁻² m; o Mamba-3 do E006 está rodando (150 épocas em 32 min no primeiro lote de vários passos). Os congelamentos das seleções entraram na fila, logo depois do Mamba-3 de cada cenário. O código que lê o teste final passou por duas revisões independentes e foi corrigido (commits `997e23a` e `719a8ad`). **Estimativa:** E006 termina perto das 23h30 de sábado, E005 perto das 4h30 e E007 perto das 10h de domingo.
- **Estimativa** a partir das medidas da Emenda 2: cerca de 5 h por cenário; fim do E007 por volta da manhã de domingo 29/11. Pode encurtar com a parada pela validação ou alongar com a carga do PC.
- **Em preparo, com apoio do assistente:** revisão independente do código de leitura do teste; rascunho do relatório 3 (`relatorio-3/`, só o método, sem números); scripts de custo (E010) e de figuras.

## O que falta

1. ~~Terminar os treinos e os tradicionais do E005, do E006 e do E007~~ (feito em 29/11, 06h29).
2. ~~Congelar as seleções do E005, do E006 e do E007 e colocá-las em commit~~ (feito, `0a5cde4`).
3. ~~Decidir a Emenda 3~~ (aprovada por Vinicius em 29/11, por volta das 9h50, na opção A; commit `9c23ccf`).
4. Terminar a fila v3: ~~tradicionais, GRU, Mamba-3 e congelamento do E008a~~ (feito às 13h26, commit `6c2e4f0`); GRU, Mamba-3 e congelamento do E008b, até 23h59 de domingo (se não terminar, o E008b sai inteiro). **Estimativa:** fim perto das 17h a 18h.
5. Commit da seleção do E008b (fecha o portão G4; a do E008a já está em `6c2e4f0`).
6. **Só então** ler o teste final, uma vez por cenário (portão G5), até segunda 30/11: [[E005 - Duffing v2]], [[E006 - Duffing com ruido v2]], [[E007 - Silverbox]], [[E008 - Saturacao e atrito]] (E008a e E008b).
7. ~~Registros e medição dedicada do custo ([[E010 - Custo computacional]]) no E005, no E006 e no E007~~ (feito em 29/11, `125f239`). Falta juntar o custo do E005 (163,0 pela Emenda 3, item 6) ao RMSE do teste no veredito de H2; a medição dedicada é descritiva.
8. Figuras, tabelas e o veredito de H1, H2 e H3 a partir dos números, incluindo o caso de a tese ser refutada.
9. Relatório 3, versão completa para o grupo e o orientador em 04/12; ensaio da [[Apresentacao A3]].
10. Push do ramo `a3-ensaios` e integração: só com autorização de Vinicius.

## Decisão de Vinicius: Emenda 3 (tomada em 29/11)

As datas de corte de 25/11 e 27/11 venceram por causa do atraso de execução, não por algo observado nos dados. **Vinicius aprovou a Emenda 3 em 29/11, por volta das 9h50, na opção A** (texto no fim de `planejamento/pre-registro-a3.md`; commit local `9c23ccf`, sem push), antes de gerar qualquer dado do E008 e de ler qualquer teste. Em resumo: o E008a e o E008b rodam no domingo, depois do E007; os treinos encerram às 23h59 de domingo; o E009 continua cortado; o Bonferroni continua sobre três cenários (98,33 %); as leituras do teste vão até segunda 30/11, depois de todas as seleções congeladas e em commit; o custo do H2 fica definido (item 6); a análise de sensibilidade não roda. Detalhes e o histórico da proposta em [[Decisoes e propostas]].

Continua com Vinicius a autorização do push (item 10 de "O que falta").

## Datas

- **Domingo 29/11, 23h59:** encerramento dos treinos (seção 11 e Emenda 3, item 2).
- **Segunda 30/11:** prazo das leituras do teste final, depois do portão G4 (Emenda 3, item 5).
- **Sexta 04/12:** versão completa do relatório para o grupo e o orientador (do plano; nada combinado com eles).
- **Segunda 07/12, até 20h:** entrega da A3 no Moodle e ao orientador. **Data inferida; confirmar no Moodle.**
- **Terça 08/12:** apresentação presencial, 15 min + 5 min de perguntas. **Confirmar no Moodle** a data, o horário individual e o local.

Veja [[Cronograma]] e [[Tarefas]].

## O que ainda não foi visto por outras pessoas

O pré-registro e as emendas foram aprovados por Vinicius; os demais integrantes e o orientador ainda não os viram. Também não há registro, no vault, do retorno da banca e do orientador em 27/10.

## Histórico (até 26/10/2026)

O texto abaixo era o estado de 26/10 e continua válido para o E001 a E004. Ficou **superado** no ponto "Próxima mudança de estágio": a tese e o recorte mudaram em 26/10 e o plano da A3 é de 21/11. Os números de E003 e E004 serão refeitos no protocolo v2 (E005 e E006); os antigos não são apagados.


Atualização baseada nos arquivos e na execução local de 12/10/2026.

| Frente | Estágio | Evidência ou próximo marco |
|---|---|---|
| Pesquisa introdutória | Registrada no relatório 1 | [[Relatorio 1.pdf]] |
| Plano para relatório 2 | Elaborado; recorte a discutir | [[Cronograma]] e [[Decisoes e propostas]] |
| Simulação linear | Implementada e executada | [[E001 - Referencias lineares]] |
| Dados | 30 trajetórias, 61.440 transições | [[Protocolo comum]] |
| Persistência e ARX | Ajustados e avaliados | ARX(2,2) selecionado pela validação |
| Verificações da base | Oito passaram | Testes físicos, causalidade e protocolo |
| Mamba-3 | Treinado e avaliado no protocolo do E001 em 17/10; três sementes | [[E002 - Mamba-3]] |
| Planta não linear (Duffing) | Executada em 26/10, com NARX polinomial | [[E003 - Duffing]] |
| Ruído de medição | Um nível (2 cm) avaliado em 26/10 | [[E004 - Duffing com ruido]] |
| Comparação com Mamba-2 | Fora do foco atual | A tese agora compara com métodos tradicionais |
| MPC | Fora do objetivo desde 26/10 | Extensão opcional; veja [[Decisao 2026-10 - Tese identificacao vs tradicionais]] |
| Documentação do grupo | Vault criado | [[Como colaborar]] |

## Primeiro resultado

O ARX alcançou RMSE de aproximadamente **1,10 × 10⁻¹³ m** sobre trajetórias previstas de 50 passos na planta linear sem ruído. Descrever como erro próximo da precisão numérica, sem atribuir significado prático às últimas casas decimais.

Isso estabelece uma referência no cenário ideal.

Em 17/10, a rede com um bloco Mamba-3 errou em média **1,16 × 10⁻² m** nas mesmas simulações de 50 passos (três sementes), contra 0,684 m da persistência. Ela aprende a dinâmica, mas não chega à exatidão do ARX na planta linear sem ruído. Veja [[E002 - Mamba-3]].

Em 26/10, na planta de Duffing, a rede ficou entre o ARX (8,9 cm) e o NARX polinomial, que é quase exato. Com ruído de 2 cm, a execução registrada mostrou a rede muito abaixo do NARX(4,4), mas a revisão encontrou um artefato de grade: com 10 atrasos, o NARX chega a 1,9 cm, equivalente à rede (1,5 cm). A hipótese de interesse (H3) está em aberto. Veja [[E004 - Duffing com ruido]].

## Próxima mudança de estágio

A primeira execução do Mamba-3 está registrada. Próximos marcos: revisão do grupo, conversa com o orientador e redação do relatório 2. Extensões possíveis: Mamba-2, ruído ou mola cúbica. Veja [[Tarefas]].

## Como atualizar

Ao concluir uma etapa, inserir aqui o estágio e um link para o registro correspondente. Não marcar como concluído apenas porque existe um plano ou um script ainda não executado.

