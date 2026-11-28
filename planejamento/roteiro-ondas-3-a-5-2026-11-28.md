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
| 18h11 | Fila da GPU iniciada, como processo independente da sessão | `resultados/fila-a3-v1/estado.jsonl` |
| 18h11 | Tradicionais do E006, E005 e E007 na CPU | `resultados/e00X-tradicionais-v1` |

### Tradicionais, só validação (observado, 28/11)

Escolhas de `experimento_tradicionais_v2.py` (grade completa, 3 processos com 2 threads, ao mesmo tempo que a fila da GPU). Nenhum teste final aberto. RMSE de validação da trajetória de 50 passos, contra a medição.

| Cenário | Relógio | ARX | NARX completo | FROLS | NARX-SE | Melhor tradicional (decisão 2) |
|---|---:|---|---|---|---|---|
| E005 | 69,5 s | ARX(32,8) `medido`, 8,79e-2 m | NARX(8,8) grau 3 `medido`, 2,54e-10 m | 15 termos (6,4) `medido`, 1,16e-5 m | 15 termos (6,4) `medido`, 8,63e-6 m | NARX completo |
| E006 | 75,3 s | ARX(32,32) `medido`, 1,01e-1 m | NARX(10,10) grau 3 `medido`, 2,74e-2 m | 25 termos (10,3) `medido`, 2,55e-2 m | 25 termos (10,3) `janela`, 1,99e-2 m | NARX-SE |
| E007 | 44,1 s | ARX(16,32) `medido`, 3,72e-3 V | NARX(2,2) grau 4 `medido`, 3,17e-3 V | 30 termos (10,3) `medido`, 4,72e-4 V | 30 termos (10,3) `medido`, 3,10e-4 V | NARX-SE |

Fonte: `resultados/fila-a3-v1/e00X-tradicionais.log` e o campo `melhor_tradicional` de `resultados/e00X-tradicionais-v1/selecao-validacao.json`. No E005 (sem ruído, classe polinomial certa), o NARX completo de grau 3 fica no nível do arredondamento numérico, como no E003. No E006, o NARX-SE fica perto do desvio do ruído de medição (0,02 m).

### Código novo de 28/11 (com apoio do assistente, sem efeito nos treinos)

- `experimentos/custo_e010.py` e `test_custo_e010.py` (12 testes): `registros` (tempos dos registros de execução e razões de custo) e `medir` (medição dedicada, para rodar com a GPU livre).
- `experimentos/figuras_relatorio_3.py` e `test_figuras_relatorio_3.py` (12 testes): figuras e tabelas só a partir de arquivos gravados; recusa qualquer caminho em `teste-final/`.
- **Leitura do custo do H2:** proposta registrada em `planejamento/proposta-emenda-3-2026-11-28.md` (item independente da opção), antes de qualquer tempo do Mamba-3 em dado de cenário.

## 2. Fila da GPU

`experimentos/fila_execucoes.py` roda as linhas de `resultados/fila-a3-v1/fila.txt` em ordem, uma tarefa por vez (cada tarefa faz até 3 treinos ao mesmo tempo, seção 6.3). O arquivo é relido ao fim de cada tarefa: dá para acrescentar tarefas sem parar a fila. Ordem: E006 GRU, E006 Mamba-3, E005 GRU, E005 Mamba-3, E007 GRU, E007 Mamba-3.

Acompanhar:

```bash
cat resultados/fila-a3-v1/estado.jsonl          # início e fim de cada tarefa, com código de saída
tail -20 resultados/fila-a3-v1/<tarefa>.log      # saída do executor (a primeira tarefa só escreve no fim)
nvidia-smi
```

**Se o PC reiniciar ou a fila morrer no meio de uma tarefa:** a tarefa tem `inicio` e não tem `fim` em `estado.jsonl`. Troque o nome dela em `fila.txt` (por exemplo `e006-mamba3` → `e006-mamba3-retomada`) e acrescente `--retomar` ao comando; os treinos já terminados são aproveitados. Depois relance a fila:

```powershell
$env:PYTHONUTF8 = "1"; Start-Process -FilePath ".venv\Scripts\python.exe" -ArgumentList "experimentos/fila_execucoes.py","--fila","resultados/fila-a3-v1/fila.txt","--pasta","resultados/fila-a3-v1" -WindowStyle Hidden
```

**E008 (só se a Emenda 3 for aprovada e estiver em commit):** comandos em `planejamento/proposta-emenda-3-2026-11-28.md`.

## 3. Portão G3/G4: congelar as seleções (só validação)

Depois que as três execuções de um cenário terminarem (tradicionais, GRU, Mamba-3) com código 0. Conferir antes, em cada pasta: `execucao.json` sem falha, `selecao-validacao.json` presente, escolha das redes com as 5 sementes.

```bash
.venv/Scripts/python.exe experimentos/congelar_selecao_v2.py --dados resultados/e006-dados-v1 --tradicionais resultados/e006-tradicionais-v1 --mamba3 resultados/e006-mamba3-v1 --gru resultados/e006-gru-v1 --selecao resultados/e006-selecao-v1.json
.venv/Scripts/python.exe experimentos/congelar_selecao_v2.py --dados resultados/e005-dados-v1 --tradicionais resultados/e005-tradicionais-v1 --mamba3 resultados/e005-mamba3-v1 --gru resultados/e005-gru-v1 --selecao resultados/e005-selecao-v1.json
.venv/Scripts/python.exe experimentos/congelar_selecao_v2.py --dados dados-externos/silverbox/e007 --tradicionais resultados/e007-tradicionais-v1 --mamba3 resultados/e007-mamba3-v1 --gru resultados/e007-gru-v1 --selecao resultados/e007-selecao-v1.json
```

Depois de todas as seleções dos cenários que couberam no prazo: **commit das seleções e das saídas de validação** (portão G4; seção 9, item 4). O commit tem que vir antes de qualquer leitura do teste. Não entram no Git os dados do Silverbox (`dados-externos/` já está no `.gitignore`).

## 4. Onda 5: teste final, uma leitura por cenário

Só depois do commit do G4. Uma vez por cenário; uma segunda leitura exige `--justificativa` (decisão 5).

```bash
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

## 6. Conferências

```bash
.venv/Scripts/python.exe -m unittest discover -s experimentos -p "test_*.py"
```
