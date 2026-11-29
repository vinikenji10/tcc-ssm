# Relatório final (A3)

`relatorio-3.tex` é o relatório final do TCC, em LaTeX, com a classe, o preâmbulo, a capa e a estrutura do relatório 2.

**Estado em 28/11/2026:** redigido com apoio do assistente, **antes de qualquer leitura de teste final**. As seções de método (2 a 9) estão completas. O resumo e as seções de resultados, discussão e conclusão (10 a 12) são esqueleto: títulos, tabelas e figuras na ordem prevista, sem nenhum número. O que depende de resultado ou de decisão do grupo aparece em vermelho, como `[PENDENTE: ...]`.

**Atualização de 29/11/2026:** com apoio do assistente, ainda **antes de qualquer leitura de teste final**, entraram na seção 10 os números que vêm só da validação (seção "Preenchido em 29/11" abaixo). Nenhum arquivo de `teste-final/` nem `dados-externos/silverbox/convertido/` foi aberto. As tabelas de teste, o veredito, a discussão e a conclusão continuam sem número. Nada foi commitado.

## Compilar no Overleaf

O PC não tem LaTeX.

1. No Overleaf, criar um projeto vazio e enviar `relatorio-3.tex`. Quando existirem, enviar também as pastas `figuras/` e `tabelas/`.
2. Em *Menu*, escolher o compilador **pdfLaTeX** e `relatorio-3.tex` como documento principal.
3. Compilar duas vezes (sumário e referências cruzadas).

Só usa pacotes do TeX Live padrão, os mesmos do relatório 2. Há um `\includegraphics`, desde 29/11: `figuras/curvas-validacao-E006.pdf` (enviar a pasta `figuras/` junto com o `.tex`). Ainda não há `\input`: as outras figuras previstas são caixas `\figurapendente{...}`, e as tabelas de teste têm células com reticências. `experimentos/figuras_relatorio_3.py` grava as figuras em `relatorio-3/figuras/` e as tabelas em `relatorio-3/tabelas/`, só relendo arquivos de `resultados/`; o nome de cada arquivo gerado está no `\pendente` da tabela ou figura que ele substitui. Ao usar `\input` de uma tabela gerada, apague a tabela do esqueleto, para não repetir rótulos.

## O que está pendente

Para listar: procurar `\pendente` e `\figurapendente` no `.tex`, ou `PENDENTE` no PDF. Em 29/11, depois do preenchimento com a validação, são 61 marcas `\pendente` no texto e 4 figuras (eram 62 e 5 em 28/11). O verificador de sintaxe conta 62 `\pendente`, porque inclui o que fica dentro da definição de `\figurapendente`.

- **Corte do E008 e do E009** (19 marcas "depende da decisão de corte do E008/E009"). A proposta de Emenda 3 (`planejamento/proposta-emenda-3-2026-11-28.md`, não aprovada) recomenda rodar o E008a e o E008b no domingo e manter o corte do E009. O apêndice A.5 tem o lugar para registrar a decisão e o commit.
- **Outras decisões:** leitura do custo de H2 (proposta no item 6 da Emenda 3; os tempos já estão na Tabela `tab:res-custo`, sem veredito); se o E011, concluído antes do corte, entra. Análise de sensibilidade de 600 épocas: não rodou até o congelamento do E006; falta confirmar, na leitura, que a seleção lida é `resultados/e006-selecao-v1.json`.
- **Procedimento:** atualizar a frase de que o pré-registro não tinha sido visto pelo grupo e pelo orientador; confirmar uma única leitura do teste por cenário; conferir os pontos do ensaio antes do teste na versão de `avaliar_teste_final.py` usada na leitura. Em 29/11 foi conferido só o hash: o `codigo_sha256` desse arquivo nas três seleções congeladas (`0da7084b...`) é igual ao SHA-256 do arquivo atual (fins de linha LF), versão do commit `719a8ad` (28/11, 19h37); o resultado está num comentário junto do pendente.
- **Datas:** entrega (07/12) e apresentação (08/12), a confirmar no Moodle.
- **Referências a conferir:** GRU, AdamW, Levenberg-Marquardt e *bootstrap* (sem referência no relatório 2 nem no levantamento); prenomes dos autores de Champneys et al., Bonassi et al. e Beintema et al. (o levantamento só traz os sobrenomes).
- **Declaração de uso de assistente de IA** (apêndice B): o grupo valida a redação e diz o que revisou pessoalmente. O relatório 2 não tinha declaração no `.tex`; esta segue o tom do repositório ("com apoio do assistente").
- **Resultados:** resumo, o que depende do teste nas seções 10 a 12 e as 4 figuras restantes. Cada marca diz de qual arquivo vem o conteúdo.
- **Atualizar:** número de testes da suíte (162 aprovados e 1 pulado no portão G2, 28/11), rodando a suíte de novo antes da entrega.

## Preenchido em 29/11 (só validação)

Tudo a partir de arquivos de validação já congelados; cada número tem `% fonte:` no `.tex`. Os números do E007 estão em mV: os arquivos gravam o RMSE em volts com o rótulo fixo `_m` do código, convertido pelo fator 1000 de `experimentos/config-silverbox-v2.json` (`units.report_factor`).

| Onde no `.tex` | O que entrou | Fonte | O que ficou pendente |
|---|---|---|---|
| Tabela `tab:res-execucao` (seção 10.1) e texto | situação da validação, data do congelamento, 12 primeiros caracteres do SHA-256 (LF) de cada seleção, ocorrências das redes e dos tradicionais, commit `0a5cde4` | `resultados/e00N-selecao-v1.json`; `selecao-validacao.json` dos tradicionais e das redes; `treino.json`; `git log`; roteiro de 28/11, seção 1 | leitura do teste e `selection_sha256` da leitura (`e00N-teste-final-v1/`); linhas E008a, E008b e E009 (corte) |
| Tabela `tab:res-escolhas` (seção 10.2) e texto | escolha e nota de validação de cada família no E005, E006 e E007; melhor tradicional; marcas de borda e de posto incompleto; notas da etapa 1 e por semente | `familias_para_congelar` e `melhor_tradicional` dos tradicionais; `entrada_familia` das redes; conferido igual nas seleções congeladas | colunas E008a e E008b (corte) |
| Figura `fig:curvas` | `figuras/curvas-validacao-E006.pdf` (e `.png`) | `experimentos/figuras_relatorio_3.py --cenario E006 gru=resultados/e006-gru-v2 mamba3=resultados/e006-mamba3-v1`, com as tabelas desviadas para uma pasta temporária; lê só `curvas.csv` e `treino.json` | nada |
| Tabela `tab:res-custo` (seção 10.8) e texto | relógio de escolha de cada família nos três cenários; razões do E005 contra a execução tradicional inteira (163,0) e contra a família do melhor tradicional (177,6), e com tempos somados (174,4 e 211,6), sem veredito de H2; medição dedicada do E005 | `resultados/e010-registros-e00N-v1/custo-registros.json`; `resultados/e010-medicoes-e005-v1/custo-medicoes.json` | simulação no teste; leitura do custo de H2 (Emenda 3, pendente da seção 7.3 mantido). As medições dedicadas do E006 e do E007 foram gravadas durante esta passada (6h33 e 6h35) e não foram usadas |
| Seção 10 (abertura) | nomes das pastas conferidos; exceção `e006-gru-v2` | listagem de `resultados/` | pastas de teste final |
| Seção 6.8 (sensibilidade) | a análise não rodou até o congelamento do E006 | `e006-selecao-v1.json`; `plano.json` das redes (modo busca); `fila-a3-v2/fila.txt` | confirmar a seleção lida na leitura do E006 |
| Seção 11.7 (limitações observadas) | limitações vistas na validação: borda do ARX e das taxas, posto incompleto, treinos de vários passos no máximo de épocas, sementes do Mamba-3 no E005 | as mesmas fontes da seção 10.1 e 10.2 | divergências no teste e segunda leitura |
| Seção 3.8 (pendente da conferência do avaliador) | comentário com a conferência do hash | seleções congeladas; SHA-256 do arquivo atual; `git log` | conferir os pontos do ensaio e a versão usada na leitura |

Ficaram como estavam, por dependerem do teste final, da decisão de corte do E008/E009, da Emenda 3 ou do grupo: resumo; tabelas e figuras de teste; veredito; discussão (menos as limitações vistas na validação); conclusão; o pendente da leitura do custo de H2 na seção 7.3; datas; referências; declaração de IA; suíte de testes.

## De onde vem cada número

Cada número do `.tex` tem, num comentário próximo, `% fonte: arquivo, seção`. Resumo:

| Seção do relatório | Fonte |
|---|---|
| 1 e 2 (contexto, tese, críticas) | `relatorio-2/relatorio-2.tex`; `planejamento/pre-registro-a3.md`, seção 8 |
| 3 (protocolo) | `pre-registro-a3.md`, seções 1, 2 e 9, Emendas 1 e 2; `experimentos/protocolo_v2.py` e `avaliar_teste_final.py` (docstrings); `git log`; `roteiro-ondas-3-a-5-2026-11-28.md` |
| 4 (cenários) | `pre-registro-a3.md`, seção 3; `experimentos/config-*-v2.json`; `registro-plantas-v2`, `registro-silverbox`, `levantamento-silverbox` (Tabela 6: números publicados de terceiros) |
| 5 (tradicionais) | `pre-registro-a3.md`, seções 4 e 5; `registro-tradicionais-v2` (tempos e observações em dados de medida, semente 4242) |
| 6 (redes) | `pre-registro-a3.md`, seções 6 e 7; `registro-neural-v2` (contagens e tempos) |
| 7 (incerteza) | `pre-registro-a3.md`, seção 8 e decisão 3; `protocolo_v2.py` (`bootstrap_families`); `proposta-emenda-3-2026-11-28.md` |
| 8 (ambiente e E011) | `registro-ambiente-pc`, `registro-kernels-oficiais`, `resultados/mamba3-kernels-oficiais-v1/resumo.md` |
| 9 (ameaças) | as fontes acima, citadas item a item |
| 10 e 11, partes de validação (29/11) | seleções congeladas, `selecao-validacao.json` dos tradicionais e das redes, `treino.json`/`curvas.csv`, `e010-registros-e00N-v1` e `e010-medicoes-e005-v1` (seção "Preenchido em 29/11") |
| 10 a 12, partes de teste (esqueleto) | arquivos de `resultados/` ainda não gerados (abaixo) |
| Apêndice A | `pre-registro-a3.md` (decisões, seção 12, Emendas 1 e 2, seção 11); `proposta-emenda-3-2026-11-28.md`; `roteiro-ondas-3-a-5-2026-11-28.md` |

Os registros e propostas citados estão em `planejamento/`.

Pastas usadas no esqueleto, com os nomes do roteiro de 28/11 (N = 5, 6 ou 7). Em 29/11 foram conferidas as de validação; as de teste final ainda não existem:

| No texto | O que é | Conferido em 29/11 |
|---|---|---|
| `resultados/e00N-dados-v1/` | dados do cenário (no E007, `dados-externos/silverbox/e007/`) | existem (conteúdo de `teste-final/` não aberto) |
| `resultados/e00N-tradicionais-v1/` | saída de `experimento_tradicionais_v2.py` | existem |
| `resultados/e00N-gru-v1/`, `resultados/e00N-mamba3-v1/` | saídas de `experimento_neural_v2.py` | existem, com uma exceção: a GRU do E006 está em `resultados/e006-gru-v2/`; `e006-gru-v1/` só registra a largada que falhou |
| `resultados/e00N-selecao-v1.json` | seleção congelada (`congelar_selecao_v2.py`) | existem, em commit (`0a5cde4`) |
| `resultados/e00N-teste-final-v1/` | leitura única do teste (`avaliar_teste_final.py`) | ainda não existem |
| `resultados/e010-registros-e00N-v1/` | `custo_e010.py registros` | existem para E005, E006 e E007 (fora do Git em 29/11) |
| `resultados/e010-medicoes-e00N-v1/` | `custo_e010.py medir` | E005 completo e usado; E006 e E007 gravados durante o preenchimento, ainda não usados |
| `<E008a-teste>`, `<E009-ruido-0005-teste>` etc. | E008 e E009, ainda sem nome no roteiro | -- |

## Checagem de sintaxe

Sem LaTeX no PC, a sintaxe foi conferida por um script Python no diretório temporário do sistema (fora do repositório): ambientes `\begin`/`\end` em ordem, chaves, células por linha em cada tabela (pela especificação de colunas e `\multicolumn`), todo `\ref` com `\label`, todo `\cite` com `\bibitem`, `_`, `#`, `^` e `&` fora do lugar, `%` no meio de linha, aspas duplas (atalho do babel), caracteres fora do conjunto seguro do pdfLaTeX, espaços e acentos em `\path` e `\pendente` sem `\protect` em legendas. O script foi testado com erros injetados. Resultado em 28/11: nenhum problema. Em 29/11, depois do preenchimento com a validação, o mesmo script (`checar_latex.py`, no diretório temporário da sessão) rodou de novo: 98 `\begin` e 98 `\end`, 31 tabelas sem erro de células, nenhum problema. A compilação no Overleaf continua sendo a verificação final; conferir nela a largura das tabelas `tab:res-escolhas` e `tab:res-custo`, que agora têm números.
