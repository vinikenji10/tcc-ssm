---
tipo: acompanhamento
status: atualizado
atualizado: 2026-11-29
tags: [tcc, acompanhamento, a3]
---

# Estado atual

Atualização de **domingo, 29/11/2026, 06h30** (a de sábado à tarde continua abaixo), a partir dos arquivos do repositório (ramo `a3-ensaios`) e das conferências do dia. O que foi **observado** vem separado do que é **estimativa** ou **proposta**. Tudo o que aparece como feito foi preparado com apoio do assistente; o grupo e o orientador ainda não revisaram o código, o pré-registro nem as emendas.

> [!warning] Resumo (domingo 29/11, 06h30)
> **Os treinos do E005, do E006 e do E007 terminaram e as três seleções estão congeladas** (fila vazia às 06h29, todas as tarefas com código 0; commit local `0a5cde4`, sem push). **Nenhum teste final foi lido.** A leitura espera Vinicius decidir a Emenda 3: se o E008 rodar, as seleções dele também precisam estar congeladas antes da primeira leitura. Pela letra do pré-registro, o E008 e o E009 estão cortados (veja [[Decisoes e propostas]]).

## Pronto (observado)

| Frente | Estado | Evidência |
|---|---|---|
| Ambiente no PC (G0) | PyTorch 2.14.1+cu132, Python 3.13, RTX 4060. E001 reproduz dentro da precisão numérica; a rede treina em CUDA com erro de validação de 1,2996 × 10⁻² m (Mac: 1,3008 × 10⁻² m) | `planejamento/registro-ambiente-pc-2026-11-21.md` |
| Pré-registro (G1) | Aprovado por Vinicius em 21/11, com cinco decisões; commit `7370a66` | `planejamento/pre-registro-a3.md`; [[Decisoes e propostas]] |
| Emendas 1 e 2 | Escritas antes de gerar qualquer dado de cenário. Emenda 1 no commit `17b585d`; Emenda 2 no `fbc1d9a` | idem |
| Protocolo v2 e leitura única do teste | Dados com teste reservado, contrato único, bootstrap, seleção congelada | `experimentos/protocolo_v2.py`, `avaliar_teste_final.py`, `congelar_selecao_v2.py`; [[Protocolo comum]] |
| Tradicionais fortes | ARX, NARX completo, FROLS e NARX por erro de simulação, com estado inicial `medido` ou `janela` | `planejamento/registro-tradicionais-v2-2026-11-21.md` |
| GRU e Mamba-3 no mesmo laço | GRU com 35.087 parâmetros; busca em duas etapas de sementes; teto de tempo por treino | `planejamento/registro-neural-v2-2026-11-21.md` |
| Silverbox (E007) | Baixado com autorização de Vinicius; índices oficiais conferem; 24 segmentos de treino, 4 de validação, 28 de teste; cenário montado fora do Git | `planejamento/registro-silverbox-2026-11-21.md` |
| E008 e E009 | Planta com saturação e atrito, multisseno e configurações prontas; nada gerado | `planejamento/registro-plantas-v2-2026-11-21.md` |
| E011 (kernels oficiais) | **Concluído em 21/11**: diferença de 0,19 % a 0,38 % na saída, do tamanho da aritmética bfloat16 do kernel oficial | [[E011 - Kernels oficiais]] |
| Verificação de hoje (G2) | Suíte completa com 162 testes OK (1 pulado, o de treino longo); ensaio curto de ponta a ponta pela linha de comando em dados temporários (semente 4242, fora do pré-registro) | commit local `fbc1d9a` ("Portão G2"), **ainda sem push** |
| Dados dos cenários | E005 e E006 gerados **uma única vez** às 18h10 (semente 20261121); E007 já montado | `resultados/e005-dados-v1`, `resultados/e006-dados-v1`, `dados-externos/silverbox/e007` |

## Escolhas na validação (observado, 29/11)

Nota de validação: RMSE da simulação de 50 passos contra a medição, média das 5 sementes nas redes. Volts no E007, metros nos outros.

| Cenário | Melhor tradicional | GRU | Mamba-3 | Tempo do Mamba-3 |
|---|---|---|---|---:|
| E005 (sem ruído) | NARX completo, 2,5 × 10⁻¹⁰ | `lr3e-3-multi_step`, 9,91 × 10⁻⁴ | `lr1e-2-one_step`, 1,746 × 10⁻² | 3 h 09 min |
| E006 (com ruído) | NARX-SE (`janela`), 1,99 × 10⁻² | `lr1e-3-one_step`, 2,016 × 10⁻² | `lr3e-3-one_step`, 2,301 × 10⁻² | 3 h 10 min |
| E007 (Silverbox) | NARX-SE, 3,10 × 10⁻⁴ | `lr3e-3-one_step`, 3,61 × 10⁻⁴ | `lr1e-2-multi_step`, 1,511 × 10⁻³ | 4 h 07 min |

São números de **validação**: não decidem H1, H2 nem H3. No E005, as sementes 3 a 5 do Mamba-3 foram bem piores que as duas primeiras (sensibilidade à semente; descritivo). Custo registrado do E005 (`resultados/e010-registros-e005-v1`): a razão de relógio Mamba-3/tradicional passa de 100 com qualquer denominador (163 contra a execução tradicional inteira, 178 contra só o NARX completo); H2 ainda depende do RMSE do teste. Detalhes e horários em `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.

## Rodando no sábado (registro de 28/11; estimativas não são resultado)

- **Fila da GPU**, iniciada às 18h11 (`experimentos/fila_execucoes.py`, registros em `resultados/fila-a3-v2/`; a v1 caiu na largada, veja o [[Diario]]): uma tarefa por vez, até 3 treinos ao mesmo tempo dentro de cada tarefa. Ordem: E006 GRU, E006 Mamba-3, E005 GRU, E005 Mamba-3, E007 GRU, E007 Mamba-3.
- **Tradicionais na CPU**: concluídos para E006, E005 e E007 em 44 a 75 s cada, só na validação (escolhas em `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`).
- **Atualização das 19h40 (observado):** a GRU do E006 terminou às 19h06 (21 min), com a configuração `lr1e-3-one_step` e nota de validação de 2,0158 × 10⁻² m; o Mamba-3 do E006 está rodando (150 épocas em 32 min no primeiro lote de vários passos). Os congelamentos das seleções entraram na fila, logo depois do Mamba-3 de cada cenário. O código que lê o teste final passou por duas revisões independentes e foi corrigido (commits `997e23a` e `719a8ad`). **Estimativa:** E006 termina perto das 23h30 de sábado, E005 perto das 4h30 e E007 perto das 10h de domingo.
- **Estimativa** a partir das medidas da Emenda 2: cerca de 5 h por cenário; fim do E007 por volta da manhã de domingo 29/11. Pode encurtar com a parada pela validação ou alongar com a carga do PC.
- **Em preparo, com apoio do assistente:** revisão independente do código de leitura do teste; rascunho do relatório 3 (`relatorio-3/`, só o método, sem números); scripts de custo (E010) e de figuras.

## O que falta

1. ~~Terminar os treinos e os tradicionais dos três cenários~~ (feito em 29/11, 06h29).
2. ~~Congelar as seleções do E005, do E006 e do E007 e colocá-las em commit~~ (feito, `0a5cde4`). O portão G4 fecha quando a Emenda 3 for decidida (com o E008, as seleções dele entram antes).
3. **Só então** ler o teste final, uma vez por cenário (portão G5): [[E005 - Duffing v2]], [[E006 - Duffing com ruido v2]], [[E007 - Silverbox]].
4. Medir o custo ([[E010 - Custo computacional]]).
5. Figuras, tabelas e o veredito de H1, H2 e H3 a partir dos números, incluindo o caso de a tese ser refutada.
6. Relatório 3, versão completa para o grupo e o orientador em 04/12; ensaio da [[Apresentacao A3]].
7. Push do ramo `a3-ensaios` e integração: só com autorização de Vinicius.

## Decisão pendente de Vinicius

As datas de corte de 25/11 e 27/11 venceram por causa do atraso de execução, não por algo observado nos dados. Pela letra do pré-registro (seção 11), o [[E009 - Varreduras]] e o [[E008 - Saturacao e atrito]] estão cortados e o experimento encerra no fim de domingo 29/11. **Proposta de Emenda 3** (não aplicada): rodar o E008a, e talvez o E008b, no domingo, quando a GPU ficar livre. As opções e a conta de tempo estão em [[Decisoes e propostas]] e em `planejamento/proposta-emenda-3-2026-11-28.md`. A emenda só vale se Vinicius a aprovar e se estiver em commit antes de gerar qualquer dado do E008.

## Datas

- **Domingo 29/11, fim do dia:** encerrar os experimentos (seção 11), salvo emenda.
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

