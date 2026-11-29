# Relatório final (A3)

`relatorio-3.tex` é o relatório final do TCC, em LaTeX, com a classe, o preâmbulo, a capa e a estrutura do relatório 2.

**Estado em 28/11/2026:** redigido com apoio do assistente, **antes de qualquer leitura de teste final**. As seções de método (2 a 9) estão completas. O resumo e as seções de resultados, discussão e conclusão (10 a 12) são esqueleto: títulos, tabelas e figuras na ordem prevista, sem nenhum número. O que depende de resultado ou de decisão do grupo aparece em vermelho, como `[PENDENTE: ...]`.

**Atualização de 29/11/2026:** com apoio do assistente, ainda **antes de qualquer leitura de teste final**, entraram na seção 10 os números que vêm só da validação (seção "Preenchido em 29/11" abaixo). Nenhum arquivo de `teste-final/` nem `dados-externos/silverbox/convertido/` foi aberto. As tabelas de teste, o veredito, a discussão e a conclusão continuam sem número. Nada foi commitado.

**Atualização de 29/11/2026, depois da Emenda 3:** a Emenda 3 foi aprovada por Vinicius em 29/11, por volta das 9h50, na opção A (`planejamento/pre-registro-a3.md`, seção "Emenda 3 - 29/11/2026", commit `9c23ccf`). Com apoio do assistente, ainda **antes de qualquer leitura de teste final**, o `.tex` passou a dizer o que vale: E008a (confirmatório) e E008b (descritivo) entram; E009 cortado, como limitação declarada; leitura do custo de H2 pela Emenda 3, item 6; Bonferroni sobre três cenários em qualquer caso; análise de sensibilidade não roda. Detalhe na seção "Atualizado depois da Emenda 3" abaixo. Nenhum arquivo de `teste-final/` nem de `dados-externos/silverbox/convertido/` foi aberto, e nenhum resultado do E008 foi lido (a fila v3 ainda roda). Nada foi commitado.

**Atualização de 29/11/2026, depois do congelamento do E008a:** com apoio do assistente, ainda **antes de qualquer leitura de teste final**, entraram os números de validação e de tempo do E008a (seção "Preenchido em 29/11, E008a" abaixo). Seleção lida: `resultados/e008a-selecao-v1.json` (13h26, commit `6c2e4f0`). Nenhum arquivo de `teste-final/` nem de `dados-externos/silverbox/convertido/` foi aberto. O E008b ainda roda na fila v3 e continua pendente. Nada foi commitado.

## Compilar no Overleaf

O PC não tem LaTeX.

1. No Overleaf, criar um projeto vazio e enviar `relatorio-3.tex`. Quando existirem, enviar também as pastas `figuras/` e `tabelas/`.
2. Em *Menu*, escolher o compilador **pdfLaTeX** e `relatorio-3.tex` como documento principal.
3. Compilar duas vezes (sumário e referências cruzadas).

Só usa pacotes do TeX Live padrão, os mesmos do relatório 2. Há um `\includegraphics`, desde 29/11: `figuras/curvas-validacao-E006.pdf` (enviar a pasta `figuras/` junto com o `.tex`). Ainda não há `\input`: as outras figuras previstas são caixas `\figurapendente{...}`, e as tabelas de teste têm células com reticências. `experimentos/figuras_relatorio_3.py` grava as figuras em `relatorio-3/figuras/` e as tabelas em `relatorio-3/tabelas/`, só relendo arquivos de `resultados/`; o nome de cada arquivo gerado está no `\pendente` da tabela ou figura que ele substitui. Ao usar `\input` de uma tabela gerada, apague a tabela do esqueleto, para não repetir rótulos.

## O que está pendente

Para listar: procurar `\pendente` e `\figurapendente` no `.tex`, ou `PENDENTE` no PDF. Em 29/11, depois do congelamento do E008a, são **46 marcas `\pendente` no texto e 2 figuras** (eram 47 e 2 depois da Emenda 3, 61 e 4 depois do preenchimento com a validação, e 62 e 5 em 28/11). O verificador de sintaxe conta 47 `\pendente` (antes, 48), porque inclui o que fica dentro da definição de `\figurapendente`.

- **E008 (Emenda 3)**, 7 marcas (eram 8). As do E008a que dependiam só da validação foram preenchidas; ficam as do E008b, todas apontando para arquivos que a fila v3 (`resultados/fila-a3-v3/`) vai gravar, e as que dependem do teste: na Tabela `tab:res-execucao`, data e SHA-256 de `resultados/e008b-selecao-v1.json` e ocorrências dos `selecao-validacao.json` do e008b (2 marcas); coluna E008b da Tabela `tab:res-escolhas` (1 marca); coluna E008b da Tabela `tab:res-custo`, de `resultados/e010-registros-e008b-v1/custo-registros.json` (1 marca, nova); fontes do teste na seção 10.6 (1 marca, E008a e E008b); leitura do E008 na discussão, seção 11.5 (1 marca, depende do teste); no apêndice A.6, o que rodou do E008b até o encerramento dos treinos (29/11, 23h59) e o commit da seleção do E008b (1 marca).
- **Outras decisões:** se o E011, concluído antes do corte, entra (seção 8.3). Análise de sensibilidade de 600 épocas: não roda (Emenda 3, item 7); falta só confirmar, na leitura, que a seleção lida é `resultados/e006-selecao-v1.json` (seção 6.7).
- **Procedimento:** atualizar a frase de que o pré-registro não tinha sido visto pelo grupo e pelo orientador; confirmar uma única leitura do teste por cenário; conferir os pontos do ensaio antes do teste na versão de `avaliar_teste_final.py` usada na leitura. Em 29/11 foi conferido só o hash: o `codigo_sha256` desse arquivo nas três seleções congeladas (`0da7084b...`) é igual ao SHA-256 do arquivo atual (fins de linha LF), versão do commit `719a8ad` (28/11, 19h37); o resultado está num comentário junto do pendente.
- **Datas:** entrega (07/12) e apresentação (08/12), a confirmar no Moodle.
- **Referências a conferir:** GRU, AdamW, Levenberg-Marquardt e *bootstrap* (sem referência no relatório 2 nem no levantamento); prenomes dos autores de Champneys et al., Bonassi et al. e Beintema et al. (o levantamento só traz os sobrenomes).
- **Declaração de uso de assistente de IA** (apêndice B): o grupo valida a redação e diz o que revisou pessoalmente. O relatório 2 não tinha declaração no `.tex`; esta segue o tom do repositório ("com apoio do assistente").
- **Resultados:** resumo, o que depende do teste nas seções 10 a 12 e as 2 figuras restantes (`fig:horizonte` e `fig:simulacao`; as duas do E009 saíram). Cada marca diz de qual arquivo vem o conteúdo.
- **Atualizar:** número de testes da suíte (162 aprovados e 1 pulado no portão G2, 28/11), rodando a suíte de novo antes da entrega.

## Preenchido em 29/11 (só validação)

Tudo a partir de arquivos de validação já congelados; cada número tem `% fonte:` no `.tex`. Os números do E007 estão em mV: os arquivos gravam o RMSE em volts com o rótulo fixo `_m` do código, convertido pelo fator 1000 de `experimentos/config-silverbox-v2.json` (`units.report_factor`).

| Onde no `.tex` | O que entrou | Fonte | O que ficou pendente |
|---|---|---|---|
| Tabela `tab:res-execucao` (seção 10.1) e texto | situação da validação, data do congelamento, 12 primeiros caracteres do SHA-256 (LF) de cada seleção, ocorrências das redes e dos tradicionais, commit `0a5cde4` | `resultados/e00N-selecao-v1.json`; `selecao-validacao.json` dos tradicionais e das redes; `treino.json`; `git log`; roteiro de 28/11, seção 1 | leitura do teste e `selection_sha256` da leitura (`e00N-teste-final-v1/`); seleção e ocorrências do E008a e do E008b (desde a Emenda 3, `\pendente` com os arquivos da fila v3) |
| Tabela `tab:res-escolhas` (seção 10.2) e texto | escolha e nota de validação de cada família no E005, E006 e E007; melhor tradicional; marcas de borda e de posto incompleto; notas da etapa 1 e por semente | `familias_para_congelar` e `melhor_tradicional` dos tradicionais; `entrada_familia` das redes; conferido igual nas seleções congeladas | colunas E008a e E008b (desde a Emenda 3, um `\pendente` abaixo da tabela com os arquivos) |
| Figura `fig:curvas` | `figuras/curvas-validacao-E006.pdf` (e `.png`) | `experimentos/figuras_relatorio_3.py --cenario E006 gru=resultados/e006-gru-v2 mamba3=resultados/e006-mamba3-v1`, com as tabelas desviadas para uma pasta temporária; lê só `curvas.csv` e `treino.json` | nada |
| Tabela `tab:res-custo` (seção 10.7, antes 10.8) e texto | relógio de escolha de cada família nos três cenários; razões do E005 contra a execução tradicional inteira (163,0) e contra a família do melhor tradicional (177,6), e com tempos somados (174,4 e 211,6); medição dedicada do E005 | `resultados/e010-registros-e00N-v1/custo-registros.json`; `resultados/e010-medicoes-e005-v1/custo-medicoes.json` | simulação no teste. A leitura do custo de H2 foi resolvida pela Emenda 3, item 6 (ver abaixo). As medições dedicadas do E006 e do E007 foram gravadas durante esta passada (6h33 e 6h35) e não foram usadas |
| Seção 10 (abertura) | nomes das pastas conferidos; exceção `e006-gru-v2` | listagem de `resultados/` | pastas de teste final |
| Seção 6.7 (sensibilidade; antes 6.8) | a análise não rodou até o congelamento do E006; desde a Emenda 3 (item 7), não roda | `e006-selecao-v1.json`; `plano.json` das redes (modo busca); `fila-a3-v2/fila.txt`; Emenda 3 | confirmar a seleção lida na leitura do E006 |
| Seção 11.7 (limitações observadas) | limitações vistas na validação: borda do ARX e das taxas, posto incompleto, treinos de vários passos no máximo de épocas, sementes do Mamba-3 no E005 | as mesmas fontes da seção 10.1 e 10.2 | divergências no teste e segunda leitura |
| Seção 3.8 (pendente da conferência do avaliador) | comentário com a conferência do hash | seleções congeladas; SHA-256 do arquivo atual; `git log` | conferir os pontos do ensaio e a versão usada na leitura |

Ficaram como estavam, por dependerem do teste final ou do grupo: resumo; tabelas e figuras de teste; veredito (menos o fator de custo de H2, preenchido depois da Emenda 3); discussão (menos as limitações vistas na validação); conclusão; datas; referências; declaração de IA; suíte de testes.

## Preenchido em 29/11, E008a (só validação)

Por volta das 13h30, depois do congelamento do E008a. Fontes: `resultados/e008a-selecao-v1.json` (criada às 13h26min44s; SHA-256 com fins de linha LF `b332f0fe9183...`), `selecao-validacao.json` de `resultados/e008a-tradicionais-v1/`, `e008a-gru-v1/` e `e008a-mamba3-v1/` (conferidos iguais à seleção, inclusive o `codigo_sha256`), `resultados/fila-a3-v3/estado.jsonl`, `resultados/e010-registros-e008a-v1/custo-registros.json` e `git log` (`6c2e4f0`, 13h27). Cada número tem `% fonte:` no `.tex`.

| Onde no `.tex` | O que entrou | O que ficou pendente |
|---|---|---|
| Tabela `tab:res-execucao` (seção 10.1) | linha do E008a: situação, data do congelamento, SHA-256, ocorrências (2 marcas resolvidas) | E008b; leitura do teste |
| Seção 10.1, depois do parágrafo da fila v3 | tarefas do E008a na fila, commit `6c2e4f0`, conferência com a seleção; itens "Redes no E008a" e "Tradicionais no E008a". Os itens do E005 ao E007 passaram a dizer isso no título | nada |
| Tabela `tab:res-escolhas` (seção 10.2) e texto | coluna E008a; colunas E008a e E008b passaram de `c` para `Y`, para aceitar `\newline`; melhor tradicional; notas da etapa 1 e das cinco sementes | coluna E008b (marca reescrita só para ela) |
| Seção 10.6 (E008) | parágrafo de validação do E008a: notas, sementes, competidores de H3; diz que a validação não decide H3 | fontes do teste (marca mantida) |
| Tabela `tab:res-custo` (seção 10.7) e texto | coluna E008a (a unidade saiu do cabeçalho; está na legenda); parágrafo descritivo do custo do E008a (163,9; critério de H2 só no E005) | coluna E008b (marca nova); simulação no teste |
| Seção 11.7 (limitações observadas) | E008a nas contagens: borda do ARX, taxa do Mamba-3 na ponta de baixo, posto incompleto, 54 treinos de vários passos | divergências no teste |
| Apêndice A.6 | o que rodou do E008a e o commit da seleção | E008b (marca reescrita só para ele) |

## Atualizado depois da Emenda 3 (29/11)

Fonte comum: `planejamento/pre-registro-a3.md`, seção "Emenda 3 - 29/11/2026" (itens 1 a 7); `git log` (`9c23ccf`, 29/11, 9h54min08s); `criado_em` de `resultados/e008a-dados-v1/manifesto.json` (9h54min18s) e `resultados/e008b-dados-v1/manifesto.json` (9h54min23s); `resultados/fila-a3-v3/fila.txt` e `estado.jsonl` (fila aberta às 9h54min52s). Do E008 só foram lidos o campo `criado_em` dos manifestos e a fila (`fila.txt` e o começo de `estado.jsonl`); nenhum resultado. As linhas citadas na tabela são as do `.tex` antes desta edição.

**Resolvidos (21 marcas):** as 19 "depende da decisão de corte do E008/E009", a "depende da aprovação da Emenda 3" (seção 7.3) e a "só se a análise de sensibilidade tiver rodado" (antiga seção 10.10).

| Onde no `.tex` (antes) | O que ficou |
|---|---|
| Introdução, 1.1 (l. 92) | E008a e E008b entram pela Emenda 3; E009 cortado por data, atraso de execução sem relação com os dados, limitação declarada |
| Tabela `tab:papeis` e nota (l. 177 e 182) | linha do E009 vira "cortado por data"; a nota diz que o E008 entra pela Emenda 3 |
| Após `tab:mudancas` (l. 231) | última linha da tabela atualizada: multisseno pelo E008b; varreduras cortadas com o E009 |
| Seção 3.1 (l. 260 a 263) | três emendas; a terceira aprovada em 29/11 pelo mesmo integrante que aprovou o pré-registro, commit `9c23ccf`, antes dos dados do E008 (o pendente de "visto pelos outros integrantes" continua) |
| Seção 4.3, E008 (l. 584, 598, 647) | o corte não se aplica; dados gerados às 9h54; legendas sem pendente |
| Seção 4.4, E009 (l. 665 e 682) | vira um parágrafo de limitação: o que seria, por que foi cortado, nenhum dado gerado. **Tabela `tab:e009` removida** |
| Seção 6.7, grade das varreduras (l. 1030) | **subseção e Tabela `tab:grade-e009` removidas**; o parágrafo da seção 4.4 cita a seção 7 do pré-registro |
| Seção 6.8 (agora 6.7), sensibilidade | Emenda 3, item 7: não roda (o pendente da leitura do E006 fica) |
| Seção 7.3, custo de H2 (l. 1158) | leitura da Emenda 3, item 6, com o registro de que, na aprovação, os tempos do E005 já eram conhecidos (163,0 e 177,6) e as duas leituras passam de 100 |
| Seção 7.4, Bonferroni (l. 1167) | Emenda 3, item 4: 98,33 % em qualquer caso |
| Seção 9, ameaças (l. 1330 e itens de custo, Bonferroni, épocas e alcance) | E009 cortado como limitação; Emenda 3 aprovada com as seleções do E005 ao E007 já congeladas (só validação); leitura do custo aprovada com os tempos à vista; sensibilidade não roda |
| Seção 10 (abertura) | pastas do E008 com e008a e e008b no lugar de e00N |
| Tabela `tab:res-execucao` e texto (l. 1495 a 1497 e 1546) | E008a e E008b: dados e fila v3 preenchidos; seleção e ocorrências como `\pendente` com os arquivos; E009: "cortado, nenhum dado gerado"; parágrafo com a ordem da fila v3 |
| Tabela `tab:res-escolhas` (l. 1605) | `\pendente` abaixo da tabela com os arquivos das colunas E008a e E008b; células continuam `\dots`; legenda inclui o E008 em m |
| Seção 10.6, E008 (l. 1805 e 1807) | só o caminho que vale (E008a com H1 e H3 confirmatório; E008b descritivo); o pendente das fontes fica, sem os nomes `<E008a-teste>` |
| Seção 10.7, E009 (l. 1811 a 1834) | **subseção e Figuras `fig:e009-ruido` e `fig:e009-dados` removidas** |
| Seção 10.8 (agora 10.7), custo (texto e l. 1898) | leitura que vale: Emenda 3, item 6; a parte de custo de H2 é atendida (163,0); H2 continua dependendo do RMSE do teste. O pendente da simulação no teste fica |
| Tabela `tab:res-veredito` (l. 1917 e 1931) | linha de H2 com o fator de custo 163,0 (com fonte); linhas do E008a ficam; pendente de corte removido |
| Seção 10.10, sensibilidade (l. 1935) | **subseção removida**; uma frase no fim da 10.8 diz que a análise não rodou |
| Seção 11.5 (l. 1965) | título "Não linearidade não polinomial"; pendente específico da leitura do E008; frase sobre as curvas cortadas |
| Apêndice A | **nova subseção A.5, Emenda 3** (`sec:emenda3`: data, quem aprovou, opção, motivo, os 7 itens, commit); A.6 (regras de corte, antes A.5) com a situação depois da emenda; Emenda 2, item 5, marcado como "não rodou"; Emenda 2, item 10, e afastamento do E009 marcados como sem efeito; item da divergência na varredura de dados removido de A.7 |

**Novas marcas (7):** as 4 células da Tabela `tab:res-execucao`, a da Tabela `tab:res-escolhas`, a da discussão do E008 (seção 11.5) e a do apêndice A.6 (o que rodou até 23h59 e o commit das seleções do E008). Conta: 61 − 21 + 7 = 47.

**Referências cruzadas:** os rótulos removidos (`tab:e009`, `tab:grade-e009`, `sec:grade-varreduras`, `sec:res-e009`, `fig:e009-ruido`, `fig:e009-dados`, `sec:res-sensibilidade`) não tinham `\ref` fora dos trechos removidos. O rótulo novo `sec:emenda3` é citado nas seções 3.1, 9 e A.6. `sec:e009` continua existindo e é citado nas seções 1, 2, 9, 10, 11 e A. Nenhum `\ref` sem `\label`.

## De onde vem cada número

Cada número do `.tex` tem, num comentário próximo, `% fonte: arquivo, seção`. Resumo:

| Seção do relatório | Fonte |
|---|---|
| 1 e 2 (contexto, tese, críticas) | `relatorio-2/relatorio-2.tex`; `planejamento/pre-registro-a3.md`, seção 8 |
| 3 (protocolo) | `pre-registro-a3.md`, seções 1, 2 e 9, Emendas 1, 2 e 3; `experimentos/protocolo_v2.py` e `avaliar_teste_final.py` (docstrings); `git log`; `roteiro-ondas-3-a-5-2026-11-28.md` |
| 4 (cenários) | `pre-registro-a3.md`, seções 3, 7 e 11 e Emenda 3; `criado_em` dos manifestos do E008a e do E008b; `experimentos/config-*-v2.json`; `registro-plantas-v2`, `registro-silverbox`, `levantamento-silverbox` (Tabela 6: números publicados de terceiros) |
| 5 (tradicionais) | `pre-registro-a3.md`, seções 4 e 5; `registro-tradicionais-v2` (tempos e observações em dados de medida, semente 4242) |
| 6 (redes) | `pre-registro-a3.md`, seções 6 e 7; `registro-neural-v2` (contagens e tempos) |
| 7 (incerteza) | `pre-registro-a3.md`, seção 8, decisão 3 e Emenda 3 (itens 4 e 6); `protocolo_v2.py` (`bootstrap_families`); `proposta-emenda-3-2026-11-28.md` (ensaio curto do custo) |
| 8 (ambiente e E011) | `registro-ambiente-pc`, `registro-kernels-oficiais`, `resultados/mamba3-kernels-oficiais-v1/resumo.md` |
| 9 (ameaças) | as fontes acima, citadas item a item |
| 10 e 11, partes de validação (29/11) | seleções congeladas, `selecao-validacao.json` dos tradicionais e das redes, `treino.json`/`curvas.csv`, `e010-registros-e00N-v1` e `e010-medicoes-e005-v1` (seção "Preenchido em 29/11"); E008: `resultados/fila-a3-v3/fila.txt` e `estado.jsonl` e manifestos (só datas) |
| 10 a 12, partes de teste (esqueleto) | arquivos de `resultados/` ainda não gerados (abaixo) |
| Apêndice A | `pre-registro-a3.md` (decisões, seção 12, Emendas 1, 2 e 3, seção 11); `proposta-emenda-3-2026-11-28.md` (opções e estimativa de tempo de 29/11, 6h40); `roteiro-ondas-3-a-5-2026-11-28.md`; `git log` (`9c23ccf`); `resultados/fila-a3-v3/estado.jsonl` |

Os registros e propostas citados estão em `planejamento/`.

Pastas usadas no esqueleto, com os nomes do roteiro de 28/11 (N = 5, 6 ou 7). Em 29/11 foram conferidas as de validação; as de teste final ainda não existem:

| No texto | O que é | Conferido em 29/11 |
|---|---|---|
| `resultados/e00N-dados-v1/` | dados do cenário (no E007, `dados-externos/silverbox/e007/`) | existem (conteúdo de `teste-final/` não aberto) |
| `resultados/e00N-tradicionais-v1/` | saída de `experimento_tradicionais_v2.py` | existem |
| `resultados/e00N-gru-v1/`, `resultados/e00N-mamba3-v1/` | saídas de `experimento_neural_v2.py` | existem, com uma exceção: a GRU do E006 está em `resultados/e006-gru-v2/`; `e006-gru-v1/` só registra a largada que falhou |
| `resultados/e00N-selecao-v1.json` | seleção congelada (`congelar_selecao_v2.py`) | existem, em commit (`0a5cde4`) |
| `resultados/e00N-teste-final-v1/` | leitura única do teste (`avaliar_teste_final.py`) | ainda não existem |
| `resultados/e010-registros-e00N-v1/` | `custo_e010.py registros` | existem para E005, E006 e E007 (fora do Git em 29/11) e, desde as 13h28, para o E008a (`e010-registros-e008a-v1/`, fora do Git) |
| `resultados/e010-medicoes-e00N-v1/` | `custo_e010.py medir` | E005 completo e usado; E006 e E007 gravados durante o preenchimento, ainda não usados |
| `resultados/e008a-*` e `resultados/e008b-*` (`-dados-v1/`, `-tradicionais-v1/`, `-gru-v1/`, `-mamba3-v1/`, `-selecao-v1.json`) | E008, com os nomes da fila v3 (`resultados/fila-a3-v3/fila.txt`) | dados gerados às 9h54 de 29/11 (só a data do manifesto foi lida); E008a com tradicionais, redes e seleção congelada (13h26, commit `6c2e4f0`); E008b com tradicionais prontos e redes na fila v3 desde 13h26; pasta de leitura do teste ainda sem nome (`relatorio-3/mapa-resultados.json` prevê `e008a-teste-final-v1`) |
| E009 | cortado (Emenda 3, item 3) | nenhuma pasta |

## Checagem de sintaxe

Sem LaTeX no PC, a sintaxe foi conferida por um script Python no diretório temporário do sistema (fora do repositório): ambientes `\begin`/`\end` em ordem, chaves, células por linha em cada tabela (pela especificação de colunas e `\multicolumn`), todo `\ref` com `\label`, todo `\cite` com `\bibitem`, `_`, `#`, `^` e `&` fora do lugar, `%` no meio de linha, aspas duplas (atalho do babel), caracteres fora do conjunto seguro do pdfLaTeX, espaços e acentos em `\path` e `\pendente` sem `\protect` em legendas. O script foi testado com erros injetados. Resultado em 28/11: nenhum problema. Em 29/11, depois do preenchimento com a validação, o mesmo script (`checar_latex.py`, no diretório temporário da sessão) rodou de novo: 98 `\begin` e 98 `\end`, 31 tabelas sem erro de células, nenhum problema. Em 29/11, depois da Emenda 3, rodou de novo: 93 `\begin` e 93 `\end`, 29 tabelas sem erro de células, nenhum `\ref` sem `\label`, 48 `\pendente` (com o da definição), nenhum problema. Em 29/11, depois do preenchimento do E008a: 94 `\begin` e 94 `\end`, chaves 1.688 e 1.688, 29 tabelas sem erro de células, nenhum `\ref` sem `\label`, 47 `\pendente` (com o da definição), nenhum problema. A compilação no Overleaf continua sendo a verificação final; conferir nela a largura das tabelas `tab:res-escolhas` (seis colunas de texto) e `tab:res-custo` (sete colunas), que agora têm números.
