# Registro do Colab - fase pós-teste (adendo de 02/12/2026, decisão 9 e seção 6)

- **Máquina:** Colab Pro, NVIDIA L4 (23.034 MiB, driver 580.82.07), 12 vCPUs, Python 3.13.16, torch 2.14.1+cu130, einops 0.8.2.
- **Pacote:** `pacote.tgz` (SHA-256 `692e811e59461bd0e2864a5a0003d489ca28d6c75bb3d4dff7d630044769939d`), feito com `git archive` do commit `6557629` (pasta `experimentos/`) e só os arquivos de desenvolvimento de E005, E006, E008a e E008b (`config.json`, `dados-desenvolvimento.npz`, `manifesto.json`, `normalizacao-treino.json`). Nenhum `teste-final/`, nenhum teste novo, nenhum dado do Silverbox. Transferido por uma pasta privada do Google Drive do Vinicius (`tcc-pos-teste/`); SHA-256 conferido no Colab antes de desempacotar.
- **Teste rápido** (`--smoke`, 2 épocas, pasta temporária, não é resultado): busca do Mamba-1 no E006 concluída com código 0, incluindo etapa 2 e extensão de borda.
- **Filas:** `fila-colab-a.txt` (E006, E005) e `fila-colab-b.txt` (E008a, E008b), cada uma com `--paralelo 3` (6 treinos ao mesmo tempo, GPU a 99 %), executadas por `experimentos/fila_execucoes.py` em processos destacados do kernel. Início: 02/12/2026 às 18h12m49s (hora de Brasília; 21h12m49s UTC no runtime).
- **Saídas:** copiadas a cada 5 min para `tcc-pos-teste/saidas/resultados/` no Drive (com `estado-colab.txt`: hora, GPU e processos) e, no fim, copiadas sem mudança para `resultados/e00N-mamba1-v1/` no PC.
- **Unidades de computação:** saldo de 599,62 às 17h57 de 02/12 (antes da L4). Teto desta fase: 100 unidades.
- **Incidente de conexão (sem efeito nos resultados):** a primeira troca para L4 não chegou ao notebook ligado ao MCP (o kernel continuou de CPU); o Vinicius fechou a aba e reconectou, e a L4 foi atribuída às 18h06.
