# Relatório final (A3)

`relatorio-3.tex` é o relatório final do TCC, em LaTeX, com a classe, o preâmbulo, a capa e a estrutura do relatório 2.

**Estado em 28/11/2026:** redigido com apoio do assistente, **antes de qualquer leitura de teste final**. As seções de método (2 a 9) estão completas. O resumo e as seções de resultados, discussão e conclusão (10 a 12) são esqueleto: títulos, tabelas e figuras na ordem prevista, sem nenhum número. O que depende de resultado ou de decisão do grupo aparece em vermelho, como `[PENDENTE: ...]`.

**Atualização de 29/11/2026:** com apoio do assistente, ainda **antes de qualquer leitura de teste final**, entraram na seção 10 os números que vêm só da validação (seção "Preenchido em 29/11" abaixo). Nenhum arquivo de `teste-final/` nem `dados-externos/silverbox/convertido/` foi aberto. As tabelas de teste, o veredito, a discussão e a conclusão continuam sem número. Nada foi commitado.

**Atualização de 29/11/2026, depois da Emenda 3:** a Emenda 3 foi aprovada por Vinicius em 29/11, por volta das 9h50, na opção A (`planejamento/pre-registro-a3.md`, seção "Emenda 3 - 29/11/2026", commit `9c23ccf`). Com apoio do assistente, ainda **antes de qualquer leitura de teste final**, o `.tex` passou a dizer o que vale: E008a (confirmatório) e E008b (descritivo) entram; E009 cortado, como limitação declarada; leitura do custo de H2 pela Emenda 3, item 6; Bonferroni sobre três cenários em qualquer caso; análise de sensibilidade não roda. Detalhe na seção "Atualizado depois da Emenda 3" abaixo. Nenhum arquivo de `teste-final/` nem de `dados-externos/silverbox/convertido/` foi aberto, e nenhum resultado do E008 foi lido (a fila v3 ainda roda). Nada foi commitado.

**Atualização de 29/11/2026, depois do congelamento do E008a:** com apoio do assistente, ainda **antes de qualquer leitura de teste final**, entraram os números de validação e de tempo do E008a (seção "Preenchido em 29/11, E008a" abaixo). Seleção lida: `resultados/e008a-selecao-v1.json` (13h26, commit `6c2e4f0`). Nenhum arquivo de `teste-final/` nem de `dados-externos/silverbox/convertido/` foi aberto. O E008b ainda roda na fila v3 e continua pendente. Nada foi commitado.

**Atualização de 29/11/2026, depois da leitura única do teste final:** as cinco leituras rodaram na fila v4 (`resultados/fila-a3-v4/`), das 16h51 às 17h02, depois do commit do portão G4 (`4d8c7a7`), uma por cenário, todas com código 0, "Leitura 1" e nenhum uso anterior (commit G5 `82aab45`; registros de uso `8dc35bd`). Com apoio do assistente, entraram no `.tex` os resultados de teste, o veredito, a discussão, a conclusão, o resumo, a validação e o custo do E008b e o que rodou do E008b no apêndice A.6 (seção "Preenchido em 29/11, depois da leitura do teste final" abaixo). **Veredito, pelos critérios pré-registrados: H1 sustentada; H2 sustentada; H3 não sustentada em nenhum dos três cenários confirmatórios, portanto refutada nos termos do pré-registro.** Os números vêm só das saídas das leituras, em `resultados/e00N-teste-final-v1/` (JSON, CSV e `resumo.md`); nenhum arquivo de `teste-final/` nem de `dados-externos/` foi aberto, nenhum `.pkl` ou `.npz` foi lido, e nada foi relido no teste. Nada foi commitado.

**Atualização de 04/12/2026, fase exploratória (adendo de 02/12):** com apoio do assistente, depois da leitura única dos testes novos (04/12, das 12h10 às 12h18, commit `2ea5c64`), entrou no `.tex` a seção 11, "Análises posteriores ao teste": o que a fase fez e por quê, a execução no PC e no Colab, a validação (Mamba-1 nos cinco cenários, extensões de taxa e treinos de 600 épocas), os testes novos do E005, do E006, do E008a e do E008b, a latência de um passo e as limitações da fase. **Tudo nessa seção é exploratório e descritivo: os vereditos de 29/11 não mudam (H1 e H2 sustentadas, H3 refutada).** Mudaram também o resumo, a discussão (subseção nova 12.7), a conclusão, os trechos que diziam que essas análises ficavam para depois e os apêndices A (subseção nova A.7, o adendo), B e C. Com a seção nova, a Discussão passou a ser a seção 12, e a Conclusão, a 13. Os números vêm só de arquivos já gravados em `resultados/` (JSON e `resumo.md`); nenhum arquivo de `teste-final/`, de `resultados/e00N-teste-novo-dados-v1/` nem de `dados-externos/silverbox/convertido/` foi aberto, nenhum `.npz` ou `.pkl` foi lido, e nenhum teste foi relido. Detalhe na seção "Escrito em 04/12, fase exploratória" abaixo. Entrou em commit local no ramo `a3-ensaios`, sem push.

**Revisão de 04/12/2026, à tarde (registros de treino):** a pedido de Vinicius ("Reescreva o relatório final levando em conta os resultados dos testes"), com apoio do assistente, o `.tex` ganhou a subseção 11.5, "Registros de treino: onde aparece a diferença entre as redes" (`sec:pos-treino`), e o resultado dela foi levado ao resumo, à introdução, à discussão, à conclusão, às limitações e aos trabalhos futuros. **Os vereditos de 29/11 não mudam, e nenhum número já escrito foi alterado.** A análise é descritiva, não estava no adendo de 02/12 e foi feita depois da leitura dos testes novos; usa só os `treino.json` das buscas (fase de validação). Nenhum treino novo rodou, nenhum arquivo de `teste-final/`, de `resultados/e00N-teste-novo-dados-v1/` nem de `dados-externos/silverbox/convertido/` foi aberto, e nenhum `.npz`, `.pkl` ou `.pt` foi lido. As seções de método (2 a 9) ficaram como estavam, a menos de uma remissão na 6.2. Detalhe na seção "Revisão de 04/12: registros de treino" abaixo. Entrou em commit local no ramo `a3-ensaios`, sem push.

**Versão final de 05/12/2026 (sem marcas vermelhas):** a pedido de Vinicius ("Preciso que faça o relatório final atualizado e renderize ele. [...] Se ainda faltar alguma informação, me pergunte"), com apoio de ferramentas de IA, as 19 marcas `\pendente` saíram, com as respostas dele de 05/12:

- **Capa:** datas de entrega (07/12) e de apresentação (08/12) confirmadas no Moodle.
- **Seções 3.1 e A.7:** saíram as frases sobre quem tinha visto o pré-registro e o adendo (pedido dele: não mencionar). Na seção 9, saiu pelo mesmo motivo a frase equivalente da lista de ameaças.
- **Seção 8.3:** o E011 entra.
- **Seção 9 e apêndice B:** o grupo revisou o código, os ensaios e o texto e consultou as referências. A declaração de uso de IA (antigo apêndice B) saiu, a pedido dele; no lugar, a seção 6 diz numa frase que foram usadas ferramentas de IA para auxiliar no desenvolvimento dos códigos de treino, e as outras 13 menções a "com apoio do assistente" viraram "com apoio de ferramentas de IA". Com isso, o antigo apêndice C virou o B.
- **Seções 11.2 e 11.5:** as duas notas foram registradas no adendo (`planejamento/adendo-pos-teste-2026-12-02.md`, seção 7, notas de 05/12/2026, 14h), e o texto passou a citá-las. A.7 diz que o adendo tem quatro notas.
- **Seção 11.7:** saiu o item das unidades do Colab (pedido dele), e em A.7 a frase de que o gasto não foi registrado.
- **Referências:** entraram Levenberg (1944), Marquardt (1963), Cho et al. (2014, GRU), Loshchilov e Hutter (2019, AdamW), Efron (1979) e Efron e Tibshirani (1993); Champneys et al., Bonassi et al. e Beintema et al. ganharam prenomes e veículo (Champneys e Bonassi saíram no *IFAC-PapersOnLine* 58(15), 2024; Beintema, no PMLR 144). Os dados foram conferidos na web em 05/12 (Crossref, ACL Anthology, arXiv, PMLR, Open Library; fontes num comentário depois da bibliografia). O número da série do livro de Efron e Tibshirani não foi confirmado e ficou de fora.
- **Apêndice B (antigo C):** a suíte de testes rodou de novo (contagem no texto).

Nenhum número de resultado mudou, nenhum ensaio rodou, e nenhum teste de modelo foi lido. A suíte de testes automáticos rodou com autorização dele, sabendo que alguns testes do Silverbox abrem o arquivo convertido em `dados-externos/silverbox/convertido/`. Uma cópia do `.tex` anterior ficou no diretório temporário da sessão.

**Versão curta de 05/12/2026 (15 páginas):** a pedido de Vinicius ("70 páginas é loucura. Veja como normalmente um TCC de primeiro semestre é estruturado"), com apoio de ferramentas de IA, o `.tex` foi reescrito na estrutura usual de um trabalho curto: resumo, 1 Introdução, 2 Trabalhos relacionados, 3 Método, 4 Resultados (com a fase exploratória como subseção 4.6), 5 Discussão, 6 Conclusão, referências e um apêndice A de uma página (datas do protocolo e reprodução). A meta escolhida por ele foi de cerca de 20 páginas; o texto ficou com 15.

- **O que saiu do texto:** a descrição item a item do protocolo, das buscas e das escolhas na validação, as tabelas por cenário, os resultados sem ruído e por horizonte, o detalhe da fase exploratória e os antigos apêndices. Esse detalhe continua em `planejamento/pre-registro-a3.md`, no adendo de 02/12 e em `resultados/`, que o texto cita.
- **Números:** nenhum foi recalculado; todos vêm da versão longa e dos arquivos de `resultados/`, com um comentário `% fonte:` perto de cada um. Nenhum arquivo de teste foi aberto.
- **Uso de IA:** ficou uma frase na seção 3.4 (ferramentas de IA para auxiliar no desenvolvimento dos códigos de treino). As outras menções sumiram com as seções cortadas.
- **Versão longa (70 páginas):** no Git, no commit `988457b` (04/12); com as correções de 05/12, só numa cópia fora do repositório (escolha dele), no diretório temporário da sessão.
- **Figuras:** quatro no texto. Duas novas nesta pasta, `teste-novo-redes.pdf` e `registros-treino-redes.pdf`, são cópias sem alteração de `apresentacao/figuras/`.
- **Slides:** os comentários `% fonte:` de `apresentacao/apresentacao.tex` citam seções da versão longa (por exemplo, "seção 11"); para segui-los, usar o commit `988457b`.
- **Compilação local (Tectonic 0.17.0):** 15 páginas, nenhuma referência ou citação indefinida, nenhuma linha além da margem; três avisos de linha frouxa (uma URL da bibliografia e a tabela do apêndice).

**Seção sobre SSMs e sem citar os outros relatórios (05/12/2026, à tarde):** a pedido de Vinicius ("vale uma explicação sobre os SSMs em si, explicando o seu uso de memória e de custo de computação, além de explicar um pouco das visões que ele permite. Além disso, não mencione os outros relatórios"):

- **Seção 2 nova, "Modelos de espaço de estados":** o sistema contínuo e a discretização; as visões contínua, recorrente e convolucional (2.1); a seletividade no Mamba, a visão matricial do Mamba-2 e as três mudanças do Mamba-3 (2.2); memória e custo, com uma tabela comparando *Transformer*, GRU, S4 e Mamba, e um parágrafo sobre o que isso quer dizer nos ensaios deste trabalho (2.3). Os detalhes da implementação vêm do código (`experimentos/mamba3_referencia.py` e `treino_neural_v2.py`), com a fonte em comentários.
- **Referências novas:** Dao e Gu (2024, Mamba-2, ICML) e Vaswani et al. (2017, *Transformer*), conferidas na web em 05/12. São 22 referências.
- **Outros relatórios:** o texto visível não cita mais o relatório 1 nem o 2. O que vinha deles aparece como "ensaios preliminares (E001 a E004)"; saiu o parágrafo das sete mudanças de protocolo, já descritas no método. Os comentários `% fonte:` continuam apontando para `relatorio-2/` quando é de lá que vem a informação; eles não aparecem no PDF.
- **Compilação local:** 17 páginas, nenhuma referência indefinida, nenhuma linha além da margem; três avisos de linha frouxa, todos na bibliografia.

**Seção 2 no molde de Cevaal et al. (05/12/2026, à tarde):** a pedido de Vinicius ("Veja como é feita a introdução sobre os SSMs no paper que vimos sobre aplicação de SSMs em controle"), a seção 2 passou a seguir o caminho do artigo de Cevaal, de Jong e Lazar (arXiv 2604.13857v2, lido em 05/12):

- Abre com a planta como modelo em espaço de estados não linear, contínuo e discretizado (como a seção III do artigo), e só então apresenta a SSM linear, agora com outras letras ($h$ para o estado, $v$ e $s$ para a entrada e a saída da camada), para não confundir com $x$, $u$ e $y$ da planta.
- A subseção 2.3 descreve o bloco Mamba como composição de funções, na notação do artigo (projeções, convolução, SiLU, SSM e porta multiplicativa), e as equações de seleção ($B_k$, $C_k$ e $\Delta_k$ calculados da entrada, com softplus), lidas como portas; acrescenta a equivalência com a porta de uma GRU, do artigo do Mamba, e a observação do artigo de que, para uma entrada fixa, a SSM é um sistema linear variante no tempo.
- Entrou a Figura 1, feita em TikZ, com o preditor e o detalhe do bloco Mamba-3 usado nos ensaios. Os números de canais saem de `experimentos/mamba3_referencia.py` e conferem com a soma de 34.949 parâmetros. O preâmbulo passou a carregar `tikz` (bibliotecas `positioning`, `arrows.meta`, `fit` e `calc`), que está no TeX Live padrão.
- O que o artigo não tem e o pedido anterior pedia (as três visões, a visão matricial do Mamba-2, o Mamba-3 e o custo) ficou.
- **Compilação local:** 19 páginas, nenhuma referência indefinida, nenhuma linha além da margem; três avisos de linha frouxa, todos na bibliografia.

**Revisão de adequação (05/12/2026, à tarde):** a pedido de Vinicius ("pesquise bastante sobre a forma como normalmente são publicados TCCs da Poli (considerando primeiro semestre) e outros artigos sobre SSMs [...] revise o relatório até que fique pronto"), com duas pesquisas na web:

- **TCCs da Poli:** não se achou regra da Poli nem do PTC para o relatório do primeiro semestre; os repositórios de TCCs (BDTA) recusaram acesso automático. As referências encontradas foram o modelo oficial de TCC do PCS no Overleaf (abnTeX2: capa, folha de rosto, resumo e *abstract* com palavras-chave, listas, sumário; Introdução com motivação, objetivos, justificativa e organização; Considerações finais com contribuições e continuidade), o guia de TCC do PQI (2016; relatórios parciais no TCC I; cerca de 20 páginas de texto na modalidade de artigo) e os slides da biblioteca da Poli (ABNT, citação autor-data ou numérica).
- **Artigos de SSMs em identificação** (Bonassi et al. 2024, Champneys et al. 2024, Alonso et al. 2024, Cevaal et al. 2026 e outros): estrutura e tamanho do relatório dentro do usual; fundamentação começando pelo sistema contínuo e pela discretização, com um diagrama do bloco; valores publicados separados dos medidos; número de parâmetros, custo, limitações e declaração de código. Pré-registro e intervalos por *bootstrap* são raros na área e precisam de uma frase de explicação.
- **Mudanças:** capa em página própria, com Universidade de São Paulo, Escola Politécnica, São Paulo e data; página com resumo e *abstract*, cada um com palavras-chave; sumário em página própria, com as referências; numeração romana no pré-texto e arábica a partir da Introdução; na Introdução, a lacuna na literatura e um parágrafo de objetivos (geral e específicos); siglas definidas na primeira ocorrência; uma frase sobre o motivo do pré-registro (seção 4.1); na seção 5.4, o Mamba-3 comparado às SSMs de Bonassi et al. no Silverbox (fora da tabela, porque o teste é definido de outro modo); Conclusão dividida em respostas, contribuições e continuidade.
- **Não adotado nesta revisão:** formatação ABNT completa (fonte 12, espaço 1,5, margens 3 e 2 cm), que dobraria o número de páginas; listas de figuras, tabelas e siglas; ficha catalográfica; departamento e curso na capa; cronograma do segundo semestre. A ABNT completa e as listas entraram depois (bloco seguinte).
- **Compilação local:** 21 páginas (capa, duas páginas de pré-texto e 18 numeradas), nenhuma referência indefinida, nenhuma linha além da margem; três avisos de linha frouxa, todos na bibliografia.

**Formatação ABNT completa (05/12/2026, à noite):** Vinicius escolheu "Adotar ABNT completa". O texto e os números não mudaram; mudou só a forma:

- **Classe:** `abntex2` (NBR 14724), que o Overleaf já tem: A4, margens de 3 cm (superior e esquerda) e 2 cm (inferior e direita), fonte 12 em todo o trabalho (títulos inclusive), espaço 1,5 no texto e simples em legendas, tabelas e referências, recuo de parágrafo de 1,25 cm.
- **Pré-texto, em páginas próprias:** capa (universidade, escola, autores com número USP, título, local e ano); folha de rosto (natureza do trabalho, orientador); resumo e *abstract*, cada um com palavras-chave; lista de ilustrações; lista de tabelas; lista de abreviaturas e siglas (19); sumário. As páginas contam desde a folha de rosto, e o número aparece a partir da Introdução, no canto superior direito.
- **Texto:** as seções viraram capítulos (seções primárias, cada uma em página nova, em maiúsculas e negrito) e as subseções, seções secundárias (NBR 6024); os títulos de parágrafo (`\paragraph`) ficam sem número e fora do sumário.
- **Figuras e tabelas:** título curto em cima, e embaixo "Fonte:" (obrigatória mesmo para produção própria) e "Nota:" com a explicação que antes estava na legenda. Na Tabela 6 (camada A), a fonte cita Champneys et al.
- **Referências:** citação numérica entre parênteses (NBR 10520), numeradas pela ordem da primeira citação (conferido por script: as 22 chaves, na ordem certa). Lista alinhada à esquerda, em espaço simples, com uma linha em branco entre as entradas (NBR 6023). Os trabalhos de evento passaram ao formato de evento (nome em maiúsculas, edição, ano e local, título dos anais em destaque), e as entradas *on-line* ganharam "Acesso em: 5 dez. 2026", a data da conferência na web. Edição e local dos eventos estão num comentário no `.tex`.
- **Apêndice:** ambiente `apendicesenv` ("APÊNDICE A – REGISTRO DO PROTOCOLO E REPRODUÇÃO").
- **Não incluído:** folha de aprovação (só existe depois da banca), ficha catalográfica (só na versão depositada), dedicatória, agradecimentos e epígrafe (opcionais), departamento e curso na capa e cronograma.
- **Compilação local (Tectonic 0.17.0):** 35 páginas (a capa, que não conta; sete páginas de pré-texto, contadas a partir da folha de rosto; e 27 numeradas, da 8 à 34), nenhuma referência indefinida, nenhuma linha além da margem, nenhum aviso de linha frouxa. Duas observações: no abnTeX2 1.9.7, `\imprimirfolhaderosto*` seguido direto de `\begin{resumo}` para a compilação, por isso há um `\cleardoublepage` entre os dois; e, ao renderizar com o poppler, as réguas das tabelas mostram um pontinho na ponta direita, que aparece com a classe `memoir` (base do abnTeX2) e não com a `article`. Conferir os dois pontos na compilação do Overleaf. A versão de 21 páginas, antes da ABNT, ficou numa cópia fora do repositório.

**Ajuste de paginação (06/12/2026):** a pedido de Vinicius ("Avalie novamente e entenda como é feito os TCCs na Poli"), com apoio de ferramentas de IA. O PDF passou de 35 para 33 páginas, só para tirar duas páginas quase vazias (fim do Método e fim da Discussão). Nenhum número mudou.

- **Método:** saíram a frase sobre os arquivos de configuração (4.1) e a da licença dos dados do Silverbox (4.2); "Ambiente" deixou de ser seção e virou título de parágrafo no fim da 4.5, sem a remissão a `requirements-pc.txt`.
- **Discussão:** na 6.3, a frase da hipótese ficou só com "nenhuma ablação foi feita" (o resto já está em Limitações); em Limitações, saiu a frase repetida da taxa na borda, o item "Implementação e procedimento" foi fundido ao item "Redes" (a frase da proteção de procedimento já está na 4.1), e saiu "o que a emenda registra".
- **Pesquisa que embasou:** não há norma de páginas do PTC; PTC3530 avalia "projeto e relatórios de acompanhamento"; monografias finais do PCS (12, de 2020 a 2025) têm de 54 a 96 páginas; as listas de figuras, tabelas e siglas são opcionais nas Diretrizes da Poli, mas 11 das 12 monografias trazem as duas primeiras. As listas e o apêndice ficaram como estavam.
- **Compilação local (Tectonic 0.17.0):** 33 páginas, nenhuma referência indefinida, nenhuma linha além da margem. A versão de 35 páginas ficou em `C:\Users\Vinicius\Projetos\TCC_SSM\relatorio-3-ABNT-35p-2026-12-05.tex` (e `.pdf`), fora do repositório.

**Revisão de redação e de ênfase (06/12/2026, 20h):** a pedido de Vinicius ("garanta que a concordância não fique esquisita e dê prioridade àquilo que de fato importa"), com apoio de ferramentas de IA. Nenhum número mudou, nenhum arquivo de resultado foi aberto, e o PDF continua com 33 páginas.

- **Tempos verbais e concordância:** resultados e vereditos no pretérito em todo o capítulo 5 (antes, 5.2 a 5.4 estavam no presente, e 5.5 e 5.6, no passado); "não diziam se ela tinha", "não trouxe vantagem que justificasse", "mostrou que o Mamba-1 também ficou atrás"; gênero corrigido em "oscilador [...] excitado" e na matriz $A$ ("fixa", "aprendidas").
- **Ênfase:** o resumo abre pela pergunta e fecha pela resposta; o objetivo geral não cita mais o protocolo, e os específicos começam pela comparação; a introdução diz o desfecho (H3 refutada); a Conclusão abre pela resposta, e a contribuição principal passa a ser a comparação e o seu resultado, com o protocolo em segundo.
- **Ordem das seções (a numeração mudou):** no Método, "Protocolo pré-registrado" foi do começo para o fim, e "Ambiente" foi para o fim de "Modelos": 4.1 Cenários, 4.2 Avaliação, 4.3 Modelos, 4.4 Incerteza e critérios de decisão, 4.5 Protocolo pré-registrado. Em Resultados, a seção "Execução" virou o segundo parágrafo de "Erro no teste final": 5.1 Erro no teste final, 5.2 Veredito, 5.3 Silverbox, 5.4 Custo, 5.5 Fase exploratória. Os comentários `fonte` de `apresentacao/deck/index.html` ainda citam a numeração anterior (4.1 a 4.5 e 5.1 a 5.6).
- **Fase exploratória (5.5):** as quatro partes vêm antes do adendo; a frase sobre a antecipação da leitura dos testes novos saiu do texto e ficou só no apêndice A (item 11), que o texto cita; em "Registros de treino", o achado vem antes da ressalva de que a análise não estava no adendo.
- **Afirmações ajustadas:** na 5.1, "a GRU fica perto dele" valia para o E006 e para o E007; agora vale só para o E006 (no E007, 1,07 contra 0,474 mV). Na 5.2, H2 ganhou a justificativa em uma frase (valores da Tabela 5). No resumo, H1 diz "nos quatro cenários em que é decidida".
- **Tabela 4:** o negrito do menor erro, citado na nota, não aparecia (`\textbf{\num{...}}` sem `detect-weight` no siunitx). Entrou a opção e a tabela ganhou `\tabcolsep` de 4,5 pt para caber na margem. No siunitx 3 a opção é aceita como obsoleta; conferir o negrito na compilação do Overleaf.
- **Remissões internas em colchetes:** a pedido de Vinicius ("fica confuso com parênteses"), as 14 remissões a seções, tabelas, figuras e ao apêndice que estavam entre parênteses passaram para colchetes, como em "[seção 4.5]" e "[Tabela 3]". As citações continuam entre parênteses (NBR 10520), e os números de equação também. Remissões no corpo da frase ("na seção 4.2", "A Tabela 4 reúne") ficaram como estavam.
- **Compilação local (Tectonic 0.17.0):** 33 páginas, nenhuma referência indefinida, nenhuma linha além da margem.

**Citações no sistema autor-data (06/12/2026, 20h40):** a pedido de Vinicius ("Acho que pode usar o padrão Autor-data"), com apoio de ferramentas de IA. As citações saíram do sistema numérico e passaram para o autor-data da NBR 10520:2023. Nenhum número mudou, e o PDF continua com 33 páginas.

- **Chamadas:** "(Gu; Dao, 2023)", com todos os autores até três e "*et al.*" a partir de quatro. Quando o autor entra na frase, "Bonassi *et al.* (2024)" e "Cevaal, De Jong e Lazar (2026)". Várias fontes ficam num só parêntese, em ordem alfabética.
- **Lista de referências:** as mesmas 22, agora em ordem alfabética, sem número e alinhadas à esquerda (NBR 6023). A página do Silverbox, que não traz ano, recebeu "[*S. l.*], [20--]".
- **Como está feito:** sem BibTeX. Cada `\bibitem` leva o rótulo "Autor, ano" no argumento opcional; `\cite` imprime o rótulo entre parênteses, e `\citesp`, sem parênteses, para reunir fontes. Uma referência nova precisa do rótulo no `\bibitem` e de entrar na posição alfabética.
- **Tabelas:** na Tabela 1, a citação foi para a segunda linha da célula. Na Tabela 3, as citações do FROLS, da GRU e do AdamW saíram das células: as duas primeiras já estavam no texto, e a do AdamW foi para o parágrafo da busca das redes. As Tabelas 2 e 3 tiveram só as larguras de coluna ajustadas, para compensar as linhas que as citações mais longas acrescentaram ao Método.
- **Texto:** na seção 6.2, "apontada pelos autores do SUBNET nesse *benchmark*" perdeu "nesse *benchmark*" (a frase já começa por "No Silverbox"), para a Discussão não voltar a ter uma página com duas linhas.
- **Nota de rodapé:** a nota com o endereço do repositório não combinava com o sistema numérico; com o autor-data, ela pode ficar.
- **Compilação local (Tectonic 0.17.0):** 33 páginas, nenhuma citação indefinida, nenhuma linha além da margem. A última página da Discussão fica cheia até a última linha: conferir no Overleaf se ela não transborda.

## Compilar no Overleaf

O PC não tem LaTeX.

**Versão curta de 05/12 (ABNT, classe `abntex2`):** enviar `relatorio-3.tex` e, numa pasta `figuras/`, as quatro figuras usadas: `trajetorias-exemplo-E008a.pdf`, `h3-diferencas-pareadas.pdf`, `teste-novo-redes.pdf` e `registros-treino-redes.pdf`. Não há `\input`; a pasta `tabelas/` não é usada. O resto desta seção descreve as versões longas.

1. No Overleaf, criar um projeto vazio e enviar `relatorio-3.tex`. Quando existirem, enviar também as pastas `figuras/` e `tabelas/`.
2. Em *Menu*, escolher o compilador **pdfLaTeX** e `relatorio-3.tex` como documento principal.
3. Compilar duas vezes (sumário e referências cruzadas).

**Compilação local de 30/11/2026.** `relatorio-3.pdf` foi gerado com o Tectonic 0.17.0 (motor XeTeX, sem instalar nada no PC), com apoio do assistente: 51 páginas, nenhuma referência ou citação indefinida, nenhuma linha além da margem. A primeira compilação parou num erro, e a versão compilada tinha defeitos de paginação. As correções mexem só no layout; nenhum texto nem número mudou:

- `\path{...}` dentro da legenda de `tab:res-comp-e005` parava a compilação (o pdfLaTeX também para). Virou `\protect\path{...}`.
- O siunitx agrupava as casas decimais com ponto: 25 números saíam como "0,216.3" no lugar de 0,2163. Entrou `group-digits=integer` no `\sisetup`.
- As Tabelas 17 a 32 iam todas para o fim do documento, porque a Tabela 17, alta e com `[ht]`, não cabia no topo da página e prendia as seguintes. No preâmbulo, os limites de flutuantes foram relaxados (`\topfraction` etc.).
- Dez linhas passavam da margem, a maioria com caminhos longos em `\path`. Entraram `\PassOptionsToPackage{hyphens}{url}` e `\emergencystretch`, e o `\tabcolsep` de `tab:literatura` e de `tab:tempo-redes` ficou menor.

**Compilação local de 04/12/2026.** Com o mesmo Tectonic 0.17.0, depois da seção 11: 66 páginas, nenhum erro, nenhuma referência ou citação indefinida, nenhuma linha além da margem. Os únicos avisos são de linha frouxa (`Underfull \hbox`), em tabelas e referências que já existiam. Entrou um `\clearpage` antes da seção 11, para a Tabela 30 e a Figura 7, dos resultados confirmatórios, não caírem dentro da seção exploratória. Não há pacote, figura nem `\input` novos: as dez tabelas novas usam `tabularx` e `booktabs`, que o preâmbulo já carregava. `relatorio-3.pdf` (fora do Git) foi substituído pela versão de 66 páginas.

**Compilação local de 04/12/2026, depois da revisão.** Com o mesmo Tectonic 0.17.0: 70 páginas, nenhum erro, nenhuma referência ou citação indefinida, nenhuma linha além da margem (`Overfull`: 0). A tabela nova (`tab:pos-treino`, Tabela 40) usa `tabular*` com `\footnotesize` e `\tabcolsep` de 4pt: com `tabularx`, a coluna da taxa ficava estreita e quebrava "3 × 10⁻³" em três linhas. A página da tabela foi olhada no PDF. Com a subseção nova, a latência passou a ser a 11.6 (Tabela 41), e as limitações da fase, a 11.7. `relatorio-3.pdf` (fora do Git) foi substituído pela versão de 70 páginas.

O Overleaf, com pdfLaTeX, continua sendo a verificação final. As fontes são as mesmas (Latin Modern), então a paginação deve ficar muito próxima.

Só usa pacotes do TeX Live padrão, os mesmos do relatório 2. Há sete `\includegraphics` (enviar a pasta `figuras/` junto com o `.tex`): `curvas-validacao-E006.pdf`, que já existia, e, desde a leitura do teste, `rmse-teste-por-familia.pdf`, `rmse-por-horizonte.pdf`, `trajetorias-exemplo-E006.pdf`, `rmse-teste-sem-ruido-por-familia.pdf`, `e007-grupos-amplitude.pdf` e `h3-diferencas-pareadas.pdf`. Não há `\input`: as tabelas de teste foram preenchidas à mão, com `\num`, a partir dos mesmos JSON que geraram `relatorio-3/tabelas/`; a pasta `tabelas/` não precisa ir para o Overleaf. Motivo: as tabelas geradas do H1 e do H3 passam da largura da página (6 e 8 colunas com texto longo), e as demais não têm as colunas nem os rótulos que o texto cita (`tab:res-e005`, `tab:res-e006` etc.). Os números das tabelas geradas foram conferidos com os do `.tex`. Na compilação, conferir a largura das tabelas `tab:res-custo` (agora com oito colunas), `tab:res-escolhas`, `tab:res-veredito` e `tab:res-h3-e008`.

Não entram no texto, mas existem em `figuras/`: `curvas-validacao-E005/E007/E008a/E008b`, `notas-validacao-tradicionais-E00N` e `trajetorias-exemplo-E005/E007/E008a/E008b`. A figura `e009-ruido` foi apagada de propósito (E009 cortado).

## O que está pendente

Para listar: procurar `\pendente` e `\figurapendente` no `.tex`, ou `PENDENTE` no PDF. Em 29/11, depois da leitura do teste final, são **14 marcas `\pendente` no texto e nenhuma figura pendente** (15 até a suíte de testes rodar, às 17h45) (eram 46 e 2 depois do congelamento do E008a, 47 e 2 depois da Emenda 3, 61 e 4 depois do preenchimento com a validação, e 62 e 5 em 28/11). O verificador de sintaxe conta 16 `\pendente`, porque inclui o que fica dentro da definição de `\figurapendente`. Nenhuma das 15 depende do teste:

- **Datas** (2): entrega (07/12) e apresentação (08/12), a confirmar no Moodle (capa).
- **Decisões e informações do grupo** (5): atualizar a frase de que o pré-registro não tinha sido visto pelos outros integrantes e pelo orientador (seção 3.1); confirmar que o E011 entra (seção 8.3); dizer se e como o grupo revisou o código e os ensaios (seção 9); validar a declaração de uso de assistente de IA e dizer o que cada um revisou pessoalmente (apêndice B, 2 marcas).
- **Referências a conferir** (7): GRU, AdamW, Levenberg-Marquardt e *bootstrap* (sem referência no relatório 2 nem no levantamento); prenomes dos autores de Champneys et al., Bonassi et al. e Beintema et al. (o levantamento só traz os sobrenomes). Ver `referencias-a-conferir.md`.
- ~~Suíte de testes~~: resolvida em 29/11 depois das leituras: 189 testes aprovados e 1 pulado (apêndice C). Ficam 14 marcas.

Resolvidas nesta passada: **31 marcas `\pendente` e as 2 `\figurapendente`** (lista na seção seguinte). Conta: 46 − 31 = 15.

**Em 04/12, depois da fase exploratória, são 18 marcas `\pendente` no texto e nenhuma figura pendente:** as 14 de 29/11, que continuam iguais, e 4 novas, todas de decisão ou de informação do Vinicius ou do grupo:

- **Seção 11.2:** o adendo não tem nota datada sobre a antecipação da leitura dos testes novos de 06/12 para 04/12; Vinicius decide se a registra no adendo.
- **Seção 11.6:** ler o saldo de unidades na página do Colab, para registrar o gasto da fase e conferir o teto de 100 unidades do adendo.
- **Apêndice A.7:** atualizar a frase de que o adendo não tinha sido visto pelos outros integrantes nem pelo orientador.
- **Apêndice C:** a suíte de testes inteira não rodou de novo depois da fase exploratória; rodar e registrar a contagem.

**Depois da revisão de 04/12, à tarde, são 19 marcas `\pendente`:** as 18 acima e 1 nova. A marca do saldo do Colab continua igual, agora na seção 11.7 (as limitações da fase mudaram de número).

- **Seção 11.5:** a análise dos registros de treino não está no adendo de 02/12; Vinicius decide se a registra nele, numa nota datada.

## Revisão de 04/12: registros de treino

Fontes: os `treino.json` das seis configurações da grade original (taxas 10⁻³, 3×10⁻³ e 10⁻²; perdas de um e de vários passos), sementes 1 e 2, de `resultados/e00N-mamba3-v1/`, `e00N-mamba1-v1/` e `e00N-gru-v1/` nos cinco cenários (a GRU do E006 está em `e006-gru-v2/`): 180 arquivos. Para os treinos longos, os `treino.json` de `resultados/e006-mamba3-600ep-v1/` e `e007-mamba3-600ep-v1/`. Campos usados: `epocas[].perda_treino`, `normalizacao.y.std`, `melhor_rmse_validacao_m`, `status`, `epocas_executadas` e `melhor_epoca`. Para a descrição dos blocos: `experimentos/mamba3_referencia.py` e `experimentos/mamba1_referencia.py`. Cada número tem `% fonte:` no `.tex`. Valores em mV no E007.

**Medida.** Perda final de um treino: a menor `perda_treino` das dez últimas épocas executadas. Na perda de vários passos, a raiz dela vezes o desvio-padrão da saída no treino dá um RMSE de 50 passos aproximado nos dados de treino, na unidade da saída. A Tabela 40 mostra, por cenário e taxa, a média das sementes 1 e 2 desse RMSE e da nota de validação do mesmo treino.

**O que a análise mostra.** Nas 13 combinações de cenário e taxa em que as seis execuções foram até a época 300, o RMSE de treino do Mamba-3 é maior que o do Mamba-1 e que o da GRU, e a nota de validação fica perto do RMSE de treino (razão de 0,95 a 1,2 fora do E005; de 1,33 a 1,76 no E005). A ordem GRU, Mamba-1 e Mamba-3 já está no ajuste aos dados de treino: a diferença não é de generalização. Com 600 épocas, o ajuste do Mamba-3 melhora, mas não alcança a GRU. A causa não foi identificada; a diferença de estrutura entre os blocos (duas cabeças, com um decaimento cada, no Mamba-3 deste tamanho; 2.688 estados com taxa própria e uma convolução de 4 amostras no Mamba-1) é hipótese, sem ablação.

| Onde no `.tex` | O que mudou |
|---|---|
| Cabeçalho e resumo | nota da revisão; uma frase no fim do resumo sobre os registros de treino |
| Seção 1.1 | data da revisão; parágrafo novo, "O resultado, em resumo" |
| Seção 6.2 (`sec:arquiteturas`) | remissão: os hiperparâmetros do bloco não entram na busca; diferenças entre os blocos na 11.5 |
| 11.1 (`sec:pos-oque`) | aviso de que a análise dos registros de treino não estava no adendo |
| 11.5 (`sec:pos-treino`), nova | medida; Tabela 40; leitura da perda de vários passos, da de um passo e dos treinos de 600 épocas; o que a análise mostra e o que não mostra; diferenças entre os blocos e a hipótese |
| 11.7 (`sec:pos-limitacoes`) | item novo sobre a análise; "arquitetura e tamanho" virou "tamanho das redes e hiperparâmetros dos blocos" |
| Discussão 12.1, 12.3 e 12.5 | os testes novos repetem o quadro da GRU e o do E008; estado das quatro hipóteses de 29/11 |
| Discussão 12.7 (`sec:disc-pos-teste`) | três parágrafos novos: a diferença já aparece no ajuste; por que o Mamba-1 pode ficar à frente do Mamba-3; o que foi conferido |
| Conclusão (seção 13) | "Depois do teste", "Alcance", um item em "o trabalho entrega" e as ablações dos blocos em trabalhos futuros |

**Como os números foram conferidos.** As linhas da Tabela 40 foram geradas por script a partir dos `treino.json`, com quatro algarismos significativos. Um segundo script refaz as contas e confere a subseção 11.5: as 15 linhas da tabela, as contagens (88 de 90 treinos até a época 300; 13 combinações comparáveis; 11, 1 e 1 na comparação entre Mamba-1 e GRU; 13 de 15 e 26 de 28 nas perdas finais), as faixas das razões, os números do E005 com a perda de um passo, os dos treinos de 600 épocas e a aritmética dos blocos; no fim, verifica que não sobra `\num` nem `\SI` da subseção sem conferência. Resultado: 51 conferências certas, nenhum erro. Os números citados fora da 11.5 (na 12.7 e na conclusão) repetem os dela ou os de tabelas que já existiam. Os scripts (`perda_treino.py`, `tabela_treino.py` e `confere_treino.py`) ficaram fora do repositório, no diretório temporário da sessão.

**Ressalvas.**

- A análise é posterior à leitura dos testes novos e não estava no adendo (marca `\pendente` na 11.5).
- Usa duas sementes por configuração e não tem intervalo de confiança.
- O RMSE de treino é aproximado: a perda é a média dos lotes de uma época, com os pesos ainda mudando; as origens de treino são tomadas a cada 64 amostras, e as de validação, a cada 16; a nota de validação é a do melhor ponto.
- Duas das 15 combinações da perda de vários passos ficam fora das contas: Mamba-3 do E006 com taxa 10⁻² (semente 1, perda não finita na época 124) e Mamba-1 do E008b com taxa 10⁻² (semente 2, parada pela validação na época 150).
- Na perda de um passo, os treinos param em épocas diferentes, e seis do Mamba-1 foram cortados pelo teto de tempo.
- A análise não separa a capacidade do bloco da dificuldade de otimizá-lo. Nenhuma ablação foi feita; testar a hipótese exige treinos novos e, para valer como teste, dados de teste novos.
- A suíte de testes não rodou nesta passada (nenhum código mudou), e a compilação no Overleaf continua por fazer.

## Escrito em 04/12, fase exploratória (adendo de 02/12)

Fontes: `planejamento/adendo-pos-teste-2026-12-02.md`; as seleções pós-teste (`resultados/e00N-selecao-pos-teste-v1.json`, cinco cenários); as buscas, as extensões e os treinos longos (`selecao-validacao.json` e `treinos/*/*/treino.json` de `resultados/e00N-mamba1-v1/`, `e00N-mamba3-taxa-v1/`, `e00N-gru-taxa-v1/`, `e00N-mamba3-600ep-v1/` e `e00N-gru-600ep-v1/`, mais as buscas originais das redes para as notas de 300 épocas); as saídas das quatro leituras, em `resultados/e005-`, `e006-`, `e008a-` e `e008b-teste-novo-leitura-v1/` (`intervalos-bootstrap.json`, `avaliacao-teste-novo.json`, `replicacao.json`, `execucao.json`, `ensaio-validacao.json` e `uso-teste-novo.jsonl`); `resultados/latencia-pos-teste-v1/e00N/latencia.json`; `resultados/mamba1-referencia-oficial-v1/resumo.md`; `resultados/colab-pos-teste-v1/registro.md`; `resultados/fila-pos-teste-v1/estado.jsonl`; para a comparação com 29/11, `intervalos-bootstrap.json`, `h1.json` e `avaliacao-teste-final.json` de `resultados/e00N-teste-final-v1/`; `git log` de 02/12 a 04/12. Os `simulacoes.npz` das leituras não foram abertos. Cada número tem `% fonte:` no `.tex`. Valores em mV no E007.

| Onde no `.tex` | O que entrou |
|---|---|
| Seção 11, abertura e 11.1 (`sec:pos-teste`, `sec:pos-oque`) | natureza exploratória da fase; as quatro perguntas do adendo; Tabela 31, com os itens da fase; Mamba-1 (arquitetura, 34.945 parâmetros, conferência com o módulo oficial); regra da extensão de taxa; treinos de 600 épocas; testes novos e regras da leitura única |
| 11.2 (`sec:pos-execucao`) | aprovação do adendo e commits; fila do PC; Colab (quedas, retomada em dobro, L4 e T4); seleções pós-teste; leitura de 04/12 e registros de uso |
| 11.3 (`sec:pos-validacao`) | Tabelas 32 a 34: notas de validação das seleções pós-teste nos cinco cenários, as nove extensões de taxa (nenhuma mudou a escolha) e os treinos de 600 épocas |
| 11.4 (`sec:pos-teste-novo`) | Tabelas 35 a 39: RMSE de 50 passos com intervalo de 95 % por família nos quatro testes novos; comparações pareadas; replicação das contas de H1, do sinal de H2 e da regra de H3 ao lado dos valores de 29/11; horizonte até 200 passos; divergência dos NARX no E006 e no E008b |
| 11.5 (`sec:pos-latencia`) | Tabela 40: latência com lote 1, na CPU e na GPU, com a ressalva das implementações de referência |
| 11.6 (`sec:pos-limitacoes`) | dez limitações da fase |
| Resumo e seções 1, 6.7, 9 e 10.8 | remissões à seção 11; o que antes ficava para depois agora aponta para ela |
| Discussão (seção 12) | das quatro hipóteses para a desvantagem do Mamba-3, duas foram examinadas, sem apoio, e duas continuam sem exame; subseção nova 12.7; latência e limitações atualizadas |
| Conclusão (seção 13) | parágrafo "Depois do teste"; item novo em "o trabalho entrega"; trabalhos futuros |
| Apêndices A.7 (`sec:adendo`), B e C | decisões 1 a 9 do adendo e as duas notas de 03/12; modelos e apoio do assistente na fase; quatro linhas novas na tabela de código e os dez arquivos novos de `experimentos/` |

**Como os números foram conferidos.** Os corpos das dez tabelas novas foram gerados por script a partir dos JSON, com quatro algarismos significativos, e colados no `.tex`. Os números do texto corrido foram conferidos por um segundo script, que lê os mesmos arquivos e compara cada número escrito com o valor da fonte, arredondado para as casas com que aparece no texto. O mesmo script confere as afirmações de ordem, de sinal e de rótulo (por exemplo, "a mesma ordem das sete famílias de 29/11" e "o mesmo rótulo em 50 e em 200 passos"), as contagens, os horários e as máquinas, e lista os números do texto que ficaram sem conferência. Resultado final: 918 conferências certas, nenhum erro e nenhum número sem conferência. Na primeira passada, o script achou um erro de arredondamento (1,120 mV no lugar de 1,119 mV, na validação do E007), corrigido. A revisão do PDF achou ainda uma legenda imprecisa na Tabela 38 e duas frases que afirmavam mais do que foi medido (GPU com lote 1; treinos em GPUs diferentes), também corrigidas. Nenhum arredondamento muda rótulo, sinal nem veredito. Os scripts ficaram fora do repositório, no diretório temporário da sessão, como o verificador de sintaxe.

**O que não foi possível verificar.**

- O gasto de unidades do Colab: o saldo depois da fase não foi lido (marca `\pendente` na seção 11.6).
- A suíte de testes depois da fase: não rodou nesta passada, porque inclui os testes do Silverbox, e esta redação não abriu `dados-externos/silverbox/convertido/`. A mensagem do commit `91fdd06` registra 52 testes aprovados, sem dizer os módulos (marca `\pendente` no apêndice C).
- Os horários do Colab e as decisões de 03/12 foram copiados de `resultados/colab-pos-teste-v1/registro.md` e do adendo, sem outra fonte para cruzar.
- A compilação no Overleaf com pdfLaTeX: a local usa o motor XeTeX do Tectonic.

## Preenchido em 29/11, depois da leitura do teste final

Fontes: as saídas das cinco leituras, em `resultados/e005-teste-final-v1/`, `e006-`, `e007-`, `e008a-` e `e008b-teste-final-v1/` (`resumo.md`, `h1.json`, `intervalos-bootstrap.json`, `metricas-teste-final.csv`, `metricas-teste-final-sem-ruido.csv`, `execucao.json`, `ensaio-antes-do-teste.json`, `uso-teste-final.json`, `avaliacao-teste-final.json` para parâmetros, divergência e tempo de simulação, e, no E007, `camada-a.json` e `grupos-amplitude.json`); `resultados/fila-a3-v4/estado.jsonl`; a validação e o custo do E008b (`resultados/e008b-selecao-v1.json`, `selecao-validacao.json` de `e008b-tradicionais-v1/`, `e008b-gru-v1/` e `e008b-mamba3-v1/`, `resultados/fila-a3-v3/estado.jsonl`, `resultados/e010-registros-e008b-v1/custo-registros.json`); `resultados/e010-medicoes-e005-v1/custo-medicoes.json` (carga inicial da GPU); `git log` e `git show 82aab45`. Os intervalos de H3 dos cenários confirmatórios são os de 98,33 % (`intervalos-bootstrap.json`, chave `h3`), e não os de 95 % da tabela de comparações do `resumo.md`. Cada número tem `% fonte:` no `.tex`. Valores em mV no E007 (fator 1000 de `units.report_factor`).

| Onde no `.tex` | O que entrou |
|---|---|
| Cabeçalho, resumo e seção 1.1 (1 marca) | data desta passada; resumo de um parágrafo com protocolo, cenários e veredito |
| Seção 3.8 (2 marcas) | versão de `avaliar_teste_final.py` usada na leitura (hash `0da7084b972d`, o das seleções, commit `719a8ad`), ensaio antes do teste (15 membros por cenário, diferença relativa nula), simulações gravadas; uma leitura por cenário, sem segunda leitura |
| Seção 6.7 (1 marca) | a leitura do E006 usou `e006-selecao-v1.json`, com as sete famílias |
| Seção 10 (abertura, 1 marca) | nomes das pastas de leitura; tabelas preenchidas à mão a partir dos mesmos arquivos das geradas |
| Tabela `tab:res-execucao` e seção 10.1 (3 marcas) | linha do E008b (congelada às 16h49, SHA-256 LF `14a596bbc09a`, ocorrências); coluna da leitura (data, uso 1) nos cinco cenários; parágrafo da fila v3 do E008b e itens "Redes no E008b" e "Tradicionais no E008b"; parágrafo "Leitura do teste final" (fila v4, tempos, commits G4, G5 e de uso, divergências no teste); parágrafo sobre o script de figuras depois da leitura (só rótulos mudaram) |
| Tabela `tab:res-escolhas` e texto (1 marca) | coluna E008b (com a marca nova §, teto de 50 termos); notas da etapa 1 e por semente do E008b |
| Seção 10.3, E005 (2 marcas e 1 figura) | `tab:res-e005` (parâmetros e RMSE de 1, 10 e 50 passos); `tab:res-comp-e005` (duas pré-registradas e três descritivas); texto de H2 e H1; figuras `fig:rmse-familias` (nova) e `fig:horizonte` |
| Seção 10.4, E006 (2 marcas e 1 figura) | `tab:res-e006`, `tab:res-h3-e006` (98,33 %); divergência do NARX completo; texto de H3 e H1; figuras `fig:simulacao` e `fig:rmse-sem-ruido` (nova) |
| Seção 10.5, E007 (3 marcas) | `tab:res-camada-a`, `tab:res-camada-b` (com as diferenças de 98,33 %), `tab:res-grupos`; verificação do carregador pelo ARX; figura `fig:grupos` (nova) |
| Seção 10.6, E008 (1 marca) | validação do E008b; tabelas novas `tab:res-e008a`, `tab:res-e008b` e `tab:res-h3-e008`; texto do E008a (H3 e H1) e do E008b (descritivo, divergências) |
| Tabela `tab:res-custo` e seção 10.7 (2 marcas) | coluna E008b; coluna de simulação no teste por membro; texto do custo do E008b (razão 91,5, descritiva) e da simulação; carga inicial da GPU na medição dedicada |
| Tabela `tab:res-veredito` e seção 10.8 (1 marca) | vereditos de H1, H2 e H3 com os valores que decidem; texto do veredito; figura `fig:h3` (nova) |
| Seções 11.1 a 11.6 (6 marcas) | leitura da tese, comparação com o relatório 2, Mamba-3 contra GRU (hipóteses não testadas, ditas como tais), Silverbox e literatura, não linearidade não polinomial, custo |
| Seção 11.7 (1 marca) | limitações da validação atualizadas com o E008b; lista nova do que o teste mostrou (divergências, semente 5 do Mamba-3 no E005 acima de 10 %, semente 2 na camada A, nenhuma segunda leitura, GPU não livre na medição dedicada, um único PC) |
| Seção 12 (3 marcas) | respostas às hipóteses e alcance; entregas (Mamba-3 no Silverbox, dito como primeira avaliação nas fontes consultadas; resultado negativo pré-registrado); trabalhos futuros sugeridos pelos resultados |
| Apêndice A.6 (1 marca) | o que rodou do E008b até o encerramento, commit G4, leituras e commit G5 |

Observações desta passada:

- O relógio do Mamba-3 no E005 é de 11.336,47 s (`resultados/e010-registros-e005-v1/custo-registros.json`), arredondado para 11.336 s no `.tex`, como já estava.
- A figura `rmse-por-horizonte.pdf` mostra o RMSE de trajetória em 1, 10 e 50 passos (de `intervalos-bootstrap.json`), e não o erro em cada passo de 1 a 50 que o esqueleto previa (`rmse_curve`); a legenda descreve o que a figura mostra.
- No E008b, a razão de custo entre o Mamba-3 e a execução tradicional inteira é de 91,5, abaixo de 100; é descritiva, porque H2 vale só no E005.
- Os números de validação do E008b foram lidos depois da leitura do teste, a partir da seleção congelada antes dela (commit `4d8c7a7`).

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
| 10 a 12, partes de teste (29/11, depois da leitura) | saídas das leituras em `resultados/e00N-teste-final-v1/` (JSON, CSV e `resumo.md`; nenhum `.pkl` ou `.npz`), `resultados/fila-a3-v4/estado.jsonl`, validação e custo do E008b, `git log` (seção "Preenchido em 29/11, depois da leitura do teste final") |
| 11 (análises posteriores ao teste, 04/12) e o que dela vai para o resumo, a discussão e a conclusão | seleções pós-teste, buscas, extensões e treinos longos, saídas das leituras dos testes novos, latência, conferência do Mamba-1, registro do Colab, fila pós-teste, adendo e `git log` (seção "Escrito em 04/12, fase exploratória") |
| Apêndice A | `pre-registro-a3.md` (decisões, seção 12, Emendas 1, 2 e 3, seção 11); `proposta-emenda-3-2026-11-28.md` (opções e estimativa de tempo de 29/11, 6h40); `roteiro-ondas-3-a-5-2026-11-28.md`; `git log` (`9c23ccf`); `resultados/fila-a3-v3/estado.jsonl` |
| Apêndice A.7 (adendo) | `planejamento/adendo-pos-teste-2026-12-02.md` (decisões 1 a 9, seções 6 e 7); `git log` (`91fdd06`) |

Desde 04/12, a Discussão é a seção 12, e a Conclusão, a 13. As linhas "10 e 11" e "10 a 12" da tabela foram escritas em 29/11 e usam a numeração daquela data (Resultados 10, Discussão 11, Conclusão 12).

Os registros e propostas citados estão em `planejamento/`.

Pastas usadas no texto, com os nomes do roteiro de 28/11 (N = 5, 6 ou 7). Em 29/11 foram conferidas as de validação e, depois da leitura, as de teste final:

| No texto | O que é | Conferido em 29/11 |
|---|---|---|
| `resultados/e00N-dados-v1/` | dados do cenário (no E007, `dados-externos/silverbox/e007/`) | existem (conteúdo de `teste-final/` não aberto) |
| `resultados/e00N-tradicionais-v1/` | saída de `experimento_tradicionais_v2.py` | existem |
| `resultados/e00N-gru-v1/`, `resultados/e00N-mamba3-v1/` | saídas de `experimento_neural_v2.py` | existem, com uma exceção: a GRU do E006 está em `resultados/e006-gru-v2/`; `e006-gru-v1/` só registra a largada que falhou |
| `resultados/e00N-selecao-v1.json` | seleção congelada (`congelar_selecao_v2.py`) | existem, em commit (`0a5cde4`) |
| `resultados/e00N-teste-final-v1/` | leitura única do teste (`avaliar_teste_final.py`) | existem para E005, E006, E007, E008a e E008b (fila v4, 16h51 a 17h02 de 29/11; commit `82aab45`); estado e previsões do E007 fora do Git |
| `resultados/e010-registros-e00N-v1/` | `custo_e010.py registros` | existem para E005, E006 e E007, para o E008a (13h28) e para o E008b (16h50, `e010-registros-e008b-v1/`, no commit `4d8c7a7`) |
| `resultados/e010-medicoes-e00N-v1/` | `custo_e010.py medir` | E005 completo e usado; E006 e E007 gravados durante o preenchimento, ainda não usados |
| `resultados/e008a-*` e `resultados/e008b-*` (`-dados-v1/`, `-tradicionais-v1/`, `-gru-v1/`, `-mamba3-v1/`, `-selecao-v1.json`) | E008, com os nomes da fila v3 (`resultados/fila-a3-v3/fila.txt`) | dados gerados às 9h54 de 29/11 (só a data do manifesto foi lida); E008a com tradicionais, redes e seleção congelada (13h26, commit `6c2e4f0`); E008b com tradicionais, redes e seleção congelada (16h49, commit `4d8c7a7`); leituras em `e008a-teste-final-v1/` e `e008b-teste-final-v1/` |
| E009 | cortado (Emenda 3, item 3) | nenhuma pasta |
| `resultados/e00N-teste-novo-dados-v1/` | testes novos do E005, do E006, do E008a e do E008b (`teste_novo_pos_teste.py`) | conferido em 04/12: existem (commit `6557629`, de 02/12); conteúdo não aberto na redação |
| `resultados/e00N-mamba1-v1/`, `e00N-mamba3-taxa-v1/`, `e00N-gru-taxa-v1/`, `e00N-mamba3-600ep-v1/`, `e00N-gru-600ep-v1/` | buscas do Mamba-1, extensões de taxa e treinos de 600 épocas (`experimento_pos_teste.py`) | conferido em 04/12: Mamba-1 nos cinco cenários; extensões do Mamba-3 no E005, no E007 e no E008a e da GRU no E006 e no E008b; 600 épocas das duas redes no E006 e no E007 |
| `resultados/e00N-selecao-pos-teste-v1.json` | seleção pós-teste (`congelar_pos_teste.py`) | conferido em 04/12: existem para os cinco cenários, em commit (`c29f2b0`) |
| `resultados/e00N-teste-novo-leitura-v1/` | leitura única dos testes novos (`teste_novo_pos_teste.py`) | conferido em 04/12: existem para E005, E006, E008a e E008b (04/12, 12h10 a 12h18; commit `2ea5c64`); `simulacoes.npz` fora do Git |
| `resultados/latencia-pos-teste-v1/` | latência de um passo (`teste_novo_pos_teste.py`) | conferido em 04/12: existe, com os cinco cenários (03/12, 22h17 a 22h20; commit `a02e9bb`) |

## Checagem de sintaxe

Sem LaTeX no PC, a sintaxe foi conferida por um script Python no diretório temporário do sistema (fora do repositório): ambientes `\begin`/`\end` em ordem, chaves, células por linha em cada tabela (pela especificação de colunas e `\multicolumn`), todo `\ref` com `\label`, todo `\cite` com `\bibitem`, `_`, `#`, `^` e `&` fora do lugar, `%` no meio de linha, aspas duplas (atalho do babel), caracteres fora do conjunto seguro do pdfLaTeX, espaços e acentos em `\path` e `\pendente` sem `\protect` em legendas. O script foi testado com erros injetados. Resultado em 28/11: nenhum problema. Em 29/11, depois do preenchimento com a validação, o mesmo script (`checar_latex.py`, no diretório temporário da sessão) rodou de novo: 98 `\begin` e 98 `\end`, 31 tabelas sem erro de células, nenhum problema. Em 29/11, depois da Emenda 3, rodou de novo: 93 `\begin` e 93 `\end`, 29 tabelas sem erro de células, nenhum `\ref` sem `\label`, 48 `\pendente` (com o da definição), nenhum problema. Em 29/11, depois do preenchimento do E008a: 94 `\begin` e 94 `\end`, chaves 1.688 e 1.688, 29 tabelas sem erro de células, nenhum `\ref` sem `\label`, 47 `\pendente` (com o da definição), nenhum problema. Em 29/11, depois da leitura do teste final: 3.038 linhas, 106 `\begin` e 106 `\end` (7 figuras, 32 tabelas), chaves 2.247 e 2.247, as 32 tabelas sem erro de células, 88 rótulos e 128 referências, nenhum `\ref` sem `\label`, 24 citações e nenhum `\bibitem` sem citação, 16 `\pendente` (com o da definição), nenhum problema. A compilação no Overleaf continua sendo a verificação final; conferir nela a largura das tabelas `tab:res-escolhas` (seis colunas de texto), `tab:res-custo` (oito colunas), `tab:res-veredito` e `tab:res-h3-e008`, e a posição das sete figuras.

Em 04/12, depois da seção da fase exploratória, a conferência foi a compilação local com o Tectonic (seção "Compilar no Overleaf"), sem erro e sem referência indefinida, mais uma contagem por script: 3.931 linhas, 129 `\begin` e 129 `\end` (7 figuras, 42 tabelas), chaves 3.327 e 3.327, 107 rótulos e 192 referências, nenhum `\ref` sem `\label`, 27 citações, nenhum `\cite` sem `\bibitem` e nenhum `\bibitem` sem citação, 19 `\pendente` fora de comentários (as 18 do texto e a da definição de `\figurapendente`). O `checar_latex.py` de 29/11 não rodou de novo.
