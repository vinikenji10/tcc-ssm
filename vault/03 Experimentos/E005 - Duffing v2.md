---
tipo: experimento
id: E005
status: em-execucao
data_inicio: 2026-11-28
atualizado: 2026-11-28
tags: [tcc, experimento, duffing, protocolo-v2, h2]
---

# E005 — Duffing sem ruído, no protocolo v2

**Situação em 28/11/2026:** dados gerados e redes na fila da GPU; **sem resultado**. Nenhum teste final foi lido. Preparado e executado com apoio do assistente; o grupo ainda deve revisar o código e o pré-registro.

- **Identificador:** E005.
- **Data e responsável:** dados gerados em 28/11/2026 às 18h10, com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** em execução (fila da GPU iniciada às 18h11 de 28/11).
- **Pergunta:** numa planta cuja classe de modelos tradicionais é a certa (polinômio) e sem ruído, o melhor método tradicional é mais exato e muito mais barato que o Mamba-3?
- **Hipótese que atende:** **H2, confirmatório** (o melhor tradicional tem RMSE menor que o Mamba-3 e custo de ajuste ao menos 100 vezes menor; o custo vem do [[E010 - Custo computacional]]). Também entra em H1 (NRMSE de 50 passos do Mamba-3 ≤ 10 %). Para **H3 é descritivo**.
- **Protocolo de referência:** [[Protocolo comum]], parte do protocolo v2 (`planejamento/pre-registro-a3.md`).
- **Mudança em relação ao [[E003 - Duffing]]:** dados novos com semente nova; teste final reservado e lido uma única vez; 20 trajetórias de teste (eram 5); tradicionais fortes (ARX, NARX completo, FROLS, NARX por erro de simulação, com estado inicial `medido` ou `janela`); GRU como segunda rede; Mamba-3 com perda de um passo e de vários passos; cinco sementes; intervalos por bootstrap.

## Desenho resumido (do pré-registro, seção 3.1)

| Item | Valor |
|---|---|
| Planta | `m p'' + c p' + k p + k3 p³ = u`; m = 1 kg, c = 0,4 N·s/m, k = 4 N/m, k3 = 20 N/m³; amostragem de 0,05 s; RK4 com 10 subpassos, segurador de ordem zero |
| Excitação | APRBS: patamares de 5 a 40 amostras, amplitude uniforme em ±2 N |
| Dados | 20 trajetórias de treino, 5 de validação e 20 de teste final, de 2.048 entradas; semente 20261121 |
| Ruído | nenhum |
| Origens | `t = 256`, a cada 16 amostras, 50 passos: 545 na validação e 2.180 no teste |
| Contrato | cada modelo recebe 256 medições e 256 entradas passadas, mais as 50 entradas futuras; nenhuma medição posterior à origem |
| Escolha | RMSE da trajetória de 50 passos na validação, igual para todas as famílias |
| Tradicionais | grades do pré-registro, seções 5.1 a 5.4; teto de 2.000 termos (decisão 1) |
| Redes | Mamba-3 (34.949 parâmetros no E004) e GRU (35.087); 6 configurações (3 taxas × 2 perdas); sementes 1 e 2 na busca e 3, 4 e 5 na configuração escolhida (decisão 4) |
| Incerteza | bootstrap por trajetória, 10.000 reamostragens, semente 20261129 |

- **Dados e separação dos conjuntos:** divisão por trajetória antes de qualquer janela. O teste final fica em `teste-final/`, dentro da pasta de dados, e só é aberto por `avaliar_teste_final.py`, depois da seleção congelada e em commit (portão G4).
- **Implementação e commit:** código no commit local `fbc1d9a` (ramo `a3-ensaios`, ainda sem push); pré-registro no commit `7370a66`.
- **Hardware e regime:** PC com RTX 4060 de 8 GB; tradicionais na CPU e redes na GPU ao mesmo tempo; até 3 treinos simultâneos dentro de cada tarefa da fila.
- **Critério de escolha na validação:** RMSE de 50 passos; desempate pelo menor número de parâmetros.

## Situação em 28/11

| Etapa | Situação |
|---|---|
| Dados | gerados uma vez, 28/11 às 18h10: `resultados/e005-dados-v1` (manifesto com SHA-256) |
| Tradicionais (CPU) | iniciados em 28/11 às 18h11; cerca de 2 min estimados |
| GRU e Mamba-3 (GPU) | na fila, depois do E006: `resultados/e005-gru-v1` e `resultados/e005-mamba3-v1`. Estimativa de cerca de 5 h por cenário, a partir das medidas da Emenda 2 (não é resultado) |
| Seleção congelada | pendente |
| Teste final | **não lido** |

## Onde estarão os resultados

- Execuções: `resultados/e005-tradicionais-v1`, `resultados/e005-gru-v1` e `resultados/e005-mamba3-v1` (a pasta dos tradicionais segue o padrão da do E006; conferir o nome).
- Registro da fila: `resultados/fila-a3-v2/estado.jsonl`.
- Seleção congelada: `resultados/e005-selecao-v1.json`. Teste final: `resultados/e005-teste-final-v1` (nomes do roteiro de 28/11, `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`).

## Resultado

**Pendente.** Preencher só depois da leitura única do teste final, com tabela de RMSE e NRMSE por família, intervalos de 95 %, o veredito de H2 e de H1 e os arquivos de evidência. Incluir o caso de a hipótese ser refutada.

## Interpretação e limites

Pendente. Limites já conhecidos: uma planta simulada, polinomial por construção; a classe NARX contém a estrutura certa, o que favorece os tradicionais; a decisão de H2 depende do custo medido no E010, que sofre influência da carga do PC.

## Próximo passo

Aguardar a fila; congelar a seleção; depois do commit do portão G4, ler o teste uma vez. Atualizar [[Estado atual]], [[Tarefas]] e [[Diario]].
