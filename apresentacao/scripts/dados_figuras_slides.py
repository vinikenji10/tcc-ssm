# dados_slides.py -- extrai, dos JSON já gravados em resultados/, os números das figuras e do texto novos dos slides
# (fase pós-teste) e confere cada um com o relatório 3. Só lê JSON e treino.json; recusa teste-final/,
# e00N-teste-novo-dados-v1/, dados-externos/ e qualquer .npz/.pkl/.pt.
import json
import math
import sys
from pathlib import Path

R = Path(sys.argv[1])
OUT = Path(sys.argv[2])
PROIBIDO = ("teste-final", "dados-externos")


def ler(rel):
    p = R / rel
    partes = [x.lower() for x in p.parts]
    if any(x in partes for x in PROIBIDO) or any(x.endswith("-teste-novo-dados-v1") for x in partes):
        raise SystemExit(f"caminho proibido: {p}")
    if p.suffix.lower() in (".npz", ".pkl", ".pt"):
        raise SystemExit(f"tipo proibido: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def sig(x, n=4):
    if x is None or not math.isfinite(x):
        return x
    return float(f"{x:.{n - 1}e}")


erros, certos = [], 0


def confere(nome, obtido, esperado, n=4):
    global certos
    if isinstance(esperado, (bool, str)) or esperado is None:
        ok = obtido == esperado
    else:
        ok = sig(obtido, n) == sig(esperado, n)
    if ok:
        certos += 1
    else:
        erros.append(f"{nome}: obtido {obtido!r}, relatório {esperado!r}")


CEN = ["E005", "E006", "E008a", "E008b"]
dados = {"teste_novo": {}, "treino": {}, "latencia": {}, "extensoes": [], "replicacao": {}}

# --- testes novos: RMSE de 50 passos contra a medição, 95 % -----------------------------------------------------
# esperado: relatorio-3.tex, Tabelas tab:pos-rmse-duffing e tab:pos-rmse-e008
ESP_RMSE = {
    "E005": {"narx_completo": 4.841e-10, "narx_se": 8.488e-6, "gru": 1.055e-3, "mamba1": 1.228e-2, "mamba3": 1.708e-2},
    "E006": {"narx_completo": None, "narx_se": 2.015e-2, "gru": 2.041e-2, "mamba1": 2.209e-2, "mamba3": 2.310e-2},
    "E008a": {"narx_completo": 5.558e-2, "narx_se": 4.400e-2, "gru": 2.683e-2, "mamba1": 3.029e-2, "mamba3": 3.548e-2},
    "E008b": {"narx_completo": None, "narx_se": None, "gru": 1.232e-2, "mamba1": 1.701e-2, "mamba3": 2.050e-2},
}
ESP_INT = {
    ("E005", "narx_completo"): (1.599e-10, 7.989e-10), ("E005", "gru"): (8.132e-4, 1.348e-3),
    ("E005", "mamba1"): (2.417e-3, 3.141e-2), ("E005", "mamba3"): (8.679e-3, 2.712e-2),
    ("E006", "narx_se"): (1.999e-2, 2.032e-2), ("E006", "gru"): (2.021e-2, 2.063e-2),
    ("E006", "mamba1"): (2.172e-2, 2.250e-2), ("E006", "mamba3"): (2.257e-2, 2.362e-2),
    ("E008a", "narx_se"): (4.244e-2, 4.566e-2), ("E008a", "gru"): (2.649e-2, 2.717e-2),
    ("E008a", "mamba1"): (2.973e-2, 3.088e-2), ("E008a", "mamba3"): (3.365e-2, 3.726e-2),
    ("E008b", "gru"): (1.205e-2, 1.260e-2), ("E008b", "mamba1"): (1.610e-2, 1.799e-2),
    ("E008b", "mamba3"): (1.849e-2, 2.256e-2),
}
# Tabela tab:pos-comparacoes (rótulos)
ESP_VERED = {
    "E005": {("mamba3", "gru"): "b_menor", ("mamba3", "mamba1"): "equivalentes", ("gru", "mamba1"): "a_menor"},
    "E006": {("mamba3", "gru"): "b_menor", ("mamba3", "mamba1"): "b_menor", ("gru", "mamba1"): "a_menor"},
    "E008a": {("mamba3", "gru"): "b_menor", ("mamba3", "mamba1"): "b_menor", ("gru", "mamba1"): "a_menor"},
    "E008b": {("mamba3", "gru"): "b_menor", ("mamba3", "mamba1"): "b_menor", ("gru", "mamba1"): "a_menor"},
}
ESP_MELHOR = {"E005": "narx_completo", "E006": "narx_se", "E008a": "narx_se", "E008b": "narx_se"}
ESP_H1 = {"E005": 0.0617, "E006": 0.0412, "E008a": 0.0686, "E008b": 0.1133}  # Tabela tab:pos-replicacao

for c in CEN:
    pasta = f"{c.lower()}-teste-novo-leitura-v1"
    iv = ler(f"{pasta}/intervalos-bootstrap.json")
    av = ler(f"{pasta}/avaliacao-teste-novo.json")
    rp = ler(f"{pasta}/replicacao.json")
    bloco = iv["intervals"]["protocolo/medida/trajectory/50"]
    melhor = av["melhor_tradicional_congelado"]
    confere(f"{c} melhor tradicional", melhor, ESP_MELHOR[c])
    fams = {}
    for f in ("narx_completo", "narx_se", "gru", "mamba1", "mamba3"):
        b = bloco["families"][f]
        pt = b["point"] if not b["diverged"] else None
        confere(f"{c} RMSE {f}", pt, ESP_RMSE[c][f])
        if (c, f) in ESP_INT:
            confere(f"{c} int.inf {f}", b["interval"][0], ESP_INT[(c, f)][0])
            confere(f"{c} int.sup {f}", b["interval"][1], ESP_INT[(c, f)][1])
        fams[f] = {"point": pt, "interval": b["interval"] if not b["diverged"] else None,
                   "members": b["members"], "diverged": b["diverged"]}
    comps = {}
    for comp in bloco["comparisons"]:
        k = (comp["a"], comp["b"])
        if k in ESP_VERED[c]:
            confere(f"{c} rótulo {k}", comp["verdict"], ESP_VERED[c][k])
            comps[f"{k[0]}-{k[1]}"] = {"difference": comp["difference"], "interval": comp["interval"],
                                       "verdict": comp["verdict"]}
    for k in ESP_VERED[c]:
        if f"{k[0]}-{k[1]}" not in comps:
            erros.append(f"{c}: comparação {k} ausente")
    confere(f"{c} H1 NRMSE", rp["h1"]["nrmse_medio"], ESP_H1[c], 3)
    confere(f"{c} regra do H3", rp["h3"]["regra_do_h3_satisfeita"], False)
    dados["teste_novo"][c] = {"melhor_tradicional": melhor, "familias": fams, "comparacoes": comps,
                              "unidade": iv["unidade"]}
    dados["replicacao"][c] = {"nrmse_medio": rp["h1"]["nrmse_medio"],
                              "regra_do_h3_satisfeita": rp["h3"]["regra_do_h3_satisfeita"]}

# contagens afirmadas nos slides
gru_frente = sum(all(dados["teste_novo"][c]["comparacoes"][k]["verdict"] == v
                     for k, v in (("mamba3-gru", "b_menor"), ("gru-mamba1", "a_menor"))) for c in CEN)
m1_frente = sum(dados["teste_novo"][c]["comparacoes"]["mamba3-mamba1"]["verdict"] == "b_menor" for c in CEN)
confere("GRU à frente do Mamba-3 e do Mamba-1 (cenários)", gru_frente, 4)
confere("Mamba-1 à frente do Mamba-3 (cenários)", m1_frente, 3)
# 600 épocas no teste novo do E006 (relatório, parágrafo "600 épocas no teste novo do E006")
iv6 = ler("e006-teste-novo-leitura-v1/intervalos-bootstrap.json")["intervals"]["protocolo/medida/trajectory/50"]
confere("E006 Mamba-3 600 épocas", iv6["families"]["mamba3_600ep"]["point"], 2.316e-2)
confere("E006 GRU 600 épocas", iv6["families"]["gru_600ep"]["point"], 2.071e-2)
for comp in iv6["comparisons"]:
    if (comp["a"], comp["b"]) == ("mamba3", "mamba3_600ep"):
        confere("E006 Mamba-3 − Mamba-3 600ep rótulo", comp["verdict"], "equivalentes")
    if (comp["a"], comp["b"]) == ("mamba3_600ep", "gru_600ep"):
        confere("E006 Mamba-3 600ep − GRU 600ep rótulo", comp["verdict"], "b_menor")
dados["teste_novo"]["E006"]["extra_600ep"] = {f: iv6["families"][f]["point"] for f in ("mamba3_600ep", "gru_600ep")}

# --- registros de treino: Tabela tab:pos-treino ----------------------------------------------------------------
PASTAS = {"mamba3": "{c}-mamba3-v1", "mamba1": "{c}-mamba1-v1", "gru": "{c}-gru-v1"}
TAXAS = [("1e-3", 1e-3), ("3e-3", 3e-3), ("1e-2", 1e-2)]
TODOS = ["E005", "E006", "E007", "E008a", "E008b"]
ESP_TREINO = {  # (Mamba-3 treino, val, Mamba-1 treino, val, GRU treino, val); None = treino fora das contas
    ("E005", "1e-3"): (9.075e-3, 1.209e-2, 4.212e-3, 7.423e-3, 1.016e-3, 1.413e-3),
    ("E005", "3e-3"): (9.925e-3, 1.435e-2, 2.583e-3, 4.228e-3, 6.444e-4, 8.768e-4),
    ("E005", "1e-2"): (1.188e-2, 1.596e-2, 1.667e-3, 2.650e-3, 6.252e-4, 1.095e-3),
    ("E006", "1e-3"): (2.335e-2, 2.539e-2, 2.191e-2, 2.364e-2, 2.043e-2, 2.043e-2),
    ("E006", "3e-3"): (2.372e-2, 2.713e-2, 2.151e-2, 2.301e-2, 2.030e-2, 2.035e-2),
    ("E006", "1e-2"): (None, 1.371e-1, 2.087e-2, 2.204e-2, 2.011e-2, 2.039e-2),
    ("E007", "1e-3"): (2.046, 1.977, 0.9178, 0.9615, 0.9430, 0.9188),
    ("E007", "3e-3"): (1.827, 1.769, 0.6837, 0.7254, 0.5326, 0.5163),
    ("E007", "1e-2"): (1.536, 1.454, 0.5064, 0.5386, 0.4058, 0.4113),
    ("E008a", "1e-3"): (3.803e-2, 4.151e-2, 3.064e-2, 3.373e-2, 3.064e-2, 3.153e-2),
    ("E008a", "3e-3"): (3.835e-2, 4.191e-2, 2.767e-2, 3.097e-2, 2.615e-2, 2.703e-2),
    ("E008a", "1e-2"): (4.031e-2, 4.482e-2, 2.657e-2, 3.061e-2, 2.502e-2, 2.651e-2),
    ("E008b", "1e-3"): (1.913e-2, 2.108e-2, 1.497e-2, 1.687e-2, 1.255e-2, 1.287e-2),
    ("E008b", "3e-3"): (1.956e-2, 2.079e-2, 1.295e-2, 1.548e-2, 1.147e-2, 1.207e-2),
    ("E008b", "1e-2"): (2.004e-2, 2.164e-2, None, 1.802e-2, 1.091e-2, 1.179e-2),
}
comparaveis, m3_maior, razoes_fora, razoes_e005, todos_300 = 0, 0, [], [], 0
for c in TODOS:
    fator = 1000.0 if c == "E007" else 1.0
    for rot, taxa in TAXAS:
        linha, completos = {}, True
        for rede, molde in PASTAS.items():
            pasta = molde.format(c=c.lower())
            if c == "E006" and rede == "gru":
                pasta = "e006-gru-v2"
            tr, va, ok = [], [], True
            for s in (1, 2):
                t = ler(f"{pasta}/treinos/lr{rot}-multi_step/semente{s}/treino.json")
                ultimas = [e["perda_treino"] for e in t["epocas"][-10:]
                           if e["perda_treino"] is not None and math.isfinite(e["perda_treino"])]
                fim = min(ultimas) if ultimas else float("nan")
                tr.append(math.sqrt(fim) * t["normalizacao"]["y"]["std"] * fator if math.isfinite(fim) else float("nan"))
                va.append(t["melhor_rmse_validacao_m"] * fator)
                if t["epocas_executadas"] != 300:
                    ok = False
                else:
                    todos_300 += 1
            linha[rede] = {"treino": sum(tr) / 2 if ok else None, "validacao": sum(va) / 2, "ok": ok}
            completos &= ok
        esp = ESP_TREINO[(c, rot)]
        for i, rede in enumerate(("mamba3", "mamba1", "gru")):
            confere(f"treino {c} {rot} {rede}", linha[rede]["treino"], esp[2 * i])
            confere(f"validação {c} {rot} {rede}", linha[rede]["validacao"], esp[2 * i + 1])
        if completos:
            comparaveis += 1
            if linha["mamba3"]["treino"] > linha["mamba1"]["treino"] and linha["mamba3"]["treino"] > linha["gru"]["treino"]:
                m3_maior += 1
            for rede in linha:
                r = linha[rede]["validacao"] / linha[rede]["treino"]
                (razoes_e005 if c == "E005" else razoes_fora).append(r)
        dados["treino"][f"{c}|{rot}"] = linha
confere("treinos até a época 300 (de 90)", todos_300, 88)
confere("combinações comparáveis", comparaveis, 13)
confere("Mamba-3 com treino maior que Mamba-1 e GRU", m3_maior, 13)
confere("razão validação/treino mín. fora do E005", min(razoes_fora), 0.947, 3)
confere("razão validação/treino máx. fora do E005", max(razoes_fora), 1.195, 3)
confere("razão validação/treino mín. E005", min(razoes_e005), 1.332, 3)
confere("razão validação/treino máx. E005", max(razoes_e005), 1.762, 3)
# 600 épocas do E006, taxa 1e-3, sementes 1 e 2 (relatório: 2,188e-2)
v600 = []
for s in (1, 2):
    t = ler(f"e006-mamba3-600ep-v1/treinos/longo-600ep-lr1e-3-multi_step/semente{s}/treino.json")
    v600.append(math.sqrt(min(e["perda_treino"] for e in t["epocas"][-10:])) * t["normalizacao"]["y"]["std"])
confere("E006 Mamba-3 600 épocas, treino", sum(v600) / 2, 2.188e-2)
dados["treino_600_e006"] = sum(v600) / 2

# --- parâmetros -------------------------------------------------------------------------------------------------
par = {}
for rede, pasta in (("mamba3", "e006-mamba3-v1"), ("mamba1", "e006-mamba1-v1"), ("gru", "e006-gru-v2")):
    par[rede] = ler(f"{pasta}/treinos/lr1e-3-multi_step/semente1/treino.json")["parametros"]
confere("parâmetros Mamba-3", par["mamba3"], 34949)
confere("parâmetros Mamba-1", par["mamba1"], 34945)
confere("parâmetros GRU", par["gru"], 35087)

# --- extensões de taxa --------------------------------------------------------------------------------------------
EXT = [("e005-mamba3-taxa-v1", "Mamba-3", "E005"), ("e007-mamba3-taxa-v1", "Mamba-3", "E007"),
       ("e008a-mamba3-taxa-v1", "Mamba-3", "E008a"), ("e006-gru-taxa-v1", "GRU", "E006"),
       ("e008b-gru-taxa-v1", "GRU", "E008b"), ("e005-mamba1-v1", "Mamba-1", "E005"),
       ("e006-mamba1-v1", "Mamba-1", "E006"), ("e007-mamba1-v1", "Mamba-1", "E007"),
       ("e008b-mamba1-v1", "Mamba-1", "E008b")]
mudaram = 0
for pasta, rede, c in EXT:
    e = ler(f"{pasta}/selecao-validacao.json")["extensao"]
    if not e.get("feita"):
        erros.append(f"extensão não feita: {pasta}")
    mudaram += bool(e["mudou"])
    dados["extensoes"].append({"rede": rede, "cenario": c, "mudou": e["mudou"]})
e8a = ler("e008a-mamba1-v1/selecao-validacao.json")["extensao"]
confere("Mamba-1 do E008a sem extensão", bool(e8a.get("feita")), False)
confere("extensões", len(EXT), 9)
confere("extensões que mudaram a escolha", mudaram, 0)

# --- latência (Tabela tab:pos-latencia) -------------------------------------------------------------------------
lat = {}
for c in TODOS:
    L = ler(f"latencia-pos-teste-v1/{c.lower()}/latencia.json")
    for f in L["familias"]:
        if not f.get("medido"):
            continue
        chave = (f["familia"], f["dispositivo"])
        lat.setdefault(chave, {"inicial": [], "marginal": [], "step": []})
        lat[chave]["inicial"].append(f["tempo_inicial_s"] * 1e3)
        lat[chave]["marginal"].append(f["latencia_marginal_s"] * 1e3)
        if f.get("latencia_step_s") is not None:
            lat[chave]["step"].append(f["latencia_step_s"] * 1e3)
ESP_LAT = {  # marginal [ms], mín. e máx. entre os cinco cenários
    ("arx", "cpu"): (0.00437, 0.00470), ("narx_completo", "cpu"): (0.00728, 0.0133),
    ("frols", "cpu"): (0.00868, 0.00911), ("narx_se", "cpu"): (0.00870, 0.00905),
    ("gru", "cuda"): (0.173, 0.268), ("gru", "cpu"): (0.0620, 0.0660),
    ("mamba1", "cuda"): (0.719, 0.761), ("mamba1", "cpu"): (0.262, 0.271),
    ("mamba3", "cuda"): (1.73, 1.80), ("mamba3", "cpu"): (0.491, 0.503),
}
for k, (lo, hi) in ESP_LAT.items():
    if k not in lat:
        erros.append(f"latência ausente: {k}")
        continue
    confere(f"latência marginal mín. {k}", min(lat[k]["marginal"]), lo, 3)
    confere(f"latência marginal máx. {k}", max(lat[k]["marginal"]), hi, 3)
dados["latencia"] = {f"{k[0]}|{k[1]}": v for k, v in lat.items()}
# razões na CPU por cenário (relatório: Mamba-3/GRU de 7,5 a 8,0)
raz = []
for c in TODOS:
    L = {(f["familia"], f["dispositivo"]): f for f in ler(f"latencia-pos-teste-v1/{c.lower()}/latencia.json")["familias"]}
    raz.append(L[("mamba3", "cpu")]["latencia_marginal_s"] / L[("gru", "cpu")]["latencia_marginal_s"])
confere("latência Mamba-3/GRU CPU mín.", min(raz), 7.5, 2)
confere("latência Mamba-3/GRU CPU máx.", max(raz), 8.0, 2)

# --- replicação das contas (Tabela tab:pos-replicacao, coluna do teste novo) ------------------------------------
rp5 = ler("e005-teste-novo-leitura-v1/replicacao.json")
confere("H2 sinal E005, diferença", rp5["h2"]["diferenca"], 1.708e-2)
confere("H2 sinal E005, rótulo", rp5["h2"]["verdict"], "b_menor")
ESP_H3 = {("E006", "narx_se"): 2.951e-3, ("E006", "gru"): 2.686e-3,
          ("E008a", "narx_se"): -8.522e-3, ("E008a", "gru"): 8.645e-3}
for c in ("E006", "E008a"):
    rp = ler(f"{c.lower()}-teste-novo-leitura-v1/replicacao.json")
    confere(f"{c} confiança do H3", round(rp["h3"]["confidence"], 5), 0.98333, 5)
    for comp in rp["h3"]["comparisons"]:
        confere(f"{c} H3 Mamba-3 − {comp['b']}", comp["difference"], ESP_H3[(c, comp["b"])])
        dados["replicacao"][c][f"h3_{comp['b']}"] = comp["difference"]

# --- 600 épocas na validação (Tabela tab:pos-600) ---------------------------------------------------------------
ESP_600 = {("E006", "mamba3"): (2.539e-2, 2.373e-2, 2.349e-2, 2.301e-2, "lr1e-3-multi_step", "e006-mamba3-v1"),
           ("E006", "gru"): (2.035e-2, 2.051e-2, 2.052e-2, 2.016e-2, "lr3e-3-multi_step", "e006-gru-v2"),
           ("E007", "mamba3"): (1.454, 2.507, 1.699, 1.511, "lr1e-2-multi_step", "e007-mamba3-v1"),
           ("E007", "gru"): (0.4113, 0.3370, 0.3070, 0.3607, "lr1e-2-multi_step", "e007-gru-v1")}
for (c, rede), (e300, e600_12, e600, eesc, rot, pasta) in ESP_600.items():
    fator = 1000.0 if c == "E007" else 1.0
    sel = ler(f"{c.lower()}-selecao-pos-teste-v1.json")["familias"]
    cand = {x["rotulo"]: x["nota"] for x in ler(f"{pasta}/selecao-validacao.json")["candidatos"]}
    ps = sel[f"{rede}_600ep"]["nota_validacao"]["por_semente"]
    confere(f"600 {c} {rede}: 300 épocas s1-2", fator * cand[rot], e300)
    confere(f"600 {c} {rede}: 600 épocas s1-2", fator * (ps["1"] + ps["2"]) / 2, e600_12)
    confere(f"600 {c} {rede}: 600 épocas, 5 sementes", fator * sel[f"{rede}_600ep"]["nota_validacao"]["rmse_trajetoria_m"], e600)
    confere(f"600 {c} {rede}: escolhida", fator * sel[rede]["nota_validacao"]["rmse_trajetoria_m"], eesc)

print(f"conferências certas: {certos}; erros: {len(erros)}")
for e in erros:
    print("ERRO", e)
if erros:  # não grava números que divergem do relatório
    raise SystemExit(f"{len(erros)} divergência(s): {OUT} não foi gravado")
OUT.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
