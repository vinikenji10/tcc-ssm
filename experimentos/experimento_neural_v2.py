"""Executor das redes do pré-registro da A3: busca em duas etapas de sementes (seção 6.4) ou varredura (seção 7).

Uso (sempre com PYTHONUTF8=1):

    python experimentos/experimento_neural_v2.py --dados <pasta do cenário> --familia mamba3 --saida <pasta nova>
    python experimentos/experimento_neural_v2.py ... --smoke                 # duas épocas: só testa o fluxo
    python experimentos/experimento_neural_v2.py ... --retomar               # continua uma execução interrompida
    python experimentos/experimento_neural_v2.py ... --varredura --taxa 0.003 --perda multi_step \
        [--trajetorias-treino 5]                                             # E009: uma configuração, sementes 1 a 3
    python experimentos/experimento_neural_v2.py ... --sensibilidade --taxa 0.003   # Emenda 2, item 5 (descritiva)

Busca: as 6 configurações (3 taxas × 2 perdas) treinam com as sementes 1 e 2; nota = média do melhor RMSE de
validação; configuração com semente sem ponto válido é descartada. A de menor nota (desempate de
`select_candidate`) treina com as sementes 3, 4 e 5; se alguma ficar sem ponto válido, é descartada e a seguinte
ocupa o lugar. Cada treino roda num processo próprio (até `--paralelo` ao mesmo tempo, `--threads` threads de
CPU cada) e grava `treinos/<configuração>/semente<k>/` com `modelo.pt`, `curvas.csv`, `treino.json` (gravado por
último: a presença dele marca o treino como concluído) e `log.txt`.

Saídas: `plano.json` (o que define a execução, conferido ao retomar), `selecao-validacao.json` (todos os
candidatos, descartes, a escolha e a entrada de família pronta para `protocolo_v2.freeze_selection`, com caminhos
relativos a esta pasta; `family_entry` os reescreve para outra pasta) e `execucao.json` (versões, dispositivo,
hashes e tempos). Nada aqui lê `teste-final/`.

`--sensibilidade` (Emenda 2, item 5, desligada por padrão): perda de vários passos com 600 épocas, na taxa dada,
sementes 1 a 5. É descritiva: `plano.json`, `selecao-validacao.json` e `execucao.json` levam `"natureza"`
descritiva e um aviso, os treinos ficam em `treinos/sensibilidade-600ep-.../` e a escolha da entrada de família
também traz a natureza. Não substitui a execução confirmatória nem entra em H3.
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import platform
import subprocess
import sys
from pathlib import Path
from time import perf_counter, sleep

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PLAN_FORMAT = "tcc-ssm/execucao-neural/v1"
RECORD_FORMAT = "tcc-ssm/treino-neural/v1"
SELECTION_FORMAT = "tcc-ssm/selecao-validacao-neural/v1"
NATURE = {"busca": "confirmatória (pré-registro, seção 6.4)",
          "varredura": "descritiva (E009, pré-registro, seção 7)",
          "sensibilidade": ("DESCRITIVA (Emenda 2, item 5): análise de sensibilidade ao tempo de treino; não é a "
                            "execução confirmatória, não substitui a escolha do cenário e não entra em H3")}
WORKER_ENV = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")


def import_torch_modules():
    """Importa torch só quando necessário (o processo principal não precisa da GPU até a conferência final)."""
    import torch
    import treino_neural_v2
    return torch, treino_neural_v2


from protocolo_v2 import (DEFAULT_CODE_FILES, DEVELOPMENT_FILE, build_members, evaluation_settings,  # noqa: E402
                          load_development, now_iso, read_json, select_candidate, sha256_file, sha256_text,
                          validation_score, write_json)
from experimento_linear import normalization_from_training  # noqa: E402


# ---------------------------------------------------------------------------------------------------
# Configuração

def pre_registered():
    from treino_neural_v2 import PRE_REGISTERED
    return copy.deepcopy(PRE_REGISTERED)


def check_mirror(mirror, base):
    """Confere o espelho `grids.networks` da configuração dos dados contra os valores do pré-registro."""
    problems = []

    def same(label, a, b):
        if a != b:
            problems.append(f"{label}: configuração {a!r}, pré-registro {b!r}")
    for family, arch in base["families"].items():
        given = mirror.get("families", {}).get(family, {})
        for key, value in arch.items():
            if key in given:
                same(f"families.{family}.{key}", given[key], value)
    same("parameters mamba3", mirror.get("families", {}).get("mamba3", {}).get("parameters_reference", 34949),
         base["expected_parameters"]["mamba3"])
    same("parameters gru", mirror.get("families", {}).get("gru", {}).get("parameters_expected", 35087),
         base["expected_parameters"]["gru"])
    same("learning_rates", [float(x) for x in mirror.get("learning_rates", base["learning_rates"])],
         base["learning_rates"])
    for loss, values in base["losses"].items():
        for key, value in mirror.get("losses", {}).get(loss, {}).items():
            same(f"losses.{loss}.{key}", value, values.get(key))
    for key in ("batch_size", "optimizer", "weight_decay", "grad_clip", "lr_schedule", "eval_every",
                "patience_evaluations", "selection_seeds", "final_seeds"):
        if key in mirror:
            same(key, mirror[key], base[key])
    if problems:
        raise ValueError("grids.networks difere do pré-registro: " + "; ".join(problems))


def network_settings(config, smoke=False):
    base = pre_registered()
    mirror = config.get("grids", {}).get("networks")
    if mirror:
        check_mirror(mirror, base)
    if smoke:  # só verifica o fluxo; não serve como resultado
        for loss in base["losses"].values():
            loss["max_epochs"] = 2
        base["eval_every"] = 1
    return base


def lr_label(lr):
    mantissa, exponent = f"{lr:.0e}".split("e")
    return f"{mantissa}e{int(exponent)}"


def config_label(lr, loss):
    return f"lr{lr_label(lr)}-{loss}"


def search_grid(base):
    """Ordem da grade (desempate): taxa por fora, perda por dentro, como em "3 taxas × 2 perdas"."""
    return [(lr, loss) for lr in base["learning_rates"] for loss in ("one_step", "multi_step")]


# ---------------------------------------------------------------------------------------------------
# Trabalhos (um treino cada)

def job_spec(plan, lr, loss, seed):
    from treino_neural_v2 import training_settings
    base = plan["redes"]
    label = config_label(lr, loss)
    if plan["modo"] == "sensibilidade":
        label = f"sensibilidade-{plan['sensibilidade']['max_epocas']}ep-{label}"
    return {"familia": plan["familia"], "arquitetura": base["families"][plan["familia"]],
            "rotulo": label, "perda": loss, "taxa": lr, "semente": seed,
            "treino": training_settings(loss, lr, base), "trajetorias_treino": plan["trajetorias_treino"],
            "dados": plan["dados"]["diretorio"], "dispositivo": plan["dispositivo"],
            "pasta": f"treinos/{label}/semente{seed}"}


def record_path(out, job):
    return Path(out) / job["pasta"] / "treino.json"


def job_done(out, job):
    path = record_path(out, job)
    if not path.is_file():
        return False
    record = read_json(path)
    if record.get("formato") != RECORD_FORMAT or record.get("trabalho") != json.loads(json.dumps(job)):
        raise RuntimeError(f"{path} existe mas não corresponde a este trabalho; não sobrescrevo.")
    return True


def load_record(out, job):
    return read_json(record_path(out, job))


def write_curves(path, record):
    evaluations = {e["epoca"]: e for e in record["avaliacoes"]}
    with Path(path).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["epoca", "perda_treino", "segundos_treino", "rmse_validacao_m", "divergiu", "melhorou"])
        for e in record["epocas"]:
            ev = evaluations.get(e["epoca"], {})
            writer.writerow([e["epoca"], e["perda_treino"], f"{e['segundos_treino']:.4f}",
                             ev.get("rmse_validacao_m", ""), ev.get("divergiu", ""), ev.get("melhorou", "")])


def run_worker(job_path):
    """Processo de um treino. Grava o checkpoint e as curvas e, por último, `treino.json`."""
    job_path = Path(job_path)
    job = read_json(job_path)
    torch, tn = import_torch_modules()
    tn.configure_determinism(job["threads"])
    out_dir = job_path.parent
    development, _ = load_development(job["dados"])
    config = read_json(Path(job["dados"]) / "config.json")
    settings = evaluation_settings(config)
    spec = job["trabalho"]
    print(f"{now_iso()} início: {spec['familia']} {spec['rotulo']} semente {spec['semente']} "
          f"em {spec['dispositivo']} ({torch.get_num_threads()} threads)", flush=True)
    record, state = tn.train_run(spec["familia"], spec["arquitetura"], spec["treino"], spec["semente"], development,
                                 settings, spec["dispositivo"], n_train=spec["trajetorias_treino"],
                                 log=lambda text: print(text, flush=True))
    expected = tn.PRE_REGISTERED["expected_parameters"][spec["familia"]]
    if spec["arquitetura"] == tn.PRE_REGISTERED["families"][spec["familia"]] and record["parametros"] != expected:
        raise RuntimeError(f"{record['parametros']} parâmetros; o pré-registro diz {expected}.")
    model_file = None
    if state is not None:
        tn.save_checkpoint(out_dir / "modelo.pt", record, state)
        model_file = "modelo.pt"
    write_curves(out_dir / "curvas.csv", record)
    record.update(formato=RECORD_FORMAT, trabalho=spec, modelo=model_file,
                  modelo_sha256=sha256_file(out_dir / model_file) if model_file else None,
                  threads=torch.get_num_threads(), concluido_em=now_iso())
    temporary = out_dir / "treino.json.tmp"
    write_json(temporary, record)
    os.replace(temporary, out_dir / "treino.json")
    print(f"{now_iso()} fim: {record['status']}; melhor validação {record['melhor_rmse_validacao_m']} m "
          f"na época {record['melhor_epoca']}; {record['segundos_total']:.1f} s", flush=True)


def run_jobs(out, jobs, parallel, threads, log=print):
    """Roda os trabalhos ainda não concluídos, até `parallel` processos ao mesmo tempo.

    Os mais longos (vários passos) começam primeiro; a ordem não muda o resultado de nenhum treino.
    Devolve os rótulos dos trabalhos rodados nesta chamada.
    """
    pending = [j for j in jobs if not job_done(out, j)]
    pending.sort(key=lambda j: (j["perda"] != "multi_step",))
    env = dict(os.environ, PYTHONUTF8="1", CUBLAS_WORKSPACE_CONFIG=":4096:8",
               **{name: str(threads) for name in WORKER_ENV})
    running, failures, ran = [], [], []
    while pending or running:
        while pending and len(running) < parallel and not failures:
            job = pending.pop(0)
            folder = Path(out) / job["pasta"]
            folder.mkdir(parents=True, exist_ok=True)
            for stale in ("modelo.pt", "curvas.csv"):  # restos de um treino interrompido
                if (folder / stale).exists():
                    (folder / stale).unlink()
            write_json(folder / "trabalho.json", {"trabalho": job, "threads": threads, "dados": job["dados"]})
            handle = (folder / "log.txt").open("w", encoding="utf-8")
            process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--trabalho",
                                        str(folder / "trabalho.json")], cwd=HERE, env=env, stdout=handle,
                                       stderr=subprocess.STDOUT)
            running.append((job, process, handle, perf_counter()))
            log(f"  início {job['rotulo']} semente {job['semente']} (pid {process.pid})")
        if not pending and not running:
            break
        sleep(0.2)
        still = []
        for job, process, handle, started in running:
            if process.poll() is None:
                still.append((job, process, handle, started))
                continue
            handle.close()
            if process.returncode != 0 or not record_path(out, job).is_file():
                failures.append(f"{job['pasta']}/log.txt (código {process.returncode})")
                log(f"  FALHA {job['rotulo']} semente {job['semente']}: veja {job['pasta']}/log.txt")
            else:
                record = load_record(out, job)
                ran.append(f"{job['rotulo']}/semente{job['semente']}")
                log(f"  fim {job['rotulo']} semente {job['semente']}: {record['status']}, melhor "
                    f"{record['melhor_rmse_validacao_m']} m na época {record['melhor_epoca']} "
                    f"({perf_counter() - started:.0f} s)")
        running = still
    if failures:
        raise RuntimeError("Treinos falharam (rode de novo com --retomar depois de corrigir): " + ", ".join(failures))
    return ran


# ---------------------------------------------------------------------------------------------------
# Busca e varredura

def summarize(record):
    return {"semente": record["semente"], "status": record["status"], "ponto_valido": record["ponto_valido"],
            "melhor_epoca": record["melhor_epoca"], "melhor_rmse_validacao_m": record["melhor_rmse_validacao_m"],
            "epocas_executadas": record["epocas_executadas"], "segundos_total": record["segundos_total"],
            "modelo": f"{record['trabalho']['pasta']}/modelo.pt" if record["modelo"] else None,
            "modelo_sha256": record["modelo_sha256"]}


def score_config(records):
    """Nota de uma configuração: média do melhor RMSE de validação; descarte se alguma semente não tem ponto válido."""
    invalid = [r["semente"] for r in records if not r["ponto_valido"]]
    if invalid:
        return None, ("sem ponto válido (todas as avaliações divergentes ou perda não finita) na(s) semente(s) "
                      + ", ".join(map(str, invalid)))
    return float(np.mean([r["melhor_rmse_validacao_m"] for r in records])), None


def candidate_entry(plan, lr, loss, records, stage):
    score, reason = score_config(records)
    return {"rotulo": config_label(lr, loss), "taxa": lr, "perda": loss, "etapa": stage,
            "sementes": [summarize(r) for r in records], "nota": score, "descartada": reason is not None,
            "motivo": reason, "parameters": records[0]["parametros"]}


def family_members(out, plan, lr, loss, seeds):
    members = []
    for seed in seeds:
        record = load_record(out, job_spec(plan, lr, loss, seed))
        members.append({"semente": seed, "artefatos": {"modelo": f"{record['trabalho']['pasta']}/modelo.pt"}})
    return members


def build_family_entry(out, plan, lr, loss, seeds, stage_one_score, development, settings):
    """Entrada de família para `freeze_selection`, com a nota recalculada pelo adaptador (o mesmo do teste)."""
    _, tn = import_torch_modules()
    base = plan["redes"]
    entry = {"adaptador": tn.ADAPTER_SPEC,
             "escolha": {"familia": plan["familia"], "rotulo": config_label(lr, loss), "taxa": lr, "perda": loss,
                         "arquitetura": base["families"][plan["familia"]],
                         "trajetorias_treino": plan["trajetorias_treino"] or len(development["treino_u"]),
                         "sementes": list(seeds), "modo": plan["modo"], "natureza": NATURE[plan["modo"]],
                         "max_epocas": base["losses"][loss]["max_epochs"],
                         "taxa_na_borda": lr in (min(base["learning_rates"]), max(base["learning_rates"]))},
             "membros": family_members(out, plan, lr, loss, seeds)}
    context = {"selection_dir": Path(out), "development": development, "config": None}
    frozen_like = {**entry, "membros": [{"semente": m["semente"],  # formato dos membros depois de freeze_selection
                                         "artefatos": {k: {"caminho": p} for k, p in m["artefatos"].items()}}
                                        for m in entry["membros"]]}
    members = build_members(frozen_like, context)
    dev = tn.training_subset(development, plan["trajetorias_treino"])
    result = validation_score(members, dev, settings)
    recorded = [load_record(out, job_spec(plan, lr, loss, s))["melhor_rmse_validacao_m"] for s in seeds]
    recomputed = [m["rmse_trajectory_m"] for m in result["members"]]
    entry["nota_validacao"] = {
        "rmse_trajetoria_m": result["score"], "horizonte_passos": result["horizon_steps"],
        "criterio": "média, entre as sementes, do RMSE da trajetória de 50 passos na validação, no melhor ponto",
        "por_semente": dict(zip(map(str, seeds), recomputed)),
        "registrado_no_treino": dict(zip(map(str, seeds), recorded)),
        "maior_diferenca_relativa_treino_recalculo": float(max(abs(a - b) / abs(b) for a, b in zip(recomputed, recorded))),
        "nota_etapa_1_sementes_1_2": stage_one_score, "descartada": result["discarded"]}
    return entry


def family_entry(run_dir, selection_dir):
    """A entrada de `selecao-validacao.json` com os caminhos dos artefatos relativos a `selection_dir`."""
    run_dir, selection_dir = Path(run_dir).resolve(), Path(selection_dir).resolve()
    entry = copy.deepcopy(read_json(run_dir / "selecao-validacao.json")["entrada_familia"])
    if entry is None:
        raise ValueError(f"{run_dir}: nenhuma configuração válida; não há entrada de família.")
    for member in entry["membros"]:
        member["artefatos"] = {label: Path(os.path.relpath(run_dir / path, selection_dir)).as_posix()
                               for label, path in member["artefatos"].items()}
    return entry


def run_search(out, plan, parallel, threads, development, settings, log):
    base = plan["redes"]
    grid = search_grid(base)
    stage_one = [job_spec(plan, lr, loss, seed) for lr, loss in grid for seed in base["selection_seeds"]]
    log(f"Etapa 1: {len(grid)} configurações × sementes {base['selection_seeds']}")
    ran = run_jobs(out, stage_one, parallel, threads, log)
    candidates = [candidate_entry(plan, lr, loss, [load_record(out, job_spec(plan, lr, loss, s))
                                                   for s in base["selection_seeds"]], 1) for lr, loss in grid]
    final_seeds = [s for s in base["final_seeds"] if s not in base["selection_seeds"]]
    stage_two, chosen, excluded = [], None, set()
    tie = settings["tie_tolerance_m"]
    while True:
        pool = [dict(c, discarded=c["descartada"] or i in excluded, score=c["nota"]) for i, c in enumerate(candidates)]
        try:
            index, info = select_candidate(pool, tie)
        except RuntimeError:
            break
        lr, loss = grid[index]
        log(f"Etapa 2: {candidates[index]['rotulo']} (nota {candidates[index]['nota']:.6e} m) com sementes {final_seeds}")
        ran += run_jobs(out, [job_spec(plan, lr, loss, s) for s in final_seeds], parallel, threads, log)
        attempt = candidate_entry(plan, lr, loss, [load_record(out, job_spec(plan, lr, loss, s)) for s in final_seeds], 2)
        attempt["escolha_etapa_1"] = json_ready(info)
        stage_two.append(attempt)
        if not attempt["descartada"]:
            chosen = index
            break
        excluded.add(index)
        log(f"  descartada na etapa 2: {attempt['motivo']}; a seguinte da etapa 1 ocupa o lugar")
    entry = None
    if chosen is not None:
        lr, loss = grid[chosen]
        entry = build_family_entry(out, plan, lr, loss, base["final_seeds"], candidates[chosen]["nota"],
                                   development, settings)
    return {"candidatos": candidates, "etapa_2": stage_two,
            "escolhida": candidates[chosen]["rotulo"] if chosen is not None else None,
            "entrada_familia": entry}, ran


def run_sweep(out, plan, parallel, threads, development, settings, log):
    base = plan["redes"]
    lr, loss = plan["varredura"]["taxa"], plan["varredura"]["perda"]
    seeds = base["sweep_seeds"]
    log(f"Varredura: {config_label(lr, loss)} com sementes {seeds}")
    ran = run_jobs(out, [job_spec(plan, lr, loss, s) for s in seeds], parallel, threads, log)
    candidate = candidate_entry(plan, lr, loss, [load_record(out, job_spec(plan, lr, loss, s)) for s in seeds], 1)
    entry = None if candidate["descartada"] else build_family_entry(out, plan, lr, loss, seeds, candidate["nota"],
                                                                    development, settings)
    return {"candidatos": [candidate], "etapa_2": [], "escolhida": None if entry is None else candidate["rotulo"],
            "entrada_familia": entry}, ran


def run_sensitivity(out, plan, parallel, threads, development, settings, log):
    spec = plan["sensibilidade"]
    lr, loss, seeds = spec["taxa"], spec["perda"], spec["sementes"]
    log(f"Sensibilidade (DESCRITIVA, Emenda 2, item 5): {config_label(lr, loss)}, {spec['max_epocas']} épocas, "
        f"sementes {seeds}")
    ran = run_jobs(out, [job_spec(plan, lr, loss, s) for s in seeds], parallel, threads, log)
    candidate = candidate_entry(plan, lr, loss, [load_record(out, job_spec(plan, lr, loss, s)) for s in seeds], 1)
    entry = None if candidate["descartada"] else build_family_entry(out, plan, lr, loss, seeds, candidate["nota"],
                                                                    development, settings)
    return {"candidatos": [candidate], "etapa_2": [], "escolhida": None if entry is None else candidate["rotulo"],
            "entrada_familia": entry}, ran


def json_ready(value):
    return json.loads(json.dumps(value, default=lambda v: v.item() if hasattr(v, "item") else str(v)))


# ---------------------------------------------------------------------------------------------------
# Execução

def code_hashes():
    from treino_neural_v2 import NETWORK_CODE_FILES
    files = sorted(set(DEFAULT_CODE_FILES) | set(NETWORK_CODE_FILES))
    return {f: sha256_file(ROOT / f) for f in files}


def environment(device):
    torch, _ = import_torch_modules()
    info = {"python": sys.version, "platform": platform.platform(), "torch": torch.__version__,
            "numpy": np.__version__, "cuda": torch.version.cuda,
            "cudnn": torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None,
            "dispositivo": device, "precisao": "float32 no treino e na simulação; float64 na interface do contrato",
            "deterministico": {"use_deterministic_algorithms": True, "cudnn.deterministic": True,
                               "cudnn.benchmark": False, "tf32": False, "CUBLAS_WORKSPACE_CONFIG": ":4096:8"}}
    if device.startswith("cuda") and torch.cuda.is_available():
        info["gpu"] = torch.cuda.get_device_name(device)
        info["gpu_memoria_bytes"] = torch.cuda.get_device_properties(device).total_memory
    return info


def make_plan(args, development, manifest, config):
    base = network_settings(config, smoke=args.smoke)
    if args.familia not in base["families"]:
        raise ValueError(f"Família desconhecida: {args.familia}")
    mode = "sensibilidade" if args.sensibilidade else "varredura" if args.varredura else "busca"
    plan = {"formato": PLAN_FORMAT, "familia": args.familia, "modo": mode, "natureza": NATURE[mode],
            "smoke": bool(args.smoke), "dispositivo": args.device, "trajetorias_treino": args.trajetorias_treino,
            "dados": {"diretorio": str(Path(args.dados).resolve()),
                      "desenvolvimento_sha256": manifest["arquivos_sha256"][DEVELOPMENT_FILE],
                      "configuracao_sha256": manifest["configuracao_sha256"]},
            "codigo_sha256": code_hashes(), "redes": base, "avaliacao": evaluation_settings(config)}
    if args.varredura and args.sensibilidade:
        raise ValueError("--varredura e --sensibilidade não se combinam.")
    if args.sensibilidade:
        sensitivity = base["sensitivity"]
        if args.taxa is None or float(args.taxa) not in base["learning_rates"]:
            raise ValueError(f"--sensibilidade exige --taxa da grade {base['learning_rates']} (a escolhida no E006 "
                             "para a perda de vários passos).")
        if args.perda not in (None, sensitivity["loss"]) or args.trajetorias_treino is not None:
            raise ValueError("--sensibilidade é só com a perda de vários passos e todas as trajetórias de treino.")
        if not args.smoke:
            base["losses"][sensitivity["loss"]]["max_epochs"] = sensitivity["max_epochs"]
        plan["sensibilidade"] = {"taxa": float(args.taxa), "perda": sensitivity["loss"],
                                 "max_epocas": base["losses"][sensitivity["loss"]]["max_epochs"],
                                 "sementes": list(sensitivity["seeds"])}
    elif args.varredura:
        if args.taxa is None or args.perda is None:
            raise ValueError("--varredura exige --taxa e --perda (a configuração escolhida no E006).")
        if float(args.taxa) not in base["learning_rates"]:
            raise ValueError(f"--taxa {args.taxa} não está na grade {base['learning_rates']}.")
        plan["varredura"] = {"taxa": float(args.taxa), "perda": args.perda}
    elif args.taxa is not None or args.perda is not None or args.trajetorias_treino is not None:
        raise ValueError("--taxa, --perda e --trajetorias-treino só valem com --varredura ou --sensibilidade.")
    return plan


def run(args, log=print):
    started = perf_counter()
    out = Path(args.saida)
    data_dir = Path(args.dados)
    development, manifest = load_development(data_dir)
    config_bytes = (data_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != manifest["configuracao_sha256"]:
        raise ValueError("config.json dos dados não corresponde ao manifesto.")
    config = json.loads(config_bytes)
    stored = read_json(data_dir / "normalizacao-treino.json")
    if stored != normalization_from_training(development):
        raise ValueError("normalizacao-treino.json não corresponde ao treino dos dados.")
    settings = evaluation_settings(config)
    plan = make_plan(args, development, manifest, config)

    if out.exists():
        if not args.retomar:
            raise FileExistsError(f"A pasta {out} já existe. Use uma pasta nova, ou --retomar para continuar.")
        previous = read_json(out / "plano.json")
        if previous != json.loads(json.dumps(plan)):
            changed = sorted(k for k in set(previous) | set(plan) if previous.get(k) != json.loads(json.dumps(plan)).get(k))
            raise ValueError(f"--retomar: a execução em {out} foi feita com outro plano (difere em {changed}).")
        log(f"Retomando {out}")
    else:
        if args.retomar:
            raise FileNotFoundError(f"--retomar: {out} não existe.")
        out.mkdir(parents=True)
        write_json(out / "plano.json", plan)

    os.environ["TCC_DEVICE"] = args.device  # o adaptador (`load_member`) usa este dispositivo na conferência
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    _, tn = import_torch_modules()
    tn.configure_determinism(args.threads)
    if plan["modo"] == "sensibilidade":
        log("ATENÇÃO: " + NATURE["sensibilidade"])
    runner = {"busca": run_search, "varredura": run_sweep, "sensibilidade": run_sensitivity}[plan["modo"]]
    selection, ran = runner(out, plan, args.paralelo, args.threads, development, settings, log)
    base = plan["redes"]
    selection = {"formato": SELECTION_FORMAT, "familia": plan["familia"], "modo": plan["modo"],
                 "natureza": plan["natureza"],
                 "smoke": plan["smoke"], "criado_em": now_iso(),
                 "criterio": ("RMSE da trajetória de 50 passos na validação, contra a medição; nota da configuração: "
                              "média entre as sementes do melhor ponto de cada uma (pré-registro, seção 6.4)"),
                 **selection,
                 "base_dos_caminhos": "a pasta deste arquivo; use experimento_neural_v2.family_entry para outra pasta",
                 "codigo_para_congelar": sorted(code_hashes()),
                 "aviso": " ".join(text for text in (
                     "Execução de verificação do fluxo (smoke): não usar como resultado." if plan["smoke"] else "",
                     NATURE["sensibilidade"] + "." if plan["modo"] == "sensibilidade" else "") if text) or None}
    write_json(out / "selecao-validacao.json", selection)

    records = [read_json(p) for p in sorted((out / "treinos").glob("*/semente*/treino.json"))]
    history_path = out / "execucao.json"
    invocations = read_json(history_path)["invocacoes"] if history_path.exists() else []
    invocations.append({"inicio_fim": now_iso(), "segundos": perf_counter() - started, "treinos_rodados": ran,
                        "paralelo": args.paralelo, "threads": args.threads})
    write_json(history_path, {
        "formato": PLAN_FORMAT, "status": "concluido", "familia": plan["familia"], "modo": plan["modo"],
        "natureza": plan["natureza"],
        "smoke": plan["smoke"], "ambiente": environment(args.device), "codigo_sha256": plan["codigo_sha256"],
        "dados": plan["dados"], "invocacoes": invocations,
        "treinos": [{"pasta": r["trabalho"]["pasta"], "status": r["status"], "epocas": r["epocas_executadas"],
                     "melhor_epoca": r["melhor_epoca"], "segundos_total": r["segundos_total"],
                     "segundos_treino": r["segundos_treino"], "segundos_avaliacao": r["segundos_avaliacao"],
                     "memoria_cuda_pico_bytes": r["memoria_cuda_pico_bytes"], "concluido_em": r["concluido_em"]}
                    for r in records],
        "segundos_gpu_somados": float(sum(r["segundos_total"] for r in records)),
        "maximos": {loss: base["losses"][loss]["max_epochs"] for loss in base["losses"]}})
    chosen = selection["escolhida"]
    log(f"Escolhida: {chosen}" if chosen else "Nenhuma configuração válida.")
    if selection["entrada_familia"]:
        log(f"Nota de validação (média das sementes): {selection['entrada_familia']['nota_validacao']['rmse_trajetoria_m']:.6e} m")
    return out


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dados", type=Path, help="pasta de um cenário (formato de protocolo_v2.save_dataset)")
    parser.add_argument("--familia", choices=("mamba3", "gru"))
    parser.add_argument("--saida", type=Path, help="pasta nova para esta execução")
    parser.add_argument("--device", default=None, help="cuda (padrão, se houver) ou cpu")
    parser.add_argument("--paralelo", type=int, default=3, help="treinos ao mesmo tempo (pré-registro: até 3)")
    parser.add_argument("--threads", type=int, default=2, help="threads de CPU por treino (pré-registro: 2)")
    parser.add_argument("--smoke", action="store_true", help="duas épocas, avaliação a cada época: só testa o fluxo")
    parser.add_argument("--retomar", action="store_true", help="continua a execução em --saida")
    parser.add_argument("--varredura", action="store_true", help="E009: uma configuração dada, sementes 1 a 3")
    parser.add_argument("--sensibilidade", action="store_true",
                        help="Emenda 2, item 5 (descritiva): vários passos, 600 épocas, --taxa dada, sementes 1 a 5")
    parser.add_argument("--taxa", type=float, default=None, help="taxa de aprendizado da varredura ou da sensibilidade")
    parser.add_argument("--perda", choices=("one_step", "multi_step"), default=None, help="perda da varredura")
    parser.add_argument("--trajetorias-treino", type=int, default=None,
                        help="varredura de dados: usa as primeiras n trajetórias de treino")
    parser.add_argument("--trabalho", type=Path, default=None, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.trabalho is None:
        missing = [name for name in ("dados", "familia", "saida") if getattr(args, name) is None]
        if missing:
            parser.error("faltam " + ", ".join(f"--{m}" for m in missing))
        if args.device is None:
            torch, _ = import_torch_modules()
            args.device = "cuda" if torch.cuda.is_available() else "cpu"
        if not 1 <= args.paralelo:
            parser.error("--paralelo precisa ser pelo menos 1")
    return args


def main(argv=None):
    args = parse_args(argv)
    if args.trabalho is not None:
        run_worker(args.trabalho)
        return
    print(f"Execução em {run(args).resolve()}")


if __name__ == "__main__":
    main()
