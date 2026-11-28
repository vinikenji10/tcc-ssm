# Registro do Silverbox (E007): download, conferência estrutural e montagem

Data: 21/11/2026. Sessão de dados do E007 (plano A3, bloco 5), com apoio do assistente. Download autorizado por Vinicius só para `SilverboxFiles.zip`. Nenhum teste final foi lido: o código fatiou e gravou os trechos de teste, mas nenhuma estatística, figura ou ajuste foi feito sobre a saída `V2` deles.

Código: `experimentos/dados_silverbox.py` (subcomandos `baixar`, `converter`, `conferir`, `montar`, `sanidade`), `experimentos/test_dados_silverbox.py`, `experimentos/config-silverbox-v2.json`. Dados em `dados-externos/silverbox/` (fora do Git).

## 1. Resumo

| Pergunta | Resposta |
|---|---|
| Os índices da divisão oficial (seção 3.3) batem com o arquivo? | **Sim.** As 10 realizações, as folgas, a flecha e os cortes de `train_val` e dos testes conferem pela entrada `V1` (seção 4). Nada foi corrigido |
| 100 zeros ou 500 amostras de folga? | **As duas coisas.** Entre realizações há cerca de 100 amostras de entrada em repouso (97 a 103, pelo limiar) seguidas de 400 amostras de extensão periódica (o fim do período repetido antes dele, um transitório). De um período estacionário ao seguinte são 500 amostras (497 a 502 medidas, 500 nos índices do carregador) |
| Segmentos | treino **24** (realizações 1 a 6, 4 cada), validação **4** (realização 7), teste final camada B **28** (multisseno 9, flecha completa 19); camada A: os 3 testes oficiais inteiros |
| ARX na validação (simulação livre da realização 7, 50 medições iniciais) | 5,6 a 7,3 mV nas ordens com 2 a 4 atrasos de saída (ARX(2,2): 5,95 mV); ordem 1 de saída: 46 a 52 mV. Mesma ordem de grandeza dos 6,95 mV publicados no multisseno |
| Patches no protocolo | `load_final_test`: nenhum. `avaliar_teste_final.py`: nenhum para a camada B; **camada A e grupos de amplitude precisam de patch** (seção 7) |

## 2. Fonte, hashes e listagem do zip

- URL: `https://drive.google.com/uc?export=download&id=17iS-6oBUUgrmiAcrZoG9S5sOaljZnDSy` (a do levantamento). O Drive devolveu o arquivo direto (`Content-Type: application/octet-stream`), sem login, aviso ou CAPTCHA.
- `SilverboxFiles.zip`: **5.793.999 bytes** (igual ao `download_size` do carregador oficial), SHA-256 `2398dda503ac4c30f46c7a1ba09d8a8864d001cc71bbeb59f207a054cc592d8c`.
- Membros (nome, bytes): `SilverboxFiles/` (0), `SNLS80mV.csv` (2.649.634), `SNLS80mV.mat` (2.097.520), `Schroeder80mV.mat` (2.097.520), `README.txt` (1.148), `README.m` (1.148, mesmo CRC do `.txt`), `Schroeder80mV.csv` (2.891.573). Nenhum caminho absoluto ou com `..`. A lista fica fixa no script (`EXPECTED_MEMBERS`): qualquer outro nome faz a extração ser recusada.
- Extraído só `SilverboxFiles/SNLS80mV.mat`, pelo nome, sem `extractall`: **2.097.520 bytes**, SHA-256 `5c7413a52255af0cb4e2f93fb6903beb92b08965ba1e6ad0a6ffedfed8477ed4`. O `README.txt` foi lido em memória (sem extrair): trata do registro Schroeder e recomenda tirar a média de `V1` e `V2` por causa de offsets de medição visíveis nos trechos de zeros. Não removemos offset (o carregador oficial também não remove); a normalização do treino e o intercepto do ARX absorvem o nível.
- Os dois hashes e os tamanhos estão fixados em `dados_silverbox.py` e em `config-silverbox-v2.json` (bloco `source`).

## 3. Conversão

`python -I -X utf8 experimentos/dados_silverbox.py converter`: `scipy.io.loadmat` (formato MAT v5, sem pickle), só as variáveis pedidas; o `.npz` é relido com `allow_pickle=False`.

- Variáveis no `.mat`: `V1` e `V2` com formato (1, 131072), `float64`; `Ovld1` e `Ovld2` (1, 1), ambos **0** (indicadores de sobrecarga do equipamento, lidos como metadado).
- Validação: vetores reais, mesmo comprimento, todos os valores finitos: **aprovado**.
- Hash do conteúdo convertido (u e y em float64, `signals_sha256`): `3bb519bc4280469c4ab5c20690db7edd03c2a57713b38c352983ee6f0f060a19`, fixado no script; o hash do arquivo `.npz` muda com a data gravada no zip e não é usado.

## 4. Conferência estrutural (só a entrada `V1`)

`experimentos/dados_silverbox.py conferir` grava `dados-externos/silverbox/estrutura.json` (cópia em `e007/estrutura.json`).

**Registro:** 131.072 amostras (2¹⁷). A frequência de amostragem **não está no arquivo** (não há vetor de tempo). O que dá para conferir é a estrutura em raias: o período de repetição é de exatamente 8.192 amostras, e em cada realização as raias fortes são **as 1.342 raias ímpares de 1 a 2.683**, todas presentes e nenhuma par. Com fs = 10⁷/2¹⁴ = 610,3515625 Hz (nota técnica), a raia 2.683 é 199,9 Hz, coerente com o multisseno ímpar de 1.342 harmônicos até 200 Hz descrito na nota. Também aparecem raias fracas em torno de 50, 150 e 250 Hz (rede elétrica), a no máximo 35 % da amplitude de uma raia excitada.

**Detecção.** Nível de repouso da entrada: offset de 6,21 mV, ruído de 2,1 mV (desvio nas janelas calmas). Amostra ativa: |u − offset| > 10,7 mV (5 desvios). Folga: pelo menos 50 amostras calmas seguidas. O período de cada realização é localizado pelo fim da repetição u[n] = u[n+8192] (a diferença dentro da extensão periódica é de 0,7 a 3 × 10⁻⁴ V, muito abaixo do sinal), que é mais nítido que o limiar de atividade.

**Flecha (amplitude crescente):** começa no início do registro (envelope RMS por blocos de 1.000 amostras é linear, R² = 0,997, e a reta zera na amostra −66) e termina na amostra **40.492** (última ativa: 40.491). A primeira amostra acima do limiar é a 3.401; antes disso a amplitude é menor que o ruído do limiar. São cerca de 40.500 amostras (a nota fala em 40.000; Bonassi et al. usam 40.500). Depois da última realização, `[127.410, 131.072)` fica em repouso.

**Realizações de multisseno** (índices base 0; "configurado" = carregador oficial e seção 3.3; "detectado" = fim da repetição):

| Realização | Bloco ativo | Repetição começa | Período configurado | Detectado | Configurado − detectado |
|---:|---|---:|---:|---:|---:|
| 1 | [40.587, 49.177) | 40.592 | 40.986 | 40.987 | −1 |
| 2 | [49.279, 57.871) | 49.283 | 49.678 | 49.679 | −1 |
| 3 | [57.974, 66.564) | 57.977 | 58.370 | 58.371 | −1 |
| 4 | [66.666, 75.256) | 66.669 | 67.062 | 67.065 | −3 |
| 5 | [75.355, 83.950) | 75.358 | 75.754 | 75.754 | 0 |
| 6 | [84.047, 92.642) | 84.052 | 84.446 | 84.447 | −1 |
| 7 | [92.741, 101.332) | 92.740 | 93.138 | 93.139 | −1 |
| 8 | [101.431, 110.024) | 101.437 | 101.830 | 101.831 | −1 |
| 9 | [110.125, 118.717) | 110.126 | 110.522 | 110.523 | −1 |
| 10 | [118.815, 127.410) | 118.821 | 119.214 | 119.216 | −2 |

Em todas, o período configurado `[k, k+8192)` está inteiro dentro do trecho periódico detectado (começa 393 a 398 amostras depois do início da repetição e termina 0 a 3 amostras antes do fim dela). As bordas detectadas variam de 0 a 3 amostras porque a entrada medida passa pelo filtro de reconstrução do gerador e as primeiras amostras de cada bloco são um transitório desse filtro. Tolerância usada: 3 amostras (`structure_tolerance_samples`). **Aviso de procedimento:** esse valor foi escrito na configuração depois de uma primeira passada só por limiar de atividade (que dava diferenças de até 4 amostras e reprovava) e antes da detecção pela repetição; o critério substantivo é a inclusão do período no trecho periódico, que vale com folga para todas.

**Folgas entre realizações:**

| Entre | Amostras calmas (limiar) | De um período ao seguinte (detectado) | Configurado |
|---|---:|---:|---:|
| 1-2 | 102 | 500 | 500 |
| 2-3 | 103 | 500 | 500 |
| 3-4 | 102 | 502 | 500 |
| 4-5 | 99 | 497 | 500 |
| 5-6 | 97 | 501 | 500 |
| 6-7 | 99 | 500 | 500 |
| 7-8 | 99 | 500 | 500 |
| 8-9 | 101 | 500 | 500 |
| 9-10 | 98 | 501 | 500 |

Entre a flecha e a realização 1: entrada em repouso em `[40.492, 40.587)` (95 amostras).

**Índices da divisão oficial** (todas as verificações de `estrutura.json` deram verdadeiro):

| Verificação | Resultado |
|---|---|
| Registro cobre todos os índices (≥ 127.400) | sim, 131.072 |
| 10 realizações detectadas, início de cada uma dentro da tolerância e período no trecho periódico | sim |
| Flecha completa `[100, 40.575)` cobre o fim da flecha (40.492) sem entrar na realização 1 (40.587) | sim; as últimas 83 amostras são repouso |
| Flecha sem extrapolação `[100, 32.100)` dentro da flecha | sim |
| `train_val` `[40.650, 105.712)` começa depois da flecha e antes do período da realização 1 | sim; 40.650 cai na extensão periódica da realização 1 |
| `train_val` termina dentro da realização 8, no corte de 75 % (65.062 = int(86.750 × 0,75)) | sim; 3.882 amostras da realização 8 em `train_val` e 4.310 no teste |
| Teste multisseno `[105.712, 127.400)` começa onde termina `train_val` e termina na realização 10 | sim; o período da 10 vai até 127.406, então o teste perde as últimas 6 amostras dela |

## 5. Montagem do cenário

`experimentos/dados_silverbox.py montar` grava `dados-externos/silverbox/e007/` (recusa pasta existente e recusa montar se alguma verificação da seção 4 falhar). Convenção do E001: um segmento de L = 2.048 amostras tem `y[a..a+2047]` e `u[a..a+2046]`.

**Regras** (seção 3.3; as escolhas de detalhe estão marcadas):
- Treino: realizações 1 a 6; validação: realização 7. Cada realização é cortada em 4 segmentos a partir do início do período configurado `k` (**escolha de detalhe:** alinhamento pelo período; assim nenhum segmento cruza folga). A extensão periódica, os zeros, o trecho `[40.650, 40.986)` e o pedaço da realização 8 em `train_val` (`[101.830, 105.712)`, 3.882 amostras) ficam de fora. Só para comparação: um corte contíguo de `train_val` a partir de 40.650 daria 31 segmentos, dos quais 22 sem cruzar folga.
- Teste final, camada B: **escolha de detalhe:** o teste multisseno é cortado por realização, com a mesma regra do treino (sem cruzar folga): realização 8 a partir de 105.712 (2 segmentos; sobram 214 amostras), realização 9 (4) e realização 10 (3; sobram 2.042 amostras, porque o teste termina 6 amostras antes do fim do período). A flecha completa é cortada de forma contígua a partir de 100 (19 segmentos, até 39.012; sobram 1.563 amostras, das quais as 83 finais são repouso). A flecha sem extrapolação não entra na camada B (seção 3.3). Um corte contíguo do teste multisseno a partir de 105.712 daria 10 segmentos, 2 deles cruzando folga. Se o grupo preferir outra regra, o cenário pode ser remontado enquanto o teste não for lido (pasta nova; a atual fica como está).
- Teste final, camada A: os três testes oficiais inteiros, `u` e `y` com o mesmo comprimento: multisseno 21.688, flecha completa 40.475, flecha sem extrapolação 32.000 amostras.

**Arquivos** (`manifesto.json` traz todos os hashes; `load_development` lê o desenvolvimento sem mudança no protocolo):

| Arquivo | Conteúdo | SHA-256 |
|---|---|---|
| `dados-desenvolvimento.npz` | `treino_u` (24, 2047), `treino_y` (24, 2048), `validacao_u` (4, 2047), `validacao_y` (4, 2048), ids | `fbe8152014d36ce1766041ab37f90b582564f63019b63570113bc7f7f23aa8e4` |
| `teste-final/dados-teste-final.npz` | `teste_final_u` (28, 2047), `teste_final_y` (28, 2048), `teste_final_ids` (camada B); `camada_a_{multisseno, flecha_completa, flecha_sem_extrapolacao}_{u, y}` | `51138f34210ddae904330ec132f540e60a4a674b7d2797a03aa10f0639f6f0f8` |
| `config.json` | bytes de `experimentos/config-silverbox-v2.json` | `cc334f3b1a018a3e8113851d3bb78f4034a17c1a2d6c552e59e3152001dbcf61` (texto com LF) |
| `normalizacao-treino.json` | média e desvio de u e y do treino | `420668f9091ea5ccc44ad99771e042b42fc241596b89030a36be787e117712a6` |
| `estrutura.json` | conferência da seção 4 | `e15dd2e2fe1e2871e3d38e41295db841157ba3c5679e9ace2da200402dcc78c4` |

Conteúdo (`arrays_sha256`): desenvolvimento `4d8a9b8978d3585f43d2eaefbd1ef715104eca43096c02ea2384205fcf112b51`, teste final `87503714255fb9ac5a4e2de2766525f3d4d05bd78ea0d3abc3c52e48a6ecc658`. O manifesto lista cada segmento com índice inicial e final no registro (só índices).

**Saída, só treino e validação** (volts): treino média 0,00084, desvio 0,0548, máx |y| 0,2163; validação média 0,00078, desvio 0,0545, máx |y| 0,1684. Entrada: desvio 0,0223 nos dois; média do treino 6,19 mV (o offset do gerador). O limite de divergência do protocolo fica em 10 × 0,2163 = 2,16 V.

Origens por segmento com o bloco `evaluation` (início 256, passo 16, 50 passos): 109, logo 436 na validação e 3.052 no teste da camada B.

## 6. Sanidade (Emenda 1, item 1): ARX só na validação

`experimentos/dados_silverbox.py sanidade` (resultado em `dados-externos/silverbox/sanidade-arx.json`). `fit_arx` nos 24 segmentos de treino; na validação, (a) simulação livre do período inteiro da realização 7 (`[93.138, 101.330)`, 8.192 amostras), iniciada com as 50 primeiras medições e RMSE de `y[50:]` (a convenção oficial), e (b) a nota de 50 passos do protocolo (`validation_score`, variante `medido`) nas 436 origens. Em mV:

| Modelo | Livre, realização 7 | 50 passos |
|---|---:|---:|
| ARX(1,1) | 50,93 | 50,38 |
| ARX(1,2) | 51,54 | 50,56 |
| ARX(1,3) | 51,30 | 50,36 |
| ARX(1,4) | 46,41 | 46,09 |
| ARX(2,1) | 6,14 | 4,64 |
| ARX(2,2) | 5,95 | 4,58 |
| ARX(2,3) | 5,96 | 4,78 |
| ARX(2,4) | 5,57 | 4,22 |
| ARX(3,1) | 6,02 | 4,69 |
| ARX(3,2) | 7,05 | 5,89 |
| ARX(3,3) | 7,01 | 5,86 |
| ARX(3,4) | 6,30 | 4,93 |
| ARX(4,1) | 6,04 | 4,86 |
| ARX(4,2) | 7,23 | 6,02 |
| ARX(4,3) | 7,26 | 5,75 |
| ARX(4,4) | 6,86 | 5,35 |

Leitura: com dois ou mais atrasos de saída (o sistema é de 2ª ordem), o erro de simulação livre fica entre 5,6 e 7,3 mV, a mesma ordem de grandeza do ARX publicado no multisseno (6,95 mV, Champneys et al., Tabela 3; o número publicado é de outro trecho, o teste, e não é comparado aqui). Com um atraso de saída o modelo não representa a ressonância e erra cerca de 50 mV. Carregador, unidades e métrica estão coerentes. Isto não é a seleção do ARX do E007 (essa usa a grade da seção 5.1 e o código dos tradicionais).

## 7. Patches necessários no protocolo (não aplicados)

**`protocolo_v2.load_final_test`: nenhum.** A função devolve todas as chaves do arquivo de teste.

**`avaliar_teste_final.py`, camada B: nenhum para funcionar.** `teste_final_u` (28, 2047) e `teste_final_y` (28, 2048) seguem o formato de trajetórias de comprimento igual; as origens, o bootstrap (por segmento) e o veredito de H3 saem como nos outros cenários, desde que a seleção congelada traga `h3` com `confianca` 0,98333 (`layer_b.h3_confidence`). Cosmético: as colunas e o `resumo.md` dizem "m"; no E007 os valores são volts (multiplicar por 1.000 para mV). Proposta: ler `config.get("units")` e rotular.

**`avaliar_teste_final.py`, grupos de amplitude (camada B):** a seção 3.3 pede também o resultado "por grupo: janela dentro ou fora da faixa de |y| do treino". Proposta (a regra está em `layer_b.amplitude_groups`): janela dentro se o máximo de |y| nos 50 alvos não passa de max |y| do treino. Patch sugerido, depois de `evaluations = ...` em `run`:

```python
    if "layer_b" in config:
        from protocolo_v2 import rollout_targets
        from experimento_linear import evaluation_origins
        origins = evaluation_origins(test["teste_final_u"].shape[1], settings)
        targets = rollout_targets(test["teste_final_y"], origins, settings["selection_horizon"])
        inside = np.abs(targets).max(axis=1) <= np.abs(development["treino_y"]).max()
        groups = {}
        for name, ev in evaluations.items():
            for member in ev["members"]:  # previsões guardadas em member["measured"]["prediction"]
                pred = member["measured"]["prediction"][:, :settings["selection_horizon"]]
                for label, mask in (("dentro", inside), ("fora", ~inside)):
                    err = (pred[mask] - targets[mask]) ** 2
                    groups.setdefault(name, {}).setdefault(label, []).append(
                        float(np.sqrt(err.mean())) if mask.any() else None)
        write_json(out / "grupos-amplitude.json", {"janelas_dentro": int(inside.sum()),
                                                   "janelas_fora": int((~inside).sum()), "rmse_V": groups})
```

(Descritivo, sem bootstrap; `member["measured"]["prediction"]` existe quando as previsões são finitas, como em `summarize_rollouts`.)

**`avaliar_teste_final.py`, camada A (necessário):** a camada A não cabe em `evaluate_members` (uma origem, H = 50, horizonte de 21.637 a 40.424 passos, comprimentos diferentes). Proposta: nova função, chamada depois de `load_final_test` com os mesmos membros e o mesmo uso do teste:

```python
def evaluate_layer_a(families, test, config):
    """Camada A do E007: simulação livre de cada teste inteiro, contrato com H = 50 e uma origem."""
    from protocolo_v2 import simulate_checked
    spec, factor = config["layer_a"], config["units"]["report_factor"]
    h, t = spec["history"], spec["origin"]                      # 50 e 50
    result = {}
    for name, members in families.items():
        result[name] = []
        for model in members:
            row = {}
            for test_name in spec["tests"]:
                u, y = test[f"camada_a_{test_name}_u"], test[f"camada_a_{test_name}_y"]
                y_past, u_past = y[None, t - h + 1:t + 1], u[None, t - h:t]   # y[1..50], u[0..49]
                u_future = u[None, t:len(y) - 1]                              # u[50..L-2] -> ŷ[51..L-1]
                y_hat = simulate_checked(model, y_past, u_past, u_future)[0]
                err = y[t + 1:] - y_hat
                row[test_name] = factor * float(np.sqrt(np.mean(err ** 2))) if np.isfinite(err).all() else None
            result[name].append(row)
    return result
```

e em `run`: `write_json(out / "camada-a.json", evaluate_layer_a(families, test, config))` quando `"layer_a" in config`, com uma tabela "multisseno / flecha completa / flecha sem extrapolação, em mV" no `resumo.md`. Requisito para os adaptadores (Onda 2 e redes): aceitar H = 50 e K de até 40.424 passos. A variante `janela` do estado inicial dos tradicionais estima o estado com 256 medições; com H = 50 ela precisa usar as 50 disponíveis (ou o E007 camada A usa só a variante `medido`). Isso é decisão do grupo e deve entrar por emenda antes da seleção.

## 8. Testes

```powershell
$env:PYTHONUTF8 = "1"; .venv\Scripts\python.exe -m unittest discover -s experimentos -p "test_dados_silverbox.py" -v
```

Resultado em 21/11/2026: 18 testes, todos aprovados (1,1 s). Cobrem, num registro sintético (flecha, folgas de 100 amostras com offset, extensão periódica de 80 e período de 256): detecção de realizações, folgas e flecha; índices errados reprovados e montagem recusada (sem correção); segmentos sem cruzar folga e realização 8 fora; contagem da divisão real (24/4/9+19) sem o arquivo; separação entre desenvolvimento e teste (saída marcada nos testes nunca aparece no desenvolvimento; `load_development` lê; `load_final_test` recusa sem seleção); recusa de membros inseguros ou inesperados no zip e de respostas HTML ou com hash errado no download; validação da conversão (variável ausente, não finito, comprimentos, matriz, complexo, texto) e conversão em `python -I` sem importar o protocolo. Dois testes usam o arquivo real e são pulados quando ele não existe (hash do conteúdo convertido, estrutura, 1.342 raias; leitura do cenário por `load_development` e hashes do manifesto); eles não abrem o teste final.

## 9. Como refazer

Da raiz do repositório, com `PYTHONUTF8=1` e no máximo 2 threads:

```powershell
$env:PYTHONUTF8 = "1"; $env:OMP_NUM_THREADS = "2"; $env:OPENBLAS_NUM_THREADS = "2"
.venv\Scripts\python.exe -I -X utf8 experimentos\dados_silverbox.py baixar
.venv\Scripts\python.exe -I -X utf8 experimentos\dados_silverbox.py converter
.venv\Scripts\python.exe experimentos\dados_silverbox.py conferir
.venv\Scripts\python.exe experimentos\dados_silverbox.py montar
.venv\Scripts\python.exe experimentos\dados_silverbox.py sanidade
```

`baixar` reaproveita o zip se ele existir (e confere o hash) e exige pasta vazia para baixar de novo; recusa HTML, hash ou tamanho diferentes. `montar` recusa a pasta `e007/` existente (use `--output` para outra). `converter` e `baixar` só dependem da biblioteca padrão, de numpy e de scipy e rodam em modo isolado.

## 10. O que não foi verificado

- A frequência de amostragem (não está no arquivo; só a coerência das raias com fs = 610,35 Hz e banda de 200 Hz).
- Igualdade com o pacote `nonlinear-benchmarks` (não instalado); os índices vêm do levantamento, que leu o código dele.
- Os `.csv` e o registro Schroeder (não extraídos).
- Se o offset de 6,2 mV da entrada deve ser removido: seguimos o carregador oficial, que não remove.
