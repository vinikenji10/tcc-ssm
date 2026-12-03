# Registro do Colab - fase pós-teste (adendo de 02/12/2026, decisão 9 e seção 6)

- **Máquina:** Colab Pro, NVIDIA L4 (23.034 MiB, driver 580.82.07), 12 vCPUs, Python 3.13.16, torch 2.14.1+cu130, einops 0.8.2.
- **Pacote:** `pacote.tgz` (SHA-256 `692e811e59461bd0e2864a5a0003d489ca28d6c75bb3d4dff7d630044769939d`), feito com `git archive` do commit `6557629` (pasta `experimentos/`) e só os arquivos de desenvolvimento de E005, E006, E008a e E008b (`config.json`, `dados-desenvolvimento.npz`, `manifesto.json`, `normalizacao-treino.json`). Nenhum `teste-final/`, nenhum teste novo, nenhum dado do Silverbox. Transferido por uma pasta privada do Google Drive do Vinicius (`tcc-pos-teste/`); SHA-256 conferido no Colab antes de desempacotar.
- **Teste rápido** (`--smoke`, 2 épocas, pasta temporária, não é resultado): busca do Mamba-1 no E006 concluída com código 0, incluindo etapa 2 e extensão de borda.
- **Filas:** `fila-colab-a.txt` (E006, E005) e `fila-colab-b.txt` (E008a, E008b), cada uma com `--paralelo 3` (6 treinos ao mesmo tempo, GPU a 99 %), executadas por `experimentos/fila_execucoes.py` em processos destacados do kernel. Início: 02/12/2026 às 18h12m49s (hora de Brasília; 21h12m49s UTC no runtime).
- **Saídas:** copiadas a cada 5 min para `tcc-pos-teste/saidas/resultados/` no Drive (com `estado-colab.txt`: hora, GPU e processos) e, no fim, copiadas sem mudança para `resultados/e00N-mamba1-v1/` no PC.
- **Unidades de computação:** saldo de 599,62 às 17h57 de 02/12 (antes da L4). Teto desta fase: 100 unidades.
- **Incidente de conexão (sem efeito nos resultados):** a primeira troca para L4 não chegou ao notebook ligado ao MCP (o kernel continuou de CPU); o Vinicius fechou a aba e reconectou, e a L4 foi atribuída às 18h06.

## Quedas, filas em dobro e troca para T4 (02 e 03/12/2026)

As horas estão no horário de Brasília. O UTC do runtime fica entre parênteses quando a hora vem dos arquivos do Colab.

1. **Primeira queda (02/12, ~19h40).** A última cópia para o Drive foi às 19h37m55s (22h37m55s UTC). A causa provável é inatividade: o runtime ficou cerca de 90 min sem nenhuma célula rodando, porque o acompanhamento era feito só pelo Drive. Estavam salvos os 12 treinos de vários passos da etapa 1, 6 do E006 e 6 do E008a, todos na L4. Os 6 treinos de um passo que estavam rodando se perderam.
2. **Retomada em dobro (02/12, 21h21).** O Vinicius retomou à mão numa L4 nova, com a mesma configuração (driver 580.82.07, Python 3.13.16, torch 2.14.1+cu130), e as saídas do Drive foram devolvidas ao runtime. A célula de lançamento foi rodada duas vezes, às 21h21m40s e às 21h22m11s, porque ela termina em segundos e parecia não ter feito nada. Com isso, duas cópias de cada fila gravaram nas mesmas pastas de treino. Com 12 processos, faltou memória na GPU: as mensagens de erro de `falhas.jsonl` são todas `torch.OutOfMemoryError`, e nenhuma é erro do código. As buscas do E008a (22h09) e do E006 (22h34) terminaram com código 1 porque havia treinos sem concluir. As filas então passaram para o E005 e o E008b, ainda em dobro. O runtime caiu de novo às ~22h45 (última cópia às 22h42m15s, 01h42m15s UTC).
3. **Separação do que rodou em dobro (03/12, 13h42; 16h42 UTC).** Numa máquina nova, uma célula moveu no Drive para `tcc-pos-teste/saidas/descartado-duplicacao-20261203-1642/` tudo o que foi produzido entre 21h21 e 22h45 de 02/12: os treinos de um passo do E006 e do E008a, os dois `falhas.jsonl`, as pastas do E005 e do E008b e o estado das duas filas. Depois, só os 12 treinos de vários passos da L4 voltaram ao runtime. Nada disso entra em `resultados/`; a pasta fica no Drive como registro.
4. **E005 sai do Colab.** Pela nota do adendo de 03/12, 13h30 (decisão do Vinicius), o Mamba-1 do E005 roda no PC. A fila A passou a ter só o E006; a fila B continua com o E008a e depois o E008b.
5. **Troca para T4 (03/12, 13h56).** Não havia L4 disponível. As filas foram relançadas numa Tesla T4 (15 GB, 8 vCPUs, mesma pilha de software: Python 3.13.16, torch 2.14.1+cu130, CUDA 13.0, cuDNN 92801), com `--paralelo 3` por fila. A mistura de L4 e T4 no E006 e no E008a foi decidida pelo Vinicius e está na nota do adendo de 03/12, 18h. A máquina de cada treino fica no campo `maquina` do `treino.json`.
6. **E006 e E008a concluídos.** O E006 terminou às 16h43m53s com código 0: 19 treinos, escolha `lr1e-2-multi_step` com nota 2,210942e-02. A extensão para 3e-2 não mudou a escolha. O E008a terminou às 16h45m33s com código 0: 15 treinos, escolha `lr3e-3-one_step` com nota 2,935486e-02, no meio da grade e sem extensão. Distribuição por máquina:

   | Cenário | Na L4 (02/12) | Na T4 (03/12) |
   |---|---|---|
   | E006 | etapa 1, vários passos, 3 taxas × sementes 1–2 (6) | etapa 1, um passo (6); etapa 2, `lr1e-2-multi_step` sementes 3–5 (3); extensão 3e-2 (4) |
   | E008a | etapa 1, vários passos, 3 taxas × sementes 1–2 (6) | etapa 1, um passo (6); etapa 2, `lr3e-3-one_step` sementes 3–5 (3) |

   As pastas `resultados/e006-mamba1-v1/` e `resultados/e008a-mamba1-v1/` foram copiadas do Drive sem mudança às 18h de 03/12. A cópia foi conferida por SHA-256, arquivo a arquivo, e todos os 34 treinos têm `modelo.pt`.
7. **E008b.** Começou às 16h45m33s na fila B e roda inteiro na T4. A última cópia para o Drive foi às 16h52m03s (19h52m03s UTC), com os 3 primeiros treinos rodando. Às 18h não havia cópia mais nova, e não foi possível conferir o runtime sem a ponte do MCP.
8. **Ponte do MCP.** O servidor local do Colab MCP reiniciou várias vezes, junto com mudanças de pasta da sessão e com novas mensagens. A cada reinício a aba ligada ao MCP perde a ligação, e a aba nova abre um notebook vazio, só com CPU. Por isso a retomada de 03/12 foi feita com células rodadas à mão pelo Vinicius.
