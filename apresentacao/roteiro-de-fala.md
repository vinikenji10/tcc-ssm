# Roteiro de fala: apresentação final do TCC

**Situação:** rascunho de 29/11/2026, revisto em 04/12/2026 para incluir a fase pós-teste (exploratória), com apoio do assistente. Ainda não foi ensaiado nem revisto pelo grupo. A versão de 30/11 está guardada em `roteiro-de-fala-30-11.md`.
**Apresentação:** terça, 08/12/2026, com 15 min de fala e 5 min de perguntas. Horário e local: **confirmar no Moodle**.
**Fonte do texto:** as notas `\note{...}` de [apresentacao.tex](apresentacao.tex), copiadas para cá em 04/12. Se os dois divergirem, vale o `.tex`. Os números vêm de `relatorio-3/relatorio-3.tex` (seções 1 a 13), de `vault/01 Projeto/Resultados e vereditos.md` e, na fase pós-teste, dos JSON de `resultados/`; a fonte de cada um está num comentário do `.tex`.

**A regra da fase pós-teste, para não errar na fala:** ela é exploratória, veio depois do teste final de 29/11 e não muda H1, H2 nem H3. Os slides 11 a 13 levam isso no subtítulo. A análise dos registros de treino (slide 13) não estava no adendo de 02/12: foi feita em 04/12, depois da leitura dos testes novos.

## Tempo

São 15 slides de fala (o 16 é o de perguntas). Pelas metas de cada nota, a fala soma **14 min 05 s**; pela contagem de palavras (1.773, contagem estrita, que conta "4,1" como duas), dá **14 min 25 s** a uns 123 palavras por minuto, o ritmo do roteiro de 30/11. Sobram de 35 a 55 s. Mesmo com três slides novos, a fala ficou um pouco mais curta que a de 30/11, porque as notas antigas foram enxugadas e o Panorama foi para a reserva.

Se o ensaio passar de 15 min, os primeiros candidatos a corte são: o último parágrafo do slide 4; no slide 10, falar só o primeiro e o último ponto; no slide 11, ler só as perguntas, sem o "o que rodou".

| Slide | Assunto | Tempo |
|---:|---|---:|
| 1 | Capa | 0 min 25 s |
| 2 | O problema e a pergunta | 1 min 00 s |
| 3 | Tese em três hipóteses | 1 min 05 s |
| 4 | Famílias comparadas | 0 min 55 s |
| 5 | Cenários | 0 min 45 s |
| 6 | Protocolo | 1 min 05 s |
| 7 | H1: sustentada | 0 min 40 s |
| 8 | H2: sustentada | 0 min 45 s |
| 9 | H3: refutada | 1 min 20 s |
| 10 | O que os dados mostram | 0 min 55 s |
| 11 | Depois do teste: quatro perguntas em aberto (exploratório) | 1 min 05 s |
| 12 | Testes novos (exploratório) | 1 min 00 s |
| 13 | Registros de treino (exploratório) | 1 min 05 s |
| 14 | Limitações | 1 min 00 s |
| 15 | Conclusão | 1 min 00 s |
| | **Total** | **14 min 05 s** |

**Quem fala cada parte:** pendente, decisão do grupo. Uma divisão possível, com tempos parecidos, é 1 a 5 (4 min 10 s), 6 a 10 (4 min 45 s) e 11 a 15 (5 min 10 s). Ela deixa a fase pós-teste inteira com uma pessoa só, o que ajuda a manter a separação entre o confirmatório e o exploratório.

## Texto por slide

### Slide 1. Capa (0 min 25 s)

Boa tarde. Somos [nomes]. O nosso TCC compara uma rede de espaço de estados estruturada, o Mamba-3, com uma rede recorrente comum, a GRU, e com quatro famílias tradicionais de identificação de sistemas, na simulação livre de 50 passos. Adianto o resultado: a hipótese principal foi refutada, e, depois do teste, investigamos por quê.

### Slide 2. O problema e a pergunta (1 min 00 s)

O trabalho trata de identificação caixa-preta: temos só a entrada e a saída medidas e queremos um modelo que preveja a saída. A motivação é o controle preditivo, o MPC, que precisa prever vários passos à frente. Por isso a tarefa é a simulação livre de 50 passos: o modelo recebe as 256 últimas medições, as entradas que as produziram e as 50 entradas futuras, e devolve os 50 passos seguintes realimentando as próprias previsões. Esse contrato é o mesmo para todos os modelos. A pergunta é se uma rede de espaço de estados seletiva, o Mamba-3, publicado em 2026, faz isso melhor que os métodos tradicionais e também melhor que uma rede recorrente comum, do mesmo tamanho.

### Slide 3. Tese em três hipóteses, com critérios fixados antes dos dados (1 min 05 s)

A tese, do relatório 2, virou três hipóteses com critério numérico fixado antes de qualquer dado. H1, viabilidade: o Mamba-3, treinado só com entrada e saída, chega a no máximo 10 por cento de NRMSE em 50 passos, na média das cinco sementes, sem valor não finito. H2, limite: sem ruído e com a classe certa, o tradicional erra menos que a rede e custa pelo menos cem vezes menos para ajustar. H3 é a hipótese principal: em pelo menos um cenário com ruído, dados reais ou não linearidade não polinomial, o Mamba-3 tem de errar menos que o melhor tradicional e também menos que a GRU, com os dois intervalos inteiramente abaixo de zero. A GRU separa o que seria próprio das SSMs do que qualquer rede recorrente faria. E deixamos escrito que a tese podia ser refutada.

### Slide 4. Famílias comparadas (0 min 55 s)

Do lado tradicional, quatro famílias: o ARX, linear; o NARX polinomial completo, até grau 4; o NARX com seleção de termos pelo FROLS; e o NARX-SE, que parte dos termos do FROLS e reajusta os coeficientes pelo erro da própria simulação de 50 passos. As grades foram fixadas antes de rodar, e os tradicionais também estimam o estado inicial nas mesmas 256 medições que a rede recebe. Do lado neural, o Mamba-3, com um bloco e cerca de 35 mil parâmetros, e uma GRU de uma camada com 0,4 por cento a mais. As duas têm a mesma grade: três taxas de aprendizado e duas perdas. Todas as famílias são escolhidas pelo erro de 50 passos na validação.

### Slide 5. Cenários (0 min 45 s)

São cinco cenários. O E005 e o E006 são o oscilador de Duffing, sem ruído e com ruído de medição de 2 centímetros; o E005 é o cenário de H2. O E007 é o Silverbox, um circuito do tipo Duffing, com dados reais de um benchmark conhecido. O E008 é uma massa-mola com saturação e atrito: a não linearidade não é polinomial. Com patamares, no E008a, ele é confirmatório; com multisseno, no E008b, só descritivo. Os confirmatórios de H3 são E006, E007 e E008a. O E009 foi cortado por data, antes de gerar qualquer dado.

### Slide 6. Protocolo: tudo escolhido na validação, teste lido uma única vez (1 min 05 s)

O relatório 2 tinha reutilizado o teste. Por isso a A3 seguiu um protocolo pré-registrado: o pré-registro entrou num commit em 21 de novembro, antes de qualquer ensaio, e só mudou por três emendas datadas, todas antes de qualquer leitura de teste. Nos simulados, os dados são divididos por trajetória: 20 para treino, 5 para validação e 20 para o teste final. Toda escolha é feita só na validação, e as seleções ficam congeladas num commit. Só então o teste final foi lido, uma única vez por cenário, em 29 de novembro, sem segunda leitura. A incerteza vem de um bootstrap pareado por trajetória, com dez mil reamostragens. Como H3 vale se passar em qualquer um de três cenários, usamos Bonferroni: intervalos de 98,33 por cento. E uma simulação que diverge vale erro infinito.

### Slide 7. H1 (viabilidade): sustentada (0 min 40 s)

Primeiro resultado: H1 sustentada. Nos quatro cenários em que decide, o NRMSE médio do Mamba-3 ficou entre 4,14 e 7,06 por cento, abaixo de 10, sem nenhum valor não finito. No E005, a semente 5 chegou a 11,4 por cento, mas o critério pré-registrado é a média, 6,12. No E008b, só relatado, a média foi de 10,49 por cento. O Mamba-3, treinado só com entrada e saída, é uma forma viável de identificar esses sistemas.

### Slide 8. H2 (limite): sustentada (0 min 45 s)

H2 também foi sustentada. No Duffing sem ruído, o NARX completo, de grau 3, errou 1,26 vezes dez à menos nove metros em 50 passos; o Mamba-3 errou 1,7 centímetro. São sete ordens de grandeza, com o intervalo da diferença acima de zero. No custo, escolher o Mamba-3 levou 3,15 horas de GPU; a execução tradicional inteira, 69,5 segundos de CPU. A razão é 163, acima de 100. A forma de calcular essa razão foi aprovada com os tempos já conhecidos, como diz o rodapé; as duas leituras passam de 100.

### Slide 9. H3, a hipótese principal: refutada (1 min 20 s)

Agora a hipótese principal. H3 não foi sustentada em nenhum dos três cenários confirmatórios; pela regra fixada antes dos dados, ela está refutada. O gráfico mostra a diferença de erro do Mamba-3 menos o competidor; negativo seria o Mamba-3 melhor, e vermelho é o competidor melhor. No E006, o Mamba-3 errou 2,95 milímetros a mais que o NARX-SE e 2,52 a mais que a GRU, com os dois intervalos acima de zero. No Silverbox, 2,45 milivolts pior que o NARX-SE e 1,86 pior que a GRU. No E008a, o Mamba-3 venceu o melhor tradicional, por quase 1 centímetro, mas perdeu para a GRU, por 8,9 milímetros. Como H3 exige vencer os dois, não passa em nenhum cenário. Nos descritivos, E005 e E008b, o Mamba-3 também ficou atrás da GRU. Não vamos reinterpretar a hipótese depois do resultado.

### Slide 10. O que os dados mostram (0 min 55 s)

Além do veredito, o teste final mostra quatro coisas. Primeiro, a derrota mais estável do Mamba-3 é para a GRU: nos cinco cenários, e de forma nítida, porque em todos a melhor semente do Mamba-3 errou mais que a pior semente da GRU, com o mesmo tamanho e o mesmo protocolo. Segundo, quando a não linearidade é polinomial, um NARX bem ajustado venceu as duas redes. Terceiro, no E008, sem polinômio, as redes passaram os tradicionais, mas de novo a GRU ganhou mais. Quarto, nenhuma rede divergiu, e tradicionais divergiram em dois cenários. Por que o Mamba-3 ficou atrás, o protocolo confirmatório não permite dizer. Foi o que motivou a fase seguinte.

### Slide 11. Depois do teste: quatro perguntas em aberto (1 min 05 s) — fase exploratória

A leitura de 29 de novembro deixou quatro perguntas, e um adendo, aprovado em 2 de dezembro antes de qualquer dado novo, tratou delas como fase exploratória: ela não muda H1, H2 nem H3, e nenhum teste final foi reaberto. Primeira: o resultado se repete? Cada cenário simulado ganhou um teste novo, de 20 trajetórias, lido uma única vez em 4 de dezembro. Segunda: vale para a família Mamba? Entrou o Mamba-1, o Mamba original, com o mesmo tamanho e o mesmo protocolo. Terceira: a taxa na borda da grade atrapalhou? Cada escolha na borda ganhou uma taxa a mais, e nenhuma das nove extensões mudou a escolha. Quarta: 300 épocas foram pouco? Com 600, o Mamba-3 não se aproximou da GRU. As duas primeiras respostas vêm agora.

### Slide 12. Testes novos: a GRU fica à frente das duas Mamba (1 min 00 s) — fase exploratória

Os testes novos, lidos uma única vez. O ponto é o erro de 50 passos contra a medição, a barra é o intervalo de 95 por cento, e os traços cinzas são as sementes. A ordem se repete nos quatro cenários: a GRU fica à frente do Mamba-1 e do Mamba-3. O Mamba-1 fica à frente do Mamba-3 em três; no E005 os dois empatam, porque uma semente do Mamba-1 errou cerca de 17 vezes mais que as outras. Contra o melhor tradicional nada muda, e as contas de H1, do sinal de H2 e da regra de H3, refeitas nos dados novos, dão o resultado de 29 de novembro. Então a desvantagem diante da GRU não é só do Mamba-3, e não dependeu do teste sorteado.

### Slide 13. Registros de treino: a diferença já está no ajuste (1 min 05 s) — fase exploratória

Onde aparece essa diferença? Esta análise não estava no adendo: veio depois da leitura dos testes novos, só com os registros de treino já gravados. Na perda de vários passos, a perda de treino dá, aproximadamente, o erro de 50 passos nos dados de treino. Ponto cheio: esse erro no fim do treino; vazado: a nota de validação. Com a mesma perda, taxas e épocas, o Mamba-3 erra mais já no treino, nas 13 combinações comparáveis, e a validação fica perto do treino: a desvantagem é de ajuste, não de generalização. Com 600 épocas o ajuste melhora, mas não alcança a GRU. A causa, não sabemos; uma hipótese é o bloco, que neste tamanho tem duas cabeças, com um decaimento cada. Não fizemos ablação. E não há indício de erro de implementação: as três redes passam pelo mesmo código de treino, de escolha e de avaliação.

### Slide 14. Limitações (1 min 00 s)

As limitações. O alcance é estreito: cinco cenários de baixa ordem, uma entrada e uma saída, um nível de ruído, uma arquitetura e um tamanho de cada rede, com os hiperparâmetros do bloco fixos. A refutação vale para esse recorte, não para SSMs em geral. No Silverbox, os intervalos tendem a ser otimistas, mas mais largos dariam empate, não vitória do Mamba-3. A fase exploratória tem limitações próprias: foi escolhida depois do resultado, com muitas comparações sem correção; os testes novos repetem a mesma planta e o mesmo tamanho, e o Silverbox ficou sem teste novo; seis treinos do Mamba-1 foram cortados pelo teto de tempo, e parte dele treinou no Colab, em duas GPUs; e a análise dos registros de treino usa duas sementes, sem intervalo.

### Slide 15. Conclusão (1 min 00 s)

Para concluir. H1 sustentada: o Mamba-3 é uma forma viável de identificar esses sistemas. H2 sustentada: com a classe certa e sem ruído, o tradicional é muito melhor e muito mais barato. H3, a hipótese principal, refutada: nestes sistemas, a SSM seletiva não trouxe vantagem que justifique o seu custo, e uma GRU comum, do mesmo tamanho, fez melhor nos cinco cenários. Depois do teste, sem mudar esses vereditos, vimos que o quadro se repete em dados novos, que o Mamba-1 também fica atrás da GRU e que a desvantagem do Mamba-3 é de ajuste, de causa ainda não identificada. O próximo passo natural é testar a hipótese do bloco com ablações, em dados e teste novos, e depois usar o modelo num MPC. Obrigado.

### Slide 16. Perguntas

[5 min de perguntas.] Os slides de reserva vêm depois deste e não contam no número total. As perguntas prováveis, com a resposta e a fonte, estão no fim deste roteiro.

## Slides de reserva

Na ordem do PDF. As reservas 2 a 6 são da fase exploratória e levam o mesmo subtítulo dos slides 11 a 13.

### Reserva 1. Panorama do teste final, todas as famílias (era o slide 10 em 30/11)

O quadro completo do teste final, em escala logarítmica. No E005, o NARX completo na casa de dez à menos nove e as redes na casa do centímetro. No E006 e no Silverbox, o melhor é o NARX-SE; no Silverbox ele erra 0,47 milivolt, contra 1,07 da GRU e 2,92 do Mamba-3. No E008 as redes ficam à frente dos polinômios, e no E008b os três NARX divergiram. Em todos os painéis a GRU fica à esquerda do Mamba-3.

### Reserva 2. Testes novos repetem as contas de H1, H2 e H3 (exploratória)

Se perguntarem se os testes novos mudam o veredito: não. Com as sete famílias originais e o mesmo bootstrap de 29 de novembro, todas as contas dão o mesmo lado: H1 abaixo de 10 por cento, o NARX à frente no E005, e a GRU à frente do Mamba-3 no E006 e no E008a. É uma replicação descritiva, na mesma planta e com o mesmo tamanho de teste.

### Reserva 3. Taxa na borda e 600 épocas (exploratória)

Se perguntarem se o Mamba-3 foi mal ajustado: a fase exploratória testou as duas suspeitas principais, na validação. Uma taxa a mais na borda não mudou nenhuma escolha. O dobro de épocas melhorou o Mamba-3 em parte das sementes, mas não o aproximou da GRU, que também melhorou com o treino longo no E007. O exame é parcial: uma taxa a mais, duas sementes, e o treino longo só na perda de vários passos.

### Reserva 4. Registros de treino, as três taxas (exploratória)

A tabela completa dos registros de treino. Em cada linha comparável, o erro de treino do Mamba-3 é o maior; o do Mamba-1 fica acima do da GRU em 11 das 13, igual numa e abaixo numa (E007, taxa de dez à menos três). A validação fica perto do treino em todas as redes.

### Reserva 5. Os blocos Mamba-1 e Mamba-3 (exploratória)

Se perguntarem por que o Mamba-1 ficaria à frente do Mamba-3: com o mesmo número de parâmetros, os dois blocos guardam memória de modos diferentes. O Mamba-3 deste tamanho tem só dois decaimentos por passo; o Mamba-1 tem milhares, mais a convolução. É compatível com os registros de treino, mas é só hipótese: não fizemos ablação, e testá-la exigiria treinos e teste novos.

### Reserva 6. Latência de um passo, lote 1, no PC (exploratória)

Para um MPC, conta o tempo de um passo. Com lote 1 na CPU, o Mamba-3 levou cerca de meio milissegundo por passo, de 7,5 a 8 vezes a GRU, e os tradicionais, centésimos de milissegundo. São implementações de referência, não os kernels otimizados.

### Reserva 7. Custo computacional (E010)

Se perguntarem sobre custo: só a razão do E005 decide H2. No E008b a razão cai para 91,5 porque o NARX-SE de 50 termos levou 30 segundos, mas esse cenário não entra em H2. Estes tempos são de lote; a latência de um passo foi medida depois, na fase exploratória, e está na reserva anterior.

### Reserva 8. Silverbox, testes oficiais (camada A) e literatura

O NARX-SE do grupo fica abaixo do NARX polinomial publicado e perto do GP-NARX e do SUBNET. A GRU do grupo fica abaixo da GRU publicada. O Mamba-3 fica acima das redes recorrentes publicadas nos três testes. O ARX do grupo fica de 1 a 5 por cento acima do ARX publicado, na mesma ordem de grandeza, o que confirma o carregador dos dados; essa conferência não tinha tolerância pré-registrada. Os números publicados mudam entre versões da planilha oficial.

### Reserva 9. Silverbox, erro dentro e fora da faixa do treino

Fora da faixa de amplitude do treino, os polinômios erram menos que as redes, o que vai no sentido da ameaça prevista antes dos dados. Dentro da faixa, NARX-SE e GRU ficam próximos. São só 64 janelas fora, sem intervalo.

### Reserva 10. Exemplos de simulação livre de 50 passos (E008a)

Para mostrar o que é a simulação livre: a partir da origem, cada modelo prevê 50 passos só com as entradas futuras. Pontos são a medição, com ruído; a linha escura é a saída sem ruído.

### Reserva 11. Conferência com os kernels oficiais (E011)

A reimplementação calcula a mesma função que o módulo oficial, com diferença do tamanho do arredondamento bfloat16 do kernel. Não dá para afirmar que os números dos ensaios se repetiriam com o kernel oficial.

### Reserva 12. Escolhas na validação

Se perguntarem se o Mamba-3 foi mal ajustado: a taxa ficou na borda em três cenários, e a regra pré-registrada não estendia a grade das redes, por custo. Na fase exploratória, cada escolha na borda ganhou uma taxa a mais, e nenhuma mudou.

## Perguntas prováveis

Respostas curtas, tiradas do relatório e do pré-registro. Entre parênteses, onde está o detalhe e o slide de reserva que ajuda. Nas respostas sobre a fase pós-teste, começar sempre por "é exploratório e não muda os vereditos".

**O Mamba-3 não foi simplesmente mal ajustado?**
O protocolo confirmatório não permitia dizer, e por isso a fase exploratória testou as duas suspeitas principais, na validação. A taxa escolhida tinha ficado na borda da grade em três cenários: com uma taxa a mais em cada escolha na borda (nove extensões, nas três redes), nenhuma escolha mudou. Quase todos os treinos de vários passos tinham ido até 300 épocas: com 600, no E006 e no E007, o Mamba-3 melhorou em parte das sementes, mas não se aproximou da GRU, e no teste novo do E006 o Mamba-3 de 600 épocas empatou com o escolhido. Os registros de treino mostram que o Mamba-3 erra mais já no ajuste aos dados de treino. O exame é parcial (uma taxa a mais, duas sementes, o treino longo só na perda de vários passos), e os hiperparâmetros do bloco não foram buscados. (Relatório, seções 11.3, 11.5 e 12.7; reservas "Taxa na borda e 600 épocas" e "Escolhas na validação".)

**Por que não estenderam a grade ou treinaram mais depois de ver o resultado?**
Estendemos, mas fora do confirmatório. Reajustar e reler o teste de 29/11 seria usar o teste para escolher o modelo, que é o erro que o relatório 2 cometeu. Por isso um adendo, aprovado em 02/12 antes de qualquer dado novo, abriu uma fase exploratória com dados de teste novos: as extensões de taxa e os treinos de 600 épocas foram escolhidos só na validação, e o teste de 29/11 não foi reaberto. Os vereditos continuam os de 29/11. (Pré-registro, seção 9 e decisão 5; relatório, seções 11.1 e 11.2.)

**Os testes novos não são uma segunda leitura do teste?**
Não. São trajetórias novas, geradas em 02/12 logo depois do commit do adendo, com a mesma configuração de cada cenário simulado. O teste de 29/11 não foi aberto de novo. Cada teste novo foi lido uma única vez, em 04/12, com as seleções pós-teste já congeladas em commit (03/12); o registro de uso marca o uso 1, sem uso anterior. (Relatório, seção 11.2.)

**Se os testes novos foram bons, por que não mudam os vereditos?**
Porque a fase é exploratória: foi escolhida depois do resultado, as comparações são muitas e sem correção, e os vereditos foram fixados pela regra pré-registrada no teste de 29/11. De todo modo, as contas de H1, H2 (sinal) e H3, refeitas nos testes novos com as sete famílias originais, dão o mesmo lado de 29/11. (Relatório, seções 11.4 e 11.7; reserva "Testes novos repetem as contas".)

**Por que o Mamba-1 fica à frente do Mamba-3?**
Não sabemos. Há uma hipótese compatível com os registros de treino: com o mesmo número de parâmetros (34.945 e 34.949), o Mamba-3 deste tamanho tem 2 cabeças, com um fator de decaimento por cabeça, e o Mamba-1 tem 128 × 21 = 2.688 estados, cada um com decaimento próprio, mais uma convolução causal. Nenhuma ablação foi feita (por exemplo, um Mamba-3 com mais cabeças, ou um Mamba-1 sem a convolução); testá-la exige treinos e teste novos. Também vale lembrar: no E005 os dois empatam, porque uma semente do Mamba-1 errou cerca de 17 vezes mais que as outras. (Relatório, seções 11.5 e 12.7; reserva "Os blocos Mamba-1 e Mamba-3".)

**A análise dos registros de treino foi planejada?**
Não. Ela não estava no adendo de 02/12: foi feita em 04/12, depois da leitura dos testes novos, só com os registros de treino já gravados na fase de validação, sem treino nem leitura nova. É descritiva: duas sementes por configuração, sem intervalo, e o erro de treino vem de uma conversão aproximada da perda em RMSE. Por isso a conclusão "a desvantagem é de ajuste" vale como descrição, e a causa fica em aberto. (Relatório, seções 11.5 e 11.7; reserva "Registros de treino, as três taxas".)

**Isso não pode ser um erro de implementação do Mamba-3?**
Não há indício. As três redes passam pelo mesmo código de treino, de escolha e de avaliação, com os mesmos dados, sementes e grade, e o número de parâmetros difere em no máximo 0,4 %. O bloco Mamba-3 calcula a mesma função que o módulo oficial, com diferença do tamanho do arredondamento bfloat16 deste; o bloco Mamba-1 coincide com o caminho de referência do módulo oficial e, mesmo assim, ficou atrás da GRU. Ficaram sem conferência o treino com os kernels oficiais e o efeito dos hiperparâmetros dos blocos. (Relatório, seção 12.7, "O que foi conferido"; reservas "Os blocos" e "kernels oficiais".)

**Por que o Silverbox não tem teste novo?**
Porque não há dado real novo do Silverbox. No E007, o Mamba-1 e os treinos de 600 épocas têm só a nota de validação, de quatro segmentos, usada na própria escolha. (Relatório, seção 11.7.)

**O Mamba-3 serviria num MPC?**
O trabalho não testou controle. Na fase exploratória, medimos a latência de um passo com lote 1, no PC: na CPU, de 0,491 a 0,503 ms por passo no Mamba-3, de 7,5 a 8,0 vezes a GRU (0,0620 a 0,0660 ms). Com período de amostragem de 50 ms, 50 passos levariam cerca de 25 ms no Mamba-3 e pouco mais de 3 ms na GRU; mas um MPC simula muitas trajetórias por período, e as implementações são de referência, não os kernels otimizados. (Relatório, seção 11.6; reserva "Latência".)

**O fator de custo de 163 não foi escolhido depois de ver os tempos?**
A proposta da forma de cálculo foi escrita às 18h45 de 28/11, antes de qualquer tempo do Mamba-3 em dado de cenário. Na aprovação, em 29/11, os tempos do E005 já eram conhecidos, e isso está registrado na Emenda 3. As duas leituras em discussão passam de 100: 163,0 contra a execução tradicional inteira e 177,6 contra só o NARX completo. Com os tempos somados, 174,4 e 211,6. (Emenda 3, item 6; relatório, seção 10.7; reserva "Custo".)

**Por que Bonferroni? Sem a correção, H3 não passaria?**
H3 vale se passar em qualquer um de três cenários, e sem correção a chance de um falso "sustentada" cresce (decisão 3; a Emenda 3, item 4, manteve 98,33 %). Aqui a correção não muda nada: um intervalo de 95 % fica dentro do de 98,33 % tirado das mesmas reamostragens, e os intervalos de 98,33 % contra a GRU já estão inteiros acima de zero nos três cenários.

**Por que H1 mede o erro contra a saída sem ruído?**
Contra a medição, só o ruído do E006 já vale cerca de 7 % de NRMSE, e o limiar de 10 % deixaria de medir o modelo. No Silverbox, a única referência é a medição. H3, por outro lado, usa a medição em todos os cenários, que é a escolha conservadora. (Relatório, seção "Critérios de H1, H2 e H3".)

**Um NARX com erro de 10⁻⁹ m não é erro de código?**
O E005 não tem ruído, e o Duffing é uma mola cúbica: a classe polinomial representa bem a planta. No E003, do relatório 2, o NARX já tinha dado 5,5 × 10⁻⁹ m. O modelo foi escolhido só na validação (nota de 2,54 × 10⁻¹⁰ m) e tem posto incompleto, com solução de norma mínima, o que está registrado como limitação. No teste novo do E005, o mesmo modelo continuou quase exato: 4,841 × 10⁻¹⁰ m. (Relatório, seções "O que mudou em relação ao relatório 2", "Escolhas na validação" e 11.4.)

**Por que a GRU, e não LSTM ou Transformer?**
A GRU entra para separar o que seria próprio das SSMs do que qualquer rede recorrente do mesmo porte faria: 35.087 parâmetros, contra 34.949 do Mamba-3, e o mesmo protocolo. Na fase exploratória entrou também o Mamba-1, para ver se o resultado era só do Mamba-3. Outras redes e as SSMs lineares por camada (S4, S5, LRU) ficam como trabalho futuro. (Relatório, seções "Arquiteturas" e "Trabalhos futuros".)

**Por que os NARX divergiram no E008b, se eram finitos na validação?**
Cada família divergiu numa única simulação, das 2.180, na mesma trajetória, e pela regra pré-registrada uma simulação divergente basta para RMSE infinito. O trabalho não examina a causa, porque isso exigiria reabrir o teste. No teste novo do E008b, as três famílias NARX divergiram de novo. (Relatório, seções "Não linearidade não polinomial" e 11.4.)

**Os números do Silverbox são comparáveis aos da literatura?**
Só de forma descritiva. O RMSE do grupo começa na amostra 51, e não na 50; os números publicados mudam entre versões; as ordens e os ajustes não são os mesmos. O ARX do grupo fica de 1 a 5 % acima do ARX publicado, na mesma ordem de grandeza, o que confirma o carregador dos dados (essa conferência não tinha tolerância pré-registrada). (Relatório, seção "Silverbox e a literatura"; reservas "Silverbox, testes oficiais" e "dentro e fora da faixa".)

**Os intervalos do Silverbox são confiáveis?**
Tendem a ser otimistas: vêm de 28 segmentos de um mesmo registro (Emenda 2, item 9). Com intervalos mais largos, as diferenças poderiam passar a conter o zero, o que daria "equivalentes"; não daria vitória do Mamba-3, porque as duas diferenças estimadas são positivas. (Relatório, seção "Silverbox e a literatura".)

**A reimplementação do Mamba-3 é fiel ao original?**
Com os mesmos pesos e entradas, a saída difere do módulo oficial em 1,9 a 3,8 × 10⁻³ (relativo), do tamanho do arredondamento bfloat16 que o kernel oficial usa. Não foram verificados o `step()` oficial nem o treino com o kernel oficial. (Relatório, seção E011; reserva "kernels oficiais".)

**Se H3 foi refutada, qual é a contribuição?**
Um resultado negativo obtido com critérios fixados antes dos dados e teste lido uma única vez, e que se repetiu em testes novos; um protocolo de comparação que pode ser reutilizado; a reimplementação conferida com os kernels oficiais; o código e os registros públicos; e uma avaliação de Mamba-3 no Silverbox, a primeira nas fontes que consultamos (a busca foi limitada). (Relatório, seção "O que o trabalho entrega".)

**Por que o E009 foi cortado?**
Pela regra de corte por data, que a Emenda 3 (item 3) manteve. A data venceu por um atraso de execução, sem relação com os dados, e nenhum dado do E009 foi gerado. (Relatório, seção E009.)
