---
tipo: experimento
id: E007
status: em-execucao
data_inicio: 2026-11-21
atualizado: 2026-11-28
tags: [tcc, experimento, silverbox, dados-reais, protocolo-v2, h3]
---

# E007 — Silverbox (dados reais)

**Situação em 28/11/2026:** cenário montado desde 21/11; tradicionais em andamento na CPU e redes no fim da fila da GPU; **sem resultado**. Nenhuma saída de teste foi lida. Preparado com apoio do assistente; o grupo ainda deve revisar.

- **Identificador:** E007.
- **Data e responsável:** download e montagem em 21/11/2026, com apoio do assistente (download autorizado por Vinicius). Responsável do grupo: a combinar.
- **Situação:** em execução (redes ainda na fila).
- **Pergunta:** num circuito real que implementa um oscilador de Duffing, o Mamba-3 supera o melhor método tradicional e a GRU?
- **Hipótese que atende:** **camada B: H3, confirmatório** (e H1, com a medição como referência do erro). **Camada A: descritivo** (comparação com a literatura).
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

## Situação em 28/11

| Etapa | Situação |
|---|---|
| Download, conversão e conferência estrutural | feitos em 21/11 (`planejamento/registro-silverbox-2026-11-21.md`). Índices oficiais conferem com o arquivo; nada foi corrigido |
| Sanidade na validação | ARX na realização 7 (simulação livre, 50 medições iniciais): 5,6 a 7,3 mV nas ordens com 2 a 4 atrasos de saída, mesma ordem de grandeza dos 6,95 mV publicados no multisseno. É validação, não teste |
| Cenário montado | `dados-externos/silverbox/e007` (fora do Git) |
| Tradicionais (CPU) | iniciados em 28/11 às 18h11 |
| GRU e Mamba-3 (GPU) | últimas da fila: `resultados/e007-gru-v1` e `resultados/e007-mamba3-v1`. Fim previsto por volta da manhã de domingo 29/11 (estimativa, não resultado) |
| Seleção congelada | pendente |
| Teste final | **não lido** |

A comparação do ARX com os números oficiais (6,95 / 14,2 / 6,58 mV, citados no levantamento, seção 7) só acontece na leitura única do teste, como verificação do carregador (Emenda 1, item 1).

## Onde estarão os resultados

`resultados/e007-tradicionais-v1`, `resultados/e007-gru-v1`, `resultados/e007-mamba3-v1`; seleção em `resultados/e007-selecao-v1.json`; teste final em `resultados/e007-teste-final-v1` (nomes do roteiro de 28/11). O arquivo de dados não entra no Git.

## Resultado

**Pendente.** Preencher depois da leitura única: camada B (RMSE de 50 passos com intervalos, H3 e H1), camada A (três números em mV por família), grupos de amplitude e a conferência do ARX contra os valores publicados.

## Interpretação e limites

Pendente. Limites já conhecidos: um único conjunto real; intervalo otimista por dependência entre segmentos; o grupo ainda precisa conferir a citação do benchmark e só citar números de artigos efetivamente consultados.

## Próximo passo

Aguardar a fila; congelar; ler o teste uma vez. Atualizar [[Estado atual]], [[Tarefas]] e [[Diario]].
