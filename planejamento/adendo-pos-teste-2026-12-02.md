# Adendo pós-teste - 02/12/2026 (fase exploratória depois da leitura única do teste final)

**Situação:** aprovado pelo Vinicius em 02/12/2026, por volta das 17h40, com as recomendações das decisões 1 a 8 e a variante com Colab da decisão 9 (mensagem dele: "Pode gastar o quanto quiser dessas unidades de computação para aplicar ao projeto e rodar os testes", depois de ver o plano e o saldo de 599,64 unidades do Colab Pro). Nenhum dado desta fase foi gerado e nenhum treino desta fase rodou antes do commit deste arquivo. Ainda não visto pelos outros integrantes nem pelo orientador.
**Data:** 02/12/2026. Escrito pelo orquestrador, com apoio do assistente.
**Natureza:** exploratória e descritiva. Este adendo **não muda H1, H2 nem H3**, não reabre nenhum teste final e não altera nenhuma seleção congelada. Os resultados vão para uma seção à parte do relatório 3 ("Análises posteriores ao teste"), separada dos resultados confirmatórios.
**Estado quando foi escrito:** o teste final de cada cenário foi lido uma única vez em 29/11/2026 (portão G5, commit `82aab45`; registros de uso em `8dc35bd`). H1 sustentada (NRMSE do Mamba-3 de 4,14 a 7,06 %), H2 sustentada (NARX completo à frente sem ruído, custo 163 vezes menor), H3 refutada (a GRU ganhou do Mamba-3 nos cinco cenários; o NARX-SE ganhou no E006 e no E007; o Mamba-3 só vence o melhor tradicional no E008a). Nenhum dado novo existe e nenhum treino desta fase rodou. Os códigos novos (seção 9) estão sendo escritos e testados só com dados temporários (semente 4242, fora do pré-registro, como as medidas da Onda 2).

## Motivo

Os vereditos ficam como estão. O que este adendo procura é um panorama melhor e ressalvas mais precisas para a discussão, em quatro pontos que o relatório 3 deixa em aberto:

1. **Os vereditos se repetem em dados novos?** Cada cenário simulado teve um único conjunto de teste de 20 trajetórias.
2. **O Mamba original (Mamba-1) nunca foi testado.** O trabalho comparou o Mamba-3 com a GRU e os tradicionais; não se sabe se o resultado vale para a família Mamba ou só para o Mamba-3.
3. **O Mamba-3 talvez não tenha tido uma chance justa.** A taxa escolhida ficou na borda da grade no E005 e no E007 ($10^{-2}$, ponta de cima) e no E008a ($10^{-3}$, ponta de baixo); pela seção 1 do pré-registro, taxa na borda nas redes é só registrada, sem extensão. A GRU ficou na borda no E006 (ponta de baixo) e no E008b (ponta de cima).
4. **A perda de vários passos pode ter parado cedo demais.** 68 dos 69 treinos de vários passos foram até o máximo de 300 épocas, com a taxa em cosseno chegando a zero; a análise de 600 épocas da Emenda 2 (item 5) foi cancelada pela Emenda 3 (item 7).

## Decisões que dependem de Vinicius

| # | Decisão | Recomendação | Alternativa |
|---|---|---|---|
| 1 | Pacote | **Itens 1 a 3 agora** (testes novos, Mamba-1, chance justa). Itens 4 a 6 só se sobrar GPU, na ordem da seção 5 | Só os itens 1 e 3 (sem Mamba-1) |
| 2 | Tamanho do Mamba-1 | **d_state = 21: 34.945 parâmetros** (Mamba-3: 34.949). É a regra que a seção 6.2 usou para a GRU: o inteiro que deixa a contagem mais próxima | d_state = 16, o padrão dos autores: 33.025 parâmetros (5,5 % a menos) |
| 3 | Extensão de taxa na borda | **As duas perdas na taxa nova**, sementes 1 e 2; nova escolha entre as 8 configurações; sementes 3 a 5 só se a escolha mudar | Só a perda da configuração escolhida (metade do custo) |
| 4 | Taxa dos treinos de 600 épocas | **Fixada agora, na grade original:** a taxa de menor nota da perda de vários passos na etapa 1 de cada família (tabela da seção 4.2) | Esperar a extensão (item 3a) e usar a taxa de vários passos depois dela |
| 5 | Teto de tempo dos treinos de 600 épocas | **240 min** (cerca de 3 vezes os 69 min de um treino sozinho, a mesma folga da Emenda 2, item 4) | 120 min, o teto atual: com 3 processos o Mamba-3 levaria de 116 a 140 min e poderia ser cortado pela carga da máquina |
| 6 | Silverbox (E007) | **Sem teste novo** (não há dado real novo). Os modelos novos do E007 aparecem só com a nota de validação, de forma descritiva, ao lado das notas de validação das sete famílias originais | Não mostrar os modelos novos no E007 |
| 7 | Tamanho dos testes novos | **20 trajetórias**, como o original (mesmo poder: uma replicação no mesmo tamanho) | 100 trajetórias (intervalos mais estreitos; também custa minutos) |
| 8 | Corte | **O que estiver congelado e em commit até domingo, 06/12, às 12h, entra na leitura única dos testes novos**; o que não estiver vira limitação declarada | Sábado, 05/12, às 23h59 |
| 9 | Máquina e custo | **Aprovada a variante com Colab (02/12):** PC e Colab Pro (L4) em paralelo, só com as unidades que o plano já inclui (saldo de 599,64 em 02/12), sem comprar unidades. O Mamba-1 de E005, E006, E008a e E008b roda no Colab; tudo o que se compara com os modelos originais (extensões de taxa e 600 épocas), o Mamba-1 do E007, a geração e a leitura dos testes novos e a latência ficam no PC (seção 6) | (proposta original) Tudo no PC, sem gasto |

## 1. O que não muda

- Os vereditos de H1, H2 e H3 e todas as seleções congeladas (`resultados/e00N-selecao-v1.json`).
- **Nenhum teste final já lido é reaberto.** Nenhuma pasta `teste-final/` é aberta e `dados-externos/silverbox/convertido/` não é lido. Nenhum modelo novo é avaliado num teste antigo: isso seria uma segunda leitura (seção `sec:sensibilidade` do relatório 3).
- O código congelado (`protocolo_v2.py`, `tradicionais_v2.py`, `experimento_tradicionais_v2.py`, `treino_neural_v2.py`, `experimento_neural_v2.py`, `experimento_mamba3.py`, `mamba3_referencia.py`, `avaliar_teste_final.py`, `congelar_selecao_v2.py` e os demais com hash nas seleções) não é editado. O código desta fase fica em arquivos novos (seção 9). O laço de treino das redes é o congelado (`treino_neural_v2.train_run`), importado sem mudança.
- Nenhuma pasta de `resultados/` é sobrescrita; as saídas novas têm nomes próprios (seção 8). Filas usam caminhos absolutos.
- Push só com autorização do Vinicius.

## 2. Item 1: testes novos (replicação) e latência

### 2.1 Geração

| Cenário | Configuração (cópia congelada) | Semente nova | Pasta |
|---|---|---|---|
| E005 | `resultados/e005-dados-v1/config.json` | 20261202 | `resultados/e005-teste-novo-dados-v1/` |
| E006 | `resultados/e006-dados-v1/config.json` | 20261202 (a do E005: mesmas forças e posições sem ruído, o ruído só muda de escala, como no original) | `resultados/e006-teste-novo-dados-v1/` |
| E008a | `resultados/e008a-dados-v1/config.json` | 20261203 | `resultados/e008a-teste-novo-dados-v1/` |
| E008b | `resultados/e008b-dados-v1/config.json` | 20261204 | `resultados/e008b-teste-novo-dados-v1/` |

- Mesma planta, excitação, ruído e tamanhos da configuração original; só a semente muda. A geração chama `protocolo_v2.generate_dataset` com os tamanhos originais (20/5/20 trajetórias de 2.048 entradas), para que a estrutura de sementes filhas seja a mesma, e grava **só as 20 trajetórias de teste**; treino e validação da semente nova são descartados sem gravar.
- O desvio do ruído do E008 é o gravado na configuração (0,025 m no E008a e 0,011 m no E008b), sem recálculo.
- Cada pasta tem manifesto com SHA-256, chaves das sementes filhas e o SHA-256 do desenvolvimento do cenário original.
- A geração acontece logo depois da aprovação. Os testes novos ficam só no PC: nunca vão para o Colab nem para o Drive.

### 2.2 Leitura única

- **Uma leitura por cenário, no PC, com todas as famílias juntas:** as sete congeladas e as famílias novas desta fase (seção 4.3). Ela acontece depois de todas as seleções pós-teste congeladas e em commit, dentro do corte da decisão 8.
- Antes de abrir o teste novo: todos os modelos são construídos a partir da seleção pós-teste e reavaliados na validação; se a nota não conferir com a congelada, a leitura para sem abrir o teste (como em `avaliar_teste_final.py`).
- Registro de uso próprio (`teste-novo/uso-teste-novo.jsonl`), gravado antes de abrir. Segunda leitura só por falha técnica antes de existirem métricas, com justificativa no registro e no relatório (a decisão 5 do pré-registro, aplicada ao teste novo).
- **Métricas do protocolo, sem mudança:** origens de t = 256 a cada 16 com espaço para 50 passos (109 por trajetória, 2.180 no total), RMSE de trajetória e de ponto final em 1, 10 e 50 passos, NRMSE, contra a medição e, com ruído, contra a saída sem ruído. Limite de divergência: 10 vezes o maior |y| do treino do cenário original; divergência no teste vale RMSE infinito.
- **Horizonte longo (novo, descritivo):** origens de t = 256 a cada 16 com espaço para 200 passos (100 por trajetória, 2.000 no total), RMSE de trajetória e de ponto final em 1, 10, 50, 100 e 200 passos.
- **Incerteza:** o bootstrap da seção 8 do pré-registro (10.000 reamostragens, semente 20261129, pareado por trajetória, sementes das redes reamostradas). Intervalos de 95 % em tudo; nas comparações do H3 no E006 e no E008a, também os de 98,33 %, para comparar com o original.
- **Replicação, descritiva:** nos dados novos, as sete famílias originais passam pelas mesmas contas do H1 (NRMSE do Mamba-3 contra a saída sem ruído ≤ 10 %), da regra do H3 (Mamba-3 contra o melhor tradicional congelado e contra a GRU) e do sinal da diferença do H2 no E005 (sem o custo). Concordância e discordância com o original são relatadas; nenhuma muda o veredito.

### 2.3 Latência de um passo

- Para cada família, um membro (o da semente 1 nas redes), em janelas da **validação** do cenário, nunca do teste.
- Latência marginal de um passo da simulação livre, lote 1: `(t(H = 201) − t(H = 1)) / 200`, e o tempo inicial `t(H = 1)`, que inclui a estimação do estado inicial da variante `janela`. Mediana de 30 repetições depois de 3 de aquecimento. Redes em `cuda` (com sincronização) e em `cpu` (2 threads); tradicionais em `cpu`. Nas redes, também a latência direta de `step` com lote 1.
- Só no PC, com a GPU livre (depois das filas).

## 3. Item 2: Mamba original (Mamba-1)

### 3.1 Arquitetura

| Parte | Valor |
|---|---|
| Moldura | a do Mamba-3 (seção 6.2): Linear(2→64), RMSNorm antes do bloco, conexão residual, RMSNorm final, Linear(64→1) |
| Bloco | `Mamba` de Gu e Dao (2023), caminho em PyTorch: `in_proj` 64→256 sem viés; conv1d causal em profundidade, largura 4, com viés; SiLU; `x_proj` 128→(4 + 2·21) sem viés; `dt_proj` 4→128 com viés (softplus); A diagonal real, `A_log` 128×21 com inicialização S4D-Real; `D`; porta `z` com SiLU; `out_proj` 128→64 sem viés |
| Hiperparâmetros do bloco | d_model 64, expand 2 (d_inner 128), d_state 21 (decisão 2), d_conv 4, dt_rank 4 (`"auto"` = ⌈64/16⌉), inicialização de `dt` como no oficial (dt_min 0,001, dt_max 0,1, piso 1e-4) |
| Parâmetros | **34.945** (Mamba-3: 34.949; GRU: 35.087). Com d_state 16: 33.025 |
| Precisão | float32 no treino e na simulação, como as outras redes |

### 3.2 Implementação e conferência

- Arquivo novo `experimentos/mamba1_referencia.py`. A varredura seletiva é a função de referência dos autores, `selective_scan_ref`, copiada sem alteração do commit `e9594ce1c732d97440f0332fdc43170a2294dbfa` de `state-spaces/mamba` (Apache-2.0), como foi feito com o Mamba-3 em `mamba3_referencia.py`. Os nomes e formatos dos parâmetros são os do módulo oficial, para que o `state_dict` carregue nele.
- **Conferência antes de qualquer treino:** o bloco e o `step` são comparados com o `Mamba` oficial no WSL2 (ambiente `~/tcc-e011`, o mesmo do E011), com o mesmo `state_dict` e entrada: saída, gradientes e 50 passos de `step` depois de um aquecimento de 256 amostras. Como a extensão CUDA do Mamba-1 não foi compilada nesse ambiente, o módulo oficial roda com `selective_scan_ref` no lugar de `selective_scan_fn`, e isso é registrado. Resultado em `resultados/mamba1-referencia-oficial-v1/`. Os tempos medidos com esta implementação não representam o *kernel* otimizado dos autores.

### 3.3 Protocolo

- Idêntico ao das outras redes (seções 6.3 e 6.4 do pré-registro e Emenda 2, item 4): taxas {1e-3, 3e-3, 1e-2}; perda de um passo (até 1.000 épocas) e de vários passos (até 300); lote 32; AdamW sem decaimento; recorte em 1,0; cosseno; avaliação a cada 10 épocas com parada depois de 10 avaliações sem melhora; tetos de 90 e 120 min; sementes 1 e 2 na etapa 1, sementes 3, 4 e 5 na configuração escolhida, com a mesma regra de descarte; mesmo critério e mesmo desempate.
- Se a taxa escolhida cair na borda, vale a extensão única da seção 4.1.
- Cenários: E005, E006, E007, E008a e E008b. E005, E006, E008a e E008b no Colab (L4); E007 no PC (seção 6).

## 4. Item 3: chance justa para o Mamba-3

### 4.1 Extensão única da grade de taxas (vale para todas as redes)

Regra: se a taxa escolhida (pela nota da etapa 1) for a menor ou a maior da grade, a grade ganha uma taxa nova, uma única vez: **3e-4** abaixo ou **3e-2** acima. A taxa nova treina com as duas perdas e as sementes 1 e 2 (decisão 3). A escolha é refeita entre as 8 configurações pela nota da etapa 1, com o mesmo desempate; as configurações novas entram no fim da ordem da grade, de modo que um empate favorece a grade original. Se a escolha mudar, a nova configuração treina com as sementes 3, 4 e 5 (mesma regra de descarte). Se a escolha nova cair na borda da grade estendida, não há segunda extensão: fica registrada como limitação.

| Família | Cenário | Taxa escolhida (perda) | Taxa nova |
|---|---|---|---|
| Mamba-3 | E005 | 1e-2 (um passo) | 3e-2 |
| Mamba-3 | E007 | 1e-2 (vários passos) | 3e-2 |
| Mamba-3 | E008a | 1e-3 (um passo) | 3e-4 |
| GRU | E006 | 1e-3 (um passo) | 3e-4 |
| GRU | E008b | 1e-2 (vários passos) | 3e-2 |
| Mamba-1 | todos | se cair na borda | 3e-4 ou 3e-2 |

Os treinos da etapa 1 da grade original não são refeitos: as notas vêm de `resultados/e00N-{mamba3,gru}-v*/selecao-validacao.json`.

### 4.2 Treino longo: 600 épocas na perda de vários passos

É a análise da Emenda 2 (item 5), cancelada pela Emenda 3 (item 7), agora no E006 e no E007, para Mamba-3 e GRU. Perda de vários passos, 600 épocas no máximo (cosseno até 600), mesma parada pela validação, sementes 1 a 5, teto de 240 min (decisão 5). Taxa: a de menor nota da perda de vários passos na etapa 1 de cada família (decisão 4):

| Família | E006 | E007 |
|---|---|---|
| Mamba-3 | 1e-3 (nota 2,539e-2 m; ponta de baixo) | 1e-2 (1,454e-3 V; ponta de cima) |
| GRU | 3e-3 (2,035e-2 m) | 1e-2 (4,113e-4 V; ponta de cima) |

Os modelos de 600 épocas são uma família extra, ao lado da escolhida; não substituem a escolha nem disputam com ela.

### 4.3 Famílias da seleção pós-teste

Por cenário, uma seleção nova, `resultados/e00N-selecao-pos-teste-v1.json`, congelada com o mesmo `protocolo_v2.freeze_selection`. Ela contém as sete famílias originais, copiadas da seleção congelada sem mudança, e as famílias extras desta fase, marcadas como exploratórias:

| Família extra | Cenários |
|---|---|
| `mamba1` | todos |
| `mamba3_taxa`, `gru_taxa` (só se a extensão mudar a escolha; se não mudar, isso é registrado e não há família extra) | os da tabela da seção 4.1 |
| `mamba3_600ep`, `gru_600ep` | E006 e E007 |

O melhor tradicional continua o da seleção original. No E007, a seleção pós-teste serve só para registrar as notas de validação (decisão 6).

## 5. Opcionais (só se sobrar GPU, nesta ordem)

4. **Tamanho, no E006:** Mamba-3 com 2 camadas (cerca de 70 mil parâmetros) e GRU de 2 camadas com estado ajustado à mesma contagem, na configuração escolhida no E006, sementes 1 a 5. Detalhes fixados numa nota datada neste arquivo, antes de rodar.
5. **E009 reduzido:** ruído de 0,005, 0,01 e 0,04 m (`experimentos/config-duffing-ruido-0005/001/004-v2.json`), com a grade reduzida da seção 7 do pré-registro; cada ponto com teste próprio, lido uma vez.
6. **Mamba-2:** exigiria implementação e conferência próprias.

Não entram nesta fase: MPC, S4/S5/LRU e Mamba-3 MIMO.

## 6. Máquinas, determinismo e custo

- **Divisão (decisão 9, variante com Colab):**
  - **PC (RTX 4060):** extensões de taxa (4.1), porque a nova escolha mistura as configurações novas com as seis da grade original, treinadas no PC; treinos de 600 épocas (4.2), comparados com os de 300 épocas do PC; Mamba-1 do E007 (os dados do Silverbox não saem do PC); geração e leitura única dos testes novos; latência. Uma fila só (`resultados/fila-pos-teste-v1/`), uma tarefa por vez, até 3 treinos ao mesmo tempo (o teto medido do PC).
  - **Colab Pro, GPU L4 (12 vCPUs):** Mamba-1 de E005, E006, E008a e E008b. Duas filas no mesmo runtime, cada uma com até 3 treinos ao mesmo tempo (6 processos: vazão de 5,6 vezes um processo, medida em 02/12 com o Mamba-3). Ordem: fila A com E006 e E005; fila B com E008a e E008b.
- **Regras do Colab:** só as unidades que o plano já inclui, nunca compra; teto desta fase de 100 unidades (cerca de 17 % do saldo de 02/12), acima disso só com novo "sim" do Vinicius; uma combinação família × cenário inteira numa máquina só (se o Colab cair, a busca é retomada no Colab; só vai para o PC com o registro da máquina de cada treino, que fica no `treino.json`); o runtime é liberado ao fim.
- **O que sobe para o Colab:** o código de `experimentos/` deste commit e, de cada cenário simulado, só os arquivos de desenvolvimento (`config.json`, `dados-desenvolvimento.npz`, `manifesto.json`, `normalizacao-treino.json`), por uma pasta privada do Google Drive do Vinicius. **Nunca** uma pasta `teste-final/`, um teste novo, nem dados do Silverbox. As saídas voltam pelo Drive e são copiadas, sem mudança, para `resultados/e00N-mamba1-v1/`.
- **Diferença de máquina:** os resultados não são idênticos bit a bit entre GPUs, e isso é declarado. A escolha da configuração do Mamba-1 usa as notas da busca, como foi treinada; na seleção pós-teste, a nota de validação de cada membro é recalculada no PC no congelamento (é ela que a leitura confere antes de abrir o teste novo) e a diferença para a nota do Colab fica registrada.
- **Teste de tempo** (feito em 02/12, dados temporários com a semente 4242, fora do pré-registro, como na Onda 2): Mamba-1 no PC com 1,35 s por época na perda de um passo e 3,5 s na de vários passos (Mamba-3: 1,235 e 6,72); Colab L4 com o Mamba-3 de vários passos, 10,75 s por época sozinho e 11,5 s com 6 processos. Registros em `resultados/mamba1-referencia-oficial-v1/tempo-pc.json` e `resultados/tempo-pos-teste-v1/colab-l4-2026-12-02.md`.
- **Determinismo:** as opções dos ensaios originais (`use_deterministic_algorithms`, cuDNN determinístico, TF32 desligado, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, 2 threads por processo), nas duas máquinas. A máquina de cada treino fica no `treino.json`.
- **Custo:** as medidas de custo do relatório continuam as do PC, como no E010. Os tetos de tempo são de relógio: uso pesado da GPU do PC pelo Vinicius (jogos, por exemplo) enquanto a fila roda deixa os treinos mais lentos e pode cortá-los no teto.
- **Quedas:** cada treino grava checkpoint e registro assim que termina; o executor novo roda um processo por treino, pula os concluídos e registra falhas sem travar a fila. No Colab, as saídas são copiadas para o Drive a cada 5 minutos.
- **Nota de 03/12/2026, 13h30: o Mamba-1 do E005 passa para o PC** (muda a decisão 9 só neste ponto; decisão do Vinicius, que respondeu "Faça essa tarefa rápida agora então" à pergunta "Rodo agora a primeira leva do Mamba-1 no E005, passando o E005 para o PC?"). Motivo: a fila do PC terminou às 10h26 de 03/12, com as 10 tarefas e nenhuma falha, e o Colab está parado desde 22h42 de 02/12. Nenhum treino do E005 tinha terminado no Colab: a pasta `e005-mamba1-v1` do Drive só tem registros de treinos interrompidos durante o período em que as filas do Colab rodaram em dobro, e ela não é copiada. Assim, a combinação família × cenário continua inteira numa máquina só. A busca roda na fila do PC (tarefa `e005-mamba1`, saída `resultados/e005-mamba1-v1/`), com o mesmo executor e o mesmo protocolo da seção 3.3. Nesta primeira vez roda só a primeira leva, de 3 treinos de vários passos: um monitor para a fila logo depois que eles gravam `treino.json`. O resto continua no PC, com retomada, quando o Vinicius pedir. A fila A do Colab fica só com o E006. O E008b continua no Colab.
- **Nota de 03/12/2026, 18h: o Mamba-1 do E006 e do E008a terminou no Colab misturando L4 e T4** (desvio da regra "uma combinação família × cenário inteira numa máquina só"; decisão do Vinicius, que, informado da mistura e do risco do teto de tempo, respondeu "Pode continuar as tarefas que estavam planejadas. O colab está rodando."). A L4 não estava disponível em 03/12, e as filas do Colab foram retomadas às 13h56 numa Tesla T4, com 3 treinos por fila (até 6 juntos). Nos dois cenários, os 6 treinos de vários passos da etapa 1 rodaram na L4 em 02/12; os de um passo da etapa 1, a etapa 2 e a extensão rodaram na T4. A máquina de cada treino fica no `treino.json`. Risco: os tetos de tempo são de relógio e a T4 é mais lenta, e um treino cortado pelo teto ficaria em desvantagem na escolha. Conferência, feita às 18h nas saídas copiadas para o Drive: nenhum dos 22 treinos da T4 nesses dois cenários terminou com o status "limite de tempo"; todos pararam pela validação ou no máximo de épocas, os de um passo em até 72 min (teto de 90) e os de vários passos em até 43 min (teto de 120). Escolhas: no E006, `lr1e-2-multi_step` (na borda; a extensão para 3e-2 não mudou a escolha); no E008a, `lr3e-3-one_step` (no meio da grade, sem extensão). A mistura é declarada no relatório. O E008b começou às 16h45 na T4 (fila B), mas a T4 caiu sem nenhum treino concluído; ele recomeçou do zero numa L4 às 19h04 (fila `fila-colab-b2`) e rodou inteiro nela, sem mistura (19 treinos, código 0, commit `ef1a218`; correção desta nota em 03/12, 23h20). Na mesma hora, a busca do E005 foi retomada no PC.

## 7. Cronograma e corte

| Quando | O quê |
|---|---|
| Qua 02/12 | Aprovação e commit deste adendo; geração dos testes novos; fila do PC iniciada com as extensões de taxa; Mamba-1 (já conferido com o código oficial e medido) iniciado no Colab |
| Qui 03/12 | Mamba-1 do Colab termina; saídas copiadas para `resultados/` |
| Até sáb 05/12 | Fila rodando, com retomada |
| Até dom 06/12, 12h | Corte (decisão 8): seleções pós-teste congeladas e em commit |
| Dom 06/12 | Leitura única dos testes novos e latência, no PC |
| Dom 06/12 e seg 07/12 | Seção "Análises posteriores ao teste" no relatório 3 e nos slides; entrega até 20h de 07/12 |

**Conta de GPU** (tempos dos ensaios originais e do teste de tempo de 02/12):
- PC, 3 treinos ao mesmo tempo: extensões de taxa do Mamba-3, 4,5 a 7 h; da GRU, menos de 1 h; Mamba-1 do E007, 2 a 3 h (a perda de vários passos custa metade da do Mamba-3 por época); 600 épocas, 8 a 10 h para o Mamba-3 e cerca de 1 h para a GRU. Total: **16 a 22 h**. Ordem da fila: extensões da GRU e do Mamba-3, Mamba-1 do E007, 600 épocas do E006, 600 épocas do E007.
- Colab L4, 6 treinos ao mesmo tempo: Mamba-1 de quatro cenários, **6 a 10 h**, algumas dezenas de unidades.

As duas contas cabem com folga na janela de cerca de 90 h entre a noite de 02/12 e o corte.

**Ordem de corte, se não couber** (decidida agora, antes de qualquer resultado): primeiro saem as 600 épocas do E007, depois as do E006, depois o Mamba-1 do E008b e do E005 (no Colab, a queda do runtime não corta nada: a busca é retomada). O Mamba-1 dos três cenários confirmatórios (E006, E007, E008a) e as extensões de taxa ficam até o fim.

A fase nova não pode atrasar o que falta no relatório 3 (marcas `\pendente` e compilação no Overleaf).

- **Nota de 05/12/2026, 14h: a leitura única dos testes novos foi antecipada de dom 06/12 para sex 04/12** (muda só a data da tabela acima; decisão do Vinicius, que autorizou a leitura com "Sim, ler agora", palavras registradas na mensagem do commit `2ea5c64`). Tudo o que tinha rodado já estava congelado e em commit desde 03/12: as cinco seleções pós-teste entraram no commit `c29f2b0`, às 22h16 de 03/12. A condição da seção 2.2 (leitura depois de todas as seleções congeladas e em commit, dentro do corte da decisão 8) foi cumprida. A leitura rodou em 04/12, das 12h10 às 12h18, uma por cenário, sem segunda leitura, e entrou no commit `2ea5c64`, às 12h22. Consequência: os opcionais da seção 5, que não tinham rodado, ficaram fora da leitura única. Esta nota foi escrita depois da leitura, por decisão do Vinicius em 05/12, para registrar a mudança de data; ela não muda nenhuma regra nem nenhum resultado.
- **Nota de 05/12/2026, 14h: análise dos registros de treino, que este adendo não previa** (acréscimo descritivo; o Vinicius decidiu em 05/12 registrá-la aqui). Em 04/12, depois da leitura única dos testes novos, a pedido do Vinicius ("Reescreva o relatório final levando em conta os resultados dos testes"), foi feita uma análise que não estava neste adendo: comparar, nas buscas já gravadas, o erro de treino com a nota de validação do Mamba-3, do Mamba-1 e da GRU, para ver se a diferença entre as redes está no ajuste aos dados de treino ou na generalização. Ela usa só os `treino.json` das buscas, gravados na fase de validação; nenhum treino novo rodou, e nenhum teste, antigo ou novo, foi aberto. É descritiva e posterior à leitura, não muda H1, H2 nem H3, e está no relatório 3, seção 11.5 ("Registros de treino").
- **Nota de 06/12/2026, 18h10: leitura adicional do teste final, só para o Mamba-1** (desvio declarado da decisão 5 do pré-registro e da seção 1 deste adendo, que dizia "Nenhum teste final já lido é reaberto" e "Nenhum modelo novo é avaliado num teste antigo: isso seria uma segunda leitura"; decisão do Vinicius em 06/12, que pediu "Pode colocar para rodar o teste" e, à pergunta "Rodo o Mamba-1 no teste final, declarado como leitura adicional de 06/12?", respondeu "Sim, declarado"). Esta nota foi escrita **antes** da leitura; a leitura não tinha rodado quando ela foi gravada, e o commit dela depende de autorização do Vinicius, de modo que a ordem é atestada pelo registro de uso do teste (uso 2, com data e justificativa) e não pelo Git. Motivo: a tabela de RMSE do teste final (relatório 3, `tab:rmse`) não tem o Mamba-1, que só entrou na fase exploratória; o Vinicius quer o número dele nos mesmos dados das outras famílias. O que é feito:
  - **O que roda:** só o Mamba-1, com os cinco membros da seleção pós-teste congelada em 03/12 (`resultados/e00N-selecao-pos-teste-v1.json`, commit `c29f2b0`), nos cinco cenários (E005, E006, E007 camada B, E008a e E008b). Nenhum treino, nenhuma escolha e nenhum ajuste: o Mamba-1 foi escolhido na validação antes desta leitura e não muda depois dela. O campo `notas.uso` dessas seleções diz "Nunca usada para ler o teste final antigo"; a frase vale até esta nota e deixa de valer para o Mamba-1 a partir dela (o arquivo congelado não é editado).
  - **O que não roda:** nenhuma das sete famílias originais é simulada de novo. Os números e as previsões delas continuam os de 29/11 (`resultados/e00N-teste-final-v1/`, `estado-apos-simulacao.pkl` com o hash conferido). Na camada A do Silverbox e nos grupos de amplitude, nada é feito.
  - **Como:** arquivo novo `experimentos/teste_final_mamba1.py`, que não edita nenhum código congelado. Antes de abrir o teste, cada membro do Mamba-1 reavalia a validação e a nota tem de conferir com a congelada (tolerância relativa de 1e-6); se não conferir, a leitura para sem abrir o teste. A leitura passa por `protocolo_v2.load_final_test`, com justificativa, e fica como **uso 2** em `teste-final/uso-teste-final.jsonl` de cada cenário. Métricas do protocolo, sem mudança (origens de t = 256 a cada 16, 50 passos, 2.180 simulações nos simulados, regra de divergência do teste). Bootstrap da seção 8 do pré-registro (10.000 reamostragens, semente 20261129), intervalos de 95 %, para o Mamba-1 contra o melhor tradicional congelado, o Mamba-3 e a GRU.
  - **Natureza:** exploratória, descritiva e posterior a todos os resultados. Não muda H1, H2 nem H3, nem a seleção original, nem nenhum número de 29/11. O teste final deixa de ter leitura única: passa a ter a leitura de 29/11, que decide as hipóteses, e esta leitura adicional de 06/12, que não decide nada. O relatório 3 declara o desvio onde dizia que nenhum teste final foi reaberto e mostra o Mamba-1 em linha separada e marcada.
  - **Saídas:** `resultados/e00N-teste-final-mamba1-v1/`.

## 8. Saídas

| Pasta ou arquivo | Conteúdo |
|---|---|
| `resultados/e00N-teste-novo-dados-v1/` | teste novo (só no PC) |
| `resultados/e00N-teste-novo-leitura-v1/` | leitura única do teste novo |
| `resultados/e00N-mamba1-v1/` | busca do Mamba-1 |
| `resultados/e00N-mamba3-taxa-v1/`, `resultados/e00N-gru-taxa-v1/` | extensão de taxa |
| `resultados/e00N-mamba3-600ep-v1/`, `resultados/e00N-gru-600ep-v1/` | treino longo |
| `resultados/e00N-selecao-pos-teste-v1.json` | seleção pós-teste congelada |
| `resultados/mamba1-referencia-oficial-v1/` | conferência do Mamba-1 com o código oficial |
| `resultados/tempo-pos-teste-*/`, `resultados/latencia-pos-teste-v1/` | tempo por época e latência |
| `resultados/fila-pos-teste-v1/` | fila do PC |
| `resultados/colab-pos-teste-v1/` | registro do Colab: máquina, comandos, filas, unidades gastas |

Todas as saídas ficam no PC, em `resultados/`. As do Mamba-1 treinado no Colab chegam pelo Drive e são copiadas sem mudança.

## 9. Código novo

| Arquivo | Função |
|---|---|
| `experimentos/mamba1_referencia.py` e `test_mamba1_referencia.py` | bloco e regressor Mamba-1 |
| `experimentos/comparar_mamba1_oficial.py` | conferência com o módulo oficial (WSL2) |
| `experimentos/redes_pos_teste.py` | registro de famílias (Mamba-1, Mamba-3, GRU) e adaptador `redes_pos_teste:load_member` |
| `experimentos/experimento_pos_teste.py` e `test_pos_teste.py` | executor: busca com extensão de borda, extensão sobre uma busca existente, treino longo, tempo; um processo por treino, retomada, falha sem travar |
| `experimentos/congelar_pos_teste.py` | seleção pós-teste (sete famílias originais e extras) |
| `experimentos/teste_novo_pos_teste.py` e `test_teste_novo_pos_teste.py` | geração do teste novo, leitura única, latência |

Os hashes desses arquivos entram em cada execução e na seleção pós-teste; depois que os treinos começam, eles só mudam com registro (como no pré-registro).
