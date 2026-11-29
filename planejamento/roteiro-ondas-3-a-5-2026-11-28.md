# Roteiro das Ondas 3 a 5 - a partir de 28/11/2026

**Natureza:** roteiro operacional do orquestrador, com apoio do assistente. Diz o que já foi feito, o que está rodando e os comandos exatos dos próximos passos. Não muda nenhuma regra do pré-registro (`planejamento/pre-registro-a3.md`).
Todos os comandos rodam na raiz do repositório, no Git Bash, com `export PYTHONUTF8=1`. No PowerShell: `$env:PYTHONUTF8 = "1"` e `.venv\Scripts\python.exe`.

## 1. Feito em 28/11

| Hora | Passo | Evidência |
|---|---|---|
| 18h | Portão G2: suíte completa, 162 testes OK, 1 pulado (treino longo, `TCC_TESTES_LONGOS=1`) | log no scratchpad da sessão; repetível com o comando da seção 6 |
| 18h | Ensaio curto de ponta a ponta pela linha de comando (gerar, tradicionais, GRU, Mamba-3, congelar, teste final), em dados temporários com a semente 4242, fora do pré-registro | scratchpad da sessão; nada em `resultados/` |
| 18h09 | Commit local `fbc1d9a` "Portão G2: modelos v2, Silverbox, congelamento e Emenda 2" | `git log` (sem push) |
| 18h10 | Dados do E005 e do E006 gerados uma única vez | `resultados/e005-dados-v1`, `resultados/e006-dados-v1` (manifestos com SHA-256) |
| 18h11 | Fila da GPU iniciada, como processo independente da sessão (v1) | `resultados/fila-a3-v1/estado.jsonl` |
| 18h11 | Tradicionais do E006, E005 e E007 na CPU | `resultados/e00X-tradicionais-v1` |
| 18h11 | **Falha na largada da fila v1:** os 3 primeiros treinos da GRU do E006 caíram ao iniciar (`FileNotFoundError` em `treinos/*/semente*/trabalho.json`), porque `--saida` relativo vira caminho relativo para os processos de treino, que rodam com `cwd` em `experimentos/` (`experimento_neural_v2.py:230-233`). Nenhum treino rodou. Percebido às 18h44 | `resultados/e006-gru-v1/treinos/*/semente*/log.txt` (pasta mantida como registro) |
| 18h45 | Fila v1 esvaziada; **fila v2** iniciada com caminhos absolutos; GRU do E006 em `resultados/e006-gru-v2`. O executor parado da v1 (processos 20180/34140, e a fila v1, 11332/11600) não pôde ser encerrado pelo assistente (permissão negada) e fica ocioso: não usa a GPU | `resultados/fila-a3-v2/estado.jsonl`; nota em `resultados/fila-a3-v1/fila.txt` |
| 18h50 | Revisão independente do código de leitura do teste: 2 bloqueantes (B1: GRU seria lida em TF32, porque `avaliar_teste_final.py` não chamava `configure_determinism`; B2: divergência não valia infinito na camada A e nos grupos de amplitude), 3 importantes e 2 menores. Corrigidos só em `avaliar_teste_final.py` e `congelar_selecao_v2.py` (o congelamento tolera mudança nesses dois), com testes; código de modelo intacto (`git diff` vazio). 87 testes OK nas suítes de protocolo, congelamento, avaliação, figuras e custo | seção 5; testes em `experimentos/test_avaliar_teste_final.py` |

| 19h06 | GRU do E006 concluída em 21 min, código 0. Escolhida `lr1e-3-one_step`; nota de validação (média das 5 sementes) de 2,0158e-2 m. Mamba-3 do E006 iniciado em seguida | `resultados/e006-gru-v2/selecao-validacao.json`; `resultados/fila-a3-v2/e006-gru.log` |
| 19h30 | Segunda revisão independente das correções: nenhum bloqueante. Corrigidos: `--recalcular` passa a refazer as métricas a partir das previsões (antes copiava as gravadas); hash do estado gravado e conferido; recálculo registra o código alterado desde o congelamento; `.gitignore` automático na saída de cenário com dados de terceiros; aviso se BLAS não estiver com 2 threads. 98 testes OK; ensaio de ponta a ponta na GPU (dados temporários) OK: TF32 desligado, ensaio na validação com diferença 0, recálculo igual, segunda leitura recusada | `experimentos/test_avaliar_teste_final.py` |

| 22h16 | Mamba-3 do E006 concluído em 3 h 10 min, código 0 (a parada pela validação encurtou os treinos). Escolhida `lr3e-3-one_step`; nota de validação (5 sementes) de 2,3014e-2 m. Congelamento do E006 feito pela fila, código 0: `resultados/e006-selecao-v1.json`, 7 famílias, melhor tradicional NARX-SE, H3 a 98,33 %; as notas registram que só `avaliar_teste_final.py` mudou depois das execuções. GRU do E005 iniciada | `resultados/e006-mamba3-v1`, `resultados/fila-a3-v2/congelar-e006.log` |

| 22h47 | GRU do E005 concluída em 31 min, código 0. Escolhida `lr3e-3-multi_step`; nota de validação (5 sementes) de 9,910e-4 m. Mamba-3 do E005 iniciado | `resultados/e005-gru-v1`, `resultados/fila-a3-v2/e005-gru.log` |
| dom 01h56 | Mamba-3 do E005 concluído em 3 h 09 min (11.337 s), código 0. Os 6 treinos de vários passos foram até o máximo de 300 épocas (cerca de 1 h cada); escolhida `lr1e-2-one_step` (etapa 1: 7,561e-3 m; sementes 3 a 5 bem piores, 0,0140, 0,0243 e 0,0339 m, as duas últimas paradas pela validação nas épocas 130 e 180); nota de validação (5 sementes) de 1,746e-2 m. Congelamento do E005 com código 0: 7 famílias, melhor tradicional `narx_completo`, H3 descritivo a 95 %. GRU do E007 iniciada | `resultados/e005-mamba3-v1`, `resultados/e005-selecao-v1.json`, `resultados/fila-a3-v2/e005-mamba3.log`, `resultados/fila-a3-v2/congelar-e005.log` |
| dom 02h22 | GRU do E007 concluída em 26 min (1.558 s), código 0. Escolhida `lr3e-3-one_step`; nota de validação (5 sementes) de 3,607e-4 V (o log escreve "m", rótulo fixo do código; no Silverbox a saída é em volts). Para comparar: NARX-SE, o melhor tradicional na validação, 3,10e-4 V. Mamba-3 do E007 iniciado | `resultados/e007-gru-v1`, `resultados/fila-a3-v2/e007-gru.log` |
| dom 06h29 | Mamba-3 do E007 concluído em 4 h 07 min (14.837 s), código 0. Os 9 treinos de vários passos foram até o máximo de 300 épocas (cerca de 70 min cada). Escolhida `lr1e-2-multi_step` (etapa 1: 1,454e-3 V; sementes 3 a 5: 1,435e-3, 1,732e-3 e 1,481e-3 V); nota de validação (5 sementes) de 1,511e-3 V. Congelamento do E007 com código 0: 7 famílias, melhor tradicional `narx_se`, H3 confirmatório a 98,33 %. **Fila vazia às 06h29.** As três seleções (E005, E006, E007) estão congeladas. A leitura dos testes espera a decisão da Emenda 3: com a opção A, o pré-registro pede todas as seleções congeladas e em commit, inclusive as do E008, antes da primeira leitura | `resultados/e007-mamba3-v1`, `resultados/e007-selecao-v1.json`, `resultados/fila-a3-v2/e007-mamba3.log`, `resultados/fila-a3-v2/congelar-e007.log` |
| dom 06h35 | E010: `custo_e010.py registros` (só registros) e `medir` (GPU livre, só `dados-desenvolvimento.npz`) nos três cenários, sem erro. No E005, razão de relógio Mamba-3/tradicional de 163,0 contra a execução tradicional inteira e de 177,6 contra só o NARX completo (as duas ≥ 100; H2 ainda depende do RMSE do teste). Simulação de 50 passos das 545 origens de validação do E005: Mamba-3 1,18 s na GPU, GRU 41 ms, NARX completo 55 ms na CPU | `resultados/e010-registros-e00N-v1`, `resultados/e010-medicoes-e00N-v1` |
| dom 09h54 | **Emenda 3 aprovada por Vinicius (opção A)** e aplicada no pré-registro, commit `9c23ccf` (09h54m08s). Dados do E008a e do E008b gerados uma única vez às 09h54m14s a 09h54m23s, depois do commit. Fila v3 iniciada às 09h54m52s (`resultados/fila-a3-v3/`): tradicionais do E008a e do E008b, GRU, Mamba-3 e congelamento do E008a, depois do E008b. Os testes do E005 ao E007 só são lidos depois do congelamento do E008 em commit (Emenda 3, item 5) | `planejamento/pre-registro-a3.md`, `resultados/e008a-dados-v1`, `resultados/e008b-dados-v1`, `resultados/fila-a3-v3/fila.txt` |
| dom 09h58 | Tradicionais do E008a (68 s) e do E008b (114 s), código 0. E008a: NARX-SE 25 termos (10,3) `medido` 4,33e-2 m (melhor), FROLS 4,65e-2, ARX(32,24) 5,49e-2, NARX(12,12) grau 2 5,55e-2. E008b: NARX-SE 50 termos (10,3) `medido` 2,05e-2 m (melhor), FROLS 50 termos 2,24e-2, NARX(10,10) grau 3 2,30e-2, ARX(8,4) 3,52e-2; no E008b o FROLS e o NARX-SE chegaram ao teto de 50 termos. GRU do E008a iniciada. Commit `500002a` (dados e tradicionais do E008, relatório e vault com a Emenda 3) | `resultados/e008a-tradicionais-v1`, `resultados/e008b-tradicionais-v1`, `resultados/fila-a3-v3/` |
| dom 10h22 | GRU do E008a concluída em 25 min (1.477 s), código 0. Escolhida `lr3e-3-one_step`; nota de validação (5 sementes) de 2,634e-2 m, abaixo do NARX-SE (4,33e-2 m). Mamba-3 do E008a iniciado | `resultados/e008a-gru-v1`, `resultados/fila-a3-v3/e008a-gru.log` |
| dom 13h26 | Mamba-3 do E008a concluído em 3 h 04 min (11.052 s), código 0. Escolhida `lr1e-3-one_step` (ponta de baixo da grade de taxa); nota de validação (5 sementes) de 3,443e-2 m: abaixo do NARX-SE (4,33e-2 m), acima da GRU (2,63e-2 m). Semente 3 parou no máximo de épocas. E008a congelado (`resultados/e008a-selecao-v1.json`, melhor tradicional NARX-SE, H3 com 98,33 %, confirmatório). GRU do E008b iniciada | `resultados/e008a-mamba3-v1`, `resultados/fila-a3-v3/e008a-mamba3.log`, `resultados/fila-a3-v3/congelar-e008a.log` |
| dom 13h56 | GRU do E008b concluída em 30 min (1.793 s), código 0. Escolhida `lr1e-2-multi_step` (ponta de cima da grade de taxa); nota de validação (5 sementes) de 1,178e-2 m, abaixo do NARX-SE (2,05e-2 m). Os treinos de vários passos foram ao máximo de 300 épocas. Mamba-3 do E008b iniciado | `resultados/e008b-gru-v1`, `resultados/fila-a3-v3/e008b-gru.log` |
| dom 16h50 | Mamba-3 do E008b concluído em 2 h 53 min (10.397 s), código 0. Escolhida `lr3e-3-one_step`; nota de validação (5 sementes) de 1,880e-2 m: abaixo do NARX-SE (2,05e-2 m), acima da GRU (1,18e-2 m). E008b congelado (`resultados/e008b-selecao-v1.json`, melhor tradicional NARX-SE, H3 descritivo a 95 %). **Fila v3 vazia às 16h49**, todas as tarefas com código 0, antes do limite de 23h59. Hashes de código das 5 seleções conferidos com os arquivos atuais (SHA-256 com fim de linha LF): iguais. E010 `registros` do E008b feito | `resultados/e008b-mamba3-v1`, `resultados/fila-a3-v3/congelar-e008b.log`, `resultados/e010-registros-e008b-v1` |
| dom 16h51 | Commit do **portão G4** (`4d8c7a7`, 16h50m53s) e fila **v4** aberta às 16h51 (`resultados/fila-a3-v4/`, OPENBLAS/OMP com 2 threads, sem `--lote`). Uma leitura do teste por cenário, todas com código 0 e "Leitura 1, nenhum uso anterior": E006 (35 s), E005 (33 s), E007 (9 min 24 s, com a camada A), E008a (33 s), E008b (33 s); fila vazia às 17h02. O ensaio da validação antes de abrir o teste conferiu em todas. Vereditos dos arquivos (`h1.json`, `intervalos-bootstrap.json`): H1 sustentada (NRMSE médio do Mamba-3: E005 6,12 %, E006 4,14 %, E007 5,49 %, E008a 7,06 %; nenhum valor não finito; E008b 10,49 %, só relatado); H2 sustentada (E005: NARX completo 1,26e-9 m contra Mamba-3 1,69e-2 m, intervalo de 95 % da diferença [8,3e-3; 2,6e-2] m; razão de custo 163); **H3 não sustentada** em nenhum confirmatório (E006 e E007: Mamba-3 pior que o NARX-SE e que a GRU; E008a: Mamba-3 melhor que o NARX-SE, intervalo de 98,33 % [-1,23e-2; -7,6e-3] m, mas pior que a GRU, [6,8e-3; 1,11e-2] m). No teste, o NARX completo divergiu no E006 e o FROLS, o NARX completo e o NARX-SE divergiram no E008b | `resultados/e00N-teste-final-v1/resumo.md`, `resultados/fila-a3-v4/` |
| dom 17h15 | Figuras e tabelas do relatório 3 geradas (`figuras_relatorio_3.py --mapa relatorio-3/mapa-resultados.json --sobrescrever`). Corrigidos só rótulos, depois da leitura e sem mudar números: na tabela do H2, o denominador de custo passa a se chamar "execução inteira, quatro famílias" (o valor, 69,5 s, já era esse); no eixo log, os rótulos dos ticks menores não se sobrepõem mais; na figura do H3, a linha de um competidor que divergiu ganha a nota "divergiu no teste". A figura `e009-ruido` foi apagada: o E009 foi cortado e ela juntaria só o E005 e o E006 | `relatorio-3/figuras/`, `relatorio-3/tabelas/` |
| dom 17h47 | Resultados do teste e vereditos escritos no relatório 3 (`b912f3d`) e no vault (`a42bc7a`, nota nova "Resultados e vereditos"); 14 marcas pendentes no relatório, nenhuma de teste. Suíte inteira depois das leituras, já com `test_dados_silverbox`: 189 testes aprovados e 1 pulado (treino longo), em 214 s. Página-resumo privada atualizada. Tudo local, sem push | `relatorio-3/`, `vault/` |

**Defeito conhecido, não corrigido de propósito:** em `run_jobs` (`experimento_neural_v2.py:222-239`), depois da falha de um treino o laço para de lançar novos, mas só sai quando não há pendentes; com pendentes, gira para sempre. Uma queda de treino no meio da noite trava a fila inteira em vez de passar à tarefa seguinte. Corrigir exigiria mudar código de modelo, cujo hash já está registrado pelos treinos em andamento (o congelamento recusaria). Mitigação: um vigia avisa o orquestrador se aparecer `Traceback` em qualquer `log.txt` de treino; se acontecer, encerrar o executor parado (Gerenciador de Tarefas ou `Stop-Process -Id <pid>`), trocar o nome da tarefa em `fila.txt`, acrescentar `--retomar` e relançar a fila. Corrigir depois da A3.

### Tradicionais, só validação (observado, 28/11)

Escolhas de `experimento_tradicionais_v2.py` (grade completa, 3 processos com 2 threads, ao mesmo tempo que a fila da GPU). Nenhum teste final aberto. RMSE de validação da trajetória de 50 passos, contra a medição.

| Cenário | Relógio | ARX | NARX completo | FROLS | NARX-SE | Melhor tradicional (decisão 2) |
|---|---:|---|---|---|---|---|
| E005 | 69,5 s | ARX(32,8) `medido`, 8,79e-2 m | NARX(8,8) grau 3 `medido`, 2,54e-10 m | 15 termos (6,4) `medido`, 1,16e-5 m | 15 termos (6,4) `medido`, 8,63e-6 m | NARX completo |
| E006 | 75,3 s | ARX(32,32) `medido`, 1,01e-1 m | NARX(10,10) grau 3 `medido`, 2,74e-2 m | 25 termos (10,3) `medido`, 2,55e-2 m | 25 termos (10,3) `janela`, 1,99e-2 m | NARX-SE |
| E007 | 44,1 s | ARX(16,32) `medido`, 3,72e-3 V | NARX(2,2) grau 4 `medido`, 3,17e-3 V | 30 termos (10,3) `medido`, 4,72e-4 V | 30 termos (10,3) `medido`, 3,10e-4 V | NARX-SE |

Fonte: `resultados/fila-a3-v1/e00X-tradicionais.log` (os logs dos tradicionais ficaram na pasta da fila v1) e o campo `melhor_tradicional` de `resultados/e00X-tradicionais-v1/selecao-validacao.json`. No E005 (sem ruído, classe polinomial certa), o NARX completo de grau 3 fica no nível do arredondamento numérico, como no E003. No E006, o NARX-SE fica perto do desvio do ruído de medição (0,02 m).

### Código novo de 28/11 (com apoio do assistente, sem efeito nos treinos)

- `experimentos/custo_e010.py` e `test_custo_e010.py` (12 testes): `registros` (tempos dos registros de execução e razões de custo) e `medir` (medição dedicada, para rodar com a GPU livre).
- `experimentos/figuras_relatorio_3.py` e `test_figuras_relatorio_3.py` (12 testes): figuras e tabelas só a partir de arquivos gravados; recusa qualquer caminho em `teste-final/`.
- **Leitura do custo do H2:** proposta registrada em `planejamento/proposta-emenda-3-2026-11-28.md` (item independente da opção), antes de qualquer tempo do Mamba-3 em dado de cenário.

## 2. Fila da GPU

`experimentos/fila_execucoes.py` roda as linhas de `resultados/fila-a3-v2/fila.txt` em ordem, uma tarefa por vez (cada tarefa faz até 3 treinos ao mesmo tempo, seção 6.3). O arquivo é relido ao fim de cada tarefa: dá para acrescentar tarefas sem parar a fila. Ordem: E006 GRU, E006 Mamba-3, E005 GRU, E005 Mamba-3, E007 GRU, E007 Mamba-3.

Acompanhar:

```bash
cat resultados/fila-a3-v2/estado.jsonl          # início e fim de cada tarefa, com código de saída
tail -20 resultados/fila-a3-v2/<tarefa>.log      # saída do executor (a primeira tarefa só escreve no fim)
nvidia-smi
```

**Se o PC reiniciar ou a fila morrer no meio de uma tarefa:** a tarefa tem `inicio` e não tem `fim` em `estado.jsonl`. Troque o nome dela em `fila.txt` (por exemplo `e006-mamba3` → `e006-mamba3-retomada`) e acrescente `--retomar` ao comando; os treinos já terminados são aproveitados. Depois relance a fila:

```powershell
$env:PYTHONUTF8 = "1"; Start-Process -FilePath ".venv\Scripts\python.exe" -ArgumentList "experimentos/fila_execucoes.py","--fila","resultados/fila-a3-v2/fila.txt","--pasta","resultados/fila-a3-v2" -WindowStyle Hidden
```

**E008 (Emenda 3 aprovada em 29/11, commit `9c23ccf`):** fila v3 em `resultados/fila-a3-v3/fila.txt`, iniciada com o mesmo comando acima trocando `fila-a3-v2` por `fila-a3-v3`.

## 3. Portão G3/G4: congelar as seleções (só validação)

**Desde 19h40 de 28/11, os três congelamentos abaixo estão na fila** (`congelar-e006`, `congelar-e005`, `congelar-e007`, cada um logo depois do Mamba-3 do seu cenário). Conferir o resultado em `estado.jsonl` (código 0) e no log da tarefa; se um falhar, corrigir a causa e congelar num arquivo novo (`-v2`), nunca sobrescrever. O congelamento grava o hash de `avaliar_teste_final.py`: qualquer mudança nele depois disso exige congelar de novo, em arquivo novo.

Conferir em cada pasta antes do G4: `execucao.json` sem falha, `selecao-validacao.json` presente, escolha das redes com as 5 sementes. Comandos equivalentes, para rodar à mão:

```bash
.venv/Scripts/python.exe experimentos/congelar_selecao_v2.py --dados resultados/e006-dados-v1 --tradicionais resultados/e006-tradicionais-v1 --mamba3 resultados/e006-mamba3-v1 --gru resultados/e006-gru-v2 --selecao resultados/e006-selecao-v1.json
.venv/Scripts/python.exe experimentos/congelar_selecao_v2.py --dados resultados/e005-dados-v1 --tradicionais resultados/e005-tradicionais-v1 --mamba3 resultados/e005-mamba3-v1 --gru resultados/e005-gru-v1 --selecao resultados/e005-selecao-v1.json
.venv/Scripts/python.exe experimentos/congelar_selecao_v2.py --dados dados-externos/silverbox/e007 --tradicionais resultados/e007-tradicionais-v1 --mamba3 resultados/e007-mamba3-v1 --gru resultados/e007-gru-v1 --selecao resultados/e007-selecao-v1.json
```

Depois de todas as seleções dos cenários que couberam no prazo: **commit das seleções e das saídas de validação** (portão G4; seção 9, item 4). O commit tem que vir antes de qualquer leitura do teste. Não entram no Git os dados do Silverbox (`dados-externos/` já está no `.gitignore`).

## 4. Onda 5: teste final, uma leitura por cenário

Só depois do commit do G4. Uma vez por cenário. Uma segunda leitura só é aceita se a primeira falhou antes de gravar métricas ou o estado das simulações (decisão 5); se a falha for depois, use `--recalcular <pasta da leitura> --saida <pasta nova>`, que refaz as saídas sem abrir o teste. Antes de abrir, o avaliador reavalia a validação inteira e confere as notas congeladas; se não conferir, para sem abrir o teste.

Rodar com 2 threads de BLAS e sem `--lote` (revisão de 28/11: a nota de 2,5e-10 m do NARX completo do E005 varia até 1,1e-7 relativo com outra configuração, ainda dentro da tolerância de 1e-6 do ensaio):

```bash
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
.venv/Scripts/python.exe experimentos/avaliar_teste_final.py --selecao resultados/e006-selecao-v1.json --saida resultados/e006-teste-final-v1
.venv/Scripts/python.exe experimentos/avaliar_teste_final.py --selecao resultados/e005-selecao-v1.json --saida resultados/e005-teste-final-v1
.venv/Scripts/python.exe experimentos/avaliar_teste_final.py --selecao resultados/e007-selecao-v1.json --saida resultados/e007-teste-final-v1
```

O E007 inclui a camada A (simulação livre dos testes oficiais inteiros, cerca de 10 min para o Mamba-3 em `cuda`). Depois: E010 (`experimentos/custo_e010.py registros`, e `medir` com a GPU livre), figuras (`experimentos/figuras_relatorio_3.py`), commit do G5 e o veredito de H1, H2 e H3 escrito a partir dos números, incluindo o caso de a tese ser refutada.

## 5. O que não fazer

- Não editar código de modelo enquanto houver treino rodando ou antes de congelar: `protocolo_v2.py`, `tradicionais_v2.py`, `experimento_tradicionais_v2.py`, `treino_neural_v2.py`, `experimento_neural_v2.py`, `experimento_mamba3.py`, `mamba3_referencia.py`. O congelamento confere que o código registrado em cada execução é o atual. Só `avaliar_teste_final.py` e `congelar_selecao_v2.py` podem mudar (a mudança fica nas notas da seleção).
- Não abrir nenhuma pasta `teste-final/` fora de `avaliar_teste_final.py`.
- **Não abrir `dados-externos/silverbox/convertido/snls80mv.npz` até a leitura do E007** (revisão de 28/11, achado M2): ele tem o registro inteiro do Silverbox, inclusive as saídas dos testes oficiais, fora de `teste-final/`. Os subcomandos `conferir` e `sanidade` de `dados_silverbox.py` o carregam; não rodá-los de novo. A proteção é de procedimento (seção 9, item 8), e o registro de uso não cobre esse arquivo.
- **Limite de divergência do E009 no teste** (revisão de 28/11, dúvida D1): a Emenda 2, item 10, fala em "desenvolvimento inteiro do E006"; o código usa o maior |y| das 20 trajetórias de treino do E006 (sem a validação), que é a regra da seção 1. Na redação, dizer "treino do E006". Só mudaria algo se uma previsão caísse entre os dois limites.
- Não rodar nada pesado na GPU com a fila ativa (o teto de tempo dos treinos é de parede).
- **Grupos de amplitude do E007** (revisão de 28/11, dúvida D-1): um membro que diverge só em janelas "fora" vale infinito no grupo "fora" e finito no "dentro"; na tabela principal ele vale infinito em tudo. Declarar essa leitura no relatório.
- **`test_dados_silverbox.py`** calcula o SHA-256 do arquivo de teste real do E007 (`dados-externos/silverbox/e007/teste-final/`). Só lê bytes para o hash, sem usar o conteúdo, mas convém não rodá-lo de novo antes da leitura do E007 (a suíte completa do G2, às 18h de 28/11, rodou esse teste uma vez).

## 6. Conferências

```bash
cd experimentos && ../.venv/Scripts/python.exe -m unittest test_protocolo_v2 test_congelar_selecao_v2 test_avaliar_teste_final test_tradicionais_v2 test_treino_neural_v2 test_plantas_v2 test_figuras_relatorio_3 test_custo_e010
```

Sem `test_dados_silverbox` antes da leitura do E007 (seção 5). Com treinos na GPU, prefixar `CUDA_VISIBLE_DEVICES=""`.
