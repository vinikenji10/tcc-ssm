# Referências a conferir (relatório 3)

**Aviso geral:** o grupo precisa ler, ou ao menos abrir, cada referência antes de citá-la (regra do plano: citar só o que foi efetivamente consultado). Os dados abaixo foram conferidos por busca na web em 28/11/2026, mas isso não substitui a leitura. Onde a página do editor não abriu, está escrito "não confirmado na fonte primária".

Estilo das entradas existentes: sobrenomes em caixa alta, iniciais dos prenomes (ex.: `GU, A.; DAO, T.`), título em `\emph{}`, veículo, local/ano, `Disponível em: \url{}` ou `DOI:`. Para manter o estilo, as entradas abaixo usam iniciais, como as já existentes. Os prenomes completos estão na ficha de cada referência, caso o grupo prefira escrevê-los por extenso.

---

## 1. Levenberg--Marquardt (linha 716)

Trecho: "Nos NARX, o mínimo é buscado pelo método de Levenberg--Marquardt \pendente{referência a conferir}".

Referências propostas (duas, uma para cada nome):

**1a. Levenberg (1944)**
- Kenneth Levenberg. "A method for the solution of certain non-linear problems in least squares". *Quarterly of Applied Mathematics*, v. 2, n. 2, p. 164--168, 1944. DOI 10.1090/qam/10666.
- Onde confirmei: apenas por resultado de busca na web (títulos e resumos que citam volume 2, número 2, p. 164--168, DOI 10.1090/qam/10666, Frankford Arsenal). **Não confirmado na fonte primária**: a página do editor (https://www.ams.org/qam/1944-02-02/S0033-569X-1944-10666-0/) devolveu 403 e a consulta ao Crossref devolveu 429. O redirecionamento de https://doi.org/10.1090/qam/10666 para a página da AMS (1944-02-02) é coerente com volume 2, número 2, mas não abre a página. O grupo deve abrir o DOI antes de citar.

```latex
\bibitem{levenberg1944} LEVENBERG, K. A method for the solution of certain non-linear problems in least
squares. \emph{Quarterly of Applied Mathematics}, v.~2, n.~2, p.~164--168, 1944.
DOI: 10.1090/qam/10666.
```

**1b. Marquardt (1963)**
- Donald W. Marquardt. "An Algorithm for Least-Squares Estimation of Nonlinear Parameters". *Journal of the Society for Industrial and Applied Mathematics*, v. 11, n. 2, p. 431--441, 1963. DOI 10.1137/0111030.
- Onde confirmei: registro do Crossref (https://api.crossref.org/works/10.1137/0111030), que lista autor Donald W. Marquardt, periódico, volume 11, número 2, páginas 431--441, ano 1963. A página do editor (https://epubs.siam.org/doi/10.1137/0111030) devolveu 403, então a página da SIAM **não foi aberta**; o DOI redireciona para ela.

```latex
\bibitem{marquardt1963} MARQUARDT, D. W. An algorithm for least-squares estimation of nonlinear parameters.
\emph{Journal of the Society for Industrial and Applied Mathematics}, v.~11, n.~2, p.~431--441, 1963.
DOI: 10.1137/0111030.
```

Como o texto fala em "amortecimento de Marquardt", cite as duas: `Levenberg--Marquardt~\cite{levenberg1944,marquardt1963}`.

---

## 2. GRU (linha 875)

Trecho: "As duas redes, Mamba-3 e GRU \pendente{referência a conferir para a GRU}".

Referência proposta: Cho et al. (2014), que introduz a unidade recorrente com porta (a GRU) no codificador-decodificador RNN.
- Kyunghyun Cho; Bart van Merriënboer; Caglar Gulcehre; Dzmitry Bahdanau; Fethi Bougares; Holger Schwenk; Yoshua Bengio. "Learning Phrase Representations using RNN Encoder--Decoder for Statistical Machine Translation". *Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, Doha, Catar, p. 1724--1734, out. 2014. ACL. DOI 10.3115/v1/D14-1179.
- Onde confirmei (abertas):
  - https://aclanthology.org/D14-1179/ (título, autores, EMNLP 2014, p. 1724--1734, DOI 10.3115/v1/D14-1179);
  - https://arxiv.org/abs/1406.1078 (mesmos autores; comentário "EMNLP 2014"; v1 em 3 jun. 2014, v3 em 3 set. 2014).
- Observação: o grupo deve confirmar, ao abrir o artigo, que a seção que define a unidade com porta de atualização e de reinício corresponde à GRU usada no código (por exemplo, `torch.nn.GRU`). Não conferi o código.

```latex
\bibitem{cho2014gru} CHO, K.; VAN MERRIËNBOER, B.; GULCEHRE, C.; BAHDANAU, D.; BOUGARES, F.; SCHWENK, H.;
BENGIO, Y. \emph{Learning Phrase Representations using RNN Encoder--Decoder for Statistical Machine
Translation}. In: \emph{Proceedings of the 2014 Conference on Empirical Methods in Natural Language
Processing (EMNLP)}. Doha: Association for Computational Linguistics, 2014. p.~1724--1734.
DOI: 10.3115/v1/D14-1179.
```

---

## 3. AdamW (linha 955)

Trecho: "Otimização & AdamW \pendente{referência a conferir}, decaimento de pesos 0, ...".

Referência proposta: Loshchilov e Hutter (ICLR 2019).
- Ilya Loshchilov; Frank Hutter. "Decoupled Weight Decay Regularization". *International Conference on Learning Representations (ICLR)*, 2019. arXiv:1711.05101.
- Onde confirmei (aberta): https://arxiv.org/abs/1711.05101 (autores; comentário "Published as a conference paper at ICLR 2019"; v1 em 14 nov. 2017, v3 revisada em 4 jan. 2019). Não abri a página do OpenReview (https://openreview.net/forum?id=Bkg6RiCqY7); não confirmei local e páginas do ICLR 2019 (Nova Orleans), então não os escrevi.
- Observação do texto, não da referência: o relatório diz "decaimento de pesos 0". O AdamW de Loshchilov e Hutter é justamente o Adam com decaimento de pesos desacoplado; com decaimento 0 ele coincide com o Adam. O grupo deve decidir se cita o AdamW mesmo assim (é o otimizador nomeado no código) ou se escreve "Adam" e cita Kingma e Ba. Não confirmei Kingma e Ba, então não os incluí.

```latex
\bibitem{loshchilov2019adamw} LOSHCHILOV, I.; HUTTER, F. \emph{Decoupled Weight Decay Regularization}.
ICLR, 2019. arXiv:1711.05101. Disponível em: \url{https://arxiv.org/abs/1711.05101}.
```

---

## 4. Bootstrap (linha 1069)

Trecho: "A incerteza é estimada por \emph{bootstrap} \pendente{referência a conferir}, com $B=\num{10000}$ reamostragens".

Referências propostas (a original e o livro; o grupo escolhe uma ou as duas):

**4a. Efron (1979)**
- Bradley Efron (o Crossref mostra "B. Efron"; o prenome Bradley vem da outra fonte abaixo). "Bootstrap Methods: Another Look at the Jackknife". *The Annals of Statistics*, v. 7, n. 1, p. 1--26, 1979. DOI 10.1214/aos/1176344552.
- Onde confirmei: registro do Crossref (https://api.crossref.org/works/10.1214/aos/1176344552): título, autor "B. Efron", periódico, volume 7, número 1, páginas 1--26, ano 1979. O DOI redireciona para a página do Project Euclid, que abri, mas ela voltou vazia; **a página do editor não foi confirmada**. O prenome "Bradley" não foi confirmado nesta fonte (o Crossref traz só a inicial). Ele aparece na listagem da Routledge para o livro (item 4b).

```latex
\bibitem{efron1979} EFRON, B. Bootstrap methods: another look at the jackknife. \emph{The Annals of
Statistics}, v.~7, n.~1, p.~1--26, 1979. DOI: 10.1214/aos/1176344552.
```

**4b. Efron e Tibshirani (1993)**
- Bradley Efron; Robert J. Tibshirani. *An Introduction to the Bootstrap*. Nova York: Chapman \& Hall, 1993. (Monographs on Statistics and Applied Probability, 57.) ISBN 0-412-04231-2.
- Onde confirmei: resultados de busca de catálogos de bibliotecas (Texas A\&M, Santa Clara, East Carolina) e a página da Routledge (https://www.routledge.com/An-Introduction-to-the-Bootstrap/Efron-Tibshirani/p/book/9780412042317). Foram resultados de busca; **não abri nenhuma dessas páginas individualmente**. Os catálogos dão Chapman \& Hall, Nova York, 1993, série 57, xvi + 436 p.; a Routledge dá 456 p. (reimpressão). Um registro mostra ©1994. O grupo deve conferir na própria cópia do livro (folha de rosto) antes de citar.

```latex
\bibitem{efron1993} EFRON, B.; TIBSHIRANI, R. J. \emph{An Introduction to the Bootstrap}. Nova York:
Chapman \& Hall, 1993. (Monographs on Statistics and Applied Probability, 57).
```

Sugestão de citação no texto: `\emph{bootstrap}~\cite{efron1979,efron1993}`. O bootstrap por trajetória do relatório é uma variante de bootstrap por blocos/clusters; nenhuma das duas referências trata dessa variante. Não procurei uma referência para ela.

---

## 5. Champneys et al. (linha 1922)

Trecho: entrada `champneys2024` ("conferir: prenomes dos autores").

- Autores confirmados em https://arxiv.org/abs/2405.10779 (aberta): Max D. Champneys; Gerben I. Beintema; Roland Tóth; Maarten Schoukens; Timothy J. Rogers.
- Título: "Baseline Results for Selected Nonlinear System Identification Benchmarks". v1: 17 mai. 2024; v2: 27 ago. 2024. A página do arXiv **não traz** referência de periódico (journal-ref) nem comentário de publicação; portanto o veículo continua sendo arXiv. DOI do arXiv: 10.48550/arXiv.2405.10779. Não busquei a versão publicada (se houver, o grupo deve procurá-la: **não confirmado**).
- Obs.: os cinco autores e o ano e versão já correspondem ao `.tex` (v2, ago. 2024).

```latex
\bibitem{champneys2024} CHAMPNEYS, M. D.; BEINTEMA, G. I.; TÓTH, R.; SCHOUKENS, M.; ROGERS, T. J.
\emph{Baseline Results for Selected Nonlinear System Identification Benchmarks}. arXiv:2405.10779,
versão 2, 27 ago. 2024. Disponível em: \url{https://arxiv.org/abs/2405.10779}.
```

---

## 6. Bonassi et al. (linha 1926)

Trecho: entrada `bonassi2024` ("conferir: prenomes dos autores e dados da publicação no IFAC").

- Autores (aberto https://arxiv.org/abs/2312.06211): Fabio Bonassi; Carl Andersson; Per Mattsson; Thomas B. Schön. A página do arXiv diz "This work has been accepted to IFAC for publication" e não traz journal-ref. As versões 1 e 2 existem (a busca listou v1 e v2).
- Dados da publicação: *IFAC-PapersOnLine*, v. 58, n. 15, p. 247--252, 2024 (20th IFAC Symposium on System Identification, SYSID 2024). DOI 10.1016/j.ifacol.2024.08.536.
- Onde confirmei: **somente por resultado de busca** (listagem do ScienceDirect, https://www.sciencedirect.com/science/article/pii/S2405896324013168, e o README do repositório dos autores, https://github.com/bonassifabio/SSM-sysid). **Abri nenhuma das duas com sucesso**: o ScienceDirect devolveu 403 e o GitHub devolveu 503. Portanto volume, número, páginas, DOI e o nome do simpósio ficam como **não confirmados na fonte primária**. O grupo deve abrir o DOI antes de citar. Se não conseguir, manter só o arXiv (que já está confirmado) e a frase "aceito no IFAC".
- Atenção: o relatório cita as Tabelas e a divisão de dados dessa referência (linhas 114, 115, 550). O PDF do arXiv é uma versão estendida; o artigo do IFAC tem 6 páginas, então os números de tabela podem diferir. Conferir qual versão o texto usa.

```latex
\bibitem{bonassi2024} BONASSI, F.; ANDERSSON, C.; MATTSSON, P.; SCHÖN, T. B. \emph{Structured state-space
models are deep Wiener models}. \emph{IFAC-PapersOnLine}, v.~58, n.~15, p.~247--252, 2024 (20th IFAC
Symposium on System Identification). DOI: 10.1016/j.ifacol.2024.08.536. Versão estendida:
arXiv:2312.06211. Disponível em: \url{https://arxiv.org/abs/2312.06211}.
```

(Se o DOI não for confirmado, usar a versão abaixo.)

```latex
\bibitem{bonassi2024} BONASSI, F.; ANDERSSON, C.; MATTSSON, P.; SCHÖN, T. B. \emph{Structured state-space
models are deep Wiener models}. Aceito no IFAC, 2024. arXiv:2312.06211. Disponível em:
\url{https://arxiv.org/abs/2312.06211}.
```

---

## 7. Beintema et al. (linha 1930)

Trecho: entrada `beintema2021` ("conferir: prenomes dos autores e veículo de publicação").

- Autores: o arXiv (https://arxiv.org/abs/2012.07697, aberto) lista "Gerben Beintema, Roland Toth, Maarten Schoukens" e o comentário "Accepted to l4dc 2021 (revised with reviewer feedback)". O prenome do meio "I." (Gerben I. Beintema) e o acento em "Tóth" vêm da entrada do Champneys (item 5), não da página do arXiv ou do PMLR, que escrevem "Gerben Beintema" e "Toth". Mantive "Tóth", como já está no `.tex`; o grupo deve decidir a grafia.
- Veículo: *Proceedings of the 3rd Conference on Learning for Dynamics and Control (L4DC)*, Proceedings of Machine Learning Research (PMLR), v. 144, p. 241--250, 2021.
- Onde confirmei (aberta): https://proceedings.mlr.press/v144/beintema21a.html (título, autores, volume 144, páginas 241--250, ano 2021).

```latex
\bibitem{beintema2021} BEINTEMA, G.; TÓTH, R.; SCHOUKENS, M. \emph{Nonlinear state-space identification
using deep encoder networks}. In: \emph{Proceedings of the 3rd Conference on Learning for Dynamics and
Control}. PMLR, v.~144, p.~241--250, 2021. arXiv:2012.07697. Disponível em:
\url{https://proceedings.mlr.press/v144/beintema21a.html}.
```

---

## Resumo do que ficou confirmado

| Referência | Situação |
|---|---|
| Cho et al. 2014 (GRU) | Confirmada em ACL Anthology e arXiv (abertas) |
| Loshchilov e Hutter 2019 (AdamW) | Confirmada no arXiv (aberto); páginas do ICLR não confirmadas |
| Beintema et al. 2021 | Confirmada no PMLR e no arXiv (abertos) |
| Champneys et al. 2024 | Autores e versão confirmados no arXiv; sem versão publicada encontrada |
| Marquardt 1963 | Crossref (dados); página da SIAM não aberta (403) |
| Efron 1979 | Crossref (dados); Project Euclid não abriu; prenome só pela Routledge |
| Efron e Tibshirani 1993 | Só catálogos de biblioteca/Routledge, vistos por busca |
| Levenberg 1944 | Só por busca; AMS 403 e Crossref 429; não confirmado na fonte primária |
| Bonassi et al. 2024 (IFAC) | Autores e "aceito no IFAC" confirmados no arXiv; volume, páginas e DOI só por busca, não confirmados na fonte primária |

Lembrete final: citar só o que o grupo abriu e consultou.
