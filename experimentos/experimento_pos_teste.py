"""Executor das redes da fase pós-teste (adendo de 02/12/2026): busca com extensão de borda, extensão sobre uma
busca existente, treino longo e medida de tempo por época.

Natureza: exploratória pós-teste; não muda H1–H3. O laço de treino é o congelado (`treino_neural_v2.train_run`,
com `prepare_training_data`, `free_run`, `NetworkModel` e `save_checkpoint`), usado por importação; a família
`mamba1` entra pelo registro de `redes_pos_teste` (substituição só em memória, documentada lá).

Uso (sempre com PYTHONUTF8=1; `--dados`, `--saida` e `--base` podem estar em qualquer lugar e viram caminhos
absolutos; no Colab, por exemplo, em /content/drive/MyDrive/...):

    python experimentos/experimento_pos_teste.py busca --dados <cenário> --familia mamba1 --saida <pasta>
    python experimentos/experimento_pos_teste.py extensao --dados <cenário> --familia mamba3 --saida <pasta nova> \\
        --base <pasta de uma busca original, ex. resultados/e005-mamba3-v1> --taxa-extra 0.03
    python experimentos/experimento_pos_teste.py longo --dados <cenário> --familia gru --saida <pasta> --taxa 0.003
    python experimentos/experimento_pos_teste.py tempo --dados <dados> --familia mamba1 --saida <pasta> \\
        --epocas 30 --perda one_step --paralelo 3
    opções comuns: --device cuda|cpu, --paralelo 3, --threads 2, --tentativas 1; --smoke (busca, extensao e longo:
    no máximo 2 épocas e avaliação a cada época; só testa o fluxo)

Modos:
- `busca`: seção 6.4 do pré-registro (3 taxas × 2 perdas com as sementes 1 e 2; a de menor nota ganha as sementes
  3, 4 e 5, com descarte e substituição como em `experimento_neural_v2.run_search`; mesmo critério e mesmo
  desempate, `select_candidate`, na ordem taxa por fora e perda por dentro). Com `--estender-borda` (padrão;
  `--sem-estender-borda` desliga): se a taxa escolhida for a menor ou a maior da grade, uma única extensão: a taxa
  nova (3e-4 ou 3e-2) com as duas perdas e as sementes 1 e 2; nova escolha entre as 8 configurações pela nota da
  etapa 1, com as novas no fim da ordem da grade (empate favorece a grade original); se a escolha mudar, a nova
  ganha as sementes 3, 4 e 5 (mesma regra de descarte). Nunca uma segunda extensão.
- `extensao`: a mesma extensão sobre uma busca que já existe (`--base`, saída de `experimento_neural_v2.py`). Lê
  as notas da etapa 1 e a escolha do `selecao-validacao.json` da base (sem retreinar e sem escrever nada lá),
  confere dados (SHA-256 do desenvolvimento e da configuração), família, valores de treino e hashes do código, e
  treina na pasta nova só a taxa extra (e, se a escolha mudar, as sementes 3, 4 e 5). Os membros da entrada de
  família apontam para os checkpoints certos (da base ou da pasta nova), com caminhos relativos à pasta nova.
- `longo`: perda de vários passos, 600 épocas, sementes 1 a 5, teto de 240 min; `--taxa` é uma das taxas base.
- `tempo`: `--paralelo K` processos ao mesmo tempo (antes, se K > 1, um processo sozinho, a referência), N épocas
  sem avaliação de validação (`eval_every = N + 1`); grava em `tempo.json` a mediana do tempo por época (sem a
  primeira) de cada processo, a máquina e a vazão relativa (K × tempo sozinho / tempo com K).

Execução: um processo por treino (este arquivo com `--trabalho`), com `cwd` em `experimentos/` e só caminhos
absolutos, até `--paralelo` ao mesmo tempo, `--threads` threads cada, ambiente com PYTHONUTF8=1,
CUBLAS_WORKSPACE_CONFIG=:4096:8 e OMP/MKL/OPENBLAS_NUM_THREADS = threads, determinismo de
`treino_neural_v2.configure_determinism`. Cada treino grava em `treinos/<rótulo>/semente<k>/` `modelo.pt`,
`curvas.csv`, `log.txt` e, por último e de forma atômica, `treino.json` (o formato de `experimento_neural_v2`, com
o campo `maquina`). Retomada sempre: rodar de novo o mesmo comando na mesma pasta pula os treinos com `treino.json`
igual ao trabalho e apaga os restos dos interrompidos antes de relançá-los; um plano diferente é recusado (só a
informação de máquina e os diretórios dos dados e da base podem mudar, para continuar em outra máquina). Falha de
um treino não trava nada: vai para `falhas.jsonl`, os outros seguem, `--tentativas N` relança até N vezes na mesma
invocação, a etapa de escolha só roda com todos os treinos de que ela depende concluídos e o código de saída é 1.

Saídas: `plano.json`, `selecao-validacao.json` (formato do executor original; entrada de família pronta para
`protocolo_v2.freeze_selection`, com o adaptador "redes_pos_teste:load_member" e a nota recalculada por ele;
`experimento_neural_v2.family_entry` reescreve os caminhos para outra pasta), `execucao.json`, `falhas.jsonl` (se
houver falha) e, no modo `tempo`, `tempo.json`. Nada aqui lê `teste-final/`.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import socket
import statistics
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from time import perf_counter, sleep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
THIS_FILE = Path(__file__).resolve()

import experimento_neural_v2 as original  # noqa: E402  (executor congelado: formatos e funções puras, sem edição)
import redes_pos_teste as redes  # noqa: E402  (importa treino_neural_v2 e torch)
from experimento_linear import normalization_from_training  # noqa: E402
from protocolo_v2 import (DEVELOPMENT_FILE, build_members, evaluation_settings, load_development,  # noqa: E402
                          now_iso, read_json, relative_path, select_candidate, sha256_file, sha256_text,
                          validation_score, write_json)

tn = redes.tn

PLAN_FORMAT = "tcc-ssm/execucao-neural-pos-teste/v1"
ORIGINAL_PLAN_FORMAT = original.PLAN_FORMAT
RECORD_FORMAT = original.RECORD_FORMAT          # treino.json no formato do executor original (mais `maquina`)
SELECTION_FORMAT = original.SELECTION_FORMAT    # selecao-validacao.json no formato do executor original
TIMING_FORMAT = "tcc-ssm/tempo-por-epoca-pos-teste/v1"
NATURE = redes.NATURE
LOSSES = ("one_step", "multi_step")
MODES = ("busca", "extensao", "longo", "tempo")
STALE_FILES = ("modelo.pt", "curvas.csv", "treino.json", "treino.json.tmp", "log.txt", "trabalho.json")
FAILURES_FILE = "falhas.jsonl"
FAILURE_HOOK = "TCC_POS_TESTE_FALHA_PROPOSITAL"
POLL_SECONDS = 0.2
EXTENSION_RULE = ("extensão única de borda (adendo pós-teste, seção 4.1): taxa nova com as duas perdas e as "
                  "sementes 1 e 2; nova escolha entre as 8 configurações pela nota da etapa 1, com as novas no fim "
                  "da ordem da grade (empate favorece a grade original); se a escolha mudar, a nova ganha as "
                  "sementes 3, 4 e 5 (mesma regra de descarte); nunca uma segunda extensão")


# ---------------------------------------------------------------------------------------------------
# Utilidades

def absolute(path):
    return Path(path).expanduser().resolve()


def write_json_atomic(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + ".tmp")
    write_json(temporary, value)
    os.replace(temporary, path)


def as_json(value):
    return json.loads(json.dumps(value))


def machine_info(device=None):
    """Máquina do processo: hostname, GPU, versões, número de CPUs e plataforma."""
    import torch
    info = {"hostname": socket.gethostname(), "plataforma": platform.platform(), "python": platform.python_version(),
            "torch": torch.__version__, "cuda": torch.version.cuda,
            "cudnn": torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None,
            "cpu_count": os.cpu_count(), "gpu": None, "gpu_memoria_bytes": None}
    if hasattr(os, "sched_getaffinity"):
        info["cpus_disponiveis"] = len(os.sched_getaffinity(0))
    if device is not None and str(device).startswith("cuda") and torch.cuda.is_available():
        info["gpu"] = torch.cuda.get_device_name(torch.device(device))
        info["gpu_memoria_bytes"] = torch.cuda.get_device_properties(torch.device(device)).total_memory
    return info


def code_hashes(family):
    """Hashes (fim de linha LF, como `protocolo_v2.sha256_file`) do código desta execução."""
    return {f: sha256_file(ROOT / f) for f in redes.code_files(family)}


def search_grid(rates):
    """Ordem da grade (desempate): taxa por fora, perda por dentro."""
    return [(float(lr), loss) for lr in rates for loss in LOSSES]


# ---------------------------------------------------------------------------------------------------
# Plano

def network_values(config, smoke, mode):
    """Valores de treino: os de `treino_neural_v2.PRE_REGISTERED` (o espelho da configuração é conferido), com o
    treino longo do adendo no modo `longo` e o --smoke (2 épocas, avaliação a cada época)."""
    base = copy.deepcopy(tn.PRE_REGISTERED)
    mirror = config.get("grids", {}).get("networks")
    if mirror:
        original.check_mirror(mirror, copy.deepcopy(tn.PRE_REGISTERED))
    if mode == "longo":
        loss = base["losses"][redes.LONG_TRAINING["loss"]]
        loss["max_epochs"] = redes.LONG_TRAINING["max_epochs"]
        loss["max_minutes"] = redes.LONG_TRAINING["max_minutes"]
    if smoke:  # só verifica o fluxo; não serve como resultado
        for loss in base["losses"].values():
            loss["max_epochs"] = 2
        base["eval_every"] = 1
    return base


def addendum_values():
    return {"taxas_base": list(redes.BASE_LEARNING_RATES), "extensao_borda": dict(redes.EDGE_EXTENSION),
            "treino_longo": dict(redes.LONG_TRAINING), "arquiteturas": copy.deepcopy(redes.ARCHITECTURES),
            "parametros_esperados": dict(redes.EXPECTED_PARAMETERS),
            "demais_valores": "treino_neural_v2.PRE_REGISTERED (campo `redes` deste plano)"}


def make_plan(args, data_dir, manifest, config):
    redes.check_constants()
    family, mode = args.familia, args.modo
    if family not in redes.FAMILIES:
        raise ValueError(f"Família desconhecida: {family}")
    smoke = bool(getattr(args, "smoke", False))
    base = network_values(config, smoke, mode)
    rates = [float(x) for x in redes.BASE_LEARNING_RATES]
    plan = {"formato": PLAN_FORMAT, "familia": family, "modo": mode, "natureza": NATURE, "smoke": smoke,
            "dispositivo": args.device, "trajetorias_treino": None,
            "arquitetura": copy.deepcopy(redes.ARCHITECTURES[family]),
            "parametros_esperados": redes.EXPECTED_PARAMETERS[family],
            "dados": {"diretorio": str(data_dir),
                      "desenvolvimento_sha256": manifest["arquivos_sha256"][DEVELOPMENT_FILE],
                      "configuracao_sha256": manifest["configuracao_sha256"]},
            "codigo_sha256": code_hashes(family), "redes": base, "avaliacao": evaluation_settings(config),
            "valores_do_adendo": addendum_values(), "maquina": machine_info(args.device)}
    grid = {"taxas": rates, "perdas": list(LOSSES), "ordem": "taxa por fora, perda por dentro"}
    if mode == "busca":
        plan["grade"] = dict(grid, extensao_borda=bool(args.estender_borda))
    elif mode == "extensao":
        extra = float(args.taxa_extra)
        if extra not in redes.EDGE_EXTENSION.values():
            raise ValueError(f"--taxa-extra {args.taxa_extra}: precisa ser uma de {sorted(redes.EDGE_EXTENSION.values())}.")
        plan["grade"] = dict(grid, extensao_borda=True)
        plan["extensao"] = {"taxa_extra": extra, "base": None}  # a base é descrita por `load_base`
    elif mode == "longo":
        if float(args.taxa) not in rates:
            raise ValueError(f"--taxa {args.taxa} não é uma das taxas base {rates}.")
        long = redes.LONG_TRAINING
        plan["longo"] = {"taxa": float(args.taxa), "perda": long["loss"],
                         "max_epocas": base["losses"][long["loss"]]["max_epochs"],
                         "max_minutos": base["losses"][long["loss"]]["max_minutes"], "sementes": list(long["seeds"])}
    elif mode == "tempo":
        if args.epocas < 1:
            raise ValueError("--epocas precisa ser pelo menos 1 (2 ou mais para a mediana sem a primeira).")
        plan["tempo"] = {"epocas": int(args.epocas), "perda": args.perda, "taxa": float(args.taxa),
                         "paralelo": int(args.paralelo), "sementes": list(range(1, args.paralelo + 1)),
                         "referencia_um_processo": args.paralelo > 1,
                         "avaliacao_validacao": "desligada (eval_every = épocas + 1)"}
    else:
        raise ValueError(f"Modo desconhecido: {mode}")
    return plan


def comparable(plan):
    """O que precisa ser igual para retomar: o plano sem a máquina e sem os diretórios (dados e base)."""
    plan = as_json(plan)
    plan.pop("maquina", None)
    plan.get("dados", {}).pop("diretorio", None)
    base = (plan.get("extensao") or {}).get("base") or {}
    base.pop("diretorio", None)
    return plan


def prepare_output(out, plan, log):
    """Cria a pasta e grava o plano, ou confere o plano gravado (retomada). Devolve True se a pasta é nova."""
    plan_path = out / "plano.json"
    if plan_path.is_file():
        previous, current = comparable(read_json(plan_path)), comparable(plan)
        if previous != current:
            changed = sorted(k for k in set(previous) | set(current) if previous.get(k) != current.get(k))
            raise ValueError(f"{out} já tem uma execução com outro plano (difere em {changed}); use outra pasta.")
        log(f"Retomando {out}")
        return False
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"{out} existe, não está vazia e não tem plano.json; use uma pasta nova.")
    out.mkdir(parents=True, exist_ok=True)
    write_json_atomic(plan_path, plan)
    return True


# ---------------------------------------------------------------------------------------------------
# Trabalhos (um treino cada)

def run_label(plan, lr, loss):
    label = original.config_label(lr, loss)
    if plan["modo"] == "longo":
        return f"longo-{plan['redes']['losses'][loss]['max_epochs']}ep-{label}"
    return label


def job_spec(plan, lr, loss, seed, label=None, training=None):
    """O trabalho de um treino, com as mesmas chaves do executor original (`experimento_neural_v2.job_spec`)."""
    label = label or run_label(plan, lr, loss)
    return {"familia": plan["familia"], "arquitetura": plan["arquitetura"], "rotulo": label, "perda": loss,
            "taxa": float(lr), "semente": int(seed),
            "treino": training or tn.training_settings(loss, lr, plan["redes"]),
            "trajetorias_treino": plan["trajetorias_treino"], "dados": plan["dados"]["diretorio"],
            "dispositivo": plan["dispositivo"], "pasta": f"treinos/{label}/semente{seed}"}


def job_key(job):
    """Identidade de um treino: o trabalho sem o diretório dos dados (o SHA-256 dos dados está no plano)."""
    return as_json({k: v for k, v in job.items() if k != "dados"})


def record_path(out, job):
    return Path(out) / job["pasta"] / "treino.json"


def read_record(out, job):
    """O registro do treino, se concluído; None se ainda não existe; erro se existe e é de outro trabalho."""
    path = record_path(out, job)
    if not path.is_file():
        return None
    try:
        record = read_json(path)
    except (OSError, ValueError) as error:
        raise RuntimeError(f"{path} ilegível ({error}); não sobrescrevo.") from error
    if record.get("formato") != RECORD_FORMAT or job_key(record.get("trabalho") or {}) != job_key(job):
        raise RuntimeError(f"{path} existe mas não corresponde a este trabalho; não sobrescrevo.")
    return record


def job_done(out, job):
    return read_record(out, job) is not None


def load_record(out, job):
    record = read_record(out, job)
    if record is None:
        raise FileNotFoundError(f"{record_path(out, job)} não existe.")
    return record


def fail_on_purpose(spec, attempt):
    """Só para os testes: TCC_POS_TESTE_FALHA_PROPOSITAL="<rótulo>/semente<k>[:N],..." derruba o treino nas
    tentativas 1 a N (em todas, sem N), antes de qualquer conta. Não muda nenhum resultado."""
    for item in filter(None, (s.strip() for s in os.environ.get(FAILURE_HOOK, "").split(","))):
        target, _, limit = item.partition(":")
        if target == f"{spec['rotulo']}/semente{spec['semente']}" and (not limit or attempt <= int(limit)):
            raise RuntimeError(f"falha proposital ({FAILURE_HOOK}={item}), tentativa {attempt}")


def run_worker(job_path):
    """Processo de um treino. Grava o checkpoint e as curvas e, por último e de forma atômica, `treino.json`."""
    job_path = absolute(job_path)
    payload = read_json(job_path)
    spec = payload["trabalho"]
    out_dir = job_path.parent
    fail_on_purpose(spec, payload.get("tentativa", 1))
    import torch
    redes.install()
    tn.configure_determinism(payload["threads"])
    development, _ = load_development(spec["dados"])
    settings = evaluation_settings(read_json(Path(spec["dados"]) / "config.json"))
    print(f"{now_iso()} início: {spec['familia']} {spec['rotulo']} semente {spec['semente']} em {spec['dispositivo']} "
          f"({torch.get_num_threads()} threads; tentativa {payload.get('tentativa', 1)})", flush=True)
    record, state = tn.train_run(spec["familia"], spec["arquitetura"], spec["treino"], spec["semente"], development,
                                 settings, spec["dispositivo"], n_train=spec["trajetorias_treino"],
                                 log=lambda text: print(text, flush=True))
    redes.check_parameters(spec["familia"], spec["arquitetura"], record["parametros"])
    model_file = None
    if state is not None:
        tn.save_checkpoint(out_dir / "modelo.pt", record, state)
        model_file = "modelo.pt"
    original.write_curves(out_dir / "curvas.csv", record)
    record.update(formato=RECORD_FORMAT, trabalho=spec, modelo=model_file,
                  modelo_sha256=sha256_file(out_dir / model_file) if model_file else None,
                  threads=torch.get_num_threads(), concluido_em=now_iso(), maquina=machine_info(spec["dispositivo"]))
    write_json_atomic(out_dir / "treino.json", record)
    print(f"{now_iso()} fim: {record['status']}; melhor validação {record['melhor_rmse_validacao_m']} na época "
          f"{record['melhor_epoca']}; {record['segundos_total']:.1f} s", flush=True)


def worker_environment(threads):
    return dict(os.environ, PYTHONUTF8="1", CUBLAS_WORKSPACE_CONFIG=":4096:8",
                **{name: str(threads) for name in original.WORKER_ENV})


def launch(out, job, attempt, threads, env):
    folder = Path(out) / job["pasta"]
    folder.mkdir(parents=True, exist_ok=True)
    for stale in STALE_FILES:  # restos de um treino interrompido ou de uma tentativa que caiu
        (folder / stale).unlink(missing_ok=True)
    job_file = folder / "trabalho.json"
    write_json_atomic(job_file, {"trabalho": job, "threads": threads, "dados": job["dados"], "tentativa": attempt})
    handle = (folder / "log.txt").open("w", encoding="utf-8")
    try:
        process = subprocess.Popen([sys.executable, str(THIS_FILE), "--trabalho", str(job_file)], cwd=str(HERE),
                                   env=env, stdout=handle, stderr=subprocess.STDOUT)
    except BaseException:
        handle.close()
        raise
    return process, handle


def log_tail(path, lines=40):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]
    except OSError:
        return []


def register_failure(out, job, attempt, code, reason, log):
    entry = {"data": now_iso(), "pasta": job["pasta"], "rotulo": job["rotulo"], "semente": job["semente"],
             "tentativa": attempt, "codigo_saida": code, "motivo": reason,
             "log_final": log_tail(Path(out) / job["pasta"] / "log.txt")}
    with (Path(out) / FAILURES_FILE).open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    log(f"  FALHA {job['rotulo']} semente {job['semente']} (tentativa {attempt}): {reason}; "
        f"veja {job['pasta']}/log.txt e {FAILURES_FILE}")


def finished(out, job, process):
    """(True, registro) se o treino terminou bem; (False, motivo) se caiu."""
    if process.returncode != 0:
        return False, f"código de saída {process.returncode}"
    try:
        record = read_record(out, job)
    except RuntimeError as error:
        return False, str(error)
    if record is None:
        return False, "o processo terminou sem gravar treino.json"
    return True, record


def run_jobs(out, jobs, parallel, threads, attempts=1, log=print):
    """Roda os trabalhos ainda não concluídos, até `parallel` processos ao mesmo tempo.

    Os mais longos (vários passos) começam primeiro; a ordem não muda o resultado de nenhum treino. Um treino que
    cai vai para `falhas.jsonl` e é relançado até `attempts` tentativas no total; os outros seguem. Devolve
    (rótulos dos treinos concluídos nesta chamada, pastas dos que ficaram sem concluir). Se esta função for
    interrompida (Ctrl+C, erro), os processos em andamento são encerrados.
    """
    out = Path(out)
    pending = [(job, 1) for job in jobs if not job_done(out, job)]
    pending.sort(key=lambda item: item[0]["perda"] != "multi_step")
    env = worker_environment(threads)
    running, ran, failed = [], [], []
    try:
        while pending or running:
            while pending and len(running) < parallel:
                job, attempt = pending.pop(0)
                try:
                    process, handle = launch(out, job, attempt, threads, env)
                except OSError as error:
                    register_failure(out, job, attempt, None, f"não foi possível iniciar o processo: {error}", log)
                    if attempt < attempts:
                        pending.append((job, attempt + 1))
                    else:
                        failed.append(job["pasta"])
                    continue
                running.append((job, attempt, process, handle, perf_counter()))
                log(f"  início {job['rotulo']} semente {job['semente']} (pid {process.pid}"
                    f"{'' if attempt == 1 else f', tentativa {attempt}'})")
            if not running:
                continue
            sleep(POLL_SECONDS)
            still = []
            for item in running:
                job, attempt, process, handle, started = item
                if process.poll() is None:
                    still.append(item)
                    continue
                handle.close()
                ok, detail = finished(out, job, process)
                if ok:
                    ran.append(f"{job['rotulo']}/semente{job['semente']}")
                    log(f"  fim {job['rotulo']} semente {job['semente']}: {detail['status']}, melhor "
                        f"{detail['melhor_rmse_validacao_m']} na época {detail['melhor_epoca']} "
                        f"({perf_counter() - started:.0f} s)")
                    continue
                register_failure(out, job, attempt, process.returncode, detail, log)
                if attempt < attempts:
                    pending.append((job, attempt + 1))
                else:
                    failed.append(job["pasta"])
            running = still
    except BaseException:
        for job, attempt, process, handle, started in running:
            if process.poll() is None:
                process.kill()
                process.wait()
            handle.close()
        raise
    return ran, failed


class Runner:
    """Roda listas de treinos e acumula, nesta invocação, o que concluiu e o que ficou sem concluir."""

    def __init__(self, out, parallel, threads, attempts, log):
        self.out, self.parallel, self.threads, self.attempts, self.log = Path(out), parallel, threads, attempts, log
        self.ran, self.failed = [], []

    def run(self, jobs, parallel=None):
        ran, failed = run_jobs(self.out, jobs, parallel or self.parallel, self.threads, self.attempts, self.log)
        self.ran += ran
        self.failed += failed
        return not failed


# ---------------------------------------------------------------------------------------------------
# Escolha (seção 6.4) e extensão de borda

@dataclass
class Choice:
    index: int | None
    complete: bool
    info: dict | None = None
    attempts: list = field(default_factory=list)
    excluded: set = field(default_factory=set)
    accepted: dict = field(default_factory=dict)


def candidate_entry(plan, lr, loss, records, stage, origin="esta execução"):
    """Candidato no formato do executor original (nota, descarte, sementes), com a origem dos treinos."""
    entry = original.candidate_entry(plan, lr, loss, records, stage)
    entry["origem"] = origin
    return entry


def stage_records(out, plan, lr, loss, seeds):
    return [load_record(out, job_spec(plan, lr, loss, s)) for s in seeds]


def choose(out, plan, runner, grid, candidates, settings, log, excluded=(), accepted=None):
    """Itens 3 e 4 da seção 6.4: a de menor nota (desempate de `select_candidate`) treina as sementes 3, 4 e 5; se
    alguma ficar sem ponto válido, é descartada e a seguinte ocupa o lugar. `accepted`: índice → etapa 2 já
    concluída e aceita (não treina de novo). Sem concluir os treinos de uma etapa 2, devolve `complete=False`."""
    base = plan["redes"]
    final_seeds = [s for s in base["final_seeds"] if s not in base["selection_seeds"]]
    excluded, accepted, attempts = set(excluded), dict(accepted or {}), []
    while True:
        pool = [dict(c, discarded=c["descartada"] or i in excluded, score=c["nota"]) for i, c in enumerate(candidates)]
        try:
            index, info = select_candidate(pool, settings["tie_tolerance_m"])
        except RuntimeError:
            return Choice(None, True, None, attempts, excluded, accepted)
        info = original.json_ready(info)
        if index in accepted:
            return Choice(index, True, info, attempts, excluded, accepted)
        lr, loss = grid[index]
        log(f"Etapa 2: {candidates[index]['rotulo']} (nota {candidates[index]['nota']:.6e}) com sementes {final_seeds}")
        if not runner.run([job_spec(plan, lr, loss, s) for s in final_seeds]):
            return Choice(None, False, info, attempts, excluded, accepted)
        attempt = candidate_entry(plan, lr, loss, stage_records(out, plan, lr, loss, final_seeds), 2)
        attempt["escolha_etapa_1"] = info
        attempts.append(attempt)
        if not attempt["descartada"]:
            accepted[index] = attempt
            return Choice(index, True, info, attempts, excluded, accepted)
        excluded.add(index)
        log(f"  descartada na etapa 2: {attempt['motivo']}; a seguinte da etapa 1 ocupa o lugar")


def extend(out, plan, runner, grid, candidates, first, extra_rate, settings, log):
    """Extensão única de borda. Devolve (grade de 8, candidatos de 8, escolha nova, registro) ou None se algum
    treino de que a escolha depende não concluiu."""
    base = plan["redes"]
    new_grid = [(float(extra_rate), loss) for loss in LOSSES]
    labels = [original.config_label(lr, loss) for lr, loss in new_grid]
    chosen_rate = grid[first.index][0]
    edge = "abaixo" if extra_rate < chosen_rate else "acima"
    log(f"Extensão de borda ({edge}): {', '.join(labels)} com sementes {base['selection_seeds']}")
    if not runner.run([job_spec(plan, lr, loss, s) for lr, loss in new_grid for s in base["selection_seeds"]]):
        return None
    new_candidates = [candidate_entry(plan, lr, loss, stage_records(out, plan, lr, loss, base["selection_seeds"]), 1)
                      for lr, loss in new_grid]
    grid8, candidates8 = list(grid) + new_grid, list(candidates) + new_candidates
    second = choose(out, plan, runner, grid8, candidates8, settings, log, excluded=first.excluded,
                    accepted=first.accepted)
    if not second.complete:
        return None
    rates = sorted({lr for lr, _ in grid8})
    final_rate = grid8[second.index][0] if second.index is not None else None
    record = {"feita": True, "regra": EXTENSION_RULE, "borda": edge, "taxa_escolhida_antes": chosen_rate,
              "taxa_extra": float(extra_rate), "configuracoes_novas": labels,
              "escolhida_antes": candidates[first.index]["rotulo"],
              "escolhida_depois": candidates8[second.index]["rotulo"] if second.index is not None else None,
              "mudou": second.index != first.index, "escolha_entre_8": second.info,
              "etapa_2_da_extensao": [a["rotulo"] for a in second.attempts],
              "taxa_final_na_borda_da_grade_estendida": final_rate in (min(rates), max(rates)),
              "segunda_extensao": "não há (regra do adendo); borda da grade estendida fica registrada como limitação"}
    log(f"Extensão: escolha {'mudou para ' + record['escolhida_depois'] if record['mudou'] else 'não mudou'}")
    return grid8, candidates8, second, record


# ---------------------------------------------------------------------------------------------------
# Entrada de família (nota recalculada pelo adaptador)

class Sources:
    """Onde está o checkpoint de cada (configuração, semente): nesta pasta ou, no modo `extensao`, na base (só
    leitura). Os caminhos devolvidos são relativos a esta pasta."""

    def __init__(self, out, plan, base=None):
        self.out, self.plan, self.base = Path(out), plan, base

    def member(self, lr, loss, seed):
        job = job_spec(self.plan, lr, loss, seed)
        record = read_record(self.out, job)
        if record is not None:
            if not record["modelo"]:
                raise ValueError(f"{job['pasta']}: treino sem ponto válido, sem checkpoint.")
            return {"semente": seed, "modelo": f"{job['pasta']}/modelo.pt", "origem": "esta execução",
                    "melhor_rmse_validacao_m": record["melhor_rmse_validacao_m"]}
        summary = self.base.summaries.get((original.config_label(lr, loss), seed)) if self.base else None
        if summary is None or not summary.get("modelo"):
            raise FileNotFoundError(f"Não encontrei o checkpoint de {original.config_label(lr, loss)} semente {seed}.")
        path = self.base.dir / summary["modelo"]
        if sha256_file(path) != summary["modelo_sha256"]:
            raise ValueError(f"{path}: SHA-256 diferente do registrado na seleção da base.")
        return {"semente": seed, "modelo": relative_path(path, self.out), "origem": "base",
                "melhor_rmse_validacao_m": summary["melhor_rmse_validacao_m"]}


def build_family_entry(out, plan, lr, loss, seeds, stage_one_score, rates, development, settings, sources,
                       extension=None):
    """Entrada de família para `freeze_selection`, com a nota recalculada pelo adaptador "redes_pos_teste:load_member"
    (como `experimento_neural_v2.build_family_entry`)."""
    base = plan["redes"]
    members = [sources.member(lr, loss, s) for s in seeds]
    rates = sorted(float(r) for r in rates)
    entry = {"adaptador": redes.ADAPTER_SPEC,
             "escolha": {"familia": plan["familia"], "rotulo": original.config_label(lr, loss), "taxa": lr,
                         "perda": loss, "arquitetura": plan["arquitetura"],
                         "trajetorias_treino": len(development["treino_u"]), "sementes": list(seeds),
                         "modo": plan["modo"], "natureza": NATURE, "max_epocas": base["losses"][loss]["max_epochs"],
                         "max_minutos": base["losses"][loss]["max_minutes"], "grade_de_taxas": rates,
                         "taxa_na_borda": lr in (min(rates), max(rates)),
                         "origem_dos_membros": {str(m["semente"]): m["origem"] for m in members}},
             "membros": [{"semente": m["semente"], "artefatos": {"modelo": m["modelo"]}} for m in members]}
    if extension is not None:
        entry["escolha"]["extensao"] = {k: extension.get(k) for k in ("feita", "borda", "taxa_extra", "mudou",
                                                                       "escolhida_antes", "escolhida_depois", "motivo")
                                        if k in extension}
    context = {"selection_dir": Path(out), "development": development, "config": None}
    frozen_like = {**entry, "membros": [{"semente": m["semente"],  # formato dos membros depois de freeze_selection
                                         "artefatos": {k: {"caminho": p} for k, p in m["artefatos"].items()}}
                                        for m in entry["membros"]]}
    models = build_members(frozen_like, context)
    result = validation_score(models, tn.training_subset(development, plan["trajetorias_treino"]), settings)
    recorded = [m["melhor_rmse_validacao_m"] for m in members]
    recomputed = [m["rmse_trajectory_m"] for m in result["members"]]
    entry["nota_validacao"] = {
        "rmse_trajetoria_m": result["score"], "horizonte_passos": result["horizon_steps"],
        "criterio": "média, entre as sementes, do RMSE da trajetória de 50 passos na validação, no melhor ponto",
        "por_semente": dict(zip(map(str, seeds), recomputed)),
        "registrado_no_treino": dict(zip(map(str, seeds), recorded)),
        "maior_diferenca_relativa_treino_recalculo": float(max(abs(a - b) / abs(b) for a, b in zip(recomputed, recorded))),
        "nota_etapa_1_sementes_1_2": stage_one_score, "descartada": result["discarded"]}
    return entry


# ---------------------------------------------------------------------------------------------------
# Modos

def incomplete(stage):
    return {"completa": False, "pendente": stage}


def run_search(out, plan, runner, development, settings, log):
    base = plan["redes"]
    rates = list(plan["grade"]["taxas"])
    grid = search_grid(rates)
    seeds = base["selection_seeds"]
    log(f"Etapa 1: {len(grid)} configurações × sementes {seeds}")
    if not runner.run([job_spec(plan, lr, loss, s) for lr, loss in grid for s in seeds]):
        return incomplete("etapa 1")
    candidates = [candidate_entry(plan, lr, loss, stage_records(out, plan, lr, loss, seeds), 1) for lr, loss in grid]
    first = choose(out, plan, runner, grid, candidates, settings, log)
    if not first.complete:
        return incomplete("etapa 2")
    final, attempts, extension = first, list(first.attempts), None
    if first.index is None:
        extension = {"feita": False, "motivo": "nenhuma configuração válida"}
    elif not plan["grade"]["extensao_borda"]:
        extension = {"feita": False, "motivo": "desligada (--sem-estender-borda)"}
    else:
        extra = redes.extension_rate(grid[first.index][0], rates)
        if extra is None:
            extension = {"feita": False, "motivo": "taxa escolhida fora da borda da grade"}
        else:
            extended = extend(out, plan, runner, grid, candidates, first, extra, settings, log)
            if extended is None:
                return incomplete("extensão de borda")
            grid, candidates, final, extension = extended
            attempts += final.attempts
            rates = rates + [extra]
    entry = None
    if final.index is not None:
        lr, loss = grid[final.index]
        entry = build_family_entry(out, plan, lr, loss, base["final_seeds"], candidates[final.index]["nota"], rates,
                                   development, settings, Sources(out, plan), extension)
    return {"completa": True, "candidatos": candidates, "etapa_2": attempts,
            "escolhida": candidates[final.index]["rotulo"] if final.index is not None else None,
            "entrada_familia": entry, "extensao": extension}


@dataclass
class BaseRun:
    dir: Path
    description: dict
    grid: list
    candidates: list
    chosen: int
    excluded: set
    accepted: dict
    summaries: dict
    stage_two: list


def load_base(base_dir, plan, out):
    """Lê e confere a busca existente do modo `extensao` (só leitura)."""
    base_dir = absolute(base_dir)
    if out == base_dir or base_dir in out.parents:
        raise ValueError(f"--saida {out} não pode ser a base nem ficar dentro dela; nada é escrito na base.")
    base_plan, selection = read_json(base_dir / "plano.json"), read_json(base_dir / "selecao-validacao.json")
    problems = []

    def same(label, a, b):
        if as_json(a) != as_json(b):
            problems.append(f"{label}: base {a!r}, aqui {b!r}")
    form = base_plan.get("formato")
    if form == ORIGINAL_PLAN_FORMAT:
        architecture = base_plan.get("redes", {}).get("families", {}).get(plan["familia"])
    elif form == PLAN_FORMAT and base_plan.get("modo") == "busca" and not base_plan.get("grade", {}).get("extensao_borda"):
        architecture = base_plan.get("arquitetura")
    else:
        raise ValueError(f"{base_dir}: não é uma busca de experimento_neural_v2.py (nem uma busca deste executor sem "
                         "extensão de borda); não estendo.")
    if selection.get("formato") != SELECTION_FORMAT:
        raise ValueError(f"{base_dir}/selecao-validacao.json não está no formato {SELECTION_FORMAT}.")
    same("família (plano)", base_plan.get("familia"), plan["familia"])
    same("família (seleção)", selection.get("familia"), plan["familia"])
    same("modo (plano)", base_plan.get("modo"), "busca")
    same("modo (seleção)", selection.get("modo"), "busca")
    same("SHA-256 do desenvolvimento", base_plan.get("dados", {}).get("desenvolvimento_sha256"),
         plan["dados"]["desenvolvimento_sha256"])
    same("SHA-256 da configuração", base_plan.get("dados", {}).get("configuracao_sha256"),
         plan["dados"]["configuracao_sha256"])
    same("smoke", bool(base_plan.get("smoke")) or bool(selection.get("smoke")), plan["smoke"])
    same("trajetórias de treino", base_plan.get("trajetorias_treino"), None)
    same("arquitetura", architecture, plan["arquitetura"])
    same("valores de treino (redes)", base_plan.get("redes"), plan["redes"])
    same("avaliação", base_plan.get("avaliacao"), plan["avaliacao"])
    changed = sorted(f for f, digest in base_plan.get("codigo_sha256", {}).items()
                     if f in plan["codigo_sha256"] and plan["codigo_sha256"][f] != digest)
    training_code = set(tn.NETWORK_CODE_FILES)  # o que define o treino; os demais (ex. avaliar_teste_final.py) só
    if set(changed) & training_code:            # ficam registrados
        problems.append("código de treino mudou desde a base: " + ", ".join(sorted(set(changed) & training_code)))
    missing = sorted(training_code - set(base_plan.get("codigo_sha256", {})))
    if missing:
        problems.append("a base não registra o hash de " + ", ".join(missing))
    rates = [float(x) for x in redes.BASE_LEARNING_RATES]
    grid = search_grid(rates)
    labels = [original.config_label(lr, loss) for lr, loss in grid]
    candidates = selection.get("candidatos") or []
    same("candidatos da etapa 1", [(c.get("rotulo"), c.get("etapa")) for c in candidates], [(l, 1) for l in labels])
    if problems:
        raise ValueError(f"A base {base_dir} não serve para a extensão: " + "; ".join(problems))
    chosen_label = selection.get("escolhida")
    if chosen_label not in labels:
        raise ValueError(f"{base_dir}: a base não tem escolha ({chosen_label!r}); não há o que estender.")
    chosen = labels.index(chosen_label)
    excluded = {labels.index(a["rotulo"]) for a in selection.get("etapa_2", []) if a.get("descartada")}
    accepted = [a for a in selection.get("etapa_2", []) if a.get("rotulo") == chosen_label and not a.get("descartada")]
    if not accepted:
        raise ValueError(f"{base_dir}: a escolha {chosen_label} não tem etapa 2 aceita na seleção da base.")
    pool = [dict(c, discarded=c["descartada"] or i in excluded, score=c["nota"]) for i, c in enumerate(candidates)]
    if select_candidate(pool, plan["avaliacao"]["tie_tolerance_m"])[0] != chosen:
        raise ValueError(f"{base_dir}: as notas da etapa 1 gravadas não levam à escolha gravada ({chosen_label}).")
    summaries = {(c["rotulo"], s["semente"]): s for c in candidates + selection.get("etapa_2", []) for s in c["sementes"]}
    for seed in plan["redes"]["final_seeds"]:  # os checkpoints da escolha da base existem e conferem
        summary = summaries.get((chosen_label, seed))
        if summary is None or not summary.get("modelo"):
            raise ValueError(f"{base_dir}: falta o checkpoint de {chosen_label} semente {seed}.")
        if sha256_file(base_dir / summary["modelo"]) != summary["modelo_sha256"]:
            raise ValueError(f"{base_dir}/{summary['modelo']}: SHA-256 diferente do registrado na seleção da base.")
    extra = plan["extensao"]["taxa_extra"]
    expected = redes.extension_rate(grid[chosen][0], rates)
    if expected is None:
        raise ValueError(f"{base_dir}: a escolha da base ({chosen_label}) não está na borda da grade; sem extensão.")
    if expected != extra:
        raise ValueError(f"{base_dir}: a escolha da base ({chosen_label}) pede a taxa extra {expected:g}, não {extra:g}.")

    def relocated(entry):  # caminhos dos checkpoints da base, relativos à pasta nova
        entry = copy.deepcopy(entry)
        entry["origem"] = "base"
        for s in entry["sementes"]:
            if s.get("modelo"):
                s["modelo"] = relative_path(base_dir / s["modelo"], out)
        return entry
    description = {"diretorio": str(base_dir), "formato_plano": form,
                   "plano_sha256": sha256_file(base_dir / "plano.json"),
                   "selecao_sha256": sha256_file(base_dir / "selecao-validacao.json"),
                   "escolhida": chosen_label, "taxa_extra_esperada": expected,
                   "codigo_diferente_fora_do_treino": sorted(set(changed) - training_code)}
    return BaseRun(base_dir, description, grid, [relocated(c) for c in candidates], chosen, excluded,
                   {chosen: relocated(accepted[-1])}, summaries,
                   [relocated(a) for a in selection.get("etapa_2", [])])


def run_extension_mode(out, plan, runner, development, settings, log, base_run):
    extra = plan["extensao"]["taxa_extra"]
    log(f"Extensão sobre {base_run.dir}: escolha da base {base_run.description['escolhida']}")
    first = Choice(base_run.chosen, True, None, [], set(base_run.excluded), dict(base_run.accepted))
    extended = extend(out, plan, runner, base_run.grid, base_run.candidates, first, extra, settings, log)
    if extended is None:
        return incomplete("extensão de borda")
    grid, candidates, final, extension = extended
    lr, loss = grid[final.index]
    rates = [float(x) for x in redes.BASE_LEARNING_RATES] + [extra]
    entry = build_family_entry(out, plan, lr, loss, plan["redes"]["final_seeds"], candidates[final.index]["nota"],
                               rates, development, settings, Sources(out, plan, base_run), extension)
    return {"completa": True, "candidatos": candidates, "etapa_2": final.attempts, "etapa_2_base": base_run.stage_two,
            "escolhida": candidates[final.index]["rotulo"], "entrada_familia": entry, "extensao": extension,
            "base": plan["extensao"]["base"]}


def run_long(out, plan, runner, development, settings, log):
    spec = plan["longo"]
    lr, loss, seeds = spec["taxa"], spec["perda"], spec["sementes"]
    log(f"Treino longo: {original.config_label(lr, loss)}, {spec['max_epocas']} épocas, teto de "
        f"{spec['max_minutos']} min, sementes {seeds}")
    if not runner.run([job_spec(plan, lr, loss, s) for s in seeds]):
        return incomplete("treino longo")
    candidate = candidate_entry(plan, lr, loss, stage_records(out, plan, lr, loss, seeds), 1)
    entry = None if candidate["descartada"] else build_family_entry(
        out, plan, lr, loss, seeds, candidate["nota"], redes.BASE_LEARNING_RATES, development, settings,
        Sources(out, plan))
    return {"completa": True, "candidatos": [candidate], "etapa_2": [],
            "escolhida": None if entry is None else candidate["rotulo"], "entrada_familia": entry, "extensao": None}


def timing_jobs(plan, processes):
    spec = plan["tempo"]
    training = tn.training_settings(spec["perda"], spec["taxa"], plan["redes"])
    training.update(max_epochs=spec["epocas"], eval_every=spec["epocas"] + 1)  # sem avaliação de validação
    label = f"tempo-{spec['epocas']}ep-p{processes}-{original.config_label(spec['taxa'], spec['perda'])}"
    return [job_spec(plan, spec["taxa"], spec["perda"], seed, label=label, training=copy.deepcopy(training))
            for seed in range(1, processes + 1)]


def timing_summary(processes, records):
    per_process = []
    for record in records:
        seconds = [e["segundos_treino"] for e in record["epocas"]]
        used = seconds[1:] if len(seconds) > 1 else seconds
        per_process.append({"semente": record["semente"], "epocas": len(seconds), "status": record["status"],
                            "mediana_segundos_por_epoca": statistics.median(used), "primeira_epoca_s": seconds[0],
                            "segundos_por_epoca": seconds, "segundos_total": record["segundos_total"],
                            "memoria_cuda_pico_bytes": record["memoria_cuda_pico_bytes"]})
    return {"processos": processes, "por_processo": per_process,
            "mediana_segundos_por_epoca": statistics.median(p["mediana_segundos_por_epoca"] for p in per_process),
            "exemplos_treino": records[0]["exemplos_treino"],
            "atualizacoes_por_epoca": records[0]["atualizacoes_por_epoca"], "maquina": records[0]["maquina"]}


def run_timing(out, plan, runner, log):
    spec = plan["tempo"]
    groups = [1, spec["paralelo"]] if spec["paralelo"] > 1 else [1]
    measures = []
    for processes in groups:
        jobs = timing_jobs(plan, processes)
        done = [j for j in jobs if job_done(out, j)]
        if done and len(done) < len(jobs):  # medida pela metade: o grupo inteiro roda de novo, junto
            log(f"Tempo com {processes} processo(s): grupo incompleto; refaço o grupo inteiro")
            for job in done:
                record_path(out, job).unlink()
        log(f"Tempo: {processes} processo(s) ao mesmo tempo, {spec['epocas']} épocas de {spec['perda']}")
        if not runner.run(jobs, parallel=processes):
            return None
        measures.append(timing_summary(processes, [load_record(out, j) for j in jobs]))
    single, together = measures[0]["mediana_segundos_por_epoca"], measures[-1]["mediana_segundos_por_epoca"]
    return {"formato": TIMING_FORMAT, "familia": plan["familia"], "natureza": NATURE, "criado_em": now_iso(),
            "perda": spec["perda"], "taxa": spec["taxa"], "epocas": spec["epocas"], "paralelo": spec["paralelo"],
            "dispositivo": plan["dispositivo"], "nproc": os.cpu_count(), "maquina": measures[-1]["maquina"],
            "grupos": measures, "mediana_segundos_por_epoca_um_processo": single,
            "mediana_segundos_por_epoca_com_paralelo": together,
            "vazao_relativa": spec["paralelo"] * single / together,
            "definicoes": {"mediana_segundos_por_epoca": "por processo, mediana do tempo de treino das épocas sem a "
                                                         "primeira; no grupo, mediana entre os processos",
                           "vazao_relativa": "épocas por segundo com K processos juntos / com um processo sozinho "
                                             "= K × (tempo sozinho) / (tempo com K)"}}


# ---------------------------------------------------------------------------------------------------
# Execução

def run(args, log=print):
    """Roda um modo; devolve 0 se tudo concluiu e 1 se algum treino ficou sem concluir."""
    started = perf_counter()
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    out, data_dir = absolute(args.saida), absolute(args.dados)
    development, manifest = load_development(data_dir)
    config_bytes = (data_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != manifest["configuracao_sha256"]:
        raise ValueError("config.json dos dados não corresponde ao manifesto.")
    config = json.loads(config_bytes)
    if read_json(data_dir / "normalizacao-treino.json") != normalization_from_training(development):
        raise ValueError("normalizacao-treino.json não corresponde ao treino dos dados.")
    settings = evaluation_settings(config)
    plan = make_plan(args, data_dir, manifest, config)
    base_run = None
    if plan["modo"] == "extensao":
        base_run = load_base(args.base, plan, out)
        plan["extensao"]["base"] = base_run.description
    prepare_output(out, plan, log)

    os.environ["TCC_DEVICE"] = plan["dispositivo"]  # o adaptador (`load_member`) usa este dispositivo na conferência
    redes.install()
    tn.configure_determinism(args.threads)
    log(f"{plan['familia']}, modo {plan['modo']}: {NATURE}")
    runner = Runner(out, args.paralelo, args.threads, args.tentativas, log)
    selection_path = out / "selecao-validacao.json"
    complete = True
    if plan["modo"] == "tempo":
        timing = run_timing(out, plan, runner, log)
        complete = timing is not None
        if complete:
            write_json_atomic(out / "tempo.json", timing)
            log(f"Tempo por época: {timing['mediana_segundos_por_epoca_um_processo']:.3f} s sozinho; vazão relativa "
                f"com {timing['paralelo']}: {timing['vazao_relativa']:.2f}")
    else:
        if plan["modo"] == "busca":
            result = run_search(out, plan, runner, development, settings, log)
        elif plan["modo"] == "extensao":
            result = run_extension_mode(out, plan, runner, development, settings, log, base_run)
        else:
            result = run_long(out, plan, runner, development, settings, log)
        complete = result.pop("completa")
        if complete:
            selection = {"formato": SELECTION_FORMAT, "familia": plan["familia"], "modo": plan["modo"],
                         "natureza": NATURE, "smoke": plan["smoke"], "criado_em": now_iso(),
                         "criterio": ("RMSE da trajetória de 50 passos na validação, contra a medição; nota da "
                                      "configuração: média entre as sementes do melhor ponto de cada uma (pré-registro, "
                                      "seção 6.4)"),
                         **result,
                         "base_dos_caminhos": ("a pasta deste arquivo; use experimento_neural_v2.family_entry para "
                                               "outra pasta"),
                         "codigo_para_congelar": sorted(plan["codigo_sha256"]),
                         "aviso": " ".join(text for text in (
                             "Execução de verificação do fluxo (smoke): não usar como resultado." if plan["smoke"] else "",
                             "Exploratória pós-teste: não muda H1–H3 e não entra nas seleções confirmatórias.")
                             if text)}
            write_json_atomic(selection_path, selection)
            chosen = selection["escolhida"]
            log(f"Escolhida: {chosen}" if chosen else "Nenhuma configuração válida.")
            if selection["entrada_familia"]:
                log(f"Nota de validação (média das sementes): "
                    f"{selection['entrada_familia']['nota_validacao']['rmse_trajetoria_m']:.6e}")
        else:
            if selection_path.exists():  # derivada dos treinos; uma versão antiga não pode ficar ao lado de falhas
                selection_path.unlink()
            log(f"Escolha não rodou: falta concluir {result['pendente']}.")

    records = [read_json(p) for p in sorted((out / "treinos").glob("*/semente*/treino.json"))]
    history_path = out / "execucao.json"
    invocations = read_json(history_path)["invocacoes"] if history_path.exists() else []
    invocations.append({"inicio_fim": now_iso(), "segundos": perf_counter() - started, "treinos_rodados": runner.ran,
                        "treinos_sem_concluir": runner.failed, "paralelo": args.paralelo, "threads": args.threads,
                        "tentativas": args.tentativas, "maquina": plan["maquina"]})
    write_json_atomic(history_path, {
        "formato": PLAN_FORMAT, "status": "concluido" if complete and not runner.failed else "incompleto",
        "familia": plan["familia"], "modo": plan["modo"], "natureza": NATURE, "smoke": plan["smoke"],
        "ambiente": original.environment(plan["dispositivo"]), "maquina": plan["maquina"],
        "codigo_sha256": plan["codigo_sha256"], "dados": plan["dados"], "invocacoes": invocations,
        "falhas": FAILURES_FILE if (out / FAILURES_FILE).exists() else None,
        "treinos": [{"pasta": r["trabalho"]["pasta"], "status": r["status"], "epocas": r["epocas_executadas"],
                     "melhor_epoca": r["melhor_epoca"], "segundos_total": r["segundos_total"],
                     "segundos_treino": r["segundos_treino"], "segundos_avaliacao": r["segundos_avaliacao"],
                     "memoria_cuda_pico_bytes": r["memoria_cuda_pico_bytes"], "concluido_em": r["concluido_em"],
                     "maquina": (r.get("maquina") or {}).get("hostname")}
                    for r in records],
        "segundos_gpu_somados": float(sum(r["segundos_total"] for r in records)),
        "maximos": {loss: plan["redes"]["losses"][loss]["max_epochs"] for loss in plan["redes"]["losses"]}})
    if runner.failed or not complete:
        log(f"Treinos sem concluir: {', '.join(runner.failed) or '-'}. Rode o mesmo comando de novo (retomada), "
            f"com --tentativas se quiser, depois de olhar {FAILURES_FILE}.")
        return 1
    return 0


def parse_args(argv=None):
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--dados", type=Path, required=True, help="pasta de dados (formato de protocolo_v2.save_dataset)")
    common.add_argument("--familia", choices=sorted(redes.FAMILIES), required=True)
    common.add_argument("--saida", type=Path, required=True, help="pasta desta execução (nova, ou a mesma para retomar)")
    common.add_argument("--device", default=None, help="cuda (padrão, se houver) ou cpu")
    common.add_argument("--paralelo", type=int, default=3, help="treinos ao mesmo tempo (no modo tempo, K)")
    common.add_argument("--threads", type=int, default=2, help="threads de CPU por treino")
    common.add_argument("--tentativas", type=int, default=1, help="tentativas por treino nesta invocação")
    smoke = argparse.ArgumentParser(add_help=False)
    smoke.add_argument("--smoke", action="store_true", help="no máximo 2 épocas, avaliação a cada época: só o fluxo")
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    modes = parser.add_subparsers(dest="modo", required=True)
    search = modes.add_parser("busca", parents=[common, smoke], help="seção 6.4 com a extensão única de borda")
    search.add_argument("--estender-borda", dest="estender_borda", action="store_true", default=True,
                        help="extensão única de borda (padrão)")
    search.add_argument("--sem-estender-borda", dest="estender_borda", action="store_false")
    extension = modes.add_parser("extensao", parents=[common, smoke], help="extensão de borda sobre uma busca existente")
    extension.add_argument("--base", type=Path, required=True, help="pasta de uma busca de experimento_neural_v2.py")
    extension.add_argument("--taxa-extra", type=float, required=True, help="3e-4 (borda de baixo) ou 3e-2 (de cima)")
    long = modes.add_parser("longo", parents=[common, smoke], help="vários passos, 600 épocas, sementes 1 a 5")
    long.add_argument("--taxa", type=float, required=True, help="uma das taxas base")
    timing = modes.add_parser("tempo", parents=[common], help="tempo por época com K processos")
    timing.add_argument("--epocas", type=int, required=True)
    timing.add_argument("--perda", choices=LOSSES, required=True)
    timing.add_argument("--taxa", type=float, default=1e-3)
    args = parser.parse_args(argv)
    for name in ("paralelo", "threads", "tentativas"):
        if getattr(args, name) < 1:
            parser.error(f"--{name} precisa ser pelo menos 1")
    if args.device is None:
        import torch
        args.device = "cuda" if torch.cuda.is_available() else "cpu"
    return args


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--trabalho"]:
        run_worker(argv[1])
        return 0
    args = parse_args(argv)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
