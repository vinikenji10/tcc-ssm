# Relatório final (A3)

`relatorio-3.tex` é o relatório final do TCC, em LaTeX, com a classe, o preâmbulo, a capa e a estrutura do relatório 2.

**Estado em 28/11/2026:** redigido com apoio do assistente, **antes de qualquer leitura de teste final**. As seções de método (2 a 9) estão completas. O resumo e as seções de resultados, discussão e conclusão (10 a 12) são esqueleto: títulos, tabelas e figuras na ordem prevista, sem nenhum número. O que depende de resultado ou de decisão do grupo aparece em vermelho, como `[PENDENTE: ...]`. Nada foi commitado.

## Compilar no Overleaf

O PC não tem LaTeX.

1. No Overleaf, criar um projeto vazio e enviar `relatorio-3.tex`. Quando existirem, enviar também as pastas `figuras/` e `tabelas/`.
2. Em *Menu*, escolher o compilador **pdfLaTeX** e `relatorio-3.tex` como documento principal.
3. Compilar duas vezes (sumário e referências cruzadas).

Só usa pacotes do TeX Live padrão, os mesmos do relatório 2. Ainda não há `\includegraphics` nem `\input`: cada figura prevista é uma caixa `\figurapendente{...}`, e cada tabela de resultado tem células com reticências. `experimentos/figuras_relatorio_3.py` grava as figuras em `relatorio-3/figuras/` e as tabelas em `relatorio-3/tabelas/`, só relendo arquivos de `resultados/`; o nome de cada arquivo gerado está no `\pendente` da tabela ou figura que ele substitui. Ao usar `\input` de uma tabela gerada, apague a tabela do esqueleto, para não repetir rótulos.

## O que está pendente

Para listar: procurar `\pendente` e `\figurapendente` no `.tex`, ou `PENDENTE` no PDF. São 62 marcas `\pendente` e 5 figuras.

- **Corte do E008 e do E009** (19 marcas "depende da decisão de corte do E008/E009"). A proposta de Emenda 3 (`planejamento/proposta-emenda-3-2026-11-28.md`, não aprovada) recomenda rodar o E008a e o E008b no domingo e manter o corte do E009. O apêndice A.5 tem o lugar para registrar a decisão e o commit.
- **Outras decisões:** leitura do custo de H2 (proposta no item 6 da Emenda 3); se o E011, concluído antes do corte, entra; se a análise de sensibilidade de 600 épocas rodou e entrou na seleção do E006 antes da leitura.
- **Procedimento:** atualizar a frase de que o pré-registro não tinha sido visto pelo grupo e pelo orientador; confirmar uma única leitura do teste por cenário; conferir os pontos do ensaio antes do teste na versão de `avaliar_teste_final.py` usada na leitura (a de 28/11 ainda não estava em commit).
- **Datas:** entrega (07/12) e apresentação (08/12), a confirmar no Moodle.
- **Referências a conferir:** GRU, AdamW, Levenberg-Marquardt e *bootstrap* (sem referência no relatório 2 nem no levantamento); prenomes dos autores de Champneys et al., Bonassi et al. e Beintema et al. (o levantamento só traz os sobrenomes).
- **Declaração de uso de assistente de IA** (apêndice B): o grupo valida a redação e diz o que revisou pessoalmente. O relatório 2 não tinha declaração no `.tex`; esta segue o tom do repositório ("com apoio do assistente").
- **Resultados:** resumo, seções 10 a 12 e as 5 figuras. Cada marca diz de qual arquivo vem o conteúdo.
- **Atualizar:** número de testes da suíte (162 aprovados e 1 pulado no portão G2, 28/11), rodando a suíte de novo antes da entrega.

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
| 10 a 12 (esqueleto) | arquivos de `resultados/` ainda não gerados (abaixo) |
| Apêndice A | `pre-registro-a3.md` (decisões, seção 12, Emendas 1 e 2, seção 11); `proposta-emenda-3-2026-11-28.md`; `roteiro-ondas-3-a-5-2026-11-28.md` |

Os registros e propostas citados estão em `planejamento/`.

Pastas usadas no esqueleto, com os nomes do roteiro de 28/11 (N = 5, 6 ou 7); conferir quando existirem:

| No texto | O que é |
|---|---|
| `resultados/e00N-dados-v1/` | dados do cenário (no E007, `dados-externos/silverbox/e007/`) |
| `resultados/e00N-tradicionais-v1/` | saída de `experimento_tradicionais_v2.py` |
| `resultados/e00N-gru-v1/`, `resultados/e00N-mamba3-v1/` | saídas de `experimento_neural_v2.py` |
| `resultados/e00N-selecao-v1.json` | seleção congelada (`congelar_selecao_v2.py`) |
| `resultados/e00N-teste-final-v1/` | leitura única do teste (`avaliar_teste_final.py`) |
| `resultados/e010-registros-e005-v1/` | `custo_e010.py registros` (nome do exemplo do script) |
| `<E008a-teste>`, `<E009-ruido-0005-teste>` etc. | E008 e E009, ainda sem nome no roteiro |

## Checagem de sintaxe

Sem LaTeX no PC, a sintaxe foi conferida por um script Python no diretório temporário do sistema (fora do repositório): ambientes `\begin`/`\end` em ordem, chaves, células por linha em cada tabela (pela especificação de colunas e `\multicolumn`), todo `\ref` com `\label`, todo `\cite` com `\bibitem`, `_`, `#`, `^` e `&` fora do lugar, `%` no meio de linha, aspas duplas (atalho do babel), caracteres fora do conjunto seguro do pdfLaTeX, espaços e acentos em `\path` e `\pendente` sem `\protect` em legendas. O script foi testado com erros injetados. Resultado em 28/11: nenhum problema. A compilação no Overleaf continua sendo a verificação final.
