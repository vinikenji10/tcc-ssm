# Proposta de Emenda 3 ao pré-registro - 28/11/2026

**Situação:** **aprovada por Vinicius em 29/11/2026, por volta das 9h50, na opção A, e aplicada em `planejamento/pre-registro-a3.md` (Emenda 3).** O texto abaixo é a proposta como foi escrita; o texto que vale é o do pré-registro.
**Quando foi escrita:** sábado 28/11/2026, por volta das 18h30. Nenhum teste final tinha sido lido. Nenhum treino de cenário tinha terminado: os primeiros (E006, GRU) começaram às 18h11. Nenhum dado do E008 ou do E009 existia.

## O problema

As regras de corte da seção 11 ligam o escopo a datas:

- blocos 1 a 4 não fechados até qua 25/11: cortar o E009 e o E011;
- Silverbox não fechado até sex 27/11: cortar o E008 e relatar o Silverbox no estado em que estiver;
- dom 29/11, fim do dia: encerrar os experimentos.

Entre 21/11 (fim da Onda 2) e 28/11 nada rodou: o código e a Emenda 2 ficaram prontos, mas sem commit, e a fila não foi aberta. As datas venceram por esse atraso, não por algo observado nos dados. Pela letra, o E008 e o E009 estão cortados. O E011 já tinha sido concluído em 21/11.

## A conta de tempo (estimativa, não é resultado)

Das medidas da Emenda 2, item 3 (Mamba-3: 23 min no um passo e 34,6 min no de vários passos, por treino sozinho; vazão de 1,74 a 1,83 vez com 3 treinos ao mesmo tempo; GRU abaixo de 1 h por cenário):

| Tarefa na fila da GPU | Duração estimada | Fim estimado |
|---|---:|---|
| E006 (GRU + Mamba-3) | cerca de 5 h | sáb 28/11, perto das 23h |
| E005 | cerca de 5 h | dom 29/11, perto das 4h |
| E007 (com a avaliação da camada A no teste, que só roda depois) | cerca de 5,5 h | dom 29/11, perto das 9h30 |
| Janela que sobra até o fim de domingo | cerca de 14 h | - |
| E008a | cerca de 5 h | dom 29/11, perto das 14h30 |
| E008b | cerca de 5 h | dom 29/11, perto das 19h30 |

A parada pela validação pode encurtar os treinos; carga da máquina pode alongá-los. A conta é refeita com os tempos reais do E006 antes da decisão final.

## Atualização de 29/11, 06h40: a conta com os tempos reais (observado)

A fila v2 esvaziou às 06h29 de domingo, sem falha. Tempos de relógio de cada cenário na GPU (GRU + Mamba-3, 3 treinos ao mesmo tempo):

| Cenário | GRU | Mamba-3 | Total |
|---|---:|---:|---:|
| E006 | 21 min | 3 h 10 min | 3 h 31 min |
| E005 | 31 min | 3 h 09 min | 3 h 40 min |
| E007 | 26 min | 4 h 07 min | 4 h 33 min |

O E008a e o E008b têm o mesmo tamanho de dado do E005 e do E006 (45 trajetórias simuladas). **Estimativa** (não é resultado): cerca de 3 h 30 min a 4 h cada, mais uns 5 min de geração de dados e tradicionais. Os dois juntos cabem até 23h59 de domingo se a fila do E008 começar até por volta das 16h; só o E008a cabe se começar até por volta das 20h.

Sobre o item 6 (custo do H2): os tempos agora são conhecidos. No E005, a razão de relógio Mamba-3/tradicional é de 163,0 contra a execução tradicional inteira e de 177,6 contra só a família do melhor tradicional (NARX completo), em `resultados/e010-registros-e005-v1/custo-registros.md`. As duas leituras passam de 100, então a escolha do denominador já não muda o veredito do custo. Como a escolha agora seria feita com os tempos à vista, o relatório deve dizer isso; a proposta do item 6 continua a mesma, escrita às 18h45 de 28/11. H2 ainda depende do RMSE do teste.

Nenhum teste final foi lido. Com a opção A ou B, a primeira leitura espera o congelamento do E008a (e do E008b) em commit.

## Opções

| | O que roda | Efeito em H3 | Risco |
|---|---|---|---|
| **A (recomendada)** | E008a e E008b no domingo, depois do E007. E009 continua cortado. Encerramento dos treinos continua dom 29/11, 23h59 | Três cenários confirmatórios, como pré-registrado (E006, E007 camada B, E008a) | Se o E008b não terminar até 23h59 de domingo, sai (seção 11, item 2 da segunda lista). Se o E008a não terminar, ele sai e vira limitação |
| B | Só E008a | Igual a A | Menor; perde o cenário descritivo do multisseno |
| C | Nada além de E005, E006 e E007 (a letra da seção 11) | Dois cenários confirmatórios; o "polinômio sem a estrutura certa" vira limitação | Nenhum de prazo; tese mais fraca justamente no cenário que separa as famílias |

Em todas as opções:

- **Bonferroni continua com 3 cenários (98,33 %)**, mesmo se o E008a sair. É o valor pré-registrado e o lado conservador; mudar para 2 depois de cortar um cenário seria uma escolha feita com o andamento à vista.
- **A análise de sensibilidade (Emenda 2, item 5) não roda.** Além de não haver janela de GPU, o congelador não tem caminho para incluí-la como família extra do E006 (`--extra-rede` só aceita execuções de varredura; revisão de 28/11, dúvida D-2), e depois da leitura do E006 uma segunda leitura é recusada. Se rodar, fica só na validação, como descritivo.
- **O teste final continua sendo lido depois de todas as seleções congeladas e em commit** (portão G4). Com a opção A, isso fica para a noite de domingo ou a manhã de segunda 30/11. A redação dos resultados começa logo depois.

## Item independente da opção: leitura do custo do H2 (E010)

A seção 8 diz: "custo de ajuste ao menos 100 vezes menor. Custo: tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, redes na GPU e tradicionais na CPU". O script do E010 (`experimentos/custo_e010.py registros`) mostrou, no ensaio curto em dados temporários, que a escolha do denominador muda o veredito (razão de 22,6 contra a execução tradicional inteira e de 678 contra só a família do melhor tradicional). Proposta, escrita às 18h45 de 28/11, quando nenhum treino do Mamba-3 em dado de cenário tinha terminado (os tempos dos tradicionais do E005, do E006 e do E007 já eram conhecidos: 69,5 s, 75,3 s e 44,1 s de relógio):

- **Numerador:** relógio do procedimento completo de escolha do Mamba-3 no E005 (as duas etapas de sementes, as 6 configurações, com os 3 treinos simultâneos do pré-registro), campo `relogio_s` de `custo-registros.json` (soma das invocações do executor).
- **Denominador:** relógio da execução tradicional inteira do E005 (`total_relogio_s`, as quatro famílias, 3 processos com 2 threads), porque achar "o melhor tradicional" (decisão 2) exige a grade das quatro famílias. É a leitura menos favorável a H2.
- **Regra:** razão ≥ 100.
- **Descritivo, ao lado, sem decidir:** razão contra só a família do melhor tradicional, tempos somados e a medição dedicada (`custo_e010.py medir`, com a GPU livre).

## Texto da emenda, se a opção A for aprovada

> ### Emenda 3 - 28/11/2026 (antes de gerar qualquer dado do E008 e de qualquer leitura de teste final)
>
> Escrita pelo orquestrador, com apoio do assistente, e aprovada por Vinicius em <data>. Motivo: as datas de corte da seção 11 venceram por um atraso de execução entre 21/11 e 28/11, sem relação com os dados (nenhum resultado de cenário existia). A conta de GPU com as medidas da Emenda 2, item 3, deixa janela para o E008 até o fim de domingo 29/11.
>
> 1. O corte do E008 por data (seção 11, primeira lista, segundo item) não é aplicado. O E008a e o E008b rodam na fila da GPU depois do E007, nesta ordem.
> 2. O encerramento dos treinos continua no fim de domingo 29/11 (23h59). Treino de cenário que não terminar até lá faz o cenário inteiro sair, como na seção 11; o E008b sai antes do E008a.
> 3. O corte do E009 por data continua valendo.
> 4. A correção de Bonferroni continua sobre três cenários (98,33 %), qualquer que seja o número de cenários confirmatórios que chegue ao teste.
> 5. As leituras do teste final podem ocorrer até segunda 30/11, depois de todas as seleções congeladas e em commit (portão G4).
> 6. Custo do H2 (esclarece a seção 8): numerador, relógio do procedimento completo de escolha do Mamba-3 no E005; denominador, relógio da execução tradicional inteira do E005 (as quatro famílias); critério, razão ≥ 100. A razão contra só a família do melhor tradicional, os tempos somados e a medição dedicada são descritivos.
>
> (Nas opções B e C, os itens 1 a 3 mudam conforme a opção; os itens 4 a 6 ficam iguais.)

## Comandos, se aprovada

```bash
PYTHONUTF8=1 .venv/Scripts/python.exe experimentos/plantas_v2.py gerar --config experimentos/config-saturacao-atrito-aprbs-v2.json --output resultados/e008a-dados-v1
PYTHONUTF8=1 .venv/Scripts/python.exe experimentos/plantas_v2.py gerar --config experimentos/config-saturacao-atrito-multisseno-v2.json --output resultados/e008b-dados-v1
```

E, no fim de `resultados/fila-a3-v2/fila.txt` (a fila relê o arquivo ao fim de cada tarefa):

```
e008a-gru | experimentos/experimento_neural_v2.py --dados resultados/e008a-dados-v1 --familia gru --saida resultados/e008a-gru-v1 --device cuda
e008a-mamba3 | experimentos/experimento_neural_v2.py --dados resultados/e008a-dados-v1 --familia mamba3 --saida resultados/e008a-mamba3-v1 --device cuda
e008b-gru | experimentos/experimento_neural_v2.py --dados resultados/e008b-dados-v1 --familia gru --saida resultados/e008b-gru-v1 --device cuda
e008b-mamba3 | experimentos/experimento_neural_v2.py --dados resultados/e008b-dados-v1 --familia mamba3 --saida resultados/e008b-mamba3-v1 --device cuda
```

Os tradicionais do E008 rodam na CPU logo depois da geração (cerca de 2 min por cenário).
