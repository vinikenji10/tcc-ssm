---
tipo: experimento
id: E010
status: concluido
atualizado: 2026-11-29
tags: [tcc, experimento, custo, h2, protocolo-v2]
---

# E010 — custo computacional

**Situação em 29/11/2026, noite:** registros e medição dedicada **feitos para o E005, o E006 e o E007** em 29/11, entre 06h31 e 06h35 (`resultados/e010-registros-e00N-v1`, `resultados/e010-medicoes-e00N-v1`, commit local `125f239`, sem push); registros do E008a e do E008b também feitos (descritivos). No E005, a razão de 163,0 passa de 100 e, com o RMSE do teste lido às 16h51, **H2 ficou sustentada** (veja [[Resultados e vereditos]]). Preparado e executado com apoio do assistente; o grupo ainda deve revisar.

> [!info] Emenda 3, item 6 (aprovada por Vinicius em 29/11/2026)
> O custo do H2 passa a ser: relógio do procedimento completo de escolha do Mamba-3 no E005, dividido pelo relógio da **execução tradicional inteira** do E005 (as quatro famílias); critério: razão ≥ 100. A razão contra só a família do melhor tradicional, os tempos somados e a medição dedicada são **descritivos**. Na aprovação, os tempos registrados do E005 já eram conhecidos: 163,0 contra a execução tradicional inteira e 177,6 contra só o NARX completo (`resultados/e010-registros-e005-v1/custo-registros.md`). Veja [[Decisoes e propostas]].

- **Identificador:** E010.
- **Data e responsável:** script de 28/11/2026; registros e medição em 29/11/2026, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** registros e medição dedicada feitos para E005, E006 e E007; só registros no E008a e no E008b. Parte do custo de H2 usada no veredito (H2 sustentada).
- **Pergunta:** quanto custa, em tempo, ajustar e simular cada família, e a razão entre o custo do Mamba-3 e o da execução tradicional inteira do E005 chega a 100 vezes (Emenda 3, item 6)?
- **Hipótese que atende:** **H2, parte do custo** (confirmatório, junto com o RMSE do E005). Nos demais cenários, descritivo.
- **Protocolo de referência:** [[Protocolo comum]], protocolo v2.

## Desenho resumido

- **Definição (pré-registro, seção 8):** tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, com as redes na GPU e os tradicionais na CPU. O denominador do H2 é a execução tradicional inteira do E005 (Emenda 3, item 6).
- **Fontes:** os registros de execução (`execucao.json` e `selecao-validacao.json` de cada pasta, que guardam tempo, dispositivo e versões) e uma medição dedicada, em CPU e em `cuda`, do tempo de ajuste e de simulação por família.
- **Script:** `experimentos/custo_e010.py`, com os subcomandos `registros` (só lê os registros) e `medir` (medição dedicada, só com `dados-desenvolvimento.npz`; o teste final não é aberto).

## Registros do E005 (observado; parte do H2)

Fonte: `resultados/e010-registros-e005-v1/custo-registros.md`. Relógio do procedimento completo de escolha.

| Família | Relógio | Observação |
|---|---:|---|
| Tradicionais, execução inteira (4 famílias) | 69,5 s | 3 processos × 2 threads de BLAS, 32 tarefas; tempo somado das famílias 3,1 min |
| NARX completo (melhor tradicional) | 63,8 s | relógio da família; as famílias dividem os processos e se sobrepõem no tempo |
| GRU | 31,4 min | 15 treinos (12 + 3), até 3 ao mesmo tempo, RTX 4060 |
| Mamba-3 | 3,15 h | 15 treinos (12 + 3), até 3 ao mesmo tempo, RTX 4060; tempo somado dos treinos 8,96 h |

| Razão de relógio Mamba-3 / tradicional | Valor | Papel |
|---|---:|---|
| Contra a execução tradicional inteira | **163,0** | **critério do H2** (Emenda 3, item 6); passa de 100 |
| Contra só o NARX completo | 177,6 | descritiva; passa de 100 |
| Tempo somado, contra a execução tradicional inteira | 174,4 | descritiva |

Para comparar (descritivo): a GRU fica em 27,1 vezes a execução tradicional inteira, abaixo de 100.

## Medição dedicada do E005 (observado; descritiva)

Fonte: `resultados/e010-medicoes-e005-v1/custo-medicoes.md`. Mediana de 3 reajustes e de 5 simulações das 545 origens de validação, depois de aquecimento. Carga no início: CPU 2,7 %; GPU 14 %, com 1.845 MiB de memória em uso.

| Família | Ajuste (CPU) | Simulação de 50 passos das 545 origens |
|---|---:|---:|
| ARX(32,8) | 24 ms | 1,9 ms (CPU) |
| NARX(8,8) grau 3 | 1,96 s | 55 ms (CPU) |
| FROLS 15 termos | 3,04 s | 2,0 ms (CPU) |
| NARX-SE 15 termos | 3,28 s | 1,8 ms (CPU) |
| GRU | treino: ver registros | 41 ms (GPU); 283 ms (CPU) |
| Mamba-3 | treino: ver registros | 1,18 s (GPU); 1,56 s (CPU) |

## E006, E007 e E008 (descritivos)

| Cenário | Tradicionais (execução inteira) | GRU | Mamba-3 | Razão Mamba-3 / tradicionais inteiros |
|---|---:|---:|---:|---:|
| E006 | 75,3 s | 21,0 min | 3,16 h | 151,0 |
| E007 | 44,1 s | 25,9 min | 4,12 h | 336,6 |
| E008a | 67,4 s | 24,6 min | 3,07 h | 163,9 |
| E008b | 113,7 s | 29,9 min | 2,89 h | 91,5 |

Fontes: `resultados/e010-registros-e006-v1`, `-e007-v1`, `-e008a-v1` e `-e008b-v1`; as medições dedicadas estão em `resultados/e010-medicoes-e006-v1` e `resultados/e010-medicoes-e007-v1` (o E008 não tem medição dedicada). No E008b, a razão fica abaixo de 100; o critério do H2 só vale no E005.

## Medidas de planejamento (não são o resultado do E010)

Tiradas das medidas da Emenda 2 (`planejamento/pre-registro-a3.md`, itens 1 e 3), em dados temporários com a semente 4242 e com o PC compartilhado:

| Item | Medida |
|---|---|
| Grade completa dos tradicionais, um cenário | 69 a 80 s de relógio, 6 threads, pico de 2,8 GiB |
| Mamba-3, um treino sozinho | 23 min (um passo, 1.000 épocas) e 34,6 min (vários passos, 300 épocas) |
| GRU, um treino sozinho | 1,0 min e 4,8 min |

Elas dimensionaram a conta de tempo dos ensaios.

## Cuidados

- O tempo de parede depende da carga da máquina (Emenda 2, item 4): nos registros, as redes rodaram com até 3 treinos ao mesmo tempo na GPU e os tradicionais com 3 processos na CPU. O relógio não é igual ao tempo somado; as duas leituras são relatadas, e só a do relógio é a do pré-registro.
- A medição dedicada é descritiva e não substitui os registros (Emenda 3, item 6).

## Onde estão os resultados

`resultados/e010-registros-e005-v1`, `-e006-v1`, `-e007-v1` (arquivos `custo-registros.md` e `.json`) e `resultados/e010-medicoes-e005-v1`, `-e006-v1`, `-e007-v1` (`custo-medicoes.md` e `.json`). Tempos brutos nos `execucao.json` de cada execução.

## Resultado (observado)

**H2 sustentada.** Parte do custo: razão de relógio de 163,0 no E005 (critério ≥ 100; Emenda 3, item 6). Parte do erro, do teste final do [[E005 - Duffing v2]] (lido às 16h51 de 29/11): NARX completo 1,26 × 10⁻⁹ m contra Mamba-3 1,69 × 10⁻² m, diferença com intervalo de 95 % [8,28 × 10⁻³; 2,64 × 10⁻²] m, acima de zero. As duas partes do critério valem.

## Interpretação e limites

**Leitura:** na planta em que a classe polinomial é a certa, o tradicional é mais exato e mais de cem vezes mais barato de escolher; a conclusão não muda com o denominador (163,0 ou 177,6). Nos outros cenários, o Mamba-3 custa de 92 a 337 vezes a execução tradicional inteira (descritivo).

Limites: um PC, uma GPU; o custo de ajuste inclui a grade escolhida pelo pré-registro, não o melhor possível de cada família; o tempo de relógio muda com a carga; a definição do critério (item 6) foi aprovada quando os números do E005 já eram conhecidos, embora as duas leituras passem de 100.

## Próximo passo

Conferir os números de custo do relatório 3 contra `resultados/e010-registros-*`. Vereditos em [[Resultados e vereditos]].
