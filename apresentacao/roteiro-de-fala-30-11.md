# Roteiro de fala: apresentação final do TCC

**Situação:** rascunho de 29/11/2026, preparado com apoio do assistente depois da leitura única do teste final. Ainda não foi ensaiado nem revisto pelo grupo.
**Apresentação:** terça, 08/12/2026, com 15 min de fala e 5 min de perguntas. Horário e local: **confirmar no Moodle**.
**Fonte do texto:** as notas `\note{...}` de [apresentacao.tex](apresentacao.tex), copiadas para cá em 29/11. Se os dois divergirem, vale o `.tex`. Os números vêm de `relatorio-3/relatorio-3.tex` e de `vault/01 Projeto/Resultados e vereditos.md`; a fonte de cada um está num comentário do `.tex`.

## Tempo

São cerca de 1.800 palavras de fala em 14 min 40 s, ou uns 123 palavras por minuto, o que deixa uns 20 s de folga. Os slides de figura (H3 e Panorama) estão mais lentos porque é preciso apontar para o gráfico. Se o ensaio passar de 15 min, os primeiros candidatos a corte são o último parágrafo do slide 4 e o slide 10, que pode virar só uma frase.

| Slide | Assunto | Tempo |
|---:|---|---:|
| 1 | Capa | 0 min 30 s |
| 2 | O problema e a pergunta | 1 min 15 s |
| 3 | Tese em três hipóteses | 1 min 25 s |
| 4 | Famílias comparadas | 1 min 10 s |
| 5 | Cenários | 1 min 00 s |
| 6 | Protocolo | 1 min 25 s |
| 7 | H1: sustentada | 0 min 50 s |
| 8 | H2: sustentada | 1 min 00 s |
| 9 | H3: refutada | 1 min 40 s |
| 10 | Panorama de todas as famílias | 1 min 00 s |
| 11 | O que os dados mostram | 1 min 20 s |
| 12 | Limitações | 1 min 05 s |
| 13 | Conclusão | 1 min 00 s |
| | **Total** | **14 min 40 s** |

**Quem fala cada parte:** pendente, decisão do grupo. Uma divisão possível, com tempos parecidos, é 1 a 5 (5 min 20 s), 6 a 9 (4 min 55 s) e 10 a 13 (4 min 25 s).

## Texto por slide

### Slide 1. Capa (0 min 30 s)

Boa tarde. Somos [nomes]. O nosso TCC compara uma rede de espaço de estados estruturada, o Mamba-3, com uma rede recorrente comum, a GRU, e com quatro famílias tradicionais de identificação de sistemas, numa tarefa só: prever 50 passos à frente por simulação livre. Já adianto o resultado principal: a hipótese central do trabalho foi refutada, e vamos mostrar como chegamos a isso.

### Slide 2. O problema e a pergunta (1 min 15 s)

O trabalho trata de identificação caixa-preta: temos só a entrada e a saída medidas de um sistema dinâmico e queremos um modelo que preveja a saída. A motivação é o controle preditivo, o MPC, que precisa de um modelo capaz de prever vários passos à frente. Por isso a tarefa é a simulação livre de 50 passos: o modelo recebe as 256 últimas medições, as entradas que as produziram e as 50 entradas futuras, e devolve os 50 passos seguintes realimentando as próprias previsões, sem ver mais nenhuma medição. Esse contrato é o mesmo para todos os modelos. A pergunta é se uma rede de espaço de estados estruturada e seletiva, o Mamba-3, publicado em 2026, faz isso melhor que os métodos tradicionais e também melhor que uma rede recorrente comum, do mesmo tamanho. O trabalho mais próximo que encontramos usa Mamba num MPC, mas compara só com outras redes e dá ao modelo o estado físico medido.

### Slide 3. Tese em três hipóteses, com critérios fixados antes dos dados (1 min 25 s)

A tese vem do relatório 2 e foi mantida sem mudança. Ela tem três partes, e cada uma virou uma hipótese com critério numérico fixado antes de qualquer dado. H1, viabilidade: o Mamba-3, treinado só com entrada e saída, chega a no máximo 10 por cento de NRMSE na simulação de 50 passos, na média das cinco sementes, sem nenhum valor não finito. H2, limite: quando a classe tradicional representa bem o sistema e não há ruído, o tradicional erra menos que a rede e custa pelo menos cem vezes menos para ajustar. H3 é a hipótese principal, a que tornaria o Mamba-3 interessante: em pelo menos um cenário com ruído, dados reais ou não linearidade não polinomial, o Mamba-3 tem de errar menos que o melhor tradicional e também menos que a GRU, com os dois intervalos inteiramente abaixo de zero. A GRU está ali para separar o que seria próprio das SSMs do que qualquer rede recorrente faria. E deixamos escrito, antes dos dados, que a tese podia ser refutada.

### Slide 4. Famílias comparadas (1 min 10 s)

Do lado tradicional, quatro famílias: o ARX, linear; o NARX polinomial completo, com todos os monômios até grau 4, limitado a 2 mil termos; o NARX com seleção de termos pelo FROLS; e o NARX-SE, que parte dos termos do FROLS e reajusta os coeficientes minimizando o erro da própria simulação de 50 passos. As grades foram fixadas antes de rodar, sem usar conhecimento da planta, e os tradicionais também estimam o estado inicial nas mesmas 256 medições que a rede recebe; no relatório 2, só a rede usava essa janela de 256 medições. Do lado neural, o Mamba-3, com um bloco e cerca de 35 mil parâmetros, e uma GRU de uma camada com praticamente o mesmo número de parâmetros, 0,4 por cento a mais. As duas têm a mesma grade de treino: três taxas de aprendizado e duas perdas. Todas as famílias são escolhidas pelo mesmo critério: o erro de 50 passos na validação.

### Slide 5. Cenários (1 min 00 s)

Rodaram cinco cenários. O E005 e o E006 são o oscilador de Duffing, com mola cúbica, sem ruído e com ruído de medição de 2 centímetros. O E005 é o cenário de H2: ali o polinômio tem a estrutura certa. O E007 é o Silverbox, um circuito eletrônico que implementa um oscilador do tipo Duffing, com dados reais de um benchmark conhecido. O E008 é uma massa-mola com saturação na entrada e atrito de Coulomb: é o cenário em que a não linearidade não é polinomial. Ele foi excitado de duas formas: com patamares no E008a, confirmatório, e com multisseno no E008b, só descritivo. Os três confirmatórios de H3 são, então, E006, E007 e E008a. O E009, que traria curvas de ruído e de quantidade de dados, foi cortado pela regra de corte por data, antes de qualquer dado dele ser gerado.

### Slide 6. Protocolo: tudo escolhido na validação, teste lido uma única vez (1 min 25 s)

O relatório 2 tinha um problema grave: o teste tinha sido reutilizado. Por isso a A3 seguiu um protocolo pré-registrado. O pré-registro entrou num commit em 21 de novembro, antes de qualquer ensaio, e só mudou por três emendas datadas, todas escritas antes de qualquer leitura de teste. Nos cenários simulados, os dados são divididos por trajetória: 20 para treino, 5 para validação e 20 para o teste final. Toda escolha, de ordem, termos, taxa de aprendizado e perda, é feita só na validação, e as seleções ficam congeladas, com hashes, num commit. Só então o teste final foi lido, uma única vez por cenário, no dia 29 de novembro, entre 16h51 e 17h02, sem segunda leitura. A incerteza vem de um bootstrap pareado por trajetória, com dez mil reamostragens, que também sorteia as sementes das redes. Como H3 vale se passar em qualquer um de três cenários, corrigimos por Bonferroni: os intervalos de H3 são de 98,33 por cento. E uma simulação que diverge no teste vale erro infinito: nada é removido.

### Slide 7. H1 (viabilidade): sustentada (0 min 50 s)

Primeiro resultado. H1 foi sustentada: nos quatro cenários em que decide, o NRMSE médio do Mamba-3 ficou entre 4,14 e 7,06 por cento, abaixo do limiar de 10, e nenhuma semente produziu valor não finito. Duas observações. No E005 a dispersão entre sementes é grande: a semente 5 chegou a 11,4 por cento, acima do limiar, mas o critério pré-registrado é a média, que ficou em 6,12. E no E008b, com multisseno, que é só relatado, a média foi de 10,49 por cento, acima de 10. Então o Mamba-3, treinado só com entrada e saída, é uma forma viável de identificar esses sistemas.

### Slide 8. H2 (limite): sustentada (1 min 00 s)

H2 também foi sustentada. No Duffing sem ruído, o NARX polinomial completo, de grau 3 com 8 atrasos, errou 1,26 vezes dez à menos nove metros em 50 passos, praticamente a precisão numérica. O Mamba-3 errou 1,7 centímetro. São sete ordens de grandeza, e o intervalo da diferença fica todo acima de zero. No custo, escolher o Mamba-3, com os 15 treinos na GPU, levou 3,15 horas de relógio; a execução tradicional inteira, com as quatro famílias, levou 69,5 segundos na CPU. A razão é 163, acima do critério de 100. Uma ressalva, que está no relatório: a forma exata de calcular essa razão foi aprovada na Emenda 3 quando os tempos já eram conhecidos. As duas leituras em discussão, 163 e 177,6, passam de 100, e a escolha não muda o veredito.

### Slide 9. H3, a hipótese principal: refutada (1 min 40 s)

Agora a hipótese principal. H3 não foi sustentada em nenhum dos três cenários confirmatórios. Pela regra que fixamos antes dos dados, a hipótese principal do trabalho está refutada. O gráfico mostra, para cada cenário, a diferença de erro do Mamba-3 menos o competidor; negativo seria o Mamba-3 melhor, e vermelho é o competidor melhor. No E006, com ruído, o Mamba-3 errou mais que o NARX-SE, 2,95 milímetros a mais, e mais que a GRU, 2,52 milímetros a mais, com os dois intervalos acima de zero. No Silverbox, a mesma coisa: 2,45 milivolts pior que o NARX-SE e 1,86 pior que a GRU. No E008a, com saturação e atrito, o Mamba-3 venceu o melhor tradicional, com quase 1 centímetro de vantagem, mas perdeu para a GRU, por 8,9 milímetros. Como H3 exige vencer os dois, não passa em nenhum cenário. Nos dois descritivos, E005 e E008b, o Mamba-3 também ficou atrás da GRU. Não vamos reinterpretar a hipótese depois do resultado: ela foi refutada.

### Slide 10. Panorama: erro de 50 passos de todas as famílias no teste (1 min 00 s)

Este é o quadro completo, com todas as famílias, em escala logarítmica. Três coisas aparecem. No E005, no alto à esquerda, o NARX completo está bem à esquerda, na casa de dez à menos nove, e as redes na casa do centímetro. No E006 e no Silverbox, o melhor é o NARX-SE, à frente das duas redes; no Silverbox ele erra 0,47 milivolt, contra 1,07 da GRU e 2,92 do Mamba-3. Embaixo, no E008, a situação se inverte: as redes ficam à frente dos polinômios, e no E008b, com multisseno, os três NARX divergiram no teste. E em todos os painéis a GRU fica à esquerda do Mamba-3, ou seja, erra menos.

### Slide 11. O que os dados mostram (1 min 20 s)

Resumindo o que os dados mostram, além do veredito. Primeiro, a derrota mais estável do Mamba-3 é para a GRU: nos cinco cenários, inclusive nos descritivos, e de forma nítida, porque em todos eles a melhor semente do Mamba-3 errou mais que a pior semente da GRU. As duas têm o mesmo tamanho e passaram pelo mesmo protocolo, e a GRU ainda levou de 5,8 a 9,5 vezes menos tempo para ser escolhida. Segundo, quando a não linearidade é polinomial, como no Duffing e no Silverbox, um NARX bem ajustado venceu as duas redes. Terceiro, quando a não linearidade não é polinomial, no E008, as redes passaram todos os tradicionais, que era o que a pergunta desse cenário previa; mas, de novo, a GRU ganhou mais. E um ponto a favor das redes, descritivo: nenhuma divergiu, enquanto tradicionais divergiram no E006 e no E008b. Por que o Mamba-3 ficou atrás, o protocolo não permite dizer; é o próximo slide.

### Slide 12. Limitações (1 min 05 s)

As limitações. O alcance é estreito: cinco cenários de baixa ordem, com uma entrada e uma saída, um nível de ruído, uma arquitetura e um tamanho de cada rede, num único PC. A refutação vale para esse recorte, não para SSMs em geral. Sobre por que o Mamba-3 ficou atrás, há hipóteses, nenhuma testada: a taxa de aprendizado escolhida caiu na borda da grade em três cenários, e a regra não estendia a grade das redes; quase todos os treinos de vários passos foram até o limite de 300 épocas, e a análise com 600 não rodou; e o bloco é uma reimplementação, que difere do kernel oficial em 0,2 a 0,4 por cento na saída. No Silverbox, os intervalos tendem a ser otimistas; mas, com intervalos mais largos, o resultado viraria empate, não vitória do Mamba-3. Testar qualquer uma dessas hipóteses exigiria dados e teste novos.

### Slide 13. Conclusão (1 min 00 s)

Para concluir. H1 sustentada: o Mamba-3 é uma forma viável de identificar esses sistemas. H2 sustentada: quando a classe tradicional é a certa e não há ruído, o tradicional é muito melhor e muito mais barato. H3, a hipótese principal, refutada: nestes sistemas, a SSM seletiva não trouxe vantagem que justifique o seu custo; uma GRU comum, do mesmo tamanho, fez melhor nos cinco cenários. O trabalho entrega um protocolo de comparação pré-registrado, com teste de uso único, a reimplementação do Mamba-3 conferida com os kernels oficiais, o código público e um resultado negativo obtido sem mexer nos critérios depois de ver os dados. Os próximos passos naturais são testar as hipóteses que levantamos sobre o treino do Mamba-3, comparar com outras SSMs e usar o modelo num MPC. Obrigado.

### Slide 14. Perguntas

[5 min de perguntas.] Os slides de reserva vêm depois deste e não contam no número total. As perguntas prováveis, com a resposta e a fonte, estão no fim do roteiro-de-fala.md.

### Reserva 0. Reserva: custo computacional (E010)

[Reserva.] Se perguntarem sobre custo: só a razão do E005 decide H2. No E008b a razão cai para 91,5 porque o NARX-SE de 50 termos levou 30 segundos, mas esse cenário não entra em H2. Na simulação, a diferença absoluta é pequena; para um MPC o que conta é a latência de um passo, que não medimos.

### Reserva 1. Reserva: Silverbox, testes oficiais (camada A) e literatura

[Reserva.] O NARX-SE do grupo fica abaixo do NARX polinomial publicado e perto do GP-NARX e do SUBNET. A GRU do grupo fica abaixo da GRU publicada. O Mamba-3 fica acima das redes recorrentes publicadas nos três testes. O ARX do grupo fica de 1 a 5 por cento acima do ARX publicado, na mesma ordem de grandeza, o que confirma o carregador dos dados; essa conferência não tinha tolerância pré-registrada. Os números publicados mudam entre versões da planilha oficial.

### Reserva 2. Reserva: Silverbox, erro dentro e fora da faixa do treino

[Reserva.] Fora da faixa de amplitude do treino, os polinômios erram menos que as redes, o que vai no sentido da ameaça prevista antes dos dados. Dentro da faixa, NARX-SE e GRU ficam próximos. São só 64 janelas fora, sem intervalo.

### Reserva 3. Reserva: exemplos de simulação livre de 50 passos (E008a)

[Reserva.] Para mostrar o que é a simulação livre: a partir da origem, cada modelo prevê 50 passos só com as entradas futuras. Pontos são a medição, com ruído; a linha escura é a saída sem ruído.

### Reserva 4. Reserva: a reimplementação do Mamba-3 contra os kernels oficiais (E011)

[Reserva.] A reimplementação calcula a mesma função que o módulo oficial, com diferença do tamanho do arredondamento bfloat16 do kernel. Não dá para afirmar que os números dos ensaios se repetiriam com o kernel oficial.

### Reserva 5. Reserva: escolhas na validação

[Reserva.] Se perguntarem se o Mamba-3 foi mal ajustado: a taxa ficou na borda em três cenários, e a regra pré-registrada não estendia a grade das redes, por custo. É uma hipótese para a derrota, não um fato verificado.

## Perguntas prováveis

Respostas curtas, tiradas do relatório e do pré-registro. Entre parênteses, onde está o detalhe e o slide de reserva que ajuda.

**O Mamba-3 não foi simplesmente mal ajustado?**
Pode ter sido; o protocolo não permite dizer. A taxa escolhida ficou na borda da grade em três cenários (E005 e E007 na ponta de cima, E008a na de baixo), e a regra pré-registrada não estendia a grade das redes, por custo. 68 dos 69 treinos de vários passos foram até o máximo de 300 épocas, e a análise com 600 épocas não rodou (Emenda 3, item 7: não havia janela de GPU). Mas a GRU passou pela mesma grade e pelo mesmo protocolo e fez melhor nos cinco cenários. (Relatório, seções "Mamba-3 contra GRU" e "Limitações observadas nos resultados"; reserva "Escolhas na validação".)

**Por que não estenderam a grade ou treinaram mais depois de ver o resultado?**
Porque o teste já foi lido. Reajustar agora seria usar o teste para escolher o modelo, que é o erro que o relatório 2 cometeu. Pelo pré-registro, depois da leitura nenhum modelo é reajustado; testar essas hipóteses exige dados e teste novos. (Pré-registro, seção 9 e decisão 5.)

**O fator de custo de 163 não foi escolhido depois de ver os tempos?**
A proposta da forma de cálculo foi escrita às 18h45 de 28/11, antes de qualquer tempo do Mamba-3 em dado de cenário. Na aprovação, em 29/11, os tempos do E005 já eram conhecidos, e isso está registrado na Emenda 3. As duas leituras em discussão passam de 100: 163,0 contra a execução tradicional inteira e 177,6 contra só o NARX completo. Com os tempos somados, 174,4 e 211,6. (Emenda 3, item 6; relatório, seção "Custo computacional (E010)"; reserva "Custo".)

**Por que Bonferroni? Sem a correção, H3 não passaria?**
H3 vale se passar em qualquer um de três cenários, e sem correção a chance de um falso "sustentada" cresce (decisão 3; a Emenda 3, item 4, manteve 98,33 %). Aqui a correção não muda nada: um intervalo de 95 % fica dentro do de 98,33 % tirado das mesmas reamostragens, e os intervalos de 98,33 % contra a GRU já estão inteiros acima de zero nos três cenários.

**Por que H1 mede o erro contra a saída sem ruído?**
Contra a medição, só o ruído do E006 já vale cerca de 7 % de NRMSE, e o limiar de 10 % deixaria de medir o modelo. No Silverbox, a única referência é a medição. H3, por outro lado, usa a medição em todos os cenários, que é a escolha conservadora. (Relatório, seção "Critérios de H1, H2 e H3".)

**Um NARX com erro de 10⁻⁹ m não é erro de código?**
O E005 não tem ruído, e o Duffing é uma mola cúbica: a classe polinomial representa bem a planta. No E003, do relatório 2, o NARX já tinha dado 5,5 × 10⁻⁹ m. O modelo foi escolhido só na validação (nota de 2,54 × 10⁻¹⁰ m) e tem posto incompleto, com solução de norma mínima, o que está registrado como limitação. (Relatório, seções "O que mudou em relação ao relatório 2" e "Escolhas na validação".)

**Por que a GRU, e não LSTM ou Transformer?**
A GRU entra para separar o que seria próprio das SSMs do que qualquer rede recorrente do mesmo porte faria: 35.087 parâmetros, contra 34.949 do Mamba-3, e o mesmo protocolo. Outras redes e as SSMs lineares por camada (S4, S5, LRU) ficam como trabalho futuro. (Relatório, seções "Arquiteturas" e "Trabalhos futuros".)

**Por que os NARX divergiram no E008b, se eram finitos na validação?**
Cada família divergiu numa única simulação, das 2.180, na mesma trajetória, e pela regra pré-registrada uma simulação divergente basta para RMSE infinito. O trabalho não examina a causa, porque isso exigiria reabrir o teste. (Relatório, seção "Não linearidade não polinomial".)

**Os números do Silverbox são comparáveis aos da literatura?**
Só de forma descritiva. O RMSE do grupo começa na amostra 51, e não na 50; os números publicados mudam entre versões; as ordens e os ajustes não são os mesmos. O ARX do grupo fica de 1 a 5 % acima do ARX publicado, na mesma ordem de grandeza, o que confirma o carregador dos dados (essa conferência não tinha tolerância pré-registrada). (Relatório, seção "Silverbox e a literatura"; reservas "Silverbox, testes oficiais" e "dentro e fora da faixa".)

**Os intervalos do Silverbox são confiáveis?**
Tendem a ser otimistas: vêm de 28 segmentos de um mesmo registro (Emenda 2, item 9). Com intervalos mais largos, as diferenças poderiam passar a conter o zero, o que daria "equivalentes"; não daria vitória do Mamba-3, porque as duas diferenças estimadas são positivas. (Relatório, seção "Silverbox e a literatura".)

**A reimplementação do Mamba-3 é fiel ao original?**
Com os mesmos pesos e entradas, a saída difere do módulo oficial em 1,9 a 3,8 × 10⁻³ (relativo), do tamanho do arredondamento bfloat16 que o kernel oficial usa. Não foram verificados o `step()` oficial nem o treino com o kernel oficial. (Relatório, seção E011; reserva "kernels oficiais".)

**Se H3 foi refutada, qual é a contribuição?**
Um resultado negativo obtido com critérios fixados antes dos dados e teste lido uma única vez; um protocolo de comparação que pode ser reutilizado; a reimplementação conferida com os kernels oficiais; o código e os registros públicos; e uma avaliação de Mamba-3 no Silverbox, a primeira nas fontes que consultamos (a busca foi limitada). (Relatório, seção "O que o trabalho entrega".)

**Por que o E009 foi cortado?**
Pela regra de corte por data, que a Emenda 3 (item 3) manteve. A data venceu por um atraso de execução, sem relação com os dados, e nenhum dado do E009 foi gerado. (Relatório, seção E009.)
