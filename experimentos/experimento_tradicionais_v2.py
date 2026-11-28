"""Executor das famílias tradicionais (pré-registro da A3, seções 4, 5 e 7): grade inteira e escolha pela validação.

Recebe a pasta de dados de um cenário (formato de `protocolo_v2.save_dataset`) e uma pasta de saída nova. Ajusta
ARX, NARX completo, FROLS e NARX-SE, cada estrutura nas variantes `medido` e `janela` do estado inicial, escolhe
por família com `protocolo_v2.validation_score` e `select_candidate` (descartando divergências), estende a grade
uma vez quando a escolha cai na borda superior de uma ordem e grava:

- `modelos/*.json`: todos os modelos ajustados (artefato "modelo" dos adaptadores de `tradicionais_v2`);
- `frols/caminho-*.json`: o caminho de cada dicionário do FROLS (termos e ERR);
- `selecao-validacao.json`: todos os candidatos (inclusive descartados), a escolha por família, o melhor
  tradicional e as entradas de família prontas para `protocolo_v2.freeze_selection` (caminhos relativos a
  esta pasta; use `families_for_selection` para outra pasta), o tempo e o pico de memória por família;
- `execucao.json` e `resumo.md`.

Só lê `dados-desenvolvimento.npz` (por `load_development`); nada em `teste-final/`.

Uso (a partir da raiz do repositório, com PYTHONUTF8=1):

    .venv\\Scripts\\python.exe experimentos/experimento_tradicionais_v2.py --dados <pasta> --saida <pasta nova>
        [--modo completo|smoke|varredura] [--smoke] [--processos 3] [--threads-blas 2]
        [--dicionario-e006 10,3] [--trajetorias-treino 5] [--sufixo-familias _treino5] [--janela-narx-melhores 3]

Modo `varredura` (seção 7, E009): exige `--dicionario-e006 n,g` (o dicionário do FROLS escolhido no E006) e nunca
roda o NARX completo; `--trajetorias-treino` só é aceito nesse modo. `--modo varredura --smoke` usa a mesma
estrutura na grade mínima (o modo gravado é "smoke", com `varredura: true`).

Uma falha numa tarefa não derruba as outras famílias: a falha fica em `selecao-validacao.json` (`falhas`), a família
sem nenhum candidato válido fica sem escolha (e fora de `familias_para_congelar`), e o processo termina com código 1.
"""
from __future__ import annotations

import os
import sys

BLAS_VARIABLES = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
DEFAULT_PROCESSES, DEFAULT_BLAS_THREADS = 3, 2   # 6 threads no total


def _blas_threads_from_argv(argv):
    for i, arg in enumerate(argv):
        if arg == "--threads-blas" and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith("--threads-blas="):
            return arg.split("=", 1)[1]
    return str(DEFAULT_BLAS_THREADS)


if __name__ == "__main__":  # antes de importar o NumPy: vale também para o processo principal
    for _name in BLAS_VARIABLES:
        os.environ[_name] = _blas_threads_from_argv(sys.argv)

import argparse
import concurrent.futures as futures
import traceback
import json
import multiprocessing
import platform
import time
from itertools import product
from pathlib import Path
from time import perf_counter

import numpy as np
import scipy

import tradicionais_v2 as tv
from protocolo_v2 import (DEVELOPMENT_FILE, MANIFEST_FILE, ROOT, DEFAULT_CODE_FILES, evaluation_settings,
                          load_development, now_iso, read_json, select_candidate, sha256_file, sha256_text,
                          validation_score, write_json)

RESULT_FORMAT = "tcc-ssm/selecao-validacao-tradicionais/v1"
CODE_FILES = tuple(DEFAULT_CODE_FILES) + ("experimentos/tradicionais_v2.py",
                                          "experimentos/experimento_tradicionais_v2.py")


# ---------------------------------------------------------------------------------------------------
# Grades

def full_grid():
    """Seções 5.1 a 5.4, com o teto de 2.000 termos (decisão 1)."""
    return {"modo": "completo",
            "arx": {"orders": [1, 2, 4, 8, 16], "border": 16, "extension": [24, 32]},
            "narx_completo": {"orders": [1, 2, 3, 4, 6, 8, 10, 12, 16], "degrees": [2, 3, 4], "border": 16,
                              "extension": [24, 32], "max_terms": tv.MAX_TERMS},
            "frols": {"orders": [1, 2, 3, 4, 6, 8, 10, 12, 16], "degrees": [2, 3, 4], "dictionaries": None,
                      "border": 16, "extension": [24, 32], "max_terms": tv.MAX_TERMS,
                      "terms_grid": list(tv.FROLS_TERMS_GRID), **tv.FROLS_SETTINGS},
            "narx_se": dict(tv.SE_SOLVER),
            "estado_inicial": dict(tv.WINDOW_SOLVER), "variantes": list(tv.VARIANTS)}


def smoke_grid():
    """Grade mínima para conferir o caminho de ponta a ponta (inclui a extensão de borda)."""
    return {"modo": "smoke",
            "arx": {"orders": [1, 2], "border": 2, "extension": [3]},
            "narx_completo": {"orders": [1, 2], "degrees": [2], "border": 2, "extension": [3],
                              "max_terms": tv.MAX_TERMS},
            "frols": {"orders": [1, 2], "degrees": [2], "dictionaries": None, "border": 2, "extension": [3],
                      "max_terms": tv.MAX_TERMS, "terms_grid": [1, 2, 3, 4, 6], **tv.FROLS_SETTINGS,
                      "max_termos": 6},
            "narx_se": {**tv.SE_SOLVER, "max_iteracoes": 5, "max_tentativas": 15},
            "estado_inicial": dict(tv.WINDOW_SOLVER), "variantes": list(tv.VARIANTS)}


def sweep_grid(dictionary, smoke=False):
    """Seção 7 (E009): ARX completo, sem NARX completo, FROLS só no dicionário escolhido no E006, NARX-SE.

    Com `smoke`, a mesma estrutura sobre a grade mínima (só para conferir o fluxo); o modo gravado continua "smoke".
    """
    grid = smoke_grid() if smoke else full_grid()
    spec = grid["frols"]
    if dictionary is None or len(dictionary) != 2 or dictionary[1] not in spec["degrees"] or \
            dictionary[0] not in spec["orders"] + spec["extension"]:
        raise ValueError(f"O modo de varredura exige o dicionário do FROLS escolhido no E006 (n, g), com n em "
                         f"{spec['orders'] + spec['extension']} e g em {spec['degrees']}; recebido {dictionary}.")
    grid["modo"] = "smoke" if smoke else "varredura"
    grid["varredura"] = True
    grid["narx_completo"] = None
    grid["frols"]["requested_dictionary"] = list(dictionary)
    return grid


def check_config_grids(config, grid):
    """Os valores do código precisam coincidir com o espelho do pré-registro na configuração, quando existe."""
    grids = config.get("grids")
    if not grids or grid["modo"] == "smoke":
        return []
    expected = {
        ("arx", "output_orders"): grid["arx"]["orders"], ("arx", "input_orders"): grid["arx"]["orders"],
        ("arx", "edge_extension"): grid["arx"]["extension"],
        ("narx_polynomial", "orders"): full_grid()["narx_completo"]["orders"],
        ("narx_polynomial", "degrees"): full_grid()["narx_completo"]["degrees"],
        ("narx_polynomial", "max_terms"): tv.MAX_TERMS,
        ("frols", "max_terms_selected"): tv.FROLS_SETTINGS["max_termos"],
        ("frols", "esr_tolerance"): tv.FROLS_SETTINGS["tolerancia_esr"],
        ("frols", "terms_grid"): list(tv.FROLS_TERMS_GRID),
        ("narx_simulation_error", "horizon"): tv.SE_SOLVER["horizonte"],
        ("narx_simulation_error", "origin_stride"): tv.SE_SOLVER["passo_origens"],
        ("narx_simulation_error", "max_iterations"): tv.SE_SOLVER["max_iteracoes"],
        ("narx_simulation_error", "relative_tolerance"): tv.SE_SOLVER["tolerancia_relativa"],
        ("initial_state", "window"): 256,
        ("initial_state", "variants"): list(tv.VARIANTS)}
    nonlinear = grids.get("initial_state", {}).get("nonlinear_solver", {})
    problems = [f"{a}.{b}: configuração {grids.get(a, {}).get(b)!r}, código {v!r}"
                for (a, b), v in expected.items() if a in grids and grids[a].get(b) != v]
    for key, code_key in (("max_iterations", "max_iteracoes"), ("relative_tolerance", "tolerancia_relativa")):
        if key in nonlinear and nonlinear[key] != tv.WINDOW_SOLVER[code_key]:
            problems.append(f"initial_state.nonlinear_solver.{key}: {nonlinear[key]!r} != {tv.WINDOW_SOLVER[code_key]!r}")
    dictionaries = grids.get("frols", {}).get("dictionaries")
    if problems:
        raise ValueError("A grade do código difere da configuração dos dados: " + "; ".join(problems))
    return dictionaries


# ---------------------------------------------------------------------------------------------------
# Tarefas (rodam em processos novos; cada uma lê os dados e grava os próprios artefatos)

def peak_memory_bytes():
    """Pico do conjunto de trabalho do processo (Windows) ou ru_maxrss (outros sistemas)."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                        ("PeakPagefileUsage", ctypes.c_size_t)]
        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        kernel.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        kernel.K32GetProcessMemoryInfo.restype = wintypes.BOOL
        if kernel.K32GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            return {"pico_conjunto_trabalho_bytes": int(counters.PeakWorkingSetSize),
                    "pico_memoria_privada_bytes": int(counters.PeakPagefileUsage)}
        return {}
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"pico_conjunto_trabalho_bytes": int(peak if sys.platform == "darwin" else peak * 1024)}


def load_task_data(context):
    development, _ = load_development(context["data_dir"])
    n = context.get("train_episodes")
    if n is not None:
        for key in ("treino_u", "treino_y", "treino_ids"):
            development[key] = development[key][:n]
    return development


def evaluate_variants(model, variants, development, settings, solver, family, structure, artifact):
    rows = []
    for variant in variants:
        adapter = tv.TraditionalAdapter(model, variant, solver)
        start = perf_counter()
        score = validation_score([adapter], development, settings)
        rows.append({"familia": family, "estrutura": structure, "variante": variant, "modelo": adapter.name,
                     "score": score["score"], "discarded": score["discarded"], "reason": score["reason"],
                     "parameters": model.parameters, "artefato": artifact,
                     "validacao": score["members"][0], "segundos_validacao": perf_counter() - start,
                     "estado_inicial": adapter.last_stats,
                     "diagnostico": {k: v for k, v in model.diagnostics.items() if k != "historico"}})
    return rows


def write_model(context, name, model):
    relative = f"modelos/{name}.json"
    write_json(Path(context["out_dir"]) / relative, tv.model_to_dict(model))
    return relative


def task_arx(task, development, context):
    u, y = development["treino_u"], development["treino_y"]
    rows = []
    for ny, nu in task["structures"]:
        start = perf_counter()
        model = tv.arx_model(u, y, ny, nu)
        fit_seconds = perf_counter() - start
        artifact = write_model(context, f"arx-ny{ny:02d}-nu{nu:02d}", model)
        for row in evaluate_variants(model, task["variants"], development, context["settings"],
                                     context["solver"], "arx", {"output_order": ny, "input_order": nu}, artifact):
            rows.append({**row, "chave": [ny, nu], "segundos_ajuste": fit_seconds})
    return rows


def task_narx(task, development, context):
    order, degree = task["structure"]
    artifact = f"modelos/narx-n{order:02d}-g{degree}.json"
    fit_seconds = None
    if task.get("reuse"):
        model = tv.model_from_dict(read_json(Path(context["out_dir"]) / artifact))
    else:
        start = perf_counter()
        model = tv.narx_model(development["treino_u"], development["treino_y"], order, degree)
        fit_seconds = perf_counter() - start
        write_model(context, f"narx-n{order:02d}-g{degree}", model)
    rows = evaluate_variants(model, task["variants"], development, context["settings"], context["solver"],
                             "narx_completo", {"order": order, "degree": degree}, artifact)
    return [{**row, "chave": [order, degree], "segundos_ajuste": fit_seconds} for row in rows]


def task_frols(task, development, context):
    order, degree = task["structure"]
    grid = context["grid"]["frols"]
    start = perf_counter()
    path = tv.frols(development["treino_u"], development["treino_y"], order, degree,
                    max_terms=grid["max_termos"], esr_tolerance=grid["tolerancia_esr"],
                    dependence_tolerance=grid["tolerancia_dependencia"])
    path_seconds = perf_counter() - start
    public = {k: v for k, v in path.items() if not k.startswith("_")}
    write_json(Path(context["out_dir"]) / f"frols/caminho-n{order:02d}-g{degree}.json",
               {**public, "segundos": path_seconds})
    rows, missing = [], []
    for n_terms in grid["terms_grid"]:
        if n_terms > len(path["selected"]):
            missing.append(n_terms)
            continue
        start = perf_counter()
        model = tv.frols_prefix_model(path, n_terms)
        fit_seconds = perf_counter() - start
        artifact = write_model(context, f"frols-n{order:02d}-g{degree}-k{n_terms:02d}", model)
        structure = {"dictionary_order": order, "dictionary_degree": degree, "n_terms": n_terms,
                     "output_lags": model.ny, "input_lags": model.nu}
        for row in evaluate_variants(model, task["variants"], development, context["settings"], context["solver"],
                                     "frols", structure, artifact):
            rows.append({**row, "chave": [order, degree, n_terms], "segundos_ajuste": fit_seconds})
    return rows, {"dicionario": [order, degree], "termos_no_caminho": len(path["selected"]), "parada": path["stop"],
                  "prefixos_inexistentes": missing, "segundos_caminho": path_seconds,
                  "termos_dependentes_pulados": path["skipped_dependent"]}


def task_narx_se(task, development, context):
    start_model = tv.model_from_dict(read_json(Path(context["out_dir"]) / task["start_artifact"]))
    start = perf_counter()
    model, record = tv.fit_simulation_error(start_model, development["treino_u"], development["treino_y"],
                                            context["grid"]["narx_se"])
    fit_seconds = perf_counter() - start
    order, degree = start_model.structure.get("dictionary_order"), start_model.structure.get("dictionary_degree")
    name = f"narx-se-n{order:02d}-g{degree}-k{start_model.parameters:02d}"
    artifact = write_model(context, name, model)
    structure = {"start_model": start_model.name, "start_artifact": task["start_artifact"],
                 "start_variant": task["start_variant"], "dictionary_order": order, "dictionary_degree": degree,
                 "n_terms": model.parameters}
    rows = evaluate_variants(model, task["variants"], development, context["settings"], context["solver"],
                             "narx_se", structure, artifact)
    summary = {k: v for k, v in record.items() if k != "historico"}
    return [{**row, "chave": [order, degree, model.parameters], "segundos_ajuste": fit_seconds}
            for row in rows], {"refinamento": summary, "historico": record["historico"]}


HANDLERS = {"arx": task_arx, "narx": task_narx, "frols": task_frols, "narx_se": task_narx_se}


def run_task(task, context):
    """Executa uma tarefa e mede tempo de relógio e pico de memória do processo.

    Uma exceção não se propaga: volta como `error` (com o traceback), para que as outras famílias sigam.
    """
    began = time.time()
    start = perf_counter()
    rows, extra, error = [], None, None
    try:
        development = load_task_data(context)
        output = HANDLERS[task["kind"]](task, development, context)
        rows, extra = output if isinstance(output, tuple) else (output, None)
        for i, row in enumerate(rows):
            row["ordem"] = list(task["order"]) + [i]
    except Exception:
        rows, extra, error = [], None, traceback.format_exc()
    return {"task": {k: v for k, v in task.items()}, "family": task["family"], "rows": rows, "extra": extra,
            "error": error, "seconds": perf_counter() - start, "began": began, "ended": time.time(),
            "memory": peak_memory_bytes(), "pid": os.getpid()}


def failed_result(task, error):
    """Resultado de uma tarefa cujo processo falhou antes de devolver algo (por exemplo, processo derrubado)."""
    now = time.time()
    return {"task": dict(task), "family": task["family"], "rows": [], "extra": None, "error": error,
            "seconds": 0.0, "began": now, "ended": now, "memory": {}, "pid": None}


# ---------------------------------------------------------------------------------------------------
# Escolha por família, borda e melhor tradicional

def select_family(rows, tolerance):
    ordered = sorted(rows, key=lambda r: r["ordem"])
    index, record = select_candidate(ordered, tolerance)
    record = {**record, "candidatos": len(ordered), "descartados": len(record["discarded"]),
              "discarded": [{**d, "modelo": ordered[d["index"]]["modelo"]} for d in record["discarded"]]}
    return ordered, ordered[index], record


def extension_tasks(family, chosen, rows, grid, context, phase):
    """Extensão única da grade quando a escolha cai na borda superior de uma ordem (seção 1)."""
    spec = grid[family]
    border, extension = spec["border"], spec["extension"]
    train, steps = context["train_shape"]
    tasks, note = [], None
    if family == "arx":
        ny, nu = chosen["estrutura"]["output_order"], chosen["estrutura"]["input_order"]
        if border not in (ny, nu):
            return [], None
        ny_set = spec["orders"] + extension if ny == border else spec["orders"]
        nu_set = spec["orders"] + extension if nu == border else spec["orders"]
        done = {tuple(r["chave"]) for r in rows}
        new = [(a, b) for a, b in product(ny_set, nu_set) if (a, b) not in done]
        for i, a in enumerate(sorted({a for a, _ in new})):
            tasks.append({"kind": "arx", "family": "arx", "structures": [s for s in new if s[0] == a],
                          "variants": grid["variantes"], "order": [phase, i]})
        note = {"motivo": f"escolha ARX({ny},{nu}) na borda {border}", "novas_estruturas": [list(s) for s in new]}
    elif family == "narx_completo":
        order = chosen["estrutura"]["order"]
        if order != border:
            return [], None
        new = [(n, g) for n in extension for g in spec["degrees"]
               if tv.full_narx_terms(n, g) <= tv.term_cap(train, steps, n, spec["max_terms"])]
        excluded = [(n, g) for n in extension for g in spec["degrees"] if (n, g) not in new]
        for i, s in enumerate(new):
            tasks.append({"kind": "narx", "family": family, "structure": list(s), "variants": grid["variantes"],
                          "order": [phase, i]})
        note = {"motivo": f"escolha n = {order} na borda", "novas_estruturas": [list(s) for s in new],
                "fora_do_teto": [list(s) for s in excluded]}
    elif family == "frols":
        order, degree = chosen["estrutura"]["dictionary_order"], chosen["estrutura"]["dictionary_degree"]
        if order != border:
            return [], None
        new = [(n, degree) for n in extension
               if tv.full_narx_terms(n, degree) <= tv.term_cap(train, steps, n, spec["max_terms"])]
        excluded = [(n, degree) for n in extension if (n, degree) not in new]
        for i, s in enumerate(new):
            tasks.append({"kind": "frols", "family": family, "structure": list(s), "variants": grid["variantes"],
                          "order": [phase, i]})
        note = {"motivo": f"escolha do dicionário ({order},{degree}) na borda", "novos_dicionarios":
                [list(s) for s in new], "fora_do_teto": [list(s) for s in excluded]}
    return tasks, note


def base_tasks(grid, context):
    train, steps = context["train_shape"]
    variants = grid["variantes"]
    tasks, records = [], {}
    orders = grid["arx"]["orders"]
    for i, ny in enumerate(orders):
        tasks.append({"kind": "arx", "family": "arx", "structures": [(ny, nu) for nu in orders],
                      "variants": variants, "order": [0, i]})
    if grid.get("narx_completo"):
        spec = grid["narx_completo"]
        rows = tv.narx_grid(train, steps, spec["orders"], spec["degrees"], spec["max_terms"])
        records["narx_completo"] = rows
        top = context.get("narx_janela_top")
        for i, row in enumerate(r for r in rows if r["enters"]):
            tasks.append({"kind": "narx", "family": "narx_completo", "structure": [row["order"], row["degree"]],
                          "variants": ["medido"] if top else variants, "order": [0, i],
                          "cost": row["terms"] * row["rows"] * (row["degree"] + 3)})
    spec = grid["frols"]
    if spec.get("requested_dictionary"):
        requested = spec["requested_dictionary"]
        dictionary = tv.largest_dictionary_under_cap(requested[0], requested[1], train, steps, spec["orders"],
                                                     spec["max_terms"])
        dictionaries = [dictionary] if dictionary else []
        records["frols_dicionario_pedido"] = {"pedido": requested, "usado": dictionary}
    else:
        dictionaries = tv.frols_dictionaries(train, steps, spec["orders"], spec["degrees"], spec["max_terms"])
    records["frols_dicionarios"] = [list(d) for d in dictionaries]
    for i, (order, degree) in enumerate(dictionaries):
        tasks.append({"kind": "frols", "family": "frols", "structure": [order, degree], "variants": variants,
                      "order": [0, i], "cost": tv.full_narx_terms(order, degree) * 1e5})
    # Mais pesadas primeiro, para equilibrar os processos.
    tasks.sort(key=lambda t: -t.get("cost", 0))
    return tasks, records


# ---------------------------------------------------------------------------------------------------
# Execução

class Runner:
    """Fila de tarefas: em processos novos (um por tarefa) ou, com 0 processos, no próprio processo."""

    def __init__(self, processes, context):
        self.context = context
        self.pool = None
        if processes > 0:
            self.pool = futures.ProcessPoolExecutor(max_workers=processes,
                                                    mp_context=multiprocessing.get_context("spawn"),
                                                    max_tasks_per_child=1)
        self.pending = {}
        self.done_inline = []

    def submit(self, task):
        if self.pool is None:
            self.done_inline.append(run_task(task, self.context))
        else:
            try:
                self.pending[self.pool.submit(run_task, task, self.context)] = task
            except Exception:
                self.done_inline.append(failed_result(task, traceback.format_exc()))

    def results(self):
        while self.done_inline or self.pending:
            if self.done_inline:
                yield self.done_inline.pop(0)
                continue
            finished, _ = futures.wait(set(self.pending), return_when=futures.FIRST_COMPLETED)
            for future in finished:
                task = self.pending.pop(future)
                try:
                    yield future.result()
                except Exception:
                    yield failed_result(task, traceback.format_exc())

    def close(self):
        if self.pool is not None:
            self.pool.shutdown(wait=True, cancel_futures=True)


def run(data_dir, output, smoke=False, processes=DEFAULT_PROCESSES, blas_threads=DEFAULT_BLAS_THREADS,
        sweep_dictionary=None, train_episodes=None, family_suffix="", narx_janela_top=None, log=None):
    log = log or (lambda *parts: print(*parts, flush=True))
    if train_episodes is not None and sweep_dictionary is None:
        raise ValueError("--trajetorias-treino só vale no modo de varredura (seção 7), que exige o dicionário do "
                         "FROLS escolhido no E006 e não roda o NARX completo.")
    data_dir, out = Path(data_dir).resolve(), Path(output).resolve()
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    if processes * blas_threads > 6:
        log(f"Aviso: {processes} processos x {blas_threads} threads de BLAS passam de 6 threads no total.")
    for name in BLAS_VARIABLES:  # herdado pelos processos filhos (criados por spawn)
        os.environ[name] = str(blas_threads)
    wall_start, began_iso = perf_counter(), now_iso()
    development, manifest = load_development(data_dir)
    config_bytes = (data_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != manifest["configuracao_sha256"]:
        raise ValueError("config.json não corresponde ao manifesto dos dados.")
    config = json.loads(config_bytes)
    settings = evaluation_settings(config)
    grid = sweep_grid(tuple(sweep_dictionary), smoke) if sweep_dictionary is not None \
        else smoke_grid() if smoke else full_grid()
    config_dictionaries = check_config_grids(config, grid)
    train = len(development["treino_u"]) if train_episodes is None else int(train_episodes)
    if not 1 <= train <= len(development["treino_u"]):
        raise ValueError(f"Número de trajetórias de treino inválido: {train_episodes}")
    steps = development["treino_u"].shape[1]
    context = {"data_dir": str(data_dir), "out_dir": str(out), "settings": settings, "grid": grid,
               "solver": grid["estado_inicial"], "train_episodes": train_episodes, "train_shape": (train, steps),
               "narx_janela_top": narx_janela_top}
    tasks, grid_records = base_tasks(grid, context)
    if grid["modo"] == "completo" and config_dictionaries and train_episodes is None and \
            [[d["order"], d["degree"]] for d in config_dictionaries] != grid_records["frols_dicionarios"]:
        # Com 20 trajetórias de 2.048 entradas, o cálculo pelo teto dá os dicionários da seção 5.3.
        raise ValueError(f"Dicionários do FROLS calculados {grid_records['frols_dicionarios']} diferem da "
                         f"configuração {config_dictionaries}.")
    (out / "modelos").mkdir(parents=True)
    (out / "frols").mkdir()

    families = ["arx"] + (["narx_completo"] if grid.get("narx_completo") else []) + ["frols", "narx_se"]
    rows = {f: [] for f in families}
    runs = {f: [] for f in families}
    extras = {f: [] for f in families}
    stage = {f: "base" for f in families}
    stage["narx_se"] = "aguardando"
    outstanding = {f: 0 for f in families}
    selections, extensions = {}, {}
    failures = {f: [] for f in families}
    family_errors = {}
    runner = Runner(processes, context)
    log(f"{len(tasks)} tarefas iniciais; {processes} processo(s), {blas_threads} thread(s) de BLAS cada.")

    def submit(task):
        outstanding[task["family"]] += 1
        runner.submit(task)

    def fail_family(family, reason):
        stage[family] = "falhou"
        family_errors[family] = reason
        log(f"{family}: FALHOU ({reason.strip().splitlines()[-1] if reason.strip() else reason}).")
        if family == "frols" and stage["narx_se"] == "aguardando":
            fail_family("narx_se", "não roda: depende do FROLS escolhido, e o FROLS falhou")

    def advance(family):
        try:
            advance_unchecked(family)
        except Exception:
            fail_family(family, traceback.format_exc())

    def advance_unchecked(family):
        if not rows[family]:
            fail_family(family, "nenhum candidato avaliado (todas as tarefas falharam)")
            return
        if family == "narx_completo" and stage[family] == "base" and narx_janela_top:
            medido = sorted((r for r in rows[family] if not r["discarded"]), key=lambda r: (r["score"], r["ordem"]))
            stage[family] = "janela"
            for i, row in enumerate(medido[:narx_janela_top]):
                submit({"kind": "narx", "family": family, "structure": row["chave"], "variants": ["janela"],
                        "reuse": True, "order": [0, row["ordem"][1], 1]})
            extensions.setdefault("corte_janela_narx", {"melhores": narx_janela_top,
                                                        "estruturas": [r["chave"] for r in medido[:narx_janela_top]]})
            if outstanding[family]:
                return
        if stage[family] in ("base", "janela"):
            _, chosen, _ = select_family(rows[family], settings["tie_tolerance_m"])
            new, note = extension_tasks(family, chosen, rows[family], grid, context, 1) \
                if family != "narx_se" else ([], None)
            extensions[family] = note
            if new:
                stage[family] = "extensao"
                log(f"{family}: escolha na borda; extensão com {len(new)} tarefa(s).")
                for task in new:
                    submit(task)
                return
        stage[family] = "final"
        ordered, chosen, record = select_family(rows[family], settings["tie_tolerance_m"])
        selections[family] = (ordered, chosen, record)
        log(f"{family}: escolhido {chosen['modelo']} (RMSE de validação {chosen['score']:.6e}, unidade de y).")
        if family == "frols":
            stage["narx_se"] = "base"
            submit({"kind": "narx_se", "family": "narx_se", "start_artifact": chosen["artefato"],
                    "start_variant": chosen["variante"], "variants": grid["variantes"], "order": [0, 0]})

    try:
        for task in tasks:
            submit(task)
        for result in runner.results():
            family = result["family"]
            outstanding[family] -= 1
            rows[family] += result["rows"]
            if result.get("error"):
                failures[family].append({"tarefa": {k: v for k, v in result["task"].items() if k != "cost"},
                                         "erro": result["error"]})
                log(f"  {family}: tarefa FALHOU: {result['error'].strip().splitlines()[-1]}")
            runs[family].append({k: result[k] for k in ("seconds", "began", "ended", "memory", "pid")} |
                                {"tarefa": {k: v for k, v in result["task"].items() if k != "cost"}})
            if result["extra"] is not None:
                extras[family].append(result["extra"])
            if not result.get("error"):
                log(f"  {family}: tarefa concluída em {result['seconds']:.1f} s ({len(result['rows'])} candidatos).")
            if outstanding[family] == 0 and stage[family] != "falhou":
                advance(family)
    finally:
        runner.close()

    for family in families:
        if family not in selections and family not in family_errors:
            family_errors[family] = f"sem escolha (etapa {stage[family]})"
    total_seconds = perf_counter() - wall_start
    write_outputs(out, data_dir, manifest, config, settings, grid, grid_records, families, selections, extensions,
                  runs, extras, total_seconds, began_iso, processes, blas_threads, train, family_suffix,
                  failures, family_errors)
    if family_errors or any(failures.values()):
        log(f"Concluído COM FALHAS em {total_seconds:.1f} s: famílias sem escolha {sorted(family_errors)}; "
            f"tarefas com falha {sum(len(v) for v in failures.values())}. Saída: {out}")
    else:
        log(f"Concluído em {total_seconds:.1f} s. Saída: {out}")
    return out


def family_timing(runs):
    if not runs:
        return None
    memory = [r["memory"].get("pico_conjunto_trabalho_bytes", 0) for r in runs]
    private = [r["memory"].get("pico_memoria_privada_bytes", 0) for r in runs]
    return {"tarefas": len(runs), "segundos_somados": float(sum(r["seconds"] for r in runs)),
            "segundos_relogio_do_primeiro_inicio_ao_ultimo_fim": float(max(r["ended"] for r in runs)
                                                                       - min(r["began"] for r in runs)),
            "maior_tarefa_s": float(max(r["seconds"] for r in runs)),
            "pico_memoria_bytes": int(max(memory)), "pico_memoria_privada_bytes": int(max(private)),
            "pico_memoria_GiB": float(max(memory) / 2 ** 30)}


def fallback_totals(rows):
    janela = [r["estado_inicial"] for r in rows if r["variante"] == "janela" and r["estado_inicial"]]
    return {"candidatos_janela": len(janela), "origens_avaliadas": int(sum(s["origens"] for s in janela)),
            "origens_que_voltaram_a_medido": int(sum(s["origens_medido"] for s in janela)),
            "no_inicio": int(sum(s.get("medido_no_inicio", 0) for s in janela)),
            "sem_ponto_finito_aceito": int(sum(s.get("medido_sem_ponto_finito", 0) for s in janela)),
            "passos_nao_finitos_rejeitados": int(sum(s.get("passos_nao_finitos_rejeitados", 0) for s in janela)),
            "origens_com_passo_nao_finito": int(sum(s.get("origens_com_passo_nao_finito", 0) for s in janela)),
            "candidatos_com_alguma_volta": int(sum(s["origens_medido"] > 0 for s in janela))}


def freeze_entry(family, chosen, solver):
    choice = {"familia": family, "estrutura": chosen["estrutura"], "variante": chosen["variante"],
              "modelo": chosen["modelo"], "parametros": chosen["parameters"],
              "estado_inicial": solver if chosen["variante"] == "janela" else None}
    return {"adaptador": tv.adapter_spec(family, chosen["variante"]), "escolha": choice,
            "nota_validacao": {"rmse_trajetoria_m": chosen["score"], "horizonte_passos": 50,
                               "criterio": "RMSE da trajetória de 50 passos na validação, contra a medição"},
            "membros": [{"semente": None, "artefatos": {"modelo": chosen["artefato"]}}]}


def families_for_selection(result_dir, selection_dir):
    """Entradas de `selecao-validacao.json` com os caminhos dos artefatos relativos a `selection_dir`."""
    result_dir = Path(result_dir).resolve()
    data = read_json(result_dir / "selecao-validacao.json")
    families = json.loads(json.dumps(data["familias_para_congelar"]))
    for entry in families.values():
        for member in entry["membros"]:
            member["artefatos"] = {label: Path(os.path.relpath(result_dir / path, Path(selection_dir).resolve()))
                                   .as_posix() for label, path in member["artefatos"].items()}
    return families, data["melhor_tradicional"]


def write_outputs(out, data_dir, manifest, config, settings, grid, grid_records, families, selections, extensions,
                  runs, extras, total_seconds, began_iso, processes, blas_threads, train, suffix,
                  failures=None, family_errors=None):
    failures = failures or {f: [] for f in families}
    family_errors = family_errors or {}
    family_records, entries = {}, {}
    for family in families:
        if family not in selections:
            family_records[family] = {"escolhido": None, "falhou": True, "motivo": family_errors.get(family),
                                      "falhas_de_tarefa": failures[family], "tempo": family_timing(runs[family]),
                                      "extras": extras[family] or None}
            continue
        ordered, chosen, record = selections[family]
        family_records[family] = {
            "escolhido": {k: chosen[k] for k in ("modelo", "estrutura", "variante", "score", "parameters",
                                                 "artefato")},
            "selecao": record, "extensao_borda": extensions.get(family),
            "estado_inicial_janela": fallback_totals(ordered), "tempo": family_timing(runs[family]),
            "extras": extras[family] or None,
            "falhou": False, "falhas_de_tarefa": failures[family],
            "candidatos": ordered}
        entries[family + suffix] = freeze_entry(family, chosen, grid["estado_inicial"])
    chosen_families = [f for f in families if f in selections]
    best, best_record = None, None
    if chosen_families:
        candidates = [{"score": selections[f][1]["score"], "parameters": selections[f][1]["parameters"],
                       "discarded": False, "name": f} for f in chosen_families]
        best_index, best_record = select_candidate(candidates, settings["tie_tolerance_m"])
        best_record = {**best_record, "familias": chosen_families}
        best = chosen_families[best_index] + suffix
    all_runs = [r for f in families for r in runs[f]]
    failed = bool(family_errors or any(failures.values()))
    timing = {"total_relogio_s": total_seconds, "por_familia": {f: family_timing(runs[f]) for f in families},
              "processos": processes, "threads_blas_por_processo": blas_threads,
              "pico_memoria_bytes": int(max((r["memory"].get("pico_conjunto_trabalho_bytes", 0) for r in all_runs),
                                            default=0))}
    write_json(out / "selecao-validacao.json", {
        "formato": RESULT_FORMAT, "criado_em": now_iso(), "cenario": config.get("scenario"), "modo": grid["modo"],
        "varredura": bool(grid.get("varredura")),
        "dados": {"diretorio": data_dir.as_posix(),
                  "desenvolvimento_sha256": manifest["arquivos_sha256"][DEVELOPMENT_FILE],
                  "configuracao_sha256": manifest["configuracao_sha256"], "trajetorias_treino": train},
        "criterio": "RMSE da trajetória de 50 passos na validação, contra a medição (validation_score)",
        "desempate": f"tolerância {settings['tie_tolerance_m']} m; menos parâmetros; ordem da grade",
        "grade": grid, "registros_da_grade": grid_records, "familias": family_records,
        "melhor_tradicional": best, "selecao_melhor_tradicional": best_record,
        "falhas": {"familias_sem_escolha": family_errors,
                   "tarefas": {f: v for f, v in failures.items() if v}} if failed else None,
        "familias_para_congelar": entries,
        "caminhos_dos_artefatos": "relativos a esta pasta; para outra pasta use families_for_selection",
        "arquivos_de_codigo_para_congelar": list(CODE_FILES),
        "codigo_sha256": {f: sha256_file(ROOT / f) for f in CODE_FILES},
        "tempo": timing})
    write_json(out / "execucao.json", {
        "status": "concluido_com_falhas" if failed else "concluido", "inicio": began_iso, "fim": now_iso(), "python": sys.version,
        "platform": platform.platform(), "numpy": np.__version__, "scipy": scipy.__version__,
        "processos": processes, "threads_blas_por_processo": blas_threads, "modo": grid["modo"],
        "total_relogio_s": total_seconds, "tarefas": len(all_runs)})
    lines = [f"# Tradicionais v2: {config.get('scenario')} ({grid['modo']})", "",
             f"Escolha pela validação ({settings['selection_horizon']} passos, contra a medição). "
             + (f"**Falhas:** famílias sem escolha {sorted(family_errors)}; tarefas com falha "
                f"{sum(len(v) for v in failures.values())} (detalhes em `selecao-validacao.json`). " if failed else "")
             + f"Melhor tradicional: **{best}**. Tempo total de relógio: {total_seconds:.1f} s "
             f"({processes} processo(s) x {blas_threads} thread(s) de BLAS).", "",
             "| Família | Escolhido | Variante | Parâmetros | RMSE validação [m] | Candidatos | Descartados | "
             "Tempo somado [s] | Pico de memória [GiB] |", "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for family in families:
        record = family_records[family]
        chosen, t = record["escolhido"], record["tempo"]
        if chosen is None:
            lines.append(f"| {tv.FAMILY_LABELS[family]} | falhou | | | | | | | |")
            continue
        lines.append(f"| {tv.FAMILY_LABELS[family]} | {chosen['modelo']} | {chosen['variante']} | "
                     f"{chosen['parameters']} | {chosen['score']:.6e} | {record['selecao']['candidatos']} | "
                     f"{record['selecao']['descartados']} | {t['segundos_somados']:.1f} | "
                     f"{t['pico_memoria_GiB']:.2f} |")
    (out / "resumo.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dados", type=Path, required=True, help="pasta de dados do cenário (save_dataset)")
    parser.add_argument("--saida", type=Path, required=True, help="pasta nova para os resultados")
    parser.add_argument("--modo", choices=("completo", "smoke", "varredura"), default=None,
                        help="completo (padrão), smoke (grade mínima) ou varredura (seção 7, E009)")
    parser.add_argument("--smoke", action="store_true", help="o mesmo que --modo smoke")
    parser.add_argument("--processos", type=int, default=DEFAULT_PROCESSES,
                        help="processos em paralelo (0: tudo no processo principal)")
    parser.add_argument("--threads-blas", type=int, default=DEFAULT_BLAS_THREADS,
                        help="threads de BLAS por processo")
    parser.add_argument("--dicionario-e006", default=None,
                        help="modo varredura: dicionário do FROLS escolhido no E006, como 'n,g' (obrigatório)")
    parser.add_argument("--trajetorias-treino", type=int, default=None,
                        help="modo varredura: usa só as primeiras n trajetórias de treino (seção 3.4)")
    parser.add_argument("--sufixo-familias", default="", help="sufixo dos nomes de família para congelar")
    parser.add_argument("--janela-narx-melhores", type=int, default=None,
                        help="regra de corte 5 (seção 11): variante janela só nos K melhores NARX completos")
    args = parser.parse_args(argv)
    mode = args.modo or ("smoke" if args.smoke else "completo")
    if args.smoke and mode == "completo":
        parser.error("--smoke contradiz --modo completo.")
    smoke = args.smoke or mode == "smoke"
    if mode == "varredura" and not args.dicionario_e006:
        parser.error("o modo varredura exige --dicionario-e006 n,g (o dicionário do FROLS escolhido no E006).")
    if mode != "varredura" and args.dicionario_e006:
        parser.error("--dicionario-e006 só vale com --modo varredura.")
    if mode != "varredura" and args.trajetorias_treino is not None:
        parser.error("--trajetorias-treino só vale com --modo varredura (seção 7: sem NARX completo).")
    sweep = tuple(int(v) for v in args.dicionario_e006.split(",")) if mode == "varredura" else None
    out = run(args.dados, args.saida, smoke=smoke, processes=args.processos,
              blas_threads=args.threads_blas, sweep_dictionary=sweep, train_episodes=args.trajetorias_treino,
              family_suffix=args.sufixo_familias, narx_janela_top=args.janela_narx_melhores)
    if read_json(out / "execucao.json")["status"] != "concluido":
        sys.exit(1)


if __name__ == "__main__":
    main()
