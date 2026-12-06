"""Dados da animação da apresentação, a partir de `simulacoes.npz` de uma leitura dos testes novos.

Não abre o teste novo nem o teste final e não roda modelo nenhum: lê só o `simulacoes.npz` que a leitura única
de 04/12 gravou (o mesmo arquivo de `ler --recalcular`), depois de conferir o SHA-256 com `simulacoes.sha256`.
Recusa qualquer caminho de `teste-final/`, `dados-externos/` ou `*-teste-novo-dados-v1/`.

Regras fixas, para o trecho exibido não ser escolhido a dedo:

- trajetória: a de RMSE mediano da rede de referência (Mamba-3) no protocolo de 50 passos, contra a medição
  (com 20 trajetórias, a 10ª em ordem crescente; média entre as sementes);
- semente de cada rede: a de RMSE mediano entre as 5, no teste novo inteiro (50 passos, contra a medição);
- origens: uma a cada `ciclo` passos a partir da primeira (64 no protocolo de 50 passos, 224 no de 200), para
  que as simulações livres exibidas não se sobreponham.

Antes de gravar, confere o RMSE de cada família (teste novo inteiro) com as tabelas do `resumo.md` da leitura
e para se algum divergir.

Uso (caminhos absolutos; `<T>` é a pasta `tcc-ssm`):

    <T>/.venv/Scripts/python.exe -I <T>/apresentacao/scripts/dados_animacao.py \
        <T>/resultados/e008a-teste-novo-leitura-v1 <T>/resultados/e008a-dados-v1/config.json \
        <T>/apresentacao/animacao/dados-e008a.js
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

FORBIDDEN = ("teste-final", "dados-externos", "teste-novo-dados")
NETWORKS = ("mamba3", "gru", "mamba1")
FAMILIES = ("mamba3", "gru", "narx_se", "frols", "narx_completo", "arx", "mamba1")
REFERENCE = "mamba3"
CYCLES = {"protocolo": 64, "longo": 224}
DECIMALS = 5
TOLERANCE = 1e-3  # o resumo.md tem 4 algarismos significativos


def refuse(path):
    text = str(path).replace("\\", "/")
    for name in FORBIDDEN:
        if name in text:
            raise SystemExit(f"Caminho recusado ({name}): {path}")
    return Path(path)


def load(reading):
    npz, noted = reading / "simulacoes.npz", (reading / "simulacoes.sha256").read_text(encoding="utf-8").split()[0]
    digest = hashlib.sha256(npz.read_bytes()).hexdigest()
    if digest != noted:
        raise SystemExit(f"SHA-256 de {npz} não confere com simulacoes.sha256.")
    return np.load(npz, allow_pickle=False), digest


def members_of(z, evaluation, family):
    prefix = f"previsoes__{evaluation}__{family}__m"
    keys = sorted((k for k in z.files if k.startswith(prefix)), key=lambda k: int(k[len(prefix):]))
    return np.stack([z[k] for k in keys])  # (membros, trajetórias × origens, horizonte)


def trajectory_rmse(pred, target, n_traj):
    """RMSE da trajetória: raiz da média, sobre origens e passos, do erro ao quadrado. -> (membros, trajetórias)"""
    err = (pred - target[None]) ** 2
    return np.sqrt(err.reshape(pred.shape[0], n_traj, -1).mean(axis=2))


def summary_tables(reading):
    """RMSE por família nas duas tabelas do resumo.md: protocolo (50 passos) e horizonte longo (coluna 200)."""
    text = (reading / "resumo.md").read_text(encoding="utf-8")
    head, _, long_part = text.partition("## Horizonte longo")
    protocol = {m[1]: float(m[2]) for m in re.finditer(
        r"^\| (\w+) \| \w+ \| \d+ \| ([0-9.e+-]+) \|", head, flags=re.M)}
    long_part = long_part.split("\n## ")[0]
    long = {}
    for m in re.finditer(r"^\| (\w+) \|((?: [0-9.e+-]+ \|){6})", long_part, flags=re.M):
        long[m[1]] = float(m[2].split("|")[4])
    return {"protocolo": protocol, "longo": long}


def rounded(a):
    return np.round(np.asarray(a, dtype=np.float64), DECIMALS).tolist()


def main(argv):
    if len(argv) != 4:
        raise SystemExit(__doc__)
    reading, config_path, out = refuse(argv[1]), refuse(argv[2]), Path(argv[3])
    z, digest = load(reading)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    meta = json.loads(str(z["metadados"]))
    if meta["cenario"] != config["scenario"]:
        raise SystemExit("Cenário da leitura diferente do cenário da configuração.")
    y, clean = z["teste_y"], z["teste_y_limpo"]
    n_traj = y.shape[0]
    noted = summary_tables(reading)

    stats, chosen_member, per_traj = {}, {}, {}
    for evaluation in ("protocolo", "longo"):
        origins = z[f"origens__{evaluation}"]
        target, target_clean = z[f"alvos__{evaluation}"], z[f"alvos_sem_ruido__{evaluation}"]
        horizon = target.shape[1]
        # Ordem das linhas: trajetória primeiro, origem depois (conferido contra a série do teste).
        rebuilt = np.stack([y[t, o + 1:o + 1 + horizon] for t in range(n_traj) for o in origins])
        if not np.array_equal(rebuilt, target):
            raise SystemExit(f"{evaluation}: os alvos não batem com a série do teste na ordem esperada.")
        stats[evaluation], per_traj[evaluation] = {}, {}
        for family in FAMILIES:
            pred = members_of(z, evaluation, family)
            if not np.isfinite(pred).all():
                raise SystemExit(f"{evaluation}/{family}: previsão não finita.")
            measured = trajectory_rmse(pred, target, n_traj)
            true = trajectory_rmse(pred, target_clean, n_traj)
            # Nota da família, como em `protocolo_v2.bootstrap_families`: RMSE de cada membro sobre todas as
            # trajetórias, origens e passos juntos, e depois a média entre os membros.
            pooled, pooled_true = np.sqrt((measured ** 2).mean(axis=1)), np.sqrt((true ** 2).mean(axis=1))
            value = float(pooled.mean())
            if abs(value - noted[evaluation][family]) > TOLERANCE * noted[evaluation][family]:
                raise SystemExit(f"{evaluation}/{family}: RMSE {value:.4e} difere do resumo.md "
                                 f"({noted[evaluation][family]:.4e}).")
            stats[evaluation][family] = {"teste_medicao": value, "teste_sem_ruido": float(pooled_true.mean()),
                                         "resumo_md": noted[evaluation][family]}
            per_traj[evaluation][family] = (measured, true)
            if evaluation == "protocolo":
                order = np.argsort(pooled, kind="stable")
                chosen_member[family] = int(order[(len(order) - 1) // 2])

    reference = per_traj["protocolo"][REFERENCE][0].mean(axis=0)
    order = np.argsort(reference, kind="stable")
    traj = int(order[(n_traj - 1) // 2])

    modes = {}
    for evaluation, cycle in CYCLES.items():
        origins = z[f"origens__{evaluation}"]
        horizon = z[f"alvos__{evaluation}"].shape[1]
        wanted = [int(o) for o in origins if (o - origins[0]) % cycle == 0 and o + horizon < y.shape[1]]
        index = {int(o): i for i, o in enumerate(origins)}
        families = {}
        for family in FAMILIES:
            pred = members_of(z, evaluation, family)
            rows = [traj * len(origins) + index[o] for o in wanted]
            block = pred[:, rows, :]  # (membros, origens exibidas, horizonte)
            measured, true = per_traj[evaluation][family]
            entry = {"previsao": rounded(block[chosen_member[family]]),
                     "membro": chosen_member[family] + 1, "membros": int(pred.shape[0]),
                     "rmse": {"trajetoria_medicao": float(measured[:, traj].mean()),
                              "trajetoria_sem_ruido": float(true[:, traj].mean()),
                              **stats[evaluation][family]}}
            if pred.shape[0] > 1:
                entry["min"], entry["max"] = rounded(block.min(axis=0)), rounded(block.max(axis=0))
            families[family] = entry
        modes[evaluation] = {"horizonte": int(horizon), "ciclo": cycle, "origens": wanted, "familias": families}

    plant, data = config["plant"], config["data"]
    scene = {
        "cenario": meta["cenario"], "natureza": meta["natureza"], "leitura": reading.name,
        "simulacoes_sha256": digest, "gerado_por": "apresentacao/scripts/dados_animacao.py",
        "ts": plant["sample_time"], "planta": plant, "ruido_medicao": data["measurement_noise_std"],
        "trajetoria": traj + 1, "trajetorias": n_traj,
        "regra": {"trajetoria": f"RMSE mediano do {REFERENCE} (50 passos, contra a medição): "
                                f"{(n_traj - 1) // 2 + 1}ª de {n_traj} em ordem crescente",
                  "semente": "RMSE mediano entre as sementes, no teste novo inteiro (50 passos)"},
        "y": rounded(y[traj]), "y_limpo": rounded(clean[traj]),
        "faixa": [float(clean.min()), float(clean.max())],
        "modos": modes,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(scene, ensure_ascii=False, separators=(",", ":"))
    out.write_text("window.CENAS = window.CENAS || {};\n"
                   f"window.CENAS[{json.dumps(scene['cenario'])}] = {payload};\n", encoding="utf-8")

    print(f"{scene['cenario']}: trajetória {traj + 1} de {n_traj}; arquivo {out} ({out.stat().st_size / 1024:.0f} kB)")
    for evaluation in modes:
        print(f"  {evaluation}: horizonte {modes[evaluation]['horizonte']}, "
              f"{len(modes[evaluation]['origens'])} origens exibidas")
        for family in FAMILIES:
            r = modes[evaluation]["familias"][family]["rmse"]
            print(f"    {family:14s} membro {modes[evaluation]['familias'][family]['membro']}  "
                  f"teste {r['teste_medicao']:.4e} (resumo {r['resumo_md']:.3e})  "
                  f"trajetória {r['trajetoria_medicao']:.4e}  sem ruído {r['trajetoria_sem_ruido']:.4e}")


if __name__ == "__main__":
    main(sys.argv)
