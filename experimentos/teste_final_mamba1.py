"""Leitura adicional do teste final, só para o Mamba-1 (nota de 06/12/2026 no adendo pós-teste).

Natureza: exploratória, descritiva e posterior a todos os resultados; não muda H1, H2 nem H3. É um DESVIO DECLARADO
da decisão 5 do pré-registro (segunda leitura só por falha técnica antes de existirem métricas) e da seção 1 do
adendo de 02/12/2026 ("Nenhum modelo novo é avaliado num teste antigo"). Decisão do Vinicius em 06/12/2026, registrada
em `planejamento/adendo-pos-teste-2026-12-02.md` (nota de 06/12/2026, 18h10) antes da leitura.

O que este arquivo faz, por cenário:
1. confere a seleção pós-teste congelada (`resultados/e00N-selecao-pos-teste-v1.json`: código e artefatos), a
   configuração e o desenvolvimento do cenário;
2. lê o estado da leitura original de 29/11/2026 (`estado-apos-simulacao.pkl`, com o hash conferido por
   `avaliar_teste_final.load_state`): previsões das sete famílias originais, origens e alvos do teste. Nenhuma família
   original é simulada de novo;
3. constrói só os membros do Mamba-1 e faz o ensaio na validação (`avaliar_teste_final.rehearse`): a nota de cada
   membro e a da família têm de conferir com as congeladas (tolerância relativa de 1e-6). Qualquer falha ou
   diferença para a leitura sem abrir o teste. Com `--ensaio`, para aqui e exercita as saídas com previsões de
   mentira (as do Mamba-3 de 29/11 no lugar das do Mamba-1), numa pasta que não é resultado;
4. abre o teste final por `protocolo_v2.load_final_test`, com justificativa: a linha de uso (uso 2) é gravada em
   `teste-final/uso-teste-final.jsonl` ANTES de abrir o arquivo;
5. confere que a saída medida do teste é a mesma da leitura original, simula o Mamba-1 nas mesmas origens
   (`avaliar_teste_final.simulate_test`) e grava `estado-apos-simulacao.pkl` (só as previsões do Mamba-1, sem as
   medições) com o hash;
6. a partir do estado relido do disco: métricas do protocolo (`evaluations_from_predictions`, com a regra de
   divergência do teste), conferência de que as métricas das sete famílias originais, refeitas das previsões
   gravadas, são as publicadas em 29/11, e bootstrap pareado (seção 8 do pré-registro: reamostragens e semente da
   configuração, intervalos de 95 %) do Mamba-1 contra o melhor tradicional congelado, o Mamba-3 e a GRU.

Não faz: camada A do Silverbox, grupos de amplitude, H1, H2, H3. `--recalcular <pasta>` refaz as saídas a partir do
estado gravado, numa pasta nova, sem abrir o teste e sem gravar linha de uso.

No bootstrap entram as oito famílias (as sete originais e o Mamba-1). O sorteio das sementes de cada rede depende do
conjunto de famílias, de modo que os intervalos das famílias originais calculados aqui podem diferir nos últimos
dígitos dos de 29/11; os de 29/11 continuam valendo, e daqui só se usam os do Mamba-1 e das diferenças com ele.

Uso (com PYTHONUTF8=1, OPENBLAS_NUM_THREADS=2 e OMP_NUM_THREADS=2, como nas notas de validação):

    .venv\\Scripts\\python.exe experimentos/teste_final_mamba1.py --selecao <seleção pós-teste>
        --leitura-original <pasta da leitura de 29/11> --saida <pasta nova> --justificativa "<texto>" [--ensaio]
    .venv\\Scripts\\python.exe experimentos/teste_final_mamba1.py --recalcular <pasta desta leitura> --saida <nova>
"""
from __future__ import annotations

# Antes de qualquer import do torch: `avaliar_teste_final` define CUBLAS_WORKSPACE_CONFIG ao ser importado.
import avaliar_teste_final as av  # noqa: I001

import argparse  # noqa: E402
import json  # noqa: E402
import pickle  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import teste_novo_pos_teste as tnp  # noqa: E402
from experimento_linear import write_csv  # noqa: E402
from protocolo_v2 import (ROOT, USAGE_LOG, bootstrap_families, build_members, divergence_limit,  # noqa: E402
                          evaluation_settings, load_development, load_final_test, load_frozen_selection, now_iso,
                          read_json, relative_path, selection_data_dir, sha256_file, sha256_text, write_json)

THIS_FILE = "experimentos/teste_final_mamba1.py"
NATURE = ("exploratória e descritiva; leitura adicional do teste final só para o Mamba-1, posterior a todos os "
          "resultados (nota de 06/12/2026 no adendo pós-teste); não muda H1, H2 nem H3")
ADDENDUM = "planejamento/adendo-pos-teste-2026-12-02.md (nota de 06/12/2026, 18h10)"
FAMILY = "mamba1"
RIVAL_NETWORKS = ("mamba3", "gru")
ORIGINAL_FAMILIES = tnp.ORIGINAL_FAMILIES
CONFIDENCE = 0.95
CALLER = "teste_final_mamba1.py:ler"
STATE_FORMAT = "tcc-ssm/estado-teste-final-mamba1/v1"
STATE_FILE, STATE_HASH_FILE = av.STATE_FILE, av.STATE_HASH_FILE  # mesmos nomes: o .gitignore do Silverbox os cobre
PREDICTIONS_FILE = av.PREDICTIONS_FILE
EVALUATION_FILE = "avaliacao-teste-final-mamba1.json"
INTERVALS_FILE = "intervalos-bootstrap-mamba1.json"
METRICS_FILE = "metricas-teste-final-mamba1.csv"
REHEARSAL_FILE = "ensaio-antes-do-teste.json"
EXECUTION_FILE = "execucao.json"
SUMMARY_FILE = "resumo.md"
USAGE_COPY = "uso-teste-final.jsonl"
ORIGINAL_EVALUATION_FILE = "avaliacao-teste-final.json"
PUBLISHED_TOLERANCE = 1e-12  # relativa, entre as métricas originais refeitas e as publicadas em 29/11


# ---------------------------------------------------------------------------------------------------
# Conferências antes de abrir o teste

def subselection(selection):
    """Só a família do Mamba-1, no formato que os auxiliares de `teste_novo_pos_teste` esperam."""
    return {"familias": {FAMILY: selection["familias"][FAMILY]}}


def scenario_of(selection, selection_path, code_root=ROOT):
    data_dir = selection_data_dir(selection, selection_path)
    development, manifest = load_development(data_dir)
    config_bytes = (data_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != selection["dados"]["configuracao_sha256"]:
        raise ValueError("A configuração dos dados não corresponde à seleção congelada.")
    return data_dir, development, manifest, json.loads(config_bytes)


def check_original(original, selection, settings, limit):
    """A leitura original tem de ser a do mesmo cenário, do mesmo teste e das mesmas configurações de avaliação."""
    problems = []
    first = original["selecao"]
    if first["cenario"] != selection["cenario"]:
        problems.append(f"cenário {first['cenario']} ≠ {selection['cenario']}")
    for key in ("teste_final_sha256", "desenvolvimento_sha256", "configuracao_sha256"):
        if first["dados"][key] != selection["dados"][key]:
            problems.append(f"dados.{key} diferente")
    if original["uso"]["uso"] != 1:
        problems.append(f"a leitura original é o uso {original['uso']['uso']}, não o 1")
    if json.dumps(original["settings"], sort_keys=True) != json.dumps(settings, sort_keys=True):
        problems.append("configurações de avaliação diferentes")
    if float(original["limite_divergencia"]) != float(limit):
        problems.append("limite de divergência diferente")
    missing = [name for name in ORIGINAL_FAMILIES if name not in original["simulacoes"]]
    if missing:
        problems.append("famílias originais ausentes do estado: " + ", ".join(missing))
    if FAMILY in original["simulacoes"]:
        problems.append("a leitura original já tem o Mamba-1")
    if first["melhor_tradicional"] != selection["melhor_tradicional"]:
        problems.append("melhor tradicional diferente")
    if problems:
        raise ValueError("A leitura original não corresponde à seleção pós-teste: " + "; ".join(problems)
                         + ". O teste final NÃO foi aberto.")


def read_usage_log(data_dir):
    log = Path(data_dir) / USAGE_LOG
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()] \
        if log.exists() else []


def check_previous_uses(previous, original):
    """Esta leitura só é feita uma vez por cenário: o registro tem de ter só o uso 1, o de 29/11."""
    if len(previous) != 1 or previous[0].get("uso") != 1 or previous[0] != {
            k: original["uso"].get(k) for k in previous[0]}:
        raise PermissionError("O registro de uso do teste final não tem só a leitura original de 29/11 "
                              f"({len(previous)} linha(s)): leitura adicional recusada. O teste final NÃO foi aberto.")


# ---------------------------------------------------------------------------------------------------
# Estado

def save_state(out, state):
    return av.save_state(out, state)


def load_state(folder):
    folder = Path(folder)
    state_path, hash_path = folder / STATE_FILE, folder / STATE_HASH_FILE
    recorded = (hash_path.read_text(encoding="utf-8").split() or [None])[0]
    digest = sha256_file(state_path)
    if digest != recorded:
        raise ValueError(f"O hash de {state_path} não confere com o gravado na leitura. Recálculo recusado.")
    with state_path.open("rb") as f:
        state = pickle.load(f)
    if not isinstance(state, dict) or state.get("formato") != STATE_FORMAT:
        raise ValueError(f"{state_path} não é um estado no formato {STATE_FORMAT}.")
    return state, digest


# ---------------------------------------------------------------------------------------------------
# Saídas

def horizon_row(member, key, horizon):
    return next(r for r in member[key]["rows"] if r["horizon_steps"] == horizon)


def check_published(evaluations, original_dir):
    """As métricas das famílias originais, refeitas das previsões gravadas em 29/11, têm de ser as publicadas."""
    published = read_json(Path(original_dir) / ORIGINAL_EVALUATION_FILE)
    compared, problems = 0, []
    for name in ORIGINAL_FAMILIES:
        for member, old in zip(evaluations[name]["members"], published[name], strict=True):
            for row, old_row in zip(member["measured"]["rows"], old["rows"], strict=True):
                new_value, old_value = row["rmse_trajectory_m"], old_row["rmse_trajectory_m"]
                compared += 1
                if old_value is None:  # divergência: null no JSON publicado
                    if np.isfinite(new_value):
                        problems.append(f"{name}/{member['name']}/{row['horizon_steps']}")
                elif not np.isfinite(new_value) or abs(new_value - old_value) > PUBLISHED_TOLERANCE * abs(old_value):
                    problems.append(f"{name}/{member['name']}/{row['horizon_steps']}")
    if problems:
        raise RuntimeError("As métricas originais refeitas não conferem com as publicadas em 29/11: "
                           + ", ".join(problems))
    return {"comparadas": compared, "tolerancia_relativa": PUBLISHED_TOLERANCE, "conferem": True,
            "arquivo": av.shown_path(Path(original_dir) / ORIGINAL_EVALUATION_FILE)}


def fmt(value, factor=1.0):
    return tnp.format_value(None if value is None else value * factor)


def fmt_interval(interval, factor=1.0):
    return "indefinido" if interval is None else f"{fmt(interval[0], factor)} a {fmt(interval[1], factor)}"


def compute_outputs(state, original, out, state_sha256, rehearsal_fake=False, recalculation=None):
    selection, settings, units = state["selecao"], original["settings"], original["units"]
    config, limit = original["config"], original["limite_divergencia"]
    simulations = {**{name: original["simulacoes"][name] for name in ORIGINAL_FAMILIES},
                   FAMILY: state["simulacoes"][FAMILY]}
    evaluations = av.evaluations_from_predictions(simulations, original["teste"], settings, limit)
    published = check_published(evaluations, state["leitura_original"]["pasta_absoluta"])
    y_clean = original["teste"].get("teste_final_y_limpo")
    horizon, best = settings["selection_horizon"], selection["melhor_tradicional"]
    entry = selection["familias"][FAMILY]
    seeds = [m.get("semente") for m in entry["membros"]]
    members = evaluations[FAMILY]["members"]

    rows = []
    for target in ("measured",) + (("clean",) if y_clean is not None else ()):
        for seed, member in zip(seeds, members):
            rows += [{"family": FAMILY, "seed": seed, "target": "medida" if target == "measured" else "sem_ruido",
                      **row, "unit": units["signal"]} for row in member[target]["rows"]]
    write_csv(out / METRICS_FILE, rows)

    boot = config["bootstrap"]
    origins = evaluations[FAMILY]["origins_per_episode"]
    pairs = [(FAMILY, best)] + [(rival, FAMILY) for rival in RIVAL_NETWORKS]
    targets = {"medida": "squared_errors"}
    if y_clean is not None:
        targets["sem_ruido"] = "squared_errors_clean"
    intervals = {}
    for target, key in targets.items():
        errors = {name: np.stack([m[key] for m in ev["members"]]) for name, ev in evaluations.items()}
        for kind in ("trajectory", "endpoint"):
            for h in settings["horizons"]:
                result = bootstrap_families(errors, origins, h, kind, boot["resamples"], boot["seed"], CONFIDENCE,
                                            pairs=pairs)
                intervals[f"{target}/{kind}/{h}"] = av.strip_replicates(result)
    main = intervals[f"medida/trajectory/{horizon}"]
    write_json(out / INTERVALS_FILE, {
        "natureza": NATURE, "unit": units["signal"], "confianca": CONFIDENCE, "pares": pairs,
        "familias_no_bootstrap": sorted(evaluations),
        "observacao": "as oito famílias entram no sorteio; os intervalos das famílias originais valem os de 29/11 "
                      "(resultados/e00N-teste-final-v1/intervalos-bootstrap.json), e daqui só se usam os do Mamba-1 "
                      "e das diferenças com ele", "intervals": intervals})

    def family_mean(key, field):
        values = [horizon_row(m, key, horizon)[field] for m in members]
        return float(np.mean(values)) if np.isfinite(values).all() else np.inf

    summary = {"rmse_trajetoria_medida": main["families"][FAMILY]["point"],
               "intervalo_95": main["families"][FAMILY]["interval"],
               "rmse_por_semente": dict(zip(map(str, seeds), main["families"][FAMILY]["members"])),
               "desvio_entre_sementes": main["families"][FAMILY]["seed_std"],
               "nrmse_trajetoria_medida": family_mean("measured", "nrmse_trajectory"),
               "membros_divergentes": sum(bool(m["divergence"]["diverged"]) for m in members)}
    if y_clean is not None:
        clean = intervals[f"sem_ruido/trajectory/{horizon}"]["families"][FAMILY]
        summary.update(rmse_trajetoria_sem_ruido=clean["point"], intervalo_95_sem_ruido=clean["interval"],
                       nrmse_trajetoria_sem_ruido=family_mean("clean", "nrmse_trajectory"))
    table = {name: {"rmse_trajetoria_medida": main["families"][name]["point"],
                    "origem": "esta leitura (06/12/2026)" if name == FAMILY else "leitura de 29/11/2026, refeita das "
                    "previsões gravadas"} for name in list(ORIGINAL_FAMILIES) + [FAMILY]}
    write_json(out / EVALUATION_FILE, {
        "natureza": NATURE, "ensaio_com_previsoes_de_mentira": bool(rehearsal_fake), "cenario": selection["cenario"],
        "horizonte_passos": horizon, "unit": units["signal"], "unidade_de_relato": units["rmse_reported"],
        "fator_de_relato": units["report_factor"], "familia": summary, "tabela": table,
        "comparacoes": main["comparisons"], "originais_refeitas_conferem_com_29_11": published,
        "membros": [{"name": m["name"], "semente": seed, "parameters": m["parameters"],
                     "simulation_seconds": m["simulation_seconds"], "divergence": m["divergence"],
                     "rows": m["measured"]["rows"], "rows_clean": m.get("clean", {}).get("rows"),
                     "rows_before_divergence_rule": m["measured"].get("rows_before_divergence_rule"),
                     "rmse_curve": m["measured"]["rmse_curve"]} for seed, m in zip(seeds, members)]})

    n_trajectories = len(original["teste"]["teste_final_y"])
    origin_list = np.asarray(state["simulacoes"][FAMILY]["origins"], dtype=np.int64)
    arrays = {"origens": np.stack([np.repeat(np.arange(n_trajectories), len(origin_list)),
                                   np.tile(origin_list, n_trajectories)], axis=1)}
    for k, member in enumerate(state["simulacoes"][FAMILY]["members"], start=1):
        with np.errstate(over="ignore", invalid="ignore"):
            arrays[f"{FAMILY}__m{k}"] = member["prediction"][:, :max(settings["horizons"])].astype(np.float32)
    np.savez_compressed(out / PREDICTIONS_FILE, **arrays)

    usage = state["uso"]
    markers = state.get("dados_de_terceiros", [])
    write_json(out / EXECUTION_FILE, {
        "status": "concluido", "natureza": NATURE, "adendo": ADDENDUM,
        "tipo": ("ENSAIO: previsões do Mamba-3 de 29/11 no lugar das do Mamba-1; o teste final NÃO foi aberto; "
                 "nada aqui é resultado") if rehearsal_fake else
                ("recálculo das saídas, sem nova leitura" if recalculation else
                 "leitura adicional do teste final, só para o Mamba-1"),
        "recalculo": recalculation, "created_at": now_iso(), "scenario": selection["cenario"],
        "python": sys.version, "platform": platform.platform(), "numpy": np.__version__,
        "selecao": state["selecao_nome"], "selection_sha256": state["selecao_sha256"],
        "test_sha256": None if usage is None else usage["teste_final_sha256"],
        "test_use": None if usage is None else usage["uso"], "justificativa": state.get("justificativa"),
        "leitura_original": state["leitura_original"], "familia_simulada": FAMILY,
        "familias_nao_simuladas": list(ORIGINAL_FAMILIES), "code_sha256": selection["codigo_sha256"],
        "codigo_leitura": THIS_FILE, "codigo_leitura_sha256": state["codigo_leitura_sha256"],
        "units": units, "origins_per_trajectory": origins, "trajectories": n_trajectories,
        "divergence_limit": limit, "rehearsal_members": len(state["ensaio"]["membros"]),
        "determinismo": state["ambiente"], "ambiente_numerico_da_leitura": state["ambiente_numerico"],
        "estado_apos_simulacao": STATE_FILE, "estado_apos_simulacao_sha256": state_sha256,
        "previsoes": PREDICTIONS_FILE, "dados_de_terceiros": markers,
        "fora_do_git": list(av.THIRD_PARTY_IGNORED) if markers else []})

    factor, unit = units["report_factor"], units["rmse_reported"]
    lines = [f"# Teste final, leitura adicional só para o Mamba-1: {selection['cenario']}", ""]
    if rehearsal_fake:
        lines += ["**ENSAIO. As previsões abaixo são as do Mamba-3 de 29/11 no lugar das do Mamba-1. O teste final "
                  "NÃO foi aberto. Nada aqui é resultado.**", ""]
    else:
        lines += [f"Uso {usage['uso']} do teste final, em {usage['data']}. Seleção: `{state['selecao_nome']}`."
                  + (" Saídas refeitas do estado gravado, sem nova leitura." if recalculation else ""), ""]
    lines += [f"Natureza: {NATURE}. Desvio declarado da decisão 5 do pré-registro e da seção 1 do adendo de 02/12; "
              f"registro em `{ADDENDUM}`.", "",
              "Só o Mamba-1 foi simulado. As linhas das outras famílias são as de 29/11 "
              f"(`{state['leitura_original']['pasta']}`), refeitas das previsões gravadas e conferidas com as "
              f"publicadas ({published['comparadas']} valores).", "",
              f"RMSE da trajetória de {horizon} passos contra a medição, em {unit}. Redes: média das sementes.", "",
              f"| Família | Membros | RMSE [{unit}] | Leitura |", "|---|---:|---:|---|"]
    for name in list(ORIGINAL_FAMILIES) + [FAMILY]:
        item = main["families"][name]
        lines.append(f"| {name} | {len(item['members'])} | {fmt(item['point'], factor)} | "
                     f"{'06/12 (adicional)' if name == FAMILY else '29/11'} |")
    item = main["families"][FAMILY]
    lines += ["", f"Mamba-1: intervalo de 95 % de {fmt_interval(item['interval'], factor)} {unit}; por semente: "
              + ", ".join(f"{s}: {fmt(v, factor)}" for s, v in zip(seeds, item["members"]))
              + f"; NRMSE médio de {100 * summary['nrmse_trajetoria_medida']:.2f} %; "
              f"{summary['membros_divergentes']} membro(s) divergente(s).", ""]
    if y_clean is not None:
        lines += [f"Contra a saída sem ruído: {fmt(summary['rmse_trajetoria_sem_ruido'], factor)} {unit} "
                  f"({fmt_interval(summary['intervalo_95_sem_ruido'], factor)}); NRMSE médio de "
                  f"{100 * summary['nrmse_trajetoria_sem_ruido']:.2f} %.", ""]
    lines += [f"Diferenças pareadas de RMSE (a − b), em {unit}, intervalo de 95 % (bootstrap de "
              f"{boot['resamples']} reamostragens de trajetórias e sementes, semente {boot['seed']}):", "",
              f"| a | b | a − b [{unit}] | Intervalo [{unit}] | Veredito |", "|---|---|---:|---|---|"]
    for c in main["comparisons"]:
        lines.append(f"| {c['a']} | {c['b']} | {fmt(c['difference'], factor)} | "
                     f"{fmt_interval(c['interval'], factor)} | {c['verdict']} |")
    (out / SUMMARY_FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# ---------------------------------------------------------------------------------------------------
# Leitura

def read(selection_path, original_dir, output_path, justification=None, rehearsal_only=False, batch_size=None,
         code_root=ROOT, threads=av.TORCH_THREADS):
    selection_path, original_dir, out = Path(selection_path), Path(original_dir), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    if not rehearsal_only and not (justification or "").strip():
        raise PermissionError("Leitura adicional do teste final só com justificativa, que fica no registro de uso.")
    numeric = av.numeric_environment(batch_size, threads)
    av.warn_numeric_environment(numeric)
    selection = load_frozen_selection(selection_path, code_root=code_root)
    if FAMILY not in selection["familias"]:
        raise ValueError(f"A seleção {selection_path.name} não tem a família {FAMILY}.")
    data_dir, development, manifest, config = scenario_of(selection, selection_path, code_root)
    settings = evaluation_settings(config)
    limit = divergence_limit(development, settings["divergence_factor"])
    markers = av.third_party_markers(manifest, config)
    original, original_digest = av.load_state(original_dir)
    check_original(original, selection, settings, limit)
    previous = read_usage_log(data_dir)
    check_previous_uses(previous, original)

    sub = subselection(selection)
    configured = tnp.prepare_determinism(sub, threads)
    context = {"selection_dir": selection_path.parent, "development": development, "config": config}
    families = {FAMILY: build_members(sub["familias"][FAMILY], context, code_sha256=selection["codigo_sha256"],
                                      code_root=code_root)}
    rehearsal = av.rehearse(families, sub["familias"], development, settings, config, batch_size)
    runtime = tnp.runtime_state(sub, families, configured)
    av.check_runtime(runtime)

    out.mkdir(parents=True)
    av.write_third_party_gitignore(out, markers)  # antes de existir qualquer outro arquivo
    write_json(out / REHEARSAL_FILE, {"natureza": NATURE, "cenario": selection["cenario"], **rehearsal})
    state = {
        "formato": STATE_FORMAT, "natureza": NATURE, "adendo": ADDENDUM, "criado_em": now_iso(),
        "pasta_da_leitura": str(out.resolve()), "selecao": selection, "selecao_nome": selection_path.name,
        "selecao_sha256": sha256_file(selection_path), "justificativa": justification,
        "leitura_original": {"pasta": av.shown_path(original_dir), "pasta_absoluta": str(original_dir.resolve()),
                             "estado_sha256": original_digest, "uso": original["uso"]},
        "ensaio": rehearsal, "ambiente": runtime, "ambiente_numerico": numeric, "dados_de_terceiros": markers,
        "codigo_leitura_sha256": sha256_file(Path(__file__))}

    if rehearsal_only:
        fake = original["simulacoes"]["mamba3"]
        state.update(uso=None, usos_anteriores=previous, registro_de_uso=None,
                     simulacoes={FAMILY: {**fake, "members": [dict(m) for m in fake["members"]]}})
        digest = save_state(out, state)
        state, digest = load_state(out)
        compute_outputs(state, original, out, digest, rehearsal_fake=True)
        return out

    # Leitura adicional: a linha de uso é gravada por `load_final_test` antes de abrir o arquivo.
    caller = f"{CALLER} saida={relative_path(out, data_dir)}"
    test, usage = load_final_test(data_dir, selection_path, caller=caller, justification=justification,
                                  code_root=code_root)
    log_text = (data_dir / USAGE_LOG).read_text(encoding="utf-8")
    (out / USAGE_COPY).write_text(log_text, encoding="utf-8")
    u, y = test["teste_final_u"], test["teste_final_y"]
    if not np.array_equal(y, original["teste"]["teste_final_y"]):
        raise RuntimeError("A saída medida do teste final não é a da leitura original de 29/11. Nada foi simulado.")
    simulations = av.simulate_test(families, u, y, settings, batch_size)
    reference = original["simulacoes"]["mamba3"]
    if not np.array_equal(np.asarray(simulations[FAMILY]["origins"]), np.asarray(reference["origins"])):
        raise RuntimeError("As origens desta leitura não são as da leitura original.")
    state.update(uso=usage, usos_anteriores=previous, registro_de_uso=log_text, simulacoes=simulations)
    digest = save_state(out, state)
    try:
        write_json(out / EXECUTION_FILE, {"status": "simulações gravadas; saídas em cálculo", "natureza": NATURE,
                                          "created_at": now_iso(), "scenario": selection["cenario"],
                                          "test_use": usage["uso"], "estado_apos_simulacao_sha256": digest})
        state, digest = load_state(out)  # as saídas saem do estado relido do disco, como no recálculo
        compute_outputs(state, original, out, digest)
    except Exception as error:
        raise RuntimeError(f"Falha depois das simulações ({error}). As previsões do Mamba-1 estão em "
                           f"{out / STATE_FILE}; corrija o código e refaça as saídas com --recalcular {out} "
                           "--saida <pasta nova>, sem nova leitura do teste.") from error
    return out


def recompute(previous_output, output_path):
    previous, out = Path(previous_output), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    state, digest = load_state(previous)
    original, original_digest = av.load_state(state["leitura_original"]["pasta_absoluta"])
    if original_digest != state["leitura_original"]["estado_sha256"]:
        raise ValueError("O estado da leitura original mudou desde esta leitura. Recálculo recusado.")
    out.mkdir(parents=True)
    av.write_third_party_gitignore(out, state.get("dados_de_terceiros", []))
    if state.get("registro_de_uso"):
        (out / USAGE_COPY).write_text(state["registro_de_uso"], encoding="utf-8")
    write_json(out / REHEARSAL_FILE, {"natureza": NATURE, "cenario": state["selecao"]["cenario"], **state["ensaio"]})
    return compute_outputs(state, original, out, digest, recalculation={
        "de": av.shown_path(previous), "estado_sha256": digest, "nova_leitura_do_teste": False,
        "linha_de_uso_gravada": False, "codigo_leitura_sha256_no_recalculo": sha256_file(Path(__file__))})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--selecao", type=Path, default=None, help="seleção pós-teste congelada")
    parser.add_argument("--leitura-original", type=Path, default=None, help="pasta da leitura de 29/11")
    parser.add_argument("--saida", type=Path, required=True, help="pasta nova")
    parser.add_argument("--justificativa", default=None, help="obrigatória na leitura; fica no registro de uso")
    parser.add_argument("--ensaio", action="store_true", help="só o ensaio; não abre o teste final")
    parser.add_argument("--lote", type=int, default=None)
    parser.add_argument("--threads", type=int, default=av.TORCH_THREADS)
    parser.add_argument("--recalcular", type=Path, default=None, metavar="PASTA")
    args = parser.parse_args(argv)
    if args.recalcular is not None:
        out = recompute(args.recalcular, args.saida)
    else:
        if args.selecao is None or args.leitura_original is None:
            parser.error("--selecao e --leitura-original são obrigatórios na leitura e no ensaio")
        out = read(args.selecao, args.leitura_original, args.saida, justification=args.justificativa,
                   rehearsal_only=args.ensaio, batch_size=args.lote, threads=args.threads)
    print((out / SUMMARY_FILE).read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
