# Roteiro de fala

Apresentação final do TCC, 08/12/2026. Este arquivo é extraído das notas de fala do deck (`deck/index.html`, tecla N). Se o texto mudar lá, gere de novo este arquivo em vez de editar aqui.

Teclas no deck: → ou espaço avança, ← volta, N mostra estas notas, F tela cheia. No slide da animação, a seta passa pelos três atos da animação antes de mudar de slide.

## Divisão da fala

| Parte | Quem | Slides | Tempo | Palavras |
|---|---|---|---|---|
| 1 | 1ª pessoa | 1 a 9 | 5:00 | 684 |
| 2 | 2ª pessoa | 10 a 16 | 4:40 | 619 |
| 3 | 3ª pessoa | 17 a 22 | 4:05 | 556 |

Os nomes ficam na constante `QUEM` do script do deck; a parte de cada slide, no `data-quem` da fala.

## Tempos

| # | Slide | Quem | Tempo | Acumulado | Palavras | Palavras/min |
|---|---|---|---|---|---|---|
| 1 | Identificação de sistemas dinâmicos com modelos de espaço de estados estruturados (SSMs) | 1ª pessoa | 0:15 | 0:15 | 36 | 144 |
| 2 | O problema: aprender a dinâmica só com dados de entrada e saída | 1ª pessoa | 0:35 | 0:50 | 81 | 139 |
| 3 | Três hipóteses, fixadas antes dos dados | 1ª pessoa | 0:35 | 1:25 | 85 | 146 |
| 4 | NARX polinomial: a próxima saída é um polinômio das últimas saídas e entradas | 1ª pessoa | 0:35 | 2:00 | 80 | 137 |
| 5 | GRU: uma rede recorrente, com portas que decidem o que o estado guarda | 1ª pessoa | 0:30 | 2:30 | 66 | 132 |
| 6 | O que é uma SSM: um sistema linear em espaço de estados, dentro de uma rede | 1ª pessoa | 0:40 | 3:10 | 94 | 141 |
| 7 | Do S4 ao Mamba-3: três visões do modelo e a seletividade | 1ª pessoa | 0:45 | 3:55 | 96 | 128 |
| 8 | O preditor: como o Mamba-3 foi usado | 1ª pessoa | 0:25 | 4:20 | 59 | 142 |
| 9 | Mamba-3 por dentro: uma projeção linear comanda a memória | 1ª pessoa | 0:40 | 5:00 | 87 | 130 |
| 10 | Duffing, sem e com ruído: a mola cúbica, a classe do NARX | 2ª pessoa | 0:25 | 5:25 | 59 | 142 |
| 11 | Silverbox: um circuito real, do tipo Duffing | 2ª pessoa | 0:20 | 5:45 | 42 | 126 |
| 12 | Saturação e atrito: uma não linearidade que não é polinômio | 2ª pessoa | 0:25 | 6:10 | 57 | 137 |
| 13 | A tarefa: prever os próximos 50 passos (2,5 s) | 2ª pessoa | 0:30 | 6:40 | 68 | 136 |
| 14 | Animação: saturação e atrito, patamares (três atos) | 2ª pessoa | 1:30 | 8:10 | 172 | 115 |
| 15 | Teste final: o erro de cada família nos cinco cenários | 2ª pessoa | 0:50 | 9:00 | 123 | 148 |
| 16 | NARX polinomial: preciso e barato, mas pode divergir | 2ª pessoa | 0:40 | 9:40 | 98 | 147 |
| 17 | GRU: tem a forma da planta; o ponto fraco é a memória longa | 3ª pessoa | 0:40 | 10:20 | 91 | 136 |
| 18 | Mamba-3: não diverge, mas custa mais e ajusta pior que a GRU | 3ª pessoa | 0:45 | 11:05 | 99 | 132 |
| 19 | H3 refutada: a diferença para a GRU não é ruído nem incerteza | 3ª pessoa | 1:00 | 12:05 | 144 | 144 |
| 20 | Qual método usar? Os resultados, lidos como duas decisões | 3ª pessoa | 0:50 | 12:55 | 113 | 136 |
| 21 | Conclusão | 3ª pessoa | 0:45 | 13:40 | 103 | 137 |
| 22 | Obrigado | 3ª pessoa | 0:05 | 13:45 | 6 | 72 |
| | **Total** | | **13:45** | | **1859** | **135** |

O ritmo médio do texto é de cerca de 135 palavras por minuto. Vale ensaiar com cronômetro.

## Fala por slide

**Parte 1: 1ª pessoa**

### 1. Identificação de sistemas dinâmicos com modelos de espaço de estados estruturados (SSMs) (0:15, até 0:15)

Boa tarde. Somos Gustavo, Ian e Vinicius, orientados pelo professor Felipe Pait. O nosso TCC compara o Mamba-3, uma rede de espaço de estados, com a GRU e com métodos tradicionais de identificação de sistemas.

### 2. O problema: aprender a dinâmica só com dados de entrada e saída (0:35, até 0:50)

Identificar um sistema é aprender a dinâmica com dados. Aqui, caixa-preta: o modelo vê a força e a posição medida, com ruído, sem as equações.

Os tradicionais, ARX e NARX, são baratos, mas dependem da estrutura escolhida. As SSMs, como o Mamba, são redes com a estrutura de um sistema em espaço de estados; na literatura consultada, só tinham sido comparadas com outras redes.

Daí a pergunta: uma SSM seletiva supera os tradicionais e uma rede recorrente comum, a GRU?

### 3. Três hipóteses, fixadas antes dos dados (0:35, até 1:25)

Para responder, fixamos três hipóteses antes de qualquer dado.

H1, viabilidade: o Mamba-3 erra no máximo 10 por cento em 50 passos. H2, limite: sem ruído e com a classe certa, o tradicional erra menos e custa ao menos cem vezes menos.

H3, a principal: em pelo menos um de três cenários, com ruído, com dados reais ou não polinomial, o Mamba-3 erra menos que o melhor tradicional e que a GRU. Senão, a tese está refutada, e isso também é um resultado.

### 4. NARX polinomial: a próxima saída é um polinômio das últimas saídas e entradas (0:35, até 2:00)

Os três métodos, um por vez. O NARX escreve a próxima posição como um polinômio das últimas posições e forças: termos como a posição ao cubo, ou a posição vezes a força. Só com os termos de grau um, é o ARX, linear.

Como o modelo é linear nos coeficientes, o ajuste é um problema de mínimos quadrados, resolvido em segundos. Usamos quatro variantes; a última, o NARX-SE, reajusta os coeficientes pelo erro da própria simulação de 50 passos.

### 5. GRU: uma rede recorrente, com portas que decidem o que o estado guarda (0:30, até 2:30)

A GRU é uma rede recorrente. Ela guarda um estado, aqui de 106 números, e a cada passo decide, com portas, quanto do estado manter e quanto trocar por um valor novo.

As portas e o valor novo dependem da entrada e do próprio estado, e passam por funções não lineares. É um modelo em espaço de estados não linear, com a função de transição aprendida.

### 6. O que é uma SSM: um sistema linear em espaço de estados, dentro de uma rede (0:40, até 3:10)

O que é uma SSM. O sistema que queremos identificar é um modelo em espaço de estados, não linear e desconhecido: um estado que evolui com a entrada e gera a saída.

Uma SSM tem a mesma forma, dentro de uma rede, mas com dinâmica linear: o estado anterior passa pela matriz A, soma com a entrada e gera a saída. O estado é grande, sem significado físico, e as matrizes são aprendidas.

O atrativo: o passado fica num estado de tamanho fixo, e o custo de um passo não cresce com o histórico.

### 7. Do S4 ao Mamba-3: três visões do modelo e a seletividade (0:45, até 3:55)

De onde vem o Mamba. O S4, de 2022, é uma SSM linear com parâmetros fixos, que pode ser calculada de três modos. Discretizada, vira uma recorrência, um passo por vez: o modo da inferência. Como os parâmetros não mudam, a mesma conta é uma convolução sobre a sequência inteira: o modo do treino.

O Mamba torna a SSM seletiva: os parâmetros são calculados da entrada a cada passo, e daí vem a não linearidade. O Mamba-3, de 2026, muda a discretização e deixa o estado girar, como um oscilador. É o bloco que usamos.

### 8. O preditor: como o Mamba-3 foi usado (0:25, até 4:20)

O preditor. O Mamba é uma arquitetura de sequências, como a GRU, não um modelo de linguagem. Não mexemos no bloco: uma camada linear recebe a força e a posição, e outra devolve a próxima posição.

O bloco foi reimplementado em PyTorch e conferido com o oficial. A GRU tem quase o mesmo tamanho: cerca de 35 mil parâmetros.

### 9. Mamba-3 por dentro: uma projeção linear comanda a memória (0:40, até 5:00)

E por dentro do bloco. A cada passo, uma única projeção linear transforma os 64 números da entrada em 406: o que escrever na memória, onde escrever, onde ler, quanto esquecer e uma porta de saída.

A memória é a SSM: um estado em duas cabeças, que só sofre contas lineares. Cada cabeça tem um fator de esquecimento entre zero e um, e o estado também pode girar.

Ou seja: um sistema linear cujos coeficientes mudam a cada passo, comandados pela entrada. A não linearidade vem daí.

**Parte 2: 2ª pessoa**

### 10. Duffing, sem e com ruído: a mola cúbica, a classe do NARX (0:25, até 5:25)

São cinco cenários, de três sistemas. Primeiro, o oscilador de Duffing: uma massa com mola cúbica, excitada por patamares de força.

A mola cúbica é um polinômio, a classe do NARX. Sem ruído, é o teste de H2. Com ruído de 2 centímetros, o NARX ajustado pelo erro de um passo sai enviesado: é o primeiro cenário de H3.

### 11. Silverbox: um circuito real, do tipo Duffing (0:20, até 5:45)

O Silverbox é um circuito eletrônico real que se comporta como um Duffing, um benchmark conhecido. É o cenário de H3 com dados reais, com os testes oficiais. O teste em flecha passa da amplitude do treino, o que favorece os polinômios.

### 12. Saturação e atrito: uma não linearidade que não é polinômio (0:25, até 6:10)

O terceiro sistema troca a mola cúbica por uma saturação da força, em 1,5 newton, e um atrito. Não é polinômio: a classe do NARX não tem a estrutura da planta.

Com patamares, é o terceiro cenário de H3. Com um multisseno, que muda a cada amostra como as forças de um MPC, é só descritivo.

### 13. A tarefa: prever os próximos 50 passos (2,5 s) (0:30, até 6:40)

A avaliação é igual para todos. Em cada instante, o modelo recebe as últimas 256 medições, as forças que as produziram e as 50 forças futuras, e simula as 50 posições seguintes, realimentando a própria previsão.

A força futura é dada, e a posição não: é a situação do controle preditivo, em que o controlador propõe forças e pergunta ao modelo o que acontece. A animação mostra isso.

### 14. Animação: saturação e atrito, patamares (três atos) (1:30, até 8:10)

**Ato 1 (20 s).** Este é o cenário de saturação e atrito, com patamares, em 3D. A seta roxa é a força, que muda em patamares e satura. À direita, a posição real e, em cinza, as medições com ruído: é só isso que os modelos veem.

**Ato 2 (40 s), seta para a direita.** Agora o Mamba-3. A cada instante, ele projeta os próximos dois segundos e meio: a curva verde à frente de “agora”. A projeção é refeita a cada passo e melhora conforme o instante se aproxima. A faixa clara vai da menor à maior previsão entre as cinco sementes; não é intervalo de confiança. No 3D, o marcador verde é onde ele previu, dois segundos e meio antes, que a massa estaria agora.

**Ato 3 (30 s), seta para a direita.** Entram a GRU, em azul, e o melhor tradicional, o NARX-SE, em laranja. Embaixo, o erro de cada um: a GRU fica mais perto do zero. Esta trajetória é só uma demonstração, fora das métricas.

### 15. Teste final: o erro de cada família nos cinco cenários (0:50, até 9:00)

O teste final, por família e cenário. A primeira linha é o ruído de medição: é o piso, porque o erro é medido contra a medição. No Duffing com ruído, os melhores estão praticamente nele.

Dois padrões pedem explicação. O primeiro: onde a não linearidade é polinomial, um NARX tem o menor erro; no Duffing sem ruído, é quase exato. Mas quatro células dizem “diverge”: a simulação explodiu.

O segundo: com saturação e atrito, as redes ficam à frente, e, em todas as colunas, a GRU erra menos que o Mamba-3. Nos dois casos, a diferença passa do intervalo de confiança. Os próximos slides explicam os dois.

A linha do Mamba-1 é exploratória: uma leitura adicional do teste. Não decide hipótese.

### 16. NARX polinomial: preciso e barato, mas pode divergir (0:40, até 9:40)

Para explicar esses números, o ponto forte e o ponto fraco de cada método. O NARX: quando a não linearidade é um polinômio, é o mais preciso e o mais barato.

O ponto fraco é a divergência. Na simulação livre, a previsão volta como entrada e entra em termos como o cubo. Um polinômio não tem limite, e, fora da região do treino, o erro pode crescer sem parar.

É raro: três simulações em 2.180 no Duffing com ruído, e uma no multisseno, onde até o NARX ajustado pela simulação divergiu. As redes não divergiram nenhuma vez.

**Parte 3: 3ª pessoa**

### 17. GRU: tem a forma da planta; o ponto fraco é a memória longa (0:40, até 10:20)

A GRU. O ponto forte: ela tem a forma da planta, um espaço de estados não linear, e o problema é pequeno e de memória curta. Foi o melhor ajuste entre as redes, com as cinco sementes quase iguais.

O ponto fraco não apareceu aqui, e vem da literatura: memória longa, de milhares de passos, e treino sequencial, que pesa em sequências longas. Nas nossas, curtas, ela treinou em minutos.

Nos testes, ela só perdeu para o NARX, onde a classe polinomial é a certa, e fora da amplitude do treino.

### 18. Mamba-3: não diverge, mas custa mais e ajusta pior que a GRU (0:45, até 11:05)

O Mamba-3. O ponto forte: não diverge. A memória dele só decai, e a saída é normalizada.

Os pontos fracos são o custo e o desempenho: horas para escolher o modelo, contra minutos da GRU, e erro maior que o dela nos cinco cenários, já no treino.

Por que ajusta pior? Como hipótese: num bloco só, a memória é linear, as portas veem só a amostra atual, e há só dois fatores de esquecimento. No modelo treinado, um quase não esquece, e o outro esquece em poucas amostras. A vantagem prometida, a memória longa, este problema não pede.

### 19. H3 refutada: a diferença para a GRU não é ruído nem incerteza (1:00, até 12:05)

A hipótese principal, H3, pedia que o Mamba-3 vencesse o melhor tradicional e a GRU em ao menos um de três cenários. Não venceu em nenhum. Nos dois primeiros, o NARX-SE tem o menor erro; com saturação e atrito, o Mamba-3 vence o NARX-SE, mas perde para a GRU.

E a diferença não é ruído nem incerteza. O tracejado é o ruído de medição, o piso do erro: todos ficam logo acima dele, e por isso os números parecem próximos. Contra a saída sem ruído, o Mamba-3 erra duas vezes e meia a GRU.

As barras são o intervalo de confiança de cada erro. Nos cenários simulados, os da GRU e do Mamba-3 nem se tocam. No Silverbox se tocam, mas a diferença medida nas mesmas trajetórias, que é a que decide, fica acima de zero nos três.

### 20. Qual método usar? Os resultados, lidos como duas decisões (0:50, até 12:55)

Juntando tudo, lemos os resultados como duas decisões. A primeira: a não linearidade cabe num polinômio? Se cabe, o NARX ajustado pelo erro de simulação é mais preciso e muito mais barato. E, como ele custa um ou dois minutos, dá para testar antes de decidir.

Se não cabe, como na saturação com atrito, vale uma rede, e hoje a escolha é a GRU: não diverge e errou menos que o Mamba-3 em todos os cenários.

A segunda decisão está em aberto: se há problemas, de memória longa ou com muitas entradas e saídas, em que a SSM passa a rede recorrente. Há um indício publicado, mas falta testar no nosso protocolo.

### 21. Conclusão (0:45, até 13:40)

Para concluir. O Mamba-3 é viável para identificar estes sistemas, mas não mostrou vantagem: uma GRU do mesmo tamanho errou menos nos cinco cenários, e um NARX fez melhor quando a não linearidade é polinomial.

O alcance é limitado: sistemas pequenos, com uma entrada e uma saída e memória curta, longe das sequências longas para as quais as SSMs foram propostas. Vale para este recorte, não para SSMs em geral.

Como trabalho futuro: verificar se, em problemas maiores e mais complexos, as SSMs passam a GRU; testar a hipótese do bloco, mudando uma peça por vez; e usar o modelo num MPC.

### 22. Obrigado (0:05, até 13:45)

Obrigado. Ficamos à disposição para perguntas.

## Reservas, para as perguntas

Ficam depois da conclusão (seta para a direita). A tecla End volta à conclusão.

### R1. Os vereditos: duas hipóteses sustentadas, a principal refutada

Os vereditos. H1, viabilidade: sustentada. O Mamba-3 errou entre 4 e 7 por cento, abaixo de 10, sem divergir.

H2, limite: sustentada. No Duffing sem ruído, o NARX erra na casa de dez à menos nove metros, contra 1,7 centímetro do Mamba-3, a um custo 163 vezes menor.

H3, a principal: refutada. O Mamba-3 teria de vencer o melhor tradicional e a GRU em um dos três cenários, e não venceu em nenhum.

### R2. Custo: horas para o Mamba-3, minutos para a GRU

O custo. Escolher o Mamba-3 levou de três a quatro horas de GPU por cenário; a GRU, de 20 a 30 minutos; os tradicionais, um a dois minutos de CPU.

A GRU, mesmo sem treinar em paralelo, foi mais rápida: as sequências são curtas, a simulação é sequencial nas duas redes, e o Mamba-3 tem um estado 77 vezes maior e roda numa implementação de referência.

### R3. Depois do teste: quatro perguntas, e o que rodamos para cada uma

A leitura do teste deixou quatro perguntas, e um adendo, em commit antes de qualquer dado novo, definiu o que rodar. Não muda os vereditos.

Um: o resultado se repete? Testes novos, lidos uma vez. Dois: vale para a família Mamba? Entrou o Mamba-1, o original. Três: a borda da grade de taxas atrapalhou? Nenhuma escolha mudou. Quatro: 300 épocas foram pouco? Com 600, o Mamba-3 não se aproximou da GRU. E, fora do adendo, os registros de treino.

### R4. Testes novos: a mesma ordem, e a diferença já aparece no treino

Nos testes novos, a ordem é a mesma nos quatro cenários: GRU, Mamba-1 e Mamba-3. O Mamba original também fica atrás da GRU.

E os registros de treino mostram onde nasce a diferença: o Mamba-3 erra mais já no treino, em 13 de 13 comparações, e a validação fica perto do treino. É ajuste, não generalização.

A causa, não sabemos. Uma hipótese é a estrutura do bloco neste tamanho, mas ainda não a testamos.

### R5. Trabalhos relacionados: o que faltava

Se perguntarem quem já fez algo parecido: o trabalho mais próximo usa o Mamba como preditor num MPC, mas compara só com outras redes e dá ao preditor o estado medido. No Silverbox, as SSMs avaliadas eram lineares por camada. Faltava comparar uma SSM seletiva com os métodos tradicionais, no mesmo protocolo.

### R6. Por que o modelo recebe a força futura

Se perguntarem se dar a força futura é “colar”: não. Num MPC, a força futura é a proposta do controlador; o que ele quer saber do modelo é a posição. A posição futura nunca chega ao modelo, e um teste automático confere isso. E conhecer a força não basta para acertar: o modelo não tem as equações nem a velocidade. O MPC em si não foi implementado.

### R7. Sementes, faixa clara e intervalos de confiança

Se perguntarem sobre a faixa nos gráficos: ela vai do menor ao maior valor entre as cinco sementes, isto é, cinco treinos da mesma rede. Não é intervalo de confiança. Os intervalos de confiança das comparações vêm de um bootstrap pareado por trajetória, que também sorteia as sementes.

### R8. Saturação e atrito (patamares): previsões de 50 passos em três origens do teste final

Três exemplos do teste final da massa-mola com saturação e atrito, com força em patamares, escolhidos pelo erro do Mamba-3: baixo, mediano e alto. A linha escura é a saída sem ruído, e os pontos são as medições. A faixa em volta das redes vai da menor à maior semente; não é intervalo de confiança.

### R9. H3: as diferenças e os intervalos

Os valores que decidem H3. No Duffing com ruído e no Silverbox, as duas diferenças são positivas, com intervalo inteiro acima de zero: o NARX-SE e a GRU erram menos. Na saturação e atrito, o Mamba-3 vence o NARX-SE por quase um centímetro, mas perde para a GRU por 8,9 milímetros. Como a regra exige vencer os dois, não passa em nenhum.

### R10. H3 refutada: a GRU ficou à frente do Mamba-3 nos cinco cenários

A hipótese principal, H3, pedia que o Mamba-3 vencesse o melhor tradicional e a GRU em ao menos um de três cenários. Não venceu em nenhum. No Duffing com ruído e no Silverbox, o NARX-SE tem o menor erro, a GRU vem perto, e o Mamba-3 fica atrás. Com saturação e atrito, o Mamba-3 vence o NARX-SE, mas perde para a GRU.

Nos cinco cenários, a melhor semente do Mamba-3 errou mais que a pior da GRU. O tracejado é o ruído de medição, o piso do erro: por isso os números parecem próximos. Contra a saída sem ruído, o Mamba-3 erra duas vezes e meia a GRU.

### R11. As diferenças não são empate: nenhum intervalo inclui o zero

E essas diferenças não são empate. Cada ponto é a diferença de erro entre o Mamba-3 e um competidor, com o intervalo de confiança. À direita do zero, o competidor é melhor.

Nenhum intervalo inclui o zero. Só uma diferença fica à esquerda: o Mamba-3 contra o NARX-SE, na saturação e atrito com patamares. Contra a GRU, todas ficam à direita, nos cinco cenários.

### R12. Silverbox: os testes oficiais e a literatura

No Silverbox, com os testes oficiais inteiros: o nosso NARX-SE fica perto dos melhores resultados publicados, e a nossa GRU fica abaixo da GRU publicada. O Mamba-3 fica acima das redes recorrentes publicadas. A comparação é aproximada, porque as grades e o ajuste dos modelos publicados são outros.

### R13. Saturação e atrito (patamares), teste novo: todas as famílias e o piso do ruído

Se perguntarem por que os erros parecem todos próximos: o erro é medido contra a medição, que tem 2,5 centímetros de ruído. Esse é o piso. A GRU está em 2,68, quase nele. Contra a posição sem ruído, que só existe porque o cenário é simulado, a GRU erra 0,94 centímetro, e o Mamba-3, 2,52.

### R14. O Mamba-3 foi mal ajustado? O que foi verificado

Se perguntarem se o Mamba-3 foi mal treinado: testamos as duas suspeitas principais. Uma taxa a mais na borda não mudou nenhuma escolha, e o dobro de épocas não aproximou o Mamba-3 da GRU. Os registros de treino mostram que ele já erra mais nos próprios dados de treino. E um erro de implementação é improvável, porque o Mamba-1, que coincide com a referência dos autores, também fica atrás da GRU.

### R15. Os blocos: Mamba-3, Mamba-1 e GRU

Se perguntarem por que o Mamba-1 ficaria à frente do Mamba-3: com o mesmo número de parâmetros, os blocos guardam memória de modos diferentes. O Mamba-3 deste tamanho tem dois fatores de decaimento por passo; o Mamba-1 tem 2.688 estados com decaimento próprio, mais uma convolução. É compatível com os registros de treino, mas é só hipótese: ainda não a testamos.
