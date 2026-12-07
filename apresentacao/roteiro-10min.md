# Roteiro de fala: 10 minutos

Apresentação final do TCC, 08/12/2026. Este arquivo é extraído das notas de fala do deck (`deck/index.html`, tecla N). Se o texto mudar lá, gere de novo este arquivo em vez de editar aqui.

Teclas no deck: → ou espaço avança, ← volta, N mostra estas notas, F tela cheia. No slide da animação, a seta passa pelos três atos da animação antes de mudar de slide.

## Tempos

| # | Slide | Tempo | Acumulado | Palavras | Palavras/min |
|---|---|---|---|---|---|
| 1 | Identificação de sistemas dinâmicos com modelos de espaço de estados estruturados (SSMs) | 0:15 | 0:15 | 36 | 144 |
| 2 | O problema: aprender a dinâmica só com dados de entrada e saída | 0:35 | 0:50 | 81 | 139 |
| 3 | Três hipóteses, fixadas antes dos dados | 0:35 | 1:25 | 85 | 146 |
| 4 | O que é uma SSM: um sistema linear em espaço de estados, dentro de uma rede | 0:40 | 2:05 | 94 | 141 |
| 5 | Do S4 ao Mamba-3: três visões do modelo e a seletividade | 0:45 | 2:50 | 96 | 128 |
| 6 | O preditor: como o Mamba-3 foi usado | 0:25 | 3:15 | 59 | 142 |
| 7 | Duffing, sem e com ruído: a mola cúbica, a classe do NARX | 0:25 | 3:40 | 59 | 142 |
| 8 | Silverbox: um circuito real, do tipo Duffing | 0:20 | 4:00 | 42 | 126 |
| 9 | Saturação e atrito: uma não linearidade que não é polinômio | 0:25 | 4:25 | 57 | 137 |
| 10 | A tarefa: prever os próximos 50 passos (2,5 s) | 0:30 | 4:55 | 68 | 136 |
| 11 | Animação: saturação e atrito, patamares (três atos) | 1:30 | 6:25 | 175 | 117 |
| 12 | Teste final: o erro de cada família nos cinco cenários | 0:35 | 7:00 | 76 | 130 |
| 13 | Os vereditos: duas hipóteses sustentadas, a principal refutada | 0:35 | 7:35 | 77 | 132 |
| 14 | H3 refutada: a GRU ficou à frente do Mamba-3 nos cinco cenários | 0:35 | 8:10 | 79 | 135 |
| 15 | Custo: horas para o Mamba-3, minutos para a GRU | 0:30 | 8:40 | 68 | 136 |
| 16 | Depois do teste: quatro perguntas, e o que rodamos para cada uma | 0:35 | 9:15 | 81 | 139 |
| 17 | Testes novos: a mesma ordem, e a diferença já aparece no treino | 0:35 | 9:50 | 77 | 132 |
| 18 | Conclusão | 0:40 | 10:30 | 94 | 141 |
| 19 | Obrigado | 0:05 | 10:35 | 6 | 72 |
| | **Total** | **10:35** | | **1410** | **133** |

O ritmo médio do texto é de cerca de 133 palavras por minuto. Vale ensaiar com cronômetro.

## Fala por slide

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

### 4. O que é uma SSM: um sistema linear em espaço de estados, dentro de uma rede (0:40, até 2:05)

O que é uma SSM. O sistema que queremos identificar é um modelo em espaço de estados, não linear e desconhecido: um estado que evolui com a entrada e gera a saída.

Uma SSM tem a mesma forma, dentro de uma rede, mas com dinâmica linear: o estado anterior passa pela matriz A, soma com a entrada e gera a saída. O estado é grande, sem significado físico, e as matrizes são aprendidas.

O atrativo: o passado fica num estado de tamanho fixo, e o custo de um passo não cresce com o histórico.

### 5. Do S4 ao Mamba-3: três visões do modelo e a seletividade (0:45, até 2:50)

De onde vem o Mamba. O S4, de 2022, é uma SSM linear com parâmetros fixos, que pode ser calculada de três modos. Discretizada, vira uma recorrência, um passo por vez: o modo da inferência. Como os parâmetros não mudam, a mesma conta é uma convolução sobre a sequência inteira: o modo do treino.

O Mamba torna a SSM seletiva: os parâmetros são calculados da entrada a cada passo, e daí vem a não linearidade. O Mamba-3, de 2026, muda a discretização e deixa o estado girar, como um oscilador. É o bloco que usamos.

### 6. O preditor: como o Mamba-3 foi usado (0:25, até 3:15)

O preditor. O Mamba é uma arquitetura de sequências, como a GRU, não um modelo de linguagem. Não mexemos no bloco: uma camada linear recebe a força e a posição, e outra devolve a próxima posição.

O bloco foi reimplementado em PyTorch e conferido com o oficial. A GRU tem quase o mesmo tamanho: cerca de 35 mil parâmetros.

### 7. Duffing, sem e com ruído: a mola cúbica, a classe do NARX (0:25, até 3:40)

São cinco cenários, de três sistemas. Primeiro, o oscilador de Duffing: uma massa com mola cúbica, excitada por patamares de força.

A mola cúbica é um polinômio, a classe do NARX. Sem ruído, é o teste de H2. Com ruído de 2 centímetros, o NARX ajustado pelo erro de um passo sai enviesado: é o primeiro cenário de H3.

### 8. Silverbox: um circuito real, do tipo Duffing (0:20, até 4:00)

O Silverbox é um circuito eletrônico real que se comporta como um Duffing, um benchmark conhecido. É o cenário de H3 com dados reais, com os testes oficiais. O teste em flecha passa da amplitude do treino, o que favorece os polinômios.

### 9. Saturação e atrito: uma não linearidade que não é polinômio (0:25, até 4:25)

O terceiro sistema troca a mola cúbica por uma saturação da força, em 1,5 newton, e um atrito. Não é polinômio: a classe do NARX não tem a estrutura da planta.

Com patamares, é o terceiro cenário de H3. Com um multisseno, que muda a cada amostra como as forças de um MPC, é só descritivo.

### 10. A tarefa: prever os próximos 50 passos (2,5 s) (0:30, até 4:55)

A avaliação é igual para todos. Em cada instante, o modelo recebe as últimas 256 medições, as forças que as produziram e as 50 forças futuras, e simula as 50 posições seguintes, realimentando a própria previsão.

A força futura é dada, e a posição não: é a situação do controle preditivo, em que o controlador propõe forças e pergunta ao modelo o que acontece. A animação mostra isso.

### 11. Animação: saturação e atrito, patamares (três atos) (1:30, até 6:25)

**Ato 1 (20 s).** Este é o cenário de saturação e atrito, com patamares, em 3D. A seta roxa é a força, que muda em patamares e satura. À direita, a posição real e, em cinza, as medições com ruído: é só isso que os modelos veem.

**Ato 2 (40 s), seta para a direita.** Agora o Mamba-3. A cada instante, ele projeta os próximos dois segundos e meio: a curva verde à frente de “agora”. A projeção é refeita a cada passo e melhora conforme o instante se aproxima. A faixa clara vai da menor à maior previsão entre as cinco sementes; não é intervalo de confiança. No 3D, o marcador verde é onde ele previu, dois segundos e meio antes, que a massa estaria agora.

**Ato 3 (30 s), seta para a direita.** Entram a GRU, em azul, e o melhor tradicional, o NARX-SE, em laranja. Embaixo, o erro de cada um: a GRU fica mais perto do zero. Esta trajetória é só uma demonstração, fora das métricas. Agora, os resultados.

### 12. Teste final: o erro de cada família nos cinco cenários (0:35, até 7:00)

O teste final, por família e cenário. No Duffing sem ruído, o NARX completo é quase exato. Com ruído e no Silverbox, o melhor é o NARX-SE. Com saturação e atrito, as redes ficam à frente; com o multisseno, os três NARX divergem. Em todas as colunas, a GRU erra menos que o Mamba-3.

A linha do Mamba-1 é exploratória: uma leitura adicional, em 6 de dezembro, declarada como desvio. Não decide hipótese.

### 13. Os vereditos: duas hipóteses sustentadas, a principal refutada (0:35, até 7:35)

Os vereditos. H1, viabilidade: sustentada. O Mamba-3 errou entre 4 e 7 por cento, abaixo de 10, sem divergir.

H2, limite: sustentada. No Duffing sem ruído, o NARX erra na casa de dez à menos nove metros, contra 1,7 centímetro do Mamba-3, a um custo 163 vezes menor.

H3, a principal: refutada. O Mamba-3 teria de vencer o melhor tradicional e a GRU em um dos três cenários, e não venceu em nenhum.

### 14. H3 refutada: a GRU ficou à frente do Mamba-3 nos cinco cenários (0:35, até 8:10)

Os três cenários de H3. No Duffing com ruído e no Silverbox, o NARX-SE tem o menor erro, a GRU vem perto, e o Mamba-3 fica atrás. Com saturação e atrito, o Mamba-3 vence o NARX-SE, mas perde para a GRU.

Nos cinco cenários, a melhor semente do Mamba-3 errou mais que a pior da GRU. E o tracejado é o ruído de medição, o piso do erro: a GRU já está encostada nele.

### 15. Custo: horas para o Mamba-3, minutos para a GRU (0:30, até 8:40)

O custo. Escolher o Mamba-3 levou de três a quatro horas de GPU por cenário; a GRU, de 20 a 30 minutos; os tradicionais, um a dois minutos de CPU.

A GRU, mesmo sem treinar em paralelo, foi mais rápida: as sequências são curtas, a simulação é sequencial nas duas redes, e o Mamba-3 tem um estado 77 vezes maior e roda numa implementação de referência.

### 16. Depois do teste: quatro perguntas, e o que rodamos para cada uma (0:35, até 9:15)

A leitura do teste deixou quatro perguntas, e um adendo, em commit antes de qualquer dado novo, definiu o que rodar. Não muda os vereditos.

Um: o resultado se repete? Testes novos, lidos uma vez. Dois: vale para a família Mamba? Entrou o Mamba-1, o original. Três: a borda da grade de taxas atrapalhou? Nenhuma escolha mudou. Quatro: 300 épocas foram pouco? Com 600, o Mamba-3 não se aproximou da GRU. E, fora do adendo, os registros de treino.

### 17. Testes novos: a mesma ordem, e a diferença já aparece no treino (0:35, até 9:50)

Nos testes novos, a ordem é a mesma nos quatro cenários: GRU, Mamba-1 e Mamba-3. O Mamba original também fica atrás da GRU.

E os registros de treino mostram onde nasce a diferença: o Mamba-3 erra mais já no treino, em 13 de 13 comparações, e a validação fica perto do treino. É ajuste, não generalização.

A causa, não sabemos. Uma hipótese é a estrutura do bloco neste tamanho, mas ainda não a testamos.

### 18. Conclusão (0:40, até 10:30)

Para concluir. O Mamba-3 é viável para identificar estes sistemas, mas não mostrou vantagem: uma GRU do mesmo tamanho errou menos nos cinco cenários, e um NARX fez melhor quando a não linearidade é polinomial.

O alcance é limitado: sistemas pequenos, com uma entrada e uma saída e memória curta, longe das sequências longas para as quais as SSMs foram propostas. Vale para este recorte, não para SSMs em geral.

Como continuidade: testar a hipótese do bloco, mudando uma peça por vez; estudar plantas com memória longa; e usar o modelo num MPC.

### 19. Obrigado (0:05, até 10:35)

Obrigado. Ficamos à disposição para perguntas.

## Reservas, para as perguntas

Ficam depois da conclusão (seta para a direita). A tecla End volta à conclusão.

### R1. Trabalhos relacionados: o que faltava

Se perguntarem quem já fez algo parecido: o trabalho mais próximo usa o Mamba como preditor num MPC, mas compara só com outras redes e dá ao preditor o estado medido. No Silverbox, as SSMs avaliadas eram lineares por camada. Faltava comparar uma SSM seletiva com os métodos tradicionais, no mesmo protocolo.

### R2. Por que o modelo recebe a força futura

Se perguntarem se dar a força futura é “colar”: não. Num MPC, a força futura é a proposta do controlador; o que ele quer saber do modelo é a posição. A posição futura nunca chega ao modelo, e um teste automático confere isso. E conhecer a força não basta para acertar: o modelo não tem as equações nem a velocidade. O MPC em si não foi implementado.

### R3. Sementes, faixa clara e intervalos de confiança

Se perguntarem sobre a faixa nos gráficos: ela vai do menor ao maior valor entre as cinco sementes, isto é, cinco treinos da mesma rede. Não é intervalo de confiança. Os intervalos de confiança das comparações vêm de um bootstrap pareado por trajetória, que também sorteia as sementes.

### R4. Saturação e atrito (patamares): previsões de 50 passos em três origens do teste final

Três exemplos do teste final da massa-mola com saturação e atrito, com força em patamares, escolhidos pelo erro do Mamba-3: baixo, mediano e alto. A linha escura é a saída sem ruído, e os pontos são as medições. A faixa em volta das redes vai da menor à maior semente; não é intervalo de confiança.

### R5. H3: as diferenças e os intervalos

Os valores que decidem H3. No Duffing com ruído e no Silverbox, as duas diferenças são positivas, com intervalo inteiro acima de zero: o NARX-SE e a GRU erram menos. Na saturação e atrito, o Mamba-3 vence o NARX-SE por quase um centímetro, mas perde para a GRU por 8,9 milímetros. Como a regra exige vencer os dois, não passa em nenhum.

### R6. H3: diferenças pareadas de erro, com os intervalos

A figura das diferenças pareadas. Cada ponto é a diferença de erro entre o Mamba-3 e um competidor, com o intervalo. À direita do zero, o competidor é melhor. Só uma diferença fica à esquerda: o Mamba-3 contra o NARX-SE, na saturação e atrito com patamares.

### R7. Silverbox: os testes oficiais e a literatura

No Silverbox, com os testes oficiais inteiros: o nosso NARX-SE fica perto dos melhores resultados publicados, e a nossa GRU fica abaixo da GRU publicada. O Mamba-3 fica acima das redes recorrentes publicadas. A comparação é aproximada, porque as grades e o ajuste dos modelos publicados são outros.

### R8. Saturação e atrito (patamares), teste novo: todas as famílias e o piso do ruído

Se perguntarem por que os erros parecem todos próximos: o erro é medido contra a medição, que tem 2,5 centímetros de ruído. Esse é o piso. A GRU está em 2,68, quase nele. Contra a posição sem ruído, que só existe porque o cenário é simulado, a GRU erra 0,94 centímetro, e o Mamba-3, 2,52.

### R9. O Mamba-3 foi mal ajustado? O que foi verificado

Se perguntarem se o Mamba-3 foi mal treinado: testamos as duas suspeitas principais. Uma taxa a mais na borda não mudou nenhuma escolha, e o dobro de épocas não aproximou o Mamba-3 da GRU. Os registros de treino mostram que ele já erra mais nos próprios dados de treino. E um erro de implementação é improvável, porque o Mamba-1, que coincide com a referência dos autores, também fica atrás da GRU.

### R10. Os blocos: Mamba-3, Mamba-1 e GRU

Se perguntarem por que o Mamba-1 ficaria à frente do Mamba-3: com o mesmo número de parâmetros, os blocos guardam memória de modos diferentes. O Mamba-3 deste tamanho tem dois fatores de decaimento por passo; o Mamba-1 tem 2.688 estados com decaimento próprio, mais uma convolução. É compatível com os registros de treino, mas é só hipótese: ainda não a testamos.
