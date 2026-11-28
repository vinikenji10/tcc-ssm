# Registro: famílias tradicionais v2 e medida de tempo na CPU (Onda 2)

**Data:** 21/11/2026. Preparado com apoio do assistente (sessão da Onda 2, tradicionais). Nada aqui foi visto pelo grupo ou pelo orientador.
**Código (sem commit):** `experimentos/tradicionais_v2.py` (modelos, estado inicial, adaptadores), `experimentos/experimento_tradicionais_v2.py` (executor), `experimentos/test_tradicionais_v2.py`.
**Para que serve:** a seção 10 do pré-registro diz que o tempo dos tradicionais na CPU "entra aqui por emenda, antes de qualquer ensaio". Este registro traz a medida; a emenda é do orquestrador.
**Segunda rodada (21/11, depois da Emenda 2):** aplicados os itens 2 (passo não finito rejeitado na variante `janela`) e 7 (qualquer H do contrato e simulações longas para a camada A do Silverbox), conferida a escala do Silverbox com dados sintéticos e refeita a medida com ruído. Resultado na seção 9; as seções 2 a 8 são da primeira rodada, salvo onde indicado.
**Terceira rodada (21/11, Emenda 2, itens 12 e 13, e modo de varredura):** seção 10.

## 1. O que foi medido

- **Dados:** gerados só para a medida, em pasta temporária, por `protocolo_v2.generate_dataset`/`save_dataset` com a configuração de `config-duffing-ruido-v2.json` e a **semente 4242** (não é semente do pré-registro). Tamanho real: 20 trajetórias de treino, 5 de validação (e 20 de teste, nunca lidas), 2.048 entradas. Planta de Duffing com ruído de 0,02 m (como o E006). Uma segunda medida, igual mas sem ruído (como o E005), serve de conferência.
- **Execução:** a grade completa das seções 5.1 a 5.4, nas duas variantes de estado inicial, com a extensão de borda e a escolha pela validação. Comando:

  ```
  PYTHONUTF8=1 .venv\Scripts\python.exe experimentos/experimento_tradicionais_v2.py --dados <pasta> --saida <pasta nova>
  ```

  Padrão: 3 processos com 2 threads de BLAS cada (6 threads no total), um processo novo por tarefa.
- **PC:** Ryzen 5 7600X, 32 GB, Windows 11, Python 3.13, NumPy 2.5.4 (OpenBLAS 0.3.34), SciPy 1.18.1. **Ao mesmo tempo** rodavam as outras sessões (treinos na GPU com cerca de 6 threads de CPU e testes das plantas novas); a carga da CPU chegou a 96 % durante a medida. Os tempos são, portanto, de um PC compartilhado, como será nos ensaios.
- **Tempo por família:** "somado" é a soma dos tempos de relógio das tarefas da família (cada tarefa num processo, 2 threads); "relógio" vai do início da primeira tarefa ao fim da última (as famílias correm em paralelo, então os intervalos se sobrepõem). **Pico de memória:** maior pico do conjunto de trabalho de um processo de tarefa (`K32GetProcessMemoryInfo`), já com o NumPy carregado.

## 2. Resultado: Duffing com ruído (tamanho real)

Tempo total de relógio da grade inteira: **69,4 s**. Pico de memória de um processo: 2,83 GiB (NARX(10,10) de grau 3, na montagem da matriz de `fit_narx`), dentro dos 3,3 GB estimados na seção 5.2.

| Família | Tarefas | Candidatos (inclui variantes) | Tempo somado | Relógio | Pico de memória | Origens que voltaram a `medido` |
|---|---:|---:|---:|---:|---:|---|
| ARX | 12 | 98 (50 + 48 da extensão) | 4,7 s | 5,4 s | 0,11 GiB | 0 de 26.705 |
| NARX completo | 21 | 42 | 129,7 s | 62,4 s | 2,83 GiB | 453 de 11.445 (todas durante as iterações; 9 dos 21 candidatos) |
| FROLS | 3 | 90 | 41,2 s | 42,2 s | 2,27 GiB | 0 de 24.525 |
| NARX-SE | 1 | 2 | 2,3 s | 2,3 s | 0,15 GiB | 0 de 545 |
| **Total** | 37 | 232 | 177,9 s | **69,4 s** | 2,83 GiB | 453 |

Escolhas (só validação, contra a medição): ARX(24,32) `medido`, 9,29e-2 m; NARX(10,10) grau 3 `medido`, 2,83e-2 m; FROLS de 30 termos do dicionário (10,3) `medido`, 2,50e-2 m; NARX-SE de 30 termos `janela`, 2,01e-2 m (melhor tradicional). São números destes dados de medida, não do E006.

O tempo de simulação dos escolhidos em 2.180 origens (o tamanho do teste final; medido com as origens do treino) foi de 0,01 a 0,9 s na variante `medido` e de 0,7 a 62 s na `janela` (o maior é o NARX(10,10) de grau 3, com 16 origens de volta a `medido`).

## 3. Conferência: Duffing sem ruído (tamanho real)

Tempo total: **80,0 s**; pico de 2,83 GiB. Tempo somado: ARX 4,3 s, NARX completo 173,0 s, FROLS 31,8 s, NARX-SE 0,7 s. Origens de volta a `medido`: NARX completo 3.926 de 11.445 (3.911 porque a simulação na janela já não era finita no ponto de partida, 15 durante as iterações); ARX, FROLS e NARX-SE, nenhuma. 15 candidatos do NARX completo foram descartados por divergência na validação e ficaram registrados. O FROLS parou pela soma das ERR com 17 termos (dicionário 6,4) e 19 termos (10,3); os prefixos de 20 a 50 desses dois dicionários não existem e ficaram registrados. Escolhido como melhor tradicional: NARX(10,10) grau 3, 1,05e-10 m na validação.

## 4. Extrapolação para os cinco cenários

O custo cresce com o número de linhas de ajuste (N, cerca de 40 mil aqui) e com o número de origens da validação (545). E005, E006, E008a e E008b têm o mesmo tamanho desta medida: cerca de 1,5 min de relógio cada, com 6 threads. O E007 (Silverbox) tem divisão própria; enquanto o número de segmentos de treino não estiver fixado, a estimativa é proporcional a N (com o dobro de amostras, cerca de 3 min). **Cinco cenários: cerca de 8 a 10 min de CPU em relógio**, mais a simulação do teste final (no máximo cerca de 1 min por família e cenário, na variante `janela` do NARX completo). As varreduras do E009 usam a grade reduzida da seção 7 (sem NARX completo) e custam menos que um cenário cada.

Está muito abaixo do limite de 3 horas: não é preciso aplicar o item 5 das regras de corte (seção 11). Mesmo com fator 5 de margem (PC mais carregado, plantas que convergem mais devagar), os tradicionais dos cinco cenários cabem em menos de 1 hora.

## 5. Observações da medida

- **Posto incompleto do NARX completo:** com n ≥ 3, todos os candidatos ficaram com posto incompleto (por exemplo, 27 de 28 colunas em n = 3, g = 2) e número de condição escalado de 8e15 a 1e17. A causa é a excitação: com patamares de pelo menos 5 amostras, nunca há duas trocas em três amostras seguidas, então `(u[t]−u[t−1])(u[t−1]−u[t−2]) = 0` exatamente, e as colunas de grau 2 em u ficam linearmente dependentes. Como manda a seção 5.2, esses candidatos foram avaliados (solução de norma mínima de `lstsq`) e marcados (`rank_deficient`).
- **ARX na borda da extensão:** nos dois conjuntos, o ARX foi escolhido em (16,16), a grade foi estendida uma vez para 24 e 32, e a nova escolha caiu em 32 (ARX(24,32) e ARX(32,32)). A regra permite uma só extensão; a escolha na borda de 32 fica como limitação a relatar.
- **Variante `janela` nos NARX:** com ruído, a `janela` foi pior que a `medido` em todos os NARX completos, exceto o NARX(1,1) de grau 2; o NARX-SE ficou com a `janela`. A simulação livre de 256 passos de um modelo de erro de equação acumula o erro do modelo, e o ajuste do estado na janela compensa esse erro em vez de filtrar o ruído. É o caso que a escolha da variante pela validação foi feita para pegar.

## 6. Decisões de implementação e pontos em que o pré-registro foi ambíguo

Em cada ponto foi implementada a leitura mais literal; nada aqui muda o pré-registro.

1. **Extensão de borda do ARX** (seção 5.1: "Extensão de borda: {24, 32}"): não diz quais combinações entram. Implementado: estende só a dimensão (saída ou entrada) que caiu em 16, combinada com todas as ordens da outra dimensão (com as duas em 16: as 24 combinações novas de {1,…,32}²).
2. **Borda do NARX completo e do FROLS** (seção 1: "borda superior de uma ordem (16)"): só n = 16 conta como borda. Os limites que vêm do teto (n = 10 no grau 3, n = 6 no grau 4) não disparam extensão. Para o FROLS, a borda é o dicionário de ordem 16; a extensão acrescenta o dicionário (24, 2), com 1.225 termos; (32, 2) tem 2.145 termos e fica fora do teto (registrado).
3. **Volta à variante `medido`** (seção 4, item 5: "Se a simulação na janela deixar de ser finita"). *Substituído pela Emenda 2, item 2 (seção 9).* Na primeira rodada foi implementado ao pé da letra, valendo também para uma tentativa de passo do Levenberg-Marquardt que gere valores não finitos, mesmo quando o último ponto aceito era finito. As contagens separam "no início" e "durante as iterações". A leitura alternativa (rejeitar o passo e aumentar o amortecimento, como a seção 5.4 manda para o NARX-SE) teria evitado as 453 voltas da medida com ruído.
4. **Iteração do Levenberg-Marquardt** (seções 4 e 5.4). *Substituído pela Emenda 2, item 13 (seção 10).* Na primeira e na segunda rodada, cada tentativa de passo, aceita ou rejeitada, contava como uma iteração; amortecimento de Marquardt (λ vezes a diagonal de J'J), λ inicial 1e-3, dividido por 10 no passo aceito e multiplicado por 10 no rejeitado. Parada pela redução relativa só em passo aceito. Jacobiano analítico (sensibilidade direta), conferido por diferenças finitas no teste.
5. **ny e nu dos modelos FROLS e NARX-SE** (seção 4: "modelo com ny atrasos de saída e nu atrasos de entrada"): são os atrasos efetivamente usados pelos termos escolhidos, não a ordem do dicionário. Isso define m e as incógnitas da `janela`.
6. **Variante `janela` de um FROLS afim nos atrasos de saída:** a seção 4 manda `lstsq` exato para o ARX e Levenberg-Marquardt para os NARX; o FROLS usa sempre o Levenberg-Marquardt, mesmo quando o modelo escolhido é afim (o teste mostra que os dois chegam ao mesmo mínimo nesse caso).
7. **Prefixos do FROLS maiores que o caminho** (seção 5.3): quando o caminho para pela soma das ERR antes de 50 termos, os números de termos maiores não são avaliados (registrados como `prefixos_inexistentes`). Termo dependente: norma euclidiana ortogonalizada abaixo de 1e-10 vezes a original (norma, não quadrado). Alvo do FROLS sem centrar, com a constante no dicionário.
8. **Ordem da grade para o desempate:** ARX por saída, depois entrada, depois variante (`medido` antes de `janela`); NARX por n, depois g, depois variante; FROLS por dicionário (na ordem da seção 5.3), número de termos, variante; candidatos da extensão depois dos da grade original.
9. **Tempo de relógio por família** (H2): com as famílias em paralelo, o "tempo da família" tem duas leituras. Gravo as duas (tempo somado das tarefas e intervalo de relógio). Para o fator de 100 de H2, a medida mais conservadora para os tradicionais é o tempo somado.

## 7. Como usar a saída na seleção congelada

`selecao-validacao.json` traz `familias_para_congelar` (adaptadores `tradicionais_v2:load_<família>_<variante>`), `melhor_tradicional` e a lista `arquivos_de_codigo_para_congelar`. Os caminhos dos artefatos são relativos à pasta da execução; `experimento_tradicionais_v2.families_for_selection(pasta_da_execucao, pasta_da_selecao)` reescreve os caminhos para outra pasta.

**Patch sugerido (fora dos meus arquivos):** `protocolo_v2.DEFAULT_CODE_FILES` não inclui o código dos adaptadores. Até mudar, `freeze_selection` precisa ser chamada com `code_files=experimento_tradicionais_v2.CODE_FILES`. Patch exato em `experimentos/protocolo_v2.py`:

```python
DEFAULT_CODE_FILES = ("experimentos/protocolo_v2.py", "experimentos/avaliar_teste_final.py",
                      "experimentos/experimento_linear.py", "experimentos/experimento_duffing.py",
                      "experimentos/tradicionais_v2.py", "experimentos/experimento_tradicionais_v2.py")
```

## 8. Verificação

- Primeira rodada: `PYTHONUTF8=1 .venv\Scripts\python.exe -m unittest discover -s experimentos -p "test_tradicionais_v2.py" -v`: 19 testes, OK; suíte inteira (`-p "test_*.py"`): 108 testes, OK. Segunda rodada: seção 9.5.
- `--smoke` de ponta a ponta, com 0 e com 3 processos; a saída foi aceita por `freeze_selection` (com `code_files=CODE_FILES`), conferida por `load_frozen_selection` e reconstruída por `build_members`, com a mesma nota de validação, bit a bit. O mesmo vale nos testes `ExecutorChecks`.
- Durante a primeira medida (com ruído), mudei só o `print` do executor para descarregar a saída a cada linha; o hash do código gravado nessa saída é o da versão depois da mudança. A medida sem ruído rodou inteira com a versão final.

## 9. Segunda rodada: Emenda 2 (itens 2 e 7)

### 9.1 O que mudou no código

- **Passo não finito na `janela` (item 2).** Uma tentativa do Levenberg-Marquardt que torne a simulação na janela não finita é rejeitada como qualquer passo que não reduz o custo (amortecimento multiplicado por 10). A origem só volta a `medido` se a simulação no ponto de partida não for finita (`no_inicio`) ou se a simulação a partir do ponto aceito ao final não for finita (`sem_ponto_finito_aceito`; com o ponto de partida finito, o ponto aceito é sempre finito, então essa contagem deve ficar em zero e existe como salvaguarda). Também são gravados os passos não finitos rejeitados e quantas origens tiveram algum. Em `selecao-validacao.json`, por família: `estado_inicial_janela` com `origens_que_voltaram_a_medido`, `no_inicio`, `sem_ponto_finito_aceito`, `passos_nao_finitos_rejeitados` e `origens_com_passo_nao_finito`.
- **Qualquer H (item 7).** Os adaptadores já usavam H = `y_past.shape[1]`; agora o mínimo é conferido por variante, com mensagem clara: `medido` precisa de H ≥ max(ny, nu − 1) e `janela`, de H ≥ max(ny, nu − 1) + 1 (pelo menos um passo simulado depois das incógnitas). Com H = 50, todos os modelos da grade cabem (o maior é o ARX(32,32) da extensão, que pede 33 na `janela`).
- **Simulação longa.** A simulação aloca a trajetória (B × (ny + K)) e, a cada passo, reutiliza os mesmos vetores de monômios (B × termos do fecho); não há alocação proporcional a K vezes o número de termos nem custo quadrático em K. As sensibilidades da `janela` só cobrem as H medições.

### 9.2 Testes novos (24 no total)

- Passo de tentativa não finito é rejeitado e a origem fica na `janela` (modelo com uma "cerca" que torna a simulação não finita fora de |y| ≤ 1,5, com o ótimo fora dela); a volta por ponto de partida não finito continua contada em `no_inicio`.
- H = 50 nas duas variantes, para ARX(3,5) e NARX(2,2) grau 3: `medido` coincide com `StepModelAdapter`; `janela` é finita, usa 50 − m passos e não recebe medições depois da origem (`NaN`); a `janela` do ARX com H = 50 coincide com a solução fechada escrita à parte.
- H curto demais dá erro claro (ARX(32,32): H = 31 falha em `medido`, H = 32 falha em `janela`, H = 33 passa).
- K = 3.000 passos numa origem coincide com a simulação passo a passo (`StepModelAdapter`); os primeiros 50 passos da `janela` com K longo são idênticos aos de K = 50.

**Tempo de 40.500 passos** (uma origem, H = 50, NARX(10,10) grau 3 com 1.771 termos, ajustado nos dados de medida; entrada APRBS sintética; 2 threads de BLAS): **0,58 s** em cada variante, contra 0,06 s com 4.050 passos (linear em K). Simulação toda finita, maior |ŷ| de 0,80 m. Pico do processo: 2,4 GB, quase todo do ajuste.

### 9.3 Escala do Silverbox (dados sintéticos)

Conjunto sintético no formato do Silverbox (24 trajetórias de treino e 4 de validação, 2.047 entradas e 2.048 saídas), gerado em pasta temporária: Duffing com ruído de 0,005 m e semente 4343 (fora do pré-registro), com u e y multiplicados por constantes para que o maior |u| e o maior |y| do treino fiquem em 0,05 (fatores 0,025 e 0,0602). Os dados reais de `dados-externos/` não foram usados. As mesmas trajetórias foram gravadas também na escala original.

- `--smoke` roda de ponta a ponta na escala de volts.
- A grade completa rodou nas duas escalas (65 s e 60 s). **Todas as escolhas foram iguais** (ARX(16,8) `medido`, NARX(8,8) grau 3 `medido`, FROLS de 30 termos (10,3) `janela`, NARX-SE de 30 termos `janela`; melhor tradicional NARX-SE), com os mesmos descartes (4 no NARX completo) e as mesmas 27 voltas a `medido`. A razão entre as notas, candidato a candidato, é o fator de escala de y, com desvio relativo de no máximo 1e-8 (NARX completo) e 7e-13 (ARX).
- Por que não quebra: o FROLS (ERR, dependência, soma das ERR), o corte do `lstsq` (colunas escaladas), as paradas do Levenberg-Marquardt (redução relativa) e o amortecimento de Marquardt são relativos; o limite de divergência é relativo ao treino. A única tolerância absoluta é a de empate (`tie_tolerance_m` = 1e-12, lida da configuração); com notas da ordem de 1e-3 V, ela continua valendo só para empates numéricos.

### 9.4 Medida com ruído refeita (mesma semente 4242)

Tempo total de relógio: **67,5 s** (antes, 69,4 s). Tempo somado: ARX 3,2 s, NARX completo 134,2 s, FROLS 40,1 s, NARX-SE 1,4 s; picos de memória iguais (2,83 GiB no NARX completo).

| Família | Voltas a `medido` (antes → agora) | Passos não finitos rejeitados (origens com algum) | Escolha |
|---|---|---|---|
| ARX | 0 → 0 | 0 | igual: ARX(24,32) `medido` |
| NARX completo | 453 → **0** | 1.755 (453 origens, em 9 candidatos) | igual: NARX(10,10) grau 3 `medido` |
| FROLS | 0 → 0 | 0 | igual: FROLS 30 termos (10,3) `medido` |
| NARX-SE | 0 → 0 | 0 | igual: NARX-SE 30 termos `janela` (melhor tradicional) |

**Nenhuma escolha mudou**, e as notas dos escolhidos são as mesmas, bit a bit. Mudaram só as notas de validação da variante `janela` dos 9 NARX completos que tinham voltas, e todas pioraram um pouco (por exemplo, NARX(6,6) grau 4: 8,93e-2 → 9,46e-2 m; NARX(4,4) grau 4: 1,63e-1 → 1,74e-1 m). Nesses modelos a `janela` já era pior que a `medido` (seção 5), e as origens que antes voltavam a `medido` agora usam a estimativa da janela. A medida sem ruído da seção 3 não foi refeita; nela, as 3.911 voltas por ponto de partida não finito continuam valendo pela Emenda 2, e só as 15 voltas durante as iterações passariam a ser passos rejeitados.

### 9.5 Verificação da segunda rodada

- `PYTHONUTF8=1 .venv\Scripts\python.exe -m unittest discover -s experimentos -p "test_tradicionais_v2.py" -v`: 24 testes, OK.
- Suíte inteira (`-p "test_*.py"`): 137 testes, OK (21/11, com os arquivos das outras sessões no estado em que estavam).

## 10. Terceira rodada: Emenda 2, itens 12 e 13, e modo de varredura

### 10.1 O que mudou no código

- **NARX-SE com ponto de partida divergente (item 12).** `fit_simulation_error` não lança mais exceção. As origens de treino em que o FROLS de partida não é finito (trajetória ou sensibilidade) ficam fora do custo; o conjunto é fixado no início e gravado (`rollouts_excluidos_nao_finitos_na_partida`, `indices_excluidos`, `rollouts_no_custo`). Se nenhuma origem for finita, o NARX-SE fica igual ao ponto de partida, com `parada = "nenhuma_origem_finita_na_partida"`.
- **Falha de uma tarefa (pedido da revisão).** Uma exceção numa tarefa (ou um processo derrubado) volta como falha registrada, com o traceback; as outras famílias seguem e gravam seus resultados. A família que fica sem candidato válido (todas as tarefas falharam, ou todos os candidatos divergiram) fica marcada `falhou`, sai de `familias_para_congelar` e do melhor tradicional; se o FROLS falha, o NARX-SE também fica sem escolha ("depende do FROLS"). `selecao-validacao.json` ganha o campo `falhas`, `execucao.json` fica com `status = "concluido_com_falhas"`, e o executor termina com código 1. Antes, uma família sem candidato válido derrubava a execução inteira sem gravar nada.
- **Iteração = passo aceito (item 13).** Variante `janela`: no máximo 20 passos aceitos por origem, com teto de 60 tentativas; NARX-SE: 100 passos aceitos, com teto de 300 tentativas (`max_tentativas` em `WINDOW_SOLVER` e `SE_SOLVER`). As saídas trazem passos aceitos e tentativas, e as paradas por limite de passos e por limite de tentativas em separado.
- **Modo de varredura explícito (seção 7).** Linha de comando: `--modo completo|smoke|varredura` (`--smoke` continua valendo como atalho). `--modo varredura` exige `--dicionario-e006 n,g` (com n na grade de 5.2 ou na extensão e g em {2, 3, 4}) e nunca roda o NARX completo; `--trajetorias-treino` fora desse modo é erro, na linha de comando e em `run()`. A opção antiga `--varredura-dicionario` deixou de existir. `--modo varredura --smoke` (ou `run(smoke=True, sweep_dictionary=...)`) aplica a mesma estrutura à grade mínima, só para conferir o fluxo; o modo gravado continua `smoke` (para que `congelar_selecao_v2.py` a reconheça como smoke), e o campo `varredura` de `selecao-validacao.json` vale `true` nas duas formas.

  ```
  PYTHONUTF8=1 .venv\Scripts\python.exe experimentos/experimento_tradicionais_v2.py --dados <pasta do E006> --saida <nova> --modo varredura --dicionario-e006 10,3 --trajetorias-treino 5 --sufixo-familias _treino5
  ```

### 10.2 Testes novos (29 no total)

- NARX-SE: uma medição absurda (50 m) na origem t = 256 da primeira trajetória de treino exclui exatamente essa origem do custo, e o refinamento segue e reduz o viés; um ponto de partida que diverge em todas as origens fica igual ao ponto de partida, sem exceção.
- Passos aceitos: com `max_iteracoes = 2`, o NARX-SE faz exatamente 2 passos aceitos; com `max_tentativas = 1`, para em 1 tentativa; na `janela`, o modelo com "cerca" faz mais tentativas que passos, sem passar de 20 passos e 60 tentativas, e os dois tetos são respeitados quando reduzidos.
- Executor: uma tarefa do NARX completo que falha deixa as outras três famílias gravadas e congeláveis; uma falha do FROLS deixa ARX e NARX completo, e o NARX-SE fica sem escolha por depender do FROLS.
- Modo de varredura: `--trajetorias-treino` sem `--modo varredura`, `--modo varredura` sem dicionário, dicionário fora do modo de varredura, `--smoke` com `--trajetorias-treino` e `--smoke` com `--modo completo` são recusados antes de criar a pasta; um dicionário fora da grade, como (5, 2), também. Com 2 trajetórias, a varredura não tem NARX completo e troca o dicionário (16, 2) pelo maior de grau 2 sob o teto do ponto, (3, 2); a varredura em grade mínima grava `modo = smoke` e `varredura = true`, também sem NARX completo.

### 10.3 Medida com ruído refeita (semente 4242)

| | Segunda rodada | Terceira rodada | Repetição |
|---|---:|---:|---:|
| Tempo total de relógio | 67,5 s | 98,2 s | 91,6 s |
| ARX, tempo somado | 3,2 s | 4,7 s | 3,5 s |
| NARX completo, tempo somado | 134,2 s | 201,7 s | 193,0 s |
| NARX completo, validação `janela` (soma) | 100,5 s | 158,9 s | 151,4 s |
| FROLS, tempo somado | 40,1 s | 47,6 s | 47,6 s |
| NARX-SE, tempo somado | 1,4 s | 3,0 s | 1,8 s |

O efeito do item 13 está na validação da `janela` do NARX completo: cerca de 50 % a mais (100 → 151 a 159 s), porque as tentativas rejeitadas não gastam mais o limite. Nos NARX completos, a média por candidato foi de 2,9 a 17,8 passos aceitos e de 2,9 a 27,8 tentativas por origem; somando todas as famílias, 2.820 paradas de origem foram pelo limite de 20 passos e nenhuma pelo teto de 60 tentativas. O resto da diferença é carga do PC: ARX e NARX-SE não mudaram de algoritmo nesta medida (o NARX-SE fez os mesmos 13 passos, sem tentativa rejeitada) e também variaram de uma execução para outra. **Grade completa: 1,5 a 1,7 min de relógio por cenário; cinco cenários, cerca de 8 min, mais as varreduras.** Continua muito abaixo das 3 horas.

**Nenhuma escolha mudou** e as notas dos escolhidos são as mesmas, bit a bit: ARX(24,32) `medido`, NARX(10,10) grau 3 `medido`, FROLS de 30 termos (10,3) `medido`, NARX-SE de 30 termos `janela` (melhor tradicional). Mudaram 19 notas de candidatos da variante `janela` (15 do NARX completo e 4 do FROLS), todas com variação relativa de no máximo 6,4e-4 (o maior caso é a `janela` do NARX(10,10) grau 3; outro exemplo: NARX(6,6) grau 4, de 9,4578e-2 para 9,4563e-2 m). Voltas a `medido`: continuam em zero; passos não finitos rejeitados no NARX completo: 1.998, em 465 origens. Nenhuma origem de treino do NARX-SE foi excluída do custo, nenhuma tarefa falhou.

### 10.4 Verificação da terceira rodada

- `test_tradicionais_v2.py`: 29 testes, OK.
- Suíte inteira (`-p "test_*.py"`): 155 testes, OK, 1 pulado (21/11, com os arquivos das outras sessões no estado em que estavam, inclusive `test_congelar_selecao_v2.py` já chamando a varredura com `sweep_dictionary`).
- `--smoke` de ponta a ponta pela linha de comando, OK.
