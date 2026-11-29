---
tipo: experimento
id: E007
status: selecao-congelada
data_inicio: 2026-11-21
atualizado: 2026-11-29
tags: [tcc, experimento, silverbox, dados-reais, protocolo-v2, h3]
---

# E007 — Silverbox (dados reais)

**Situação em 29/11/2026, por volta das 10h:** treinos concluídos e **seleção congelada** às 06h29 de 29/11 (`resultados/e007-selecao-v1.json`, commit local `0a5cde4`, sem push). **Nenhuma saída de teste foi lida.** Pela Emenda 3 (item 5), a leitura só acontece depois de todas as seleções congeladas e em commit, inclusive as do [[E008 - Saturacao e atrito]], e pode ir até segunda 30/11. Preparado com apoio do assistente; o grupo ainda deve revisar.

- **Identificador:** E007.
- **Data e responsável:** download e montagem em 21/11/2026, com apoio do assistente (download autorizado por Vinicius). Responsável do grupo: a combinar.
- **Situação:** seleção congelada; aguardando a leitura única do teste.
- **Pergunta:** num circuito real que implementa um oscilador de Duffing, o Mamba-3 supera o melhor método tradicional e a GRU?
- **Hipótese que atende:** **camada B: H3, confirmatório** (98,33 %; e H1, com a medição como referência do erro). **Camada A: descritivo** (comparação com a literatura).
- **Protocolo de referência:** [[Protocolo comum]], protocolo v2, com a divisão própria do Silverbox.
- **Mudança em relação aos ensaios simulados:** dados reais, com ruído e dinâmica que a planta ideal não tem; sem saída sem ruído (a referência é a medição); divisão em segmentos dentro do registro.

## Desenho resumido (pré-registro, seção 3.3, Emendas 1 e 2)

| Item | Valor |
|---|---|
| Fonte | benchmark Silverbox (Wigren e Schoukens, ECC 2013); arquivo `SNLS80mV.mat`, `V1` = entrada, `V2` = saída; fs ≈ 610,35 Hz. Levantamento: `planejamento/levantamento-silverbox-2026-11-21.md` |
| Arquivos | `SilverboxFiles.zip`, 5.793.999 bytes, SHA-256 `2398dda5…592d8c`; `SNLS80mV.mat`, 2.097.520 bytes, SHA-256 `5c7413a5…8477ed4` (completos em `planejamento/registro-silverbox-2026-11-21.md`) |
| Onde ficam os dados | `dados-externos/silverbox/` e `dados-externos/silverbox/e007`, **fora do Git** (a página do benchmark não declara licença); só o script e os hashes entram no repositório |
| Treino e validação | segmentos de 2.048 amostras dentro de `[40650:105712]`: 24 de treino (realizações 1 a 6) e 4 de validação (realização 7); nenhum cruza a folga entre realizações |
| Teste, camada B (H3) | 28 segmentos (9 de multisseno e 19 da flecha completa), 3.052 origens, com o protocolo do E005 (256 medições, 50 passos); bootstrap por segmento |
| Teste, camada A (literatura) | simulação livre dos três testes oficiais inteiros (multisseno, flecha completa, flecha sem extrapolação), com 50 medições iniciais; RMSE em mV |
| Grupos de amplitude | janela "dentro" ou "fora" da faixa de |y| do treino; descritivo, sem bootstrap |
| Limite declarado | segmentos vizinhos do mesmo registro não são independentes; o intervalo tende a ser otimista (Emenda 2, item 9) |

## Situação em 29/11

| Etapa | Situação |
|---|---|
| Download, conversão e conferência estrutural | feitos em 21/11 (`planejamento/registro-silverbox-2026-11-21.md`). Índices oficiais conferem com o arquivo; nada foi corrigido |
| Sanidade na validação | ARX na realização 7 (simulação livre, 50 medições iniciais): 5,6 a 7,3 mV nas ordens com 2 a 4 atrasos de saída, mesma ordem de grandeza dos 6,95 mV publicados no multisseno. É validação, não teste |
| Cenário montado | `dados-externos/silverbox/e007` (fora do Git) |
| Tradicionais (CPU) | concluídos em 28/11: 44,1 s de relógio para a grade inteira (`resultados/e007-tradicionais-v1`) |
| GRU (GPU) | concluída às 02h22 de 29/11, em 26 min, código 0 (15 treinos): `resultados/e007-gru-v1` |
| Mamba-3 (GPU) | concluído às 06h29 de 29/11, em 4 h 07 min, código 0 (15 treinos): `resultados/e007-mamba3-v1`. Os 9 treinos de vários passos foram até o máximo de 300 épocas (cerca de 70 min cada) |
| Seleção congelada | 06h29 de 29/11, código 0: `resultados/e007-selecao-v1.json`, 7 famílias, melhor tradicional NARX-SE, H3 confirmatório a 98,33 %. Em commit (`0a5cde4`) |
| Custo ([[E010 - Custo computacional]]) | registros e medição dedicada feitos em 29/11; descritivos neste cenário |
| Teste final | **não lido**; leitura depois do commit das seleções do E008 (Emenda 3, item 5), até segunda 30/11 |

## Escolhas na validação (observado; não decidem H3 nem H1)

RMSE da simulação de 50 passos contra a medição, na validação (4 segmentos da realização 7), em **volts**. Nas redes, média das 5 sementes. O campo da seleção se chama `rmse_trajetoria_m` e o log escreve "m": é rótulo fixo do código; no Silverbox a saída é em volts. Fontes: `resultados/e007-selecao-v1.json` e `planejamento/roteiro-ondas-3-a-5-2026-11-28.md`.

| Família | Escolha | Nota de validação |
|---|---|---:|
| Persistência | referência, não compete | 7,69 × 10⁻² |
| ARX | ARX(16,32), `medido`, 49 parâmetros | 3,72 × 10⁻³ |
| NARX completo | NARX(2,2) grau 4, `medido`, 70 parâmetros | 3,17 × 10⁻³ |
| FROLS | 30 termos (dicionário 10,3), `medido` | 4,72 × 10⁻⁴ |
| **NARX-SE (melhor tradicional, decisão 2)** | 30 termos (dicionário 10,3), `medido` | 3,10 × 10⁻⁴ |
| GRU | `lr3e-3-one_step` | 3,61 × 10⁻⁴ |
| Mamba-3 | `lr1e-2-multi_step` | 1,511 × 10⁻³ |

- **Mamba-3:** sementes 1 e 2 com 1,454 × 10⁻³ V em média; sementes 3, 4 e 5 com 1,435 × 10⁻³, 1,732 × 10⁻³ e 1,481 × 10⁻³ V.
- **Taxa na borda:** a taxa escolhida do Mamba-3 (1 × 10⁻²) está na borda da grade. Pelo pré-registro, isso é registrado como limitação, sem extensão da grade.
- A seleção registra que só `avaliar_teste_final.py` mudou depois da execução dos tradicionais.
- Custo registrado (descritivo aqui): razão de relógio Mamba-3/tradicional de 336,6 contra a execução tradicional inteira (`resultados/e010-registros-e007-v1`).

A comparação do ARX com os números oficiais (6,95 / 14,2 / 6,58 mV, citados no levantamento, seção 7) só acontece na leitura única do teste, como verificação do carregador (Emenda 1, item 1).

## Onde estarão os resultados

`resultados/e007-tradicionais-v1`, `resultados/e007-gru-v1`, `resultados/e007-mamba3-v1`; seleção em `resultados/e007-selecao-v1.json`; custo em `resultados/e010-registros-e007-v1` e `resultados/e010-medicoes-e007-v1`; teste final em `resultados/e007-teste-final-v1` (nomes do roteiro de 28/11). O arquivo de dados não entra no Git.

## Resultado

**Pendente.** Preencher depois da leitura única: camada B (RMSE de 50 passos com intervalos, H3 e H1), camada A (três números em mV por família), grupos de amplitude e a conferência do ARX contra os valores publicados.

## Interpretação e limites

Pendente. Os números acima são de validação. Limites já conhecidos: um único conjunto real; intervalo otimista por dependência entre segmentos; taxa do Mamba-3 na borda da grade; o grupo ainda precisa conferir a citação do benchmark e só citar números de artigos efetivamente consultados.

## Próximo passo

Aguardar o commit das seleções do E008 (portão G4); depois, ler o teste uma vez. Atualizar [[Estado atual]], [[Tarefas]] e [[Diario]].
