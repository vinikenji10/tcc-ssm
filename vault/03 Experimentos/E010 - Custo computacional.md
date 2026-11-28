---
tipo: experimento
id: E010
status: em-preparo
atualizado: 2026-11-28
tags: [tcc, experimento, custo, h2, protocolo-v2]
---

# E010 — custo computacional

**Situação em 28/11/2026:** script de medição em preparo, com apoio do assistente; **sem resultado**. O custo só pode ser fechado depois que as execuções de ajuste terminarem.

- **Identificador:** E010.
- **Data e responsável:** em preparo em 28/11/2026, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** em preparo.
- **Pergunta:** quanto custa, em tempo, ajustar e simular cada família, e a razão entre o custo do melhor tradicional e o do Mamba-3 passa de 100 vezes?
- **Hipótese que atende:** **H2, parte do custo** (confirmatório, junto com o RMSE do E005). Nos demais cenários, descritivo.
- **Protocolo de referência:** [[Protocolo comum]], protocolo v2.

## Desenho resumido

- **Definição (pré-registro, seção 8):** tempo de relógio do procedimento completo de escolha da família (grade e validação), no mesmo PC, com as redes na GPU e os tradicionais na CPU.
- **Fontes (plano, Onda 5):** os registros de execução (`execucao.json` de cada pasta, que guardam tempo, dispositivo e versões) e uma medição dedicada, em CPU e em `cuda`, do tempo de ajuste e de simulação por família.
- **Script:** `experimentos/custo_e010.py` (subcomandos `registros` e `medir`, segundo o roteiro de 28/11 em `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`). A medição com a GPU livre só pode rodar depois da fila.

## Medidas de planejamento (não são o resultado do E010)

Tiradas das medidas da Emenda 2 (`planejamento/pre-registro-a3.md`, itens 1 e 3), em dados temporários com a semente 4242 e com o PC compartilhado:

| Item | Medida |
|---|---|
| Grade completa dos tradicionais, um cenário | 69 a 80 s de relógio, 6 threads, pico de 2,8 GiB |
| Mamba-3, um treino sozinho | 23 min (um passo, 1.000 épocas) e 34,6 min (vários passos, 300 épocas) |
| GRU, um treino sozinho | 1,0 min e 4,8 min |

Elas dimensionam a conta de tempo dos ensaios. A razão final do H2 sairá do E010, com a mesma definição de custo para as duas famílias.

## Cuidados

- A Emenda 2 (item 4) já registra que o tempo de parede depende da carga da máquina; as execuções da fila rodam com até 3 treinos simultâneos e os tradicionais na CPU ao mesmo tempo. Proposta: a medição dedicada do E010 usa a GPU e a CPU livres e vale ao lado dos tempos dos registros, sem substituí-los.
- Escolher a hora da medição só depois de a fila acabar.

## Onde estarão os resultados

Pasta a definir pelo script (nome sugerido: `resultados/e010-custo-v1`); tempos brutos nos `execucao.json` de cada execução.

## Resultado

**Pendente.**

## Interpretação e limites

Pendente. Limites já conhecidos: um PC, uma GPU; o custo de ajuste inclui a grade escolhida pelo pré-registro, não o melhor possível de cada família; o tempo de relógio muda com a carga.

## Próximo passo

Rodar `registros` depois da fila e `medir` com a máquina livre; depois, atualizar [[E005 - Duffing v2]] (H2), [[Estado atual]] e [[Diario]].
