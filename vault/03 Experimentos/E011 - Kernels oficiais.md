---
tipo: experimento
id: E011
status: executado-localmente
data_execucao: 2026-11-21
atualizado: 2026-11-28
tags: [tcc, experimento, mamba3, kernels, fidelidade]
---

# E011 — comparação com os kernels oficiais do Mamba-3

**Resultado:** funcionou. Com o mesmo `state_dict` e a mesma entrada, o módulo oficial `mamba_ssm.Mamba3` (SISO, kernels Triton) e a reimplementação do grupo (`experimentos/mamba3_referencia.py`) diferem de **0,19 % a 0,38 %** na saída (erro relativo L2). A diferença tem o tamanho da aritmética bfloat16 que o kernel oficial usa por projeto. Execução de 21/11/2026, com apoio do assistente; o grupo ainda deve revisar.

- **Identificador:** E011.
- **Data e responsável:** 21/11/2026, de 13h50 a 14h20 (cerca de 30 min, dentro do teto de 3 h do plano), com apoio do assistente. Responsável do grupo: a combinar.
- **Situação:** executado.
- **Pergunta:** a nossa reimplementação calcula a mesma função que o código oficial do Mamba-3?
- **Hipótese que atende:** nenhuma das três. **Descritivo**: sustenta a fidelidade da implementação usada em todos os ensaios (relevante para H1 e H3).
- **Protocolo de referência:** não usa o [[Protocolo comum]]; compara saídas e gradientes do bloco, sem dados de teste.
- **Mudança em relação ao [[E002 - Mamba-3]]:** o E002 usou só a reimplementação a partir das funções de referência dos autores; aqui o bloco é comparado ao módulo oficial.

## Configuração

| Item | Valor |
|---|---|
| Oficial | `state-spaces/mamba` no commit `e9594ce1c732d97440f0332fdc43170a2294dbfa` (23/07/2026; o `main` estava nesse commit em 21/11), `mamba_ssm` 2.3.2.post1 |
| Máquina | RTX 4060 de 8 GB (sm_89), driver 610.88, WSL2 Ubuntu 24.04.3 |
| Software | Python 3.12.16, PyTorch 2.14.1+cu130, Triton 3.8.0, gcc 16.2.0 (conda-forge, usado pelo Triton) |
| Bloco | `d_model=64, d_state=64, expand=2, headdim=64`, `rope_fraction=0.5`, `chunk_size=64`; os padrões e a configuração dos ensaios |
| Entrada | lote 32, L = 256 e 512. (a) pesos aleatórios do próprio módulo oficial, sementes 0, 1 e 2; (b) pesos treinados de `resultados/mamba3-v1/` (sementes 1 a 3), com janelas dos **dados de treino** do E001. O teste não foi lido |
| Compara | `forward` da sequência inteira e `backward`. O `step()` oficial não foi usado |

## Resultados observados

Fonte: `resultados/mamba3-kernels-oficiais-v1/resumo.md` e `execucao.json`; script `experimentos/comparar_kernels_oficiais.py`; 12 casos.

| Medida | Valor |
|---|---|
| Saída do bloco, oficial × nosso float32 (rel. L2) | 3,7 a 3,8 × 10⁻³ (pesos aleatórios); 1,9 a 2,0 × 10⁻³ (pesos treinados) |
| Gradiente em relação à entrada (rel. L2) | 3,2 a 4,4 × 10⁻³ |
| Gradientes dos parâmetros | até 4,4 × 10⁻² (`dt_bias`, semente 3, L = 256); os de `dt` e dos ângulos são os mais sensíveis |
| Nosso float32 × nossa versão float64 (rel. L2) | até 3,7 × 10⁻⁷ |
| Efeito na previsão de um passo da rede treinada | RMS de Δŷ de 4,0 a 6,5 × 10⁻⁴ m (máximo 3,1 × 10⁻³ m); o RMSE de um passo dessas redes no E001 é 1,0 a 1,2 × 10⁻³ m |

Duas chamadas seguidas do módulo oficial deram saídas idênticas bit a bit nesta GPU.

## Interpretação e limites

- A diferença está no kernel oficial, não na reimplementação: o oficial fica à mesma distância do nosso float32 e do float64, e o nosso float32 fica a menos de 5 × 10⁻⁷ do float64. Arredondar só as entradas do kernel para bfloat16 já explica cerca de dois terços da diferença.
- **Permite afirmar:** a reimplementação calcula a mesma função do módulo oficial SISO no commit fixado; a diferença medida é do tamanho da aritmética bfloat16 do kernel.
- **Não permite afirmar:** igualdade bit a bit; que os números dos ensaios se repetiriam com o kernel oficial (menos preciso); nada sobre `step()` oficial, treino com o kernel oficial, tempos ou `Input_States`.
- Limites: uma GPU, lote 32, L de 256 e 512, uma configuração de bloco; o commit oficial não tem as correções de precisão ainda abertas (issues #1059 e #1070).
- Registro da instalação, versões e problemas (compilador C para o Triton, `apache-tvm-ffi==0.1.9`, CRLF no hash): `planejamento/registro-kernels-oficiais-2026-11-21.md`. O ambiente do WSL (`~/tcc-e011/`, 8,7 GB) pode ser apagado depois da revisão do grupo.

## Onde estão os resultados

`resultados/mamba3-kernels-oficiais-v1/` (`resumo.md`, `execucao.json`). O resumo traz uma frase sugerida para o relatório, que o grupo deve revisar.

## Próximo passo

Revisão do grupo; citar a frase no relatório 3 só depois de conferir os números. Atualizar [[Estado atual]] e [[Tarefas]].
