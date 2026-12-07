"""Maior saída que cada rede congelada consegue produzir, pela estrutura da rede.

Para os slides "Por que um NARX polinomial pode divergir" e "O Mamba-3 pode divergir?" do deck (07/12/2026).
Só lê pesos (modelo.pt) e JSON já gravados; não treina, não simula e não abre dados de teste.

A conta, em unidades normalizadas (y_norm = (y - média) / desvio, estatísticas do treino):
  GRU     o estado fica em (-1, 1): é uma média ponderada entre o estado anterior e uma tanh, a partir de zero.
          A saída é linear no estado: |y_norm| <= soma |w_i| + |b|.
  Mamba   antes da saída há uma RMSNorm: o vetor de 64 números sai com norma no máximo raiz(64) = 8, vezes o
          ganho g aprendido. A saída é linear: |y_norm| <= 8 * norma(w * g) + |b| (Cauchy-Schwarz).
São limites superiores: a rede pode nunca chegar a eles. Em unidades físicas: |y| <= |média| + desvio * limite.
O limiar de divergência do protocolo é 10 vezes a maior |y| do treino (limit_m de avaliacao-teste-final.json).

Uso: python limite_saida_redes.py <pasta resultados> <saida.json>
"""
import json
import math
import sys

import torch

RESULTADOS, SAIDA = sys.argv[1], sys.argv[2]
CENARIOS = ["e005", "e006", "e007", "e008a", "e008b"]


def limite_normalizado(familia, estado):
    w = estado["head.weight"].double().flatten()
    b = float(estado["head.bias"].double().abs().sum())
    if familia == "gru":
        return float(w.abs().sum()) + b
    g = estado["final_norm.weight"].double().flatten()
    return math.sqrt(g.numel()) * float((w * g).norm()) + b


saida = {"descricao": __doc__.strip().splitlines()[0], "cenarios": {}}
for cenario in CENARIOS:
    selecao = json.load(open(f"{RESULTADOS}/{cenario}-selecao-v1.json", encoding="utf-8"))["familias"]
    pos = json.load(open(f"{RESULTADOS}/{cenario}-selecao-pos-teste-v1.json", encoding="utf-8"))["familias"]
    avaliacao = json.load(open(f"{RESULTADOS}/{cenario}-teste-final-v1/avaliacao-teste-final.json", encoding="utf-8"))
    membro = avaliacao["gru"][0] if isinstance(avaliacao["gru"], list) else avaliacao["gru"]
    limiar = membro["divergence"]["limit_m"]
    maior_treino = limiar / 10
    familias = {"gru": selecao["gru"], "mamba3": selecao["mamba3"]}
    if "mamba1" in pos:
        familias["mamba1"] = pos["mamba1"]
    registro = {"maior_y_treino": maior_treino, "limiar_divergencia": limiar, "familias": {}}
    for nome, familia in familias.items():
        limites = []
        for m in familia["membros"]:
            ponto = torch.load(f"{RESULTADOS}/{m['artefatos']['modelo']['caminho']}", map_location="cpu",
                               weights_only=False)
            norma = ponto["normalizacao"]["y"]
            limites.append(abs(norma["mean"]) + norma["std"] * limite_normalizado(nome, ponto["estado"]))
        registro["familias"][nome] = {
            "limite_por_semente": limites,
            "maior_limite": max(limites),
            "maior_limite_sobre_maior_y_treino": max(limites) / maior_treino,
            "maior_limite_sobre_limiar": max(limites) / limiar,
        }
    saida["cenarios"][cenario] = registro

resumo = {}
for nome in ["gru", "mamba3", "mamba1"]:
    razoes = [c["familias"][nome]["maior_limite_sobre_maior_y_treino"] for c in saida["cenarios"].values()
              if nome in c["familias"]]
    resumo[nome] = {"menor_razao": min(razoes), "maior_razao": max(razoes)}
saida["resumo_maior_saida_sobre_maior_y_treino"] = resumo
json.dump(saida, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for cenario, c in saida["cenarios"].items():
    print(cenario, "maior |y| do treino %.4g" % c["maior_y_treino"],
          " ".join("%s %.2fx" % (n, f["maior_limite_sobre_maior_y_treino"]) for n, f in c["familias"].items()))
print(json.dumps(resumo))
