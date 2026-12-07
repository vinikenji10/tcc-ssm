# Apresentação final do TCC (rascunho)

Slides em Beamer para a apresentação de **terça, 08/12/2026** (15 min de fala e 5 min de perguntas; horário e local a confirmar no Moodle). Rascunho de 29/11/2026, preparado com apoio do assistente depois da leitura única do teste final, compilado em 30/11 e **revisto em 04/12/2026 para incluir a fase pós-teste** (exploratória, adendo de 02/12). Ainda não foi ensaiado nem revisto pelo grupo.

| Arquivo | O que é |
|---|---|
| `apresentacao.tex` | 15 slides de fala, o slide de perguntas e 12 de reserva, com uma nota de fala (`\note{...}`) por slide e a fonte de cada número num comentário |
| `apresentacao.pdf` | Os slides compilados (16 páginas contadas no rodapé e 12 de reserva) |
| `apresentacao-notas.pdf` | Uma página por slide com a miniatura e a nota de fala, para ensaiar |
| `roteiro-de-fala.md` | O texto das notas, para ensaiar sem compilar, com a tabela de tempos e as perguntas prováveis com resposta e fonte |
| `figuras/` | As duas figuras novas da fase pós-teste (`teste-novo-redes`, `registros-treino-redes`, em PDF e PNG) e `dados-figuras.json`, os números de que elas saem |
| `scripts/` | `dados_figuras_slides.py` (extrai e confere os números) e `figuras_slides.py` (desenha as figuras) |
| `*-30-11.*` | Cópias da versão de 30/11 (`.tex`, os dois PDFs, o roteiro e este README), guardadas antes da revisão, porque a pasta está fora do Git |

Os PDFs foram gerados com o Tectonic 0.17.0 (motor XeTeX), não com o pdfLaTeX que o Overleaf vai usar. As fontes são as mesmas (Latin Modern), então as quebras devem coincidir, mas a versão do Overleaf é a que vale. Na capa, os campos `[PENDENTE: ...]` aparecem em vermelho de propósito.

Nenhum ensaio foi rodado e nenhum resultado foi mudado para estes arquivos. Nenhum teste foi relido. Nenhum arquivo de `teste-final/`, de `resultados/e00N-teste-novo-dados-v1/` nem de `dados-externos/silverbox/convertido/` foi aberto, e nenhum `.npz`, `.pkl` ou `.pt` foi lido. As figuras do relatório (`relatorio-3/figuras/`) entram sem alteração. Os números vêm de `relatorio-3/relatorio-3.tex`, de `vault/01 Projeto/Resultados e vereditos.md` e, na fase pós-teste, dos JSON e `treino.json` já gravados em `resultados/`.

## O que mudou em 04/12

A fase pós-teste entrou separada da confirmatória. Os slides dela levam no subtítulo, em laranja: "Fase exploratória, depois do teste final – não muda H1, H2 nem H3".

- **Slides novos**: 11, "Depois do teste: quatro perguntas em aberto" (o que o adendo de 02/12 rodou e por quê: testes novos, Mamba-1, extensões de taxa, 600 épocas); 12, "Testes novos: a GRU fica à frente das duas Mamba" (figura nova); 13, "Registros de treino: a diferença já está no ajuste" (figura nova; diz que a análise é de 04/12, posterior aos testes novos e fora do adendo).
- **Slides alterados**: 10, "O que os dados mostram" (subtítulo "Teste final de 29/11" e um último ponto que leva à fase exploratória); 14, "Limitações" (duas colunas: do trabalho e da fase exploratória); 15, "Conclusão" (um ponto "Depois do teste", sem mudar os vereditos, e próximos passos com as ablações); 16, "Perguntas" (lista das reservas). Todas as notas de fala foram encurtadas para caber nos 15 min.
- **Para a reserva**: o "Panorama" (era o slide 10), agora reserva 1.
- **Reservas novas** (2 a 6): testes novos repetem as contas de H1, H2 e H3; taxa na borda e 600 épocas; registros de treino (tabela completa); os blocos Mamba-1 e Mamba-3; latência de um passo. Nas reservas antigas, mudaram só a nota do custo (E010), que agora aponta para a latência, e o rodapé das escolhas na validação, que diz que nenhuma extensão de taxa mudou a escolha.

## Compilar no Overleaf

1. Criar um projeto vazio e enviar `apresentacao.tex`.
2. Criar a pasta `figuras/` e enviar para ela o conteúdo de `relatorio-3/figuras/` **e** os dois PDFs de `apresentacao/figuras/` (o `\graphicspath` procura em `../relatorio-3/figuras/` e em `figuras/`). São usadas seis figuras: `h3-diferencas-pareadas.pdf`, `rmse-teste-por-familia.pdf`, `e007-grupos-amplitude.pdf` e `trajetorias-exemplo-E008a.pdf`, do relatório, e `teste-novo-redes.pdf` e `registros-treino-redes.pdf`, desta pasta.
3. Compilador **pdfLaTeX**, duas passadas (o número total de slides no rodapé só aparece certo na segunda).
4. Para ver as notas de fala, descomentar no preâmbulo uma das duas linhas `\setbeameroption`: `show notes on second screen=right` (slide e nota lado a lado) ou `show only notes` (só as notas; é a que gerou `apresentacao-notas.pdf`). A opção lado a lado não foi conferida: no Tectonic, o texto preto do lado do slide não apareceu no renderizador de PDF do Windows. No pdfLaTeX isso não deve acontecer, mas vale olhar antes de usar.

Para recompilar localmente sem LaTeX instalado: baixar o [Tectonic](https://github.com/tectonic-typesetting/tectonic/releases) e rodar `tectonic apresentacao.tex` dentro desta pasta. Na primeira vez ele baixa os pacotes sozinho.

Pacotes usados, todos do TeX Live padrão e os mesmos de 30/11: `beamer`, `babel` (brazil), `lmodern`, `amsmath`, `amssymb`, `booktabs`, `array`, `siunitx`, `appendixnumberbeamer` e `pgfpages`. Os slides de reserva vêm depois de `\appendix` e não entram no total do rodapé.

## Figuras novas

As duas figuras seguem o estilo de `experimentos/figuras_relatorio_3.py`: as mesmas cores por família (GRU `#0E7490`, Mamba-3 `#059669`, NARX completo `#B91C1C`, NARX-SE `#D97706`), DejaVu Sans, sem bordas de cima e da direita, ponto com intervalo de 95 % e traços das sementes. O Mamba-1, que não aparece no relatório, usa `#C0399A`, a cor da página de situação. Cada rede tem também marcador próprio (GRU círculo, Mamba-1 quadrado, Mamba-3 losango) e o nome na linha, porque o verde do Mamba-3 e o azul-petróleo da GRU, herdados do relatório, ficam próximos (num validador de paleta, a distância entre os dois ficou abaixo do mínimo recomendado para visão normal) e o rosa do Mamba-1 fica perto da GRU para quem tem protanopia. A cor nunca é o único jeito de saber qual é a rede.

Para refazer (de qualquer pasta, com caminhos absolutos; `<T>` é a pasta `tcc-ssm`):

```
python -I <T>/apresentacao/scripts/dados_figuras_slides.py <T>/resultados <T>/apresentacao/figuras/dados-figuras.json
<T>/.venv/Scripts/python.exe -I <T>/apresentacao/scripts/figuras_slides.py <T>/apresentacao/figuras/dados-figuras.json <T>/apresentacao/figuras
```

O primeiro script só lê JSON e `treino.json`, e recusa qualquer caminho de `teste-final/`, `dados-externos/` ou `*-teste-novo-dados-v1/` e qualquer `.npz`, `.pkl` ou `.pt`. Ele confere cada número que extrai com o valor do relatório e para se algum divergir. O segundo precisa do matplotlib (está no `.venv` do projeto).

## Antes do dia 08/12

- **Nomes**: o repositório é público. Os nomes dos integrantes e do orientador estão como `\pendente{...}` na capa e devem ser preenchidos só na cópia do Overleaf, não aqui.
- **Data**: confirmar horário e local no Moodle (capa).
- **Olhar a versão do Overleaf**: no Tectonic nenhum slide transborda. Se o pdfLaTeX mostrar algum aviso *Overfull*, cortar texto em vez de diminuir a fonte. Os quadros mais justos são a tabela da reserva de registros de treino e a do slide 11.
- **Legibilidade das figuras**: as figuras do relatório foram feitas para a página A4. Projetadas, os rótulos dos eixos ficam pequenos, sobretudo em `h3-diferencas-pareadas` (slide 9) e `rmse-teste-por-familia` (reserva 1). As duas figuras novas foram feitas no tamanho do slide, com fonte de 9 pt. Testar no projetor.
- **Divisão da fala** entre os três integrantes: pendente (há uma sugestão no roteiro).
- **Ensaiar com cronômetro**: as metas das notas somam 14 min 05 s; a contagem de palavras dá cerca de 14 min 25 s a uns 123 palavras por minuto.
- **Notas no adendo**: decididas pelo Vinicius em 05/12. As duas foram registradas no adendo (seção 7, notas de 05/12/2026): a antecipação da leitura dos testes novos de 06/12 para 04/12 e a análise dos registros de treino, feita fora do adendo. Os slides continuam certos como estão: o 11 e o 13 dizem que a análise não estava no adendo e veio depois dos testes novos, e o 11 diz que a leitura foi em 04/12.

## Verificação feita

**Em 04/12.** O script `scripts/dados_figuras_slides.py` extraiu dos JSON todos os números novos dos slides (testes novos, replicação de H1 a H3, extensões de taxa, 600 épocas, registros de treino, parâmetros, latência) e conferiu cada um com o relatório, em 4 algarismos significativos: 230 conferências, nenhum erro. Nenhuma divergência entre o relatório e os JSON apareceu. Cada número novo tem a fonte num comentário `% fonte:` do `.tex`.

O arquivo foi compilado com o Tectonic 0.17.0, e cada página nova ou alterada foi renderizada e olhada. As primeiras compilações tiveram transbordamentos nos slides 11 e 13 e em cinco reservas, e o `siunitx` agrupava casas decimais ("0,004.37"); tudo foi corrigido cortando texto, ajustando tabelas e a altura das figuras, e com `group-digits=integer`. A cor da fase exploratória, que lembrava o vermelho de "refutada", passou para laranja-escuro. Na compilação final, o log não tem nenhum *Overfull*, *Underfull* ou erro (28 páginas; notas, 28 páginas). Uma checagem do `.tex` confirmou: `\begin`/`\end` em ordem (28 frames, 11 tabelas, 13 listas), chaves balanceadas, nenhuma aspa dupla (atalho do babel) e só caracteres acentuados do Latin-1 fora dos comentários.

**Em 29 e 30/11** (versão anterior): um script conferiu a estrutura do `.tex` e os 107 números decimais dos slides contra o relatório, a nota de resultados, o pré-registro e as tabelas geradas; a compilação com o Tectonic teve dois transbordamentos, corrigidos cortando texto.

A compilação no Overleaf, com pdfLaTeX, continua sendo a verificação final.

## Animação (06/12)

`animacao/index.html` é uma página única, sem internet e sem biblioteca externa, para abrir no navegador durante a fala (duplo clique no arquivo; `F` põe em tela cheia). Tem uma cena, a do E008a, que corre sem parar e é contada em três atos que avançam com `→` ou `PageDown` (e voltam com `←` ou `PageUp`), com uma legenda grande embaixo:

1. só o sistema (massa, mola e trilho em 3D, com a seta da força aplicada) e a curva da posição com as medições;
2. entra o Mamba-3: a cada instante ele projeta os próximos 2,5 s (50 passos) a partir das medições até ali e da força planejada; a projeção aparece à frente de "agora" no gráfico, e o marcador verde no 3D é onde ele previu, 2,5 s antes, que a massa estaria agora;
3. entram GRU e NARX-SE e o gráfico do erro da previsão feita 2,5 s antes.

Há um só sistema na tela: o bloco escuro e o mastro são a massa real, e cada modelo é um marcador colorido em altura própria. A tabela sob o 3D dá a posição, a força (com aviso quando satura), o erro de cada modelo naquele instante e o RMSE do teste novo inteiro. `C` mostra a barra de controles (lupa, modelos do ato 3, velocidade); FROLS, NARX completo e ARX entram por ali, em cinza. O Mamba-1 está nos dados, mas ainda não na tela.

- **É uma demonstração, fora das métricas.** A trajetória exibida foi gerada só para a animação (configuração original do E008a, semente 20261206, primeira trajetória gerada) e nenhum número dela entra em H1–H3 nem nas tabelas. O único número de resultado na tela é o RMSE do teste novo inteiro, copiado de `dados-e008a.js`.
- **Dados**: `animacao/dados-e008a-demo.js`, gerado por `scripts/inferencia_demo.py`. O script carrega a seleção congelada pós-teste (com conferência do código), reconstrói os 19 membros, repete o ensaio na validação (para se algum membro não reproduzir a nota congelada) e roda só inferência, com uma origem a cada passo em vez de a cada 16. Não treina, não escolhe nada e não abre `teste-final/` nem `*-teste-novo-dados-v1/`. As previsões cruas ficam em `animacao/inferencia-demo-e008a.npz`.
- **`dados-e008a.js`** continua sendo gerado por `scripts/dados_animacao.py` a partir de `resultados/e008a-teste-novo-leitura-v1/simulacoes.npz` (SHA-256 conferido; RMSE por família conferido com o `resumo.md`). Dele vêm o RMSE oficial e a semente exibida de cada rede (a de RMSE mediano no teste novo; a faixa clara vai do mínimo ao máximo das 5).
- **O que é artifício de desenho**: a "lupa" amplia no 3D a distância de cada marcador ao mastro e vem ligada em 5×, com aviso na tela (`L` troca entre 1×, 5× e 10×); o movimento entre amostras é interpolado, e a projeção desliza misturando as de duas origens vizinhas. O bloco real usa a posição sem ruído; os gráficos mostram também a medição. A seta tem comprimento proporcional à força aplicada; o trecho tracejado é o que foi pedido além da saturação.
- **Cor da GRU**: aqui é azul (`#1D5FBF`), não o azul-petróleo das figuras, porque ao lado do verde do Mamba-3 o validador de paleta reprovou o par (distância 13,7, mínimo 15).

Para refazer os dados, a partir da pasta `tcc-ssm` (o primeiro comando lê só o `simulacoes.npz`; o segundo usa a GPU e leva poucos minutos):

```
.venv/Scripts/python.exe -I apresentacao/scripts/dados_animacao.py resultados/e008a-teste-novo-leitura-v1 resultados/e008a-dados-v1/config.json apresentacao/animacao/dados-e008a.js
PYTHONUTF8=1 TCC_DEVICE=cuda OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 .venv/Scripts/python.exe apresentacao/scripts/inferencia_demo.py resultados/e008a-selecao-pos-teste-v1.json apresentacao/animacao 20261206
```

## Deck de 10 minutos (06/12)

Slides para a fala de 10 minutos, publicados como artifacts:

- versão atual, com um slide por ensaio (07/12): https://claude.ai/artifact/X87xrEMnnmBGm2txSfXpTY
  (slug `f3f0a840-9806-4222-ac95-68c2c085c18f`), com link público;
- versão anterior (06/12), com link público e sem os slides por ensaio: https://claude.ai/artifact/RLbRbDedgAKrS4KsvHP8Wj
  (slug `c517ac8a-bbbb-4faf-bee5-ef761e39b3c8`).

O Beamer de 15 minutos (`apresentacao.tex`) continua como está.

- `deck/index.html`: o deck. 22 slides principais, na ordem dos capítulos do relatório (com um slide final de agradecimento), e 15 de reserva. Cada número tem a fonte num comentário `fonte:` ao lado.
  Desde 06/12 à noite, o deck passa por cada ensaio, como o Beamer de 04/12: um slide por sistema (Duffing sem e com
  ruído, Silverbox, saturação e atrito com patamares e com multisseno), cada um com a planta, a entrada, o ruído e o
  papel nas hipóteses; e, antes dos testes novos, um slide com as quatro perguntas do adendo, o que rodou para cada uma e a resposta (mais a análise dos
  registros de treino, fora do adendo). Os esboços das entradas foram gerados com os parâmetros das configurações
  (`experimentos/config-*-v2.json`) e não são os dados. Para caber nos 10 minutos, as outras falas foram encurtadas. O slide de protocolo
  (passos e linha do tempo) saiu em 07/12, a pedido do Vinicius, e o tempo dele voltou para a animação, o S4 e a SSM.
  Também em 07/12, a pedido dele, o texto visível não usa os códigos dos ensaios (E005 a E008b), só os nomes; os
  códigos ficam nos comentários de fonte.
  Estilo editorial desde 06/12: fundo cor de papel, fios finos no lugar de cartões, tabelas no padrão booktabs,
  gráficos de pirulito (linha fina com um ponto no valor, a partir de zero), tópicos sem negrito de abertura e um
  cabeçalho corrido com os cinco capítulos, montado pelo script a partir da marca "N · Capítulo" de cada slide.
  Fontes: Source Serif 4 (títulos e texto) e Source Sans 3 (rótulos, tabelas e gráficos), do Google Fonts; sem rede,
  o deck usa o Cambria e o Segoe UI. Para trocar o fundo, basta mudar `--fundo` (e `--painel`) no `:root`.
  Os diagramas da SSM, das três visões do S4 e das plantas são desenhos próprios (SVG), feitos do texto do relatório.
  A faixa de sinais da capa é um desenho ilustrativo, sem dados.
- `deck/figuras/`: duas figuras do relatório, usadas em reservas. Desde 07/12 são geradas de novo por
  `deck/scripts/figuras_sem_codigo.py` (o mesmo `experimentos/figuras_relatorio_3.py`, com o mesmo mapa de resultados),
  trocando só os títulos: o nome do cenário no lugar do código. As tabelas geradas junto ficaram iguais às do
  relatório, fora os títulos.
- `deck/animacao.html`: cópia de `animacao/index.html` com o que ela precisa para rodar dentro do deck (avisa o deck
  do ato atual, repassa as setas e pausa fora do slide) e, desde 06/12, com as cores de papel e as fontes do deck.
  A animação original não foi alterada.
- `deck/dados-e008a-demo.js`: cópia sem alteração de `animacao/dados-e008a-demo.js`.
- `deck/fontes/`: Source Serif 4 e Source Sans 3 (SIL Open Font License 1.1), baixadas do Google Fonts em 07/12, só os
  subconjuntos latin e latin-ext (cerca de 600 KB), com `fontes.css`. O deck e `deck/animacao.html` carregam as fontes daqui, e não
  da internet: a pasta `deck` inteira funciona offline. Para apresentar, abrir `deck/index.html` no Chrome ou no Edge e apertar F
  (tela cheia). Conferido com o Edge sem acesso à rede.
- `roteiro-10min.md`: fala por slide e tabela de tempos (soma 13:45, com a divisão da fala em três partes, desde 07/12). É gerado das notas do deck:
  `python deck/gera-roteiro.py deck/index.html roteiro-10min.md`.

### Métodos e o porquê de cada um (07/12, depois do retorno do professor)

O professor apontou que a apresentação não explicava os métodos comparados nem dizia, qualitativamente, por que cada um
se comporta como se comporta, e que a tabela do teste final trazia valores próximos, que pouco dizem sozinhos. Mudanças:

- **Um slide por método, antes da SSM**: `narx` (o polinômio das últimas saídas e entradas, o ajuste por mínimos
  quadrados e as quatro variantes) e `gru` (a célula, as três equações e a leitura como espaço de estados não linear).
  O Mamba-3 já tinha os slides `ssm`, `s4` e `mamba`.
- **Três slides sobre o porquê, antes dos vereditos**: `por-que-narx` (a realimentação num polinômio sem limite; o
  ajuste de um passo nunca roda a simulação; o que divergiu e em quantas simulações), `por-que-gru` (a forma da planta,
  problema pequeno e de memória curta) e `limite-mamba` (não diverge porque o fator de decaimento fica entre 0 e 1 e a
  saída é normalizada; o preço é não extrapolar; a hipótese para o ajuste pior, escrita como hipótese).
- **A tabela do teste final** saiu do fluxo principal e passou pela reserva, mas voltou no mesmo dia: vem logo depois
  da animação e antes dos três slides do porquê, que ela motiva (as células "diverge" e a ordem entre a GRU e o
  Mamba-3). O slide de H3 ganhou a coluna do erro
  contra a saída sem ruído, que mostra que os valores só parecem próximos por causa do piso do ruído.
- **Número novo, calculado para estes slides**: a maior saída que cada rede congelada consegue produzir, pela estrutura
  (GRU: estado em (−1, 1) e saída linear; Mamba: RMSNorm antes da saída). `deck/scripts/limite_saida_redes.py` lê só os
  pesos e os JSON das seleções e grava `deck/scripts/limite-saida-redes.json`: de 1,9 a 2,7 vezes a maior saída do
  treino na GRU e de 1,1 a 1,5 vezes no Mamba-3, nos cinco cenários, contra o limiar de divergência de 10 vezes. É um
  limite superior; não está no relatório. Para refazer, a partir de `tcc-ssm`:
  `.venv/Scripts/python.exe apresentacao/deck/scripts/limite_saida_redes.py resultados apresentacao/deck/scripts/limite-saida-redes.json`
- **O que é medido e o que é hipótese**: as contagens de divergência, os erros dentro e fora da amplitude do treino no
  Silverbox e a faixa entre sementes vêm dos resultados já gravados. Que a GRU vá bem por ter a forma da planta, e que
  o Mamba-3 se ajuste pior por ter memória linear com coeficientes calculados só da amostra atual, são leituras da
  estrutura dos modelos, não testadas; o slide do Mamba diz isso.
- **Conclusão**: a coluna "Continuidade" virou "Trabalho futuro" e abre com a pergunta que fica: as duas redes não
  divergiram em nenhum cenário; falta verificar se, em problemas maiores e mais complexos, as SSMs passam a GRU.
- **Qual método usar** (`decisao`, antes da conclusão): os resultados lidos como duas decisões. Primeira: a não
  linearidade cabe num polinômio? Se sim, NARX ajustado pelo erro de simulação; se não, uma rede, e hoje a GRU. Segunda,
  em aberto: se há problemas (memória longa, muitas entradas e saídas) em que a SSM passa a rede recorrente; o indício
  citado é o artigo de Cevaal, de Jong e Lazar (2026), resumido no relatório 2. Não tem número novo.
- **Para a reserva, por causa do tempo**: `custo`, `pos-teste` e `exploratoria` (e a animação do Mamba-1, ainda
  oculta) saíram do fluxo principal e são as reservas 2 a 4, logo depois dos vereditos. O custo ficou numa frase da
  conclusão (a GRU custou de 6 a 9 vezes menos para escolher).
- **Fala em três partes**: 1ª pessoa, slides 1 a 9 (introdução e modelos, 5:00); 2ª pessoa, 10 a 16 (cenários, tarefa,
  animação, tabela e o slide do NARX, 4:40); 3ª pessoa, 17 a 22 (as redes, H3, a decisão e a conclusão, 4:05).
  A parte de cada slide está no `data-quem` da fala; os nomes, na constante `QUEM` do script do deck. As notas (tecla N)
  e o roteiro mostram quem fala.
- **Vereditos e H3 num slide só**: o slide dos vereditos (`hipoteses`) foi para a reserva, porque a conclusão já os
  traz; a fala de H3 diz o critério e o veredito. O slide `h3` foi refeito para responder à crítica dos valores
  próximos numa única figura: três painéis (Duffing com ruído, Silverbox, saturação e atrito com patamares), cada um
  com o erro do NARX-SE, da GRU e do Mamba-3 no mesmo eixo, cada qual com o seu intervalo de 95 % (os das tabelas
  `relatorio-3/tabelas/tabela-rmse-teste-*.tex`), e o ruído de medição tracejado. Sob cada painel fica só o erro contra a saída sem ruído. A diferença
  pareada entre o Mamba-3 e a GRU saiu dos painéis (repetia o que as barras mostram em dois dos três cenários e trazia
  um segundo nível de confiança); ficou só a do Silverbox, no texto (+1,86 mV, de 1,13 a 2,66), e as três estão na
  reserva `reserva-intervalos`. Nos dois cenários simulados os intervalos da GRU e
  do Mamba-3 não se tocam; no Silverbox tocam-se por pouco (1,67 contra 1,64 mV), e quem decide é a diferença
  pareada, que não inclui o zero (não é incerteza). A linha tracejada mostra por que os valores parecem próximos
  (não é ruído). Uma primeira versão tinha só uma barra, a do intervalo da diferença, na linha do Mamba-3, e parecia
  ser o intervalo dele. As duas versões anteriores ficaram na reserva: `reserva-h3-pirulitos` (medição e saída sem ruído
  lado a lado) e `reserva-h3-figura` (a figura do relatório, com os dois pares). Os números de H1 (4,1 a 7,1 %) e de
  H2 (custo 163 vezes menor) ficaram só na reserva.
- **Ponto forte e ponto fraco** (`por-que-narx`, `por-que-gru` e `limite-mamba`, refeitos para ficarem menos densos): cada um tem uma figura ou tabela
  à esquerda e três blocos à direita, com o ponto fraco em vermelho. NARX: preciso e barato; fraco, a divergência.
  GRU: tem a forma da planta; fraco, memória longa e treino sequencial, que vêm da literatura e não apareceram aqui
  (a perda do gradiente em dependências longas não está no relatório: é resultado clássico, a conferir antes de
  citar). Mamba-3: não diverge; fraco, custo e desempenho. Saíram dos slides, e continuam nos resultados: as 545
  simulações da validação, a comparação FROLS contra NARX-SE sem ruído, a tabela do Silverbox dentro e fora da
  amplitude e o limite de saída das redes (este, só em `deck/scripts/limite-saida-redes.json`).
- **Tabela de resultados em cm, com a significância numa frase** (`tabela`): as colunas simuladas passaram de m para
  cm (o Silverbox continua em mV), o que tira os expoentes de quase todas as células; os valores são os mesmos da
  tabela geral do relatório 3. O subtítulo diz que a diferença entre o melhor e cada um dos outros tem intervalo de
  95 % que não inclui o zero, e a fala diz o mesmo da GRU contra o Mamba-3 nas cinco colunas; as duas afirmações vêm
  da lista `comparisons` (chave `medida/trajectory/50`) de `intervalos-bootstrap.json` de cada teste final. Uma versão
  com o intervalo entre colchetes em cada célula foi testada e ficou carregada.
- **Piso do erro na tabela**: a primeira linha da tabela é o ruído de medição de cada cenário (desvio-padrão, da
  tabela de cenários do relatório 3: 0; 2,00 cm; o do registro, no Silverbox; 2,50 cm; 1,10 cm). Como o erro é medido
  contra a medição, ele não fica abaixo do ruído (RMSE² = ruído² + erro sem ruído²), e por isso os melhores do Duffing
  com ruído estão em 2 cm. A nota do Mamba-1 encurtou para uma linha, para a linha nova caber.
- **GRU na saturação com patamares, 2,68 e não 2,69**: o valor é 0,026846 m (`intervalos-bootstrap.json` do teste
  final). O relatório 3 traz 2,69e-2 na tabela geral (arredondado do 2,685e-2 do `resumo.md`) e 0,0268 na tabela do
  cenário. O deck passou a usar 2,68 na tabela de resultados, no slide da GRU e em H3. O relatório não foi alterado.
- **O bloco Mamba-3 por dentro** (`bloco-mamba3`, o slide 9, novo): depois do slide do preditor (`mamba`, o 8; a
  linhagem, `s4`, continua o 7), uma figura do bloco com as dimensões deste TCC: a entrada de 64 números passa por uma norma e por uma
  projeção linear, que a cada passo gera 406 números (a porta, o que escrever, onde escrever e onde ler, quanto
  esquecer por cabeça e quanto girar o estado); esses números comandam a SSM, que guarda o estado (2 cabeças de
  64 × 64) e só faz contas lineares; a leitura passa pela porta, por outra projeção e pela soma residual. Vem das
  seções "A rede inteira" e "A memória" do artifact "Do código ao gradiente: o treino do Mamba-3" (pasta
  `explicacao-treino`, fora do repositório). **Animação (escolhida depois de quatro rodadas):** nada se mexe até a conta
  chegar. Os blocos acendem na ordem (norma, projeção, as três linhas da SSM, porta, projeção de saída, soma),
  cerca de 1 s cada, e cada seta só começa a correr quando é ativada, com um ponto pequeno que anda só sobre a
  seta e nunca atravessa um bloco. O ciclo dura 12,5 s, recomeça ao chegar no slide e some com
  `prefers-reduced-motion`. É SMIL dentro do SVG (grupo `.onda`), gerado por um script; os tempos estão em
  `keyTimes`, como fração do ciclo. O diagrama foi redesenhado na mesma rodada: a caixa de desenho passou de
  1.180 para 1.250 de largura, as setas pretas ganharam cerca de 40 de comprimento e a cabeça delas diminuiu,
  porque estavam esmagadas entre os blocos. As versões descartadas (pontos que atravessavam os blocos, traço
  correndo o tempo todo, trechos acendendo um por vez, sozinhos ou na seta) saíram do arquivo. Uma primeira
  tentativa, que trocava o slide da linhagem por um passo em três atos, foi desfeita a pedido.
- **A mesma animação nos slides 4, 5, 6 e 8** (`narx`, `gru`, `ssm` e `mamba`, a pedido): os blocos acendem na
  ordem da conta, cerca de 1 s cada, cada seta só começa a correr quando é ativada, e a linha tracejada de
  realimentação corre por último, com um ponto que leva a previsão de volta à entrada. Ciclos de 10 a 12 s, que
  recomeçam ao chegar no slide (`ir()` zera o relógio do SVG que tiver um grupo `.onda`). No NARX, as filas
  acendem, as setas levam aos monômios e à soma, e a previsão volta para a fila de posições. Na GRU, o estado
  anterior e a entrada chegam à célula, e o novo estado vai à camada linear e ao atraso. Na SSM, anima primeiro
  o sistema, em cima, e depois a SSM: o estado anterior passa por A, a entrada por B, a soma forma o estado, que
  vai a C e ao atraso. No preditor, o desenho foi refeito com mais espaço entre os blocos (setas de 60 no lugar
  de 40), porque as setas estavam esmagadas como as do slide 9. Nos quatro, a cabeça das setas diminuiu um
  pouco. As setas muito curtas (menos de 35) não têm falhas correndo. Tudo gerado por
  script, em SMIL, e some com `prefers-reduced-motion`.
- **Animações simples nos slides 2, 7 e 10 a 13** (a pedido; em CSS, exceto onde dito, e paradas com
  `prefers-reduced-motion`):
  - `problema` (2): a força rola para a direita, entrando no sistema, e a posição medida rola para a esquerda, com
    os pontos novos aparecendo à direita (classe `.rola`, dentro de um recorte; a posição rolava para a direita e
    foi invertida a pedido). As setas correm o tempo todo. Os dois sinais foram redesenhados como esboços periódicos, para a emenda sumir.
  - `s4` (7): a curva da visão contínua rola; na recorrente, os estados acendem um por vez; na convolucional, a
    sequência inteira acende de uma vez (as duas em SMIL, com o mesmo ciclo de 6,5 s, para o contraste aparecer).
  - `cenario-duffing` (10): a massa oscila ±12 e a mola acompanha (`.vai` e `.mola`).
  - `cenario-silverbox` (11): falhas correm pela entrada, pelo circuito e pela saída, e a realimentação tracejada
    anda (`.marcha`).
  - `cenario-saturacao` (12): a massa anda e para nas pontas (`.atrito`), e um ponto percorre a curva de saturação.
  - `tarefa` (13): o tempo anda. A curva, as medições e a força rolam para a esquerda; à direita do "agora", a
    mesma curva aparece tracejada, como previsão, e vira medição ao cruzar a linha. A curva é um esboço periódico
    novo (880 de largura, ciclo de 24 s), e os rótulos "posição futura" e "medições, com ruído" mudaram de altura
    para a curva não passar por cima deles.
  - Esboços da força nos slides 10 a 12 (pedido seguinte): os de patamares rolam para a esquerda, com a emenda
    virando mais um degrau; o multisseno rola emendado com a própria cópia espelhada, para não dar salto; o da
    flecha, no Silverbox, é desenhado da esquerda para a direita (`.revela`), para a amplitude crescer na tela.
  Os movimentos das plantas e os sinais são ilustração, não a resposta simulada nem os dados.
- **Os dois fatores de esquecimento no slide do Mamba-3** (`limite-mamba`): a tabela ganhou a linha do tamanho do
  estado (106 números na GRU, 8.192 no Mamba-3) e os dois fatores medidos no modelo treinado no Duffing com ruído
  (uma semente, 10 s de validação): 0,9996 a 1,0000 numa cabeça e 0,88 a 0,92 na outra. Entram como ilustração da
  hipótese, que continua sem teste.
- **Tempo**: a fala soma 13:45 (chegou a 14:00 antes de os slides irem para a reserva; era 10:35 em 06/12). A versão
  publicada (artifact) foi atualizada em 07/12, antes de os três slides do porquê serem refeitos, de a tabela voltar
  (agora em cm) e de H3 virar um slide só.

Teclas: → ou espaço avança, ← volta, N abre as notas de fala, F tela cheia, End vai para a conclusão. No slide da animação (o 14), a
seta passa pelos três atos da animação antes de mudar de slide.

Para ver no computador, sem o claude.ai: servir a pasta `deck/` (por exemplo `python -m http.server 8767` dentro
dela) e abrir `http://localhost:8767/`. Abrir o arquivo direto pelo Explorer não carrega a animação.

Animação do Mamba-1: há um slide oculto, `animacao-mamba1`, logo depois do slide da fase exploratória. Quando a
página existir em `deck/animacao-mamba1.html` (falando com o deck como a `animacao.html` faz), basta apagar o
atributo `hidden` desse slide e ajustar o tempo de fala dele.

Para republicar depois de editar: `publish_files` do servidor de artifacts com o slug da versão atual (acima) e os
arquivos alterados. A versão anterior, pública, não é mais atualizada.
