# Apresentação final do TCC (rascunho)

Slides em Beamer para a apresentação de **terça, 08/12/2026** (15 min de fala e 5 min de perguntas; horário e local a confirmar no Moodle). Rascunho de 29/11/2026, preparado com apoio do assistente depois da leitura única do teste final, e compilado em 30/11/2026. Ainda não foi ensaiado nem revisto pelo grupo.

| Arquivo | O que é |
|---|---|
| `apresentacao.tex` | 13 slides de fala, o slide de perguntas e 6 de reserva, com uma nota de fala (`\note{...}`) por slide e a fonte de cada número num comentário |
| `apresentacao.pdf` | Os slides compilados (14 páginas contadas no rodapé e 6 de reserva) |
| `apresentacao-notas.pdf` | Uma página por slide com a miniatura e a nota de fala, para ensaiar |
| `roteiro-de-fala.md` | O texto das notas, para ensaiar sem compilar, com a tabela de tempos e as perguntas prováveis com resposta e fonte |

Os dois PDFs foram gerados com o Tectonic 0.17.0 (motor XeTeX), não com o pdfLaTeX que o Overleaf vai usar. As fontes são as mesmas (Latin Modern), então as quebras devem coincidir, mas a versão do Overleaf é a que vale. Na capa, os campos `[PENDENTE: ...]` aparecem em vermelho de propósito.

Nenhum experimento foi rodado e nenhum resultado foi mudado para estes arquivos. As figuras são as de `relatorio-3/figuras/`, sem alteração. Os números vêm de `relatorio-3/relatorio-3.tex` e de `vault/01 Projeto/Resultados e vereditos.md`.

## Compilar no Overleaf

1. Criar um projeto vazio e enviar `apresentacao.tex`.
2. Enviar a pasta `relatorio-3/figuras/` com o nome `figuras/` (o `\graphicspath` procura em `../relatorio-3/figuras/` e em `figuras/`). Só quatro figuras são usadas: `h3-diferencas-pareadas.pdf`, `rmse-teste-por-familia.pdf`, `e007-grupos-amplitude.pdf` e `trajetorias-exemplo-E008a.pdf`.
3. Compilador **pdfLaTeX**, duas passadas (o número total de slides no rodapé só aparece certo na segunda).
4. Para ver as notas de fala, descomentar no preâmbulo uma das duas linhas `\setbeameroption`: `show notes on second screen=right` (slide e nota lado a lado) ou `show only notes` (só as notas; é a que gerou `apresentacao-notas.pdf`). A opção lado a lado não foi conferida: no Tectonic, o texto preto do lado do slide não apareceu no renderizador de PDF do Windows. No pdfLaTeX isso não deve acontecer, mas vale olhar antes de usar.

Para recompilar localmente sem LaTeX instalado: baixar o [Tectonic](https://github.com/tectonic-typesetting/tectonic/releases) e rodar `tectonic apresentacao.tex` dentro desta pasta. Na primeira vez ele baixa os pacotes sozinho.

Pacotes usados, todos do TeX Live padrão: `beamer`, `babel` (brazil), `lmodern`, `amsmath`, `amssymb`, `booktabs`, `array`, `siunitx`, `appendixnumberbeamer` e `pgfpages`. Os slides de reserva vêm depois de `\appendix` e não entram no total do rodapé.

## Antes do dia 08/12

- **Nomes**: o repositório é público. Os nomes dos integrantes e do orientador estão como `\pendente{...}` na capa e devem ser preenchidos só na cópia do Overleaf, não aqui.
- **Data**: confirmar horário e local no Moodle (capa).
- **Olhar a versão do Overleaf**: no Tectonic nenhum slide transborda. Se o pdfLaTeX mostrar algum aviso *Overfull*, cortar texto em vez de diminuir a fonte.
- **Legibilidade das figuras**: as figuras foram feitas para a página A4 do relatório. Projetadas, os rótulos dos eixos ficam pequenos, sobretudo em `h3-diferencas-pareadas` (slide 9) e `rmse-teste-por-familia` (slide 10). Testar no projetor; se não der para ler, a saída é gerar versões das figuras com fonte maior para os slides.
- **Divisão da fala** entre os três integrantes: pendente (há uma sugestão no roteiro).
- **Ensaiar com cronômetro**: o texto das notas soma cerca de 14 min 40 s a uns 123 palavras por minuto.

## Verificação feita

Em 29/11, um script de checagem (no diretório temporário da sessão, fora do repositório; o mesmo tipo de checagem descrito em `relatorio-3/README.md`) conferiu: `\begin`/`\end` em ordem (46 e 46), chaves balanceadas, células por linha em cada tabela, nomes de comando válidos, as quatro figuras existentes no `\graphicspath`, uma nota em cada um dos 20 frames, nenhum caractere fora do conjunto seguro do pdfLaTeX e nenhuma aspa dupla (atalho do babel). Testado com seis erros injetados, pegou todos. Resultado no arquivo final: nenhum problema.

Outro script comparou os 107 números decimais dos slides com o relatório, a nota de resultados, o pré-registro e as tabelas geradas: todos aparecem nas fontes, exceto as cores RGB do preâmbulo e três valores do E011 que o relatório dá como faixa (conferidos à mão). Os números falados nas notas foram conferidos à mão.

Em 30/11, o arquivo foi compilado com o Tectonic 0.17.0 e cada página foi renderizada e olhada. A primeira compilação teve dois transbordamentos: o slide 4 (famílias), 6,7 pt de altura a mais, e a tabela do slide 7 (H1), 16 pt de largura a mais. Os dois foram corrigidos cortando texto. Também foram corrigidos:

- o título da capa, que deixava "modelos" sozinho numa linha;
- as figuras dos slides 9 e 10, que ganharam altura com legendas de uma linha;
- o título do slide de reserva E011, que quebrava em duas linhas;
- o título curto, que agora aparece no cabeçalho das notas no lugar de "modelosde espaço".

Nenhum número nem nota de fala mudou. Na compilação final, o log não tem nenhum *Overfull*, *Underfull* ou erro.

A compilação no Overleaf, com pdfLaTeX, continua sendo a verificação final.
