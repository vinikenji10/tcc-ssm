"""Avaliação única no teste final (Onda 5 do plano A3).

Lê a seleção congelada, constrói os modelos pelos adaptadores registrados, carrega o teste final uma vez
(o carregamento fica no registro de uso) e grava métricas e intervalos de bootstrap. Nada é ajustado nem
escolhido aqui: os modelos são construídos antes de abrir o teste, e um erro de adaptador não consome o uso.

Na mesma leitura, conforme a configuração do cenário:
- H1 (seção 8): NRMSE da trajetória de 50 passos do Mamba-3, contra a saída sem ruído nos cenários simulados e
  contra a medição no Silverbox;
- E007, camada A (seção 3.3; Emenda 2, item 7): simulação livre de cada teste oficial inteiro com H = 50 medições,
  RMSE a partir da amostra 51, na unidade de relato (mV); a flecha sem extrapolação é o trecho inicial da
  simulação da flecha completa;
- E007, grupos de amplitude da camada B (Emenda 2, item 8): janelas dentro e fora da faixa de |y| do treino,
  descritivo, sem bootstrap.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

from congelar_selecao_v2 import check_h3_spec
from experimento_linear import evaluation_origins, write_csv
from protocolo_v2 import (ROOT, USAGE_LOG, bootstrap_families, build_members, divergence_limit, evaluate_members,
                          evaluation_settings, h3_verdict, load_development, load_final_test, load_frozen_selection,
                          now_iso, rollout_targets, rollout_windows, selection_data_dir, sha256_file, sha256_text,
                          simulate_checked, write_json)

H1_NETWORK = "mamba3"
H1_SCENARIOS = ("E005", "E006", "E007", "E008a")  # seção 8: nos demais o NRMSE é só relatado
H1_THRESHOLD = 0.10
DEFAULT_UNITS = {"signal": "m", "rmse_reported": "m", "report_factor": 1}
# Camada A: testes que saem da simulação de outro (Emenda 2, item 7).
LAYER_A_PREFIX_OF = {"flecha_sem_extrapolacao": "flecha_completa"}
# Ensaio antes da leitura (Emenda 2, item 14): origens da validação por trajetória e K da camada A curta.
REHEARSAL_TRAJECTORIES, REHEARSAL_ORIGINS, REHEARSAL_LONG_HORIZON = 2, 2, 1000


def rehearse(families, development, settings, config, batch_size=None):
    """Antes de abrir o teste: cada membro de cada família simula algumas origens da validação, com o mesmo H e
    no mesmo processo (mesmo dispositivo); no E007, também com o H da camada A e um K longo, mas curto. Qualquer
    erro aborta a avaliação sem consumir a leitura do teste. Não decide nada: só confere que os modelos rodam."""
    u, y = development["validacao_u"][:REHEARSAL_TRAJECTORIES], development["validacao_y"][:REHEARSAL_TRAJECTORIES]
    horizon = max(settings["horizons"])
    origins = evaluation_origins(u.shape[1], settings)[:REHEARSAL_ORIGINS]
    windows = rollout_windows(u, y, origins, settings["history"], horizon)
    long_case = None
    if "layer_a" in config:
        h, t = config["layer_a"]["history"], config["layer_a"]["origin"]
        k = min(REHEARSAL_LONG_HORIZON, u.shape[1] - t)
        long_case = (y[:1, t - h + 1:t + 1], u[:1, t - h:t], u[:1, t:t + k])
    record = []
    for name, members in families.items():
        for model in members:
            try:
                simulate_checked(model, *windows, batch_size=batch_size)
                if long_case is not None:
                    simulate_checked(model, *long_case)
            except Exception as error:
                raise RuntimeError(f"Ensaio antes do teste falhou em {name} / {model.name}: {error}. "
                                   "O teste final não foi aberto.") from error
            record.append({"familia": name, "modelo": model.name})
    return {"origens_de_validacao": int(len(windows[0])), "historico": settings["history"],
            "horizonte": horizon, "camada_a": None if long_case is None else
            {"historico": long_case[0].shape[1], "horizonte": long_case[2].shape[1]}, "membros": record}


def comparison_pairs(selection):
    """Comparações pré-registradas primeiro (com "melhor_tradicional" resolvido), depois os demais pares."""
    names = sorted(selection["familias"])

    def resolve(name):
        return selection["melhor_tradicional"] if name == "melhor_tradicional" else name

    declared = [tuple(resolve(n) for n in pair) for pair in selection.get("comparacoes", [])]
    others = [pair for pair in combinations(names, 2) if pair not in declared and pair[::-1] not in declared]
    return declared, others


def strip_replicates(result):
    return {k: v for k, v in result.items() if k != "replicates"}


def units_of(config):
    """Unidade do sinal e unidade de relato (E007: V e mV, fator 1.000); padrão: metros."""
    return {**DEFAULT_UNITS, **config.get("units", {})}


def h1_reference(test, manifest):
    """Referência de H1 (seção 8): sem ruído nos simulados; a medição nos dados medidos e nos simulados sem ruído."""
    if test.get("teste_final_y_limpo") is not None:
        return "sem_ruido"
    return "medida" if manifest.get("dados_medidos") else "medida (igual à saída sem ruído: cenário sem ruído)"


def h1_check(evaluations, scenario, horizon, reference):
    evaluation = evaluations.get(H1_NETWORK)
    if evaluation is None:
        return None
    key = "clean" if reference == "sem_ruido" else "measured"
    nrmse, nonfinite = [], []
    for member in evaluation["members"]:
        row = next(r for r in member[key]["rows"] if r["horizon_steps"] == horizon)
        nrmse.append(row["nrmse_trajectory"])
        nonfinite.append(int(member["measured"]["nonfinite_values"]))
    mean = float(np.mean(nrmse))
    sustained = bool(np.isfinite(mean) and mean <= H1_THRESHOLD and not any(nonfinite))
    return {"rede": H1_NETWORK, "aplicavel": scenario in H1_SCENARIOS, "referencia": reference,
            "horizonte_passos": horizon, "limiar": H1_THRESHOLD, "nrmse_por_semente": nrmse,
            "nrmse_medio": mean, "valores_nao_finitos_por_semente": nonfinite, "sustentada": sustained}


def check_layer_a_layout(manifest, config):
    """Antes de abrir o teste: índices da camada A coerentes com a Emenda 2, item 7."""
    spec = config["layer_a"]
    if spec["origin"] < spec["history"] or spec["metric_from_index"] != spec["origin"] + 1:
        raise ValueError("Camada A: a origem precisa de H medições e H entradas, e a métrica começa em origem + 1.")
    layout = manifest.get("camada_a")
    if not layout:
        raise ValueError("O manifesto não descreve a camada A (camada_a).")
    for test_name in spec["tests"]:
        if test_name not in layout:
            raise ValueError(f"Camada A: o teste {test_name} não está no manifesto.")
        parent = LAYER_A_PREFIX_OF.get(test_name)
        if parent and (layout[test_name]["inicio"] != layout[parent]["inicio"]
                       or layout[test_name]["fim"] > layout[parent]["fim"]):
            raise ValueError(f"Camada A: {test_name} não é o trecho inicial de {parent}.")


def evaluate_layer_a(families, test, config, limit):
    """Camada A do E007: uma simulação livre por teste oficial (H = 50, uma origem), RMSE na unidade de relato."""
    spec, units = config["layer_a"], units_of(config)
    history, origin, factor = spec["history"], spec["origin"], units["report_factor"]
    simulated = [name for name in spec["tests"] if name not in LAYER_A_PREFIX_OF]
    for child, parent in LAYER_A_PREFIX_OF.items():
        if child in spec["tests"]:
            n = len(test[f"camada_a_{child}_y"])
            if not (np.array_equal(test[f"camada_a_{child}_y"], test[f"camada_a_{parent}_y"][:n])
                    and np.array_equal(test[f"camada_a_{child}_u"], test[f"camada_a_{parent}_u"][:n])):
                raise ValueError(f"Camada A: {child} não é o trecho inicial de {parent} nos dados.")
    result = {}
    for name, members in families.items():
        rows = []
        for model in members:
            predictions, row, diverged = {}, {}, False
            for test_name in simulated:
                u, y = test[f"camada_a_{test_name}_u"], test[f"camada_a_{test_name}_y"]
                predictions[test_name] = simulate_checked(model, y[None, origin - history + 1:origin + 1],
                                                          u[None, origin - history:origin],
                                                          u[None, origin:len(y) - 1])[0]  # ŷ[origem+1 .. L-1]
            for test_name in spec["tests"]:
                source = LAYER_A_PREFIX_OF.get(test_name, test_name)
                y = test[f"camada_a_{test_name}_y"]
                y_hat = predictions[source][:len(y) - origin - 1]
                with np.errstate(over="ignore", invalid="ignore"):
                    error = y[origin + 1:] - y_hat
                    finite = bool(np.isfinite(error).all())
                    row[test_name] = factor * float(np.sqrt(np.mean(error ** 2))) if finite else None
                    diverged |= (not finite) or bool(np.abs(y_hat).max() > limit)
            rows.append({"modelo": model.name, "rmse": row, "divergencia": diverged})
        mean = {t: (float(np.mean([r["rmse"][t] for r in rows])) if all(r["rmse"][t] is not None for r in rows)
                    else None) for t in spec["tests"]}
        result[name] = {"membros": rows, "media_entre_membros": mean}
    return {"testes": spec["tests"], "unidade": units["rmse_reported"], "historico": history, "origem": origin,
            "a_partir_da_amostra": origin + 1, "amostra_oficial": spec.get("official_metric_from_index"),
            "flecha_sem_extrapolacao": "trecho inicial da simulação da flecha completa", "familias": result}


def amplitude_groups(evaluations, test, development, settings, units):
    """Emenda 2, item 8: janela "dentro" se o maior |y| dos seus 50 alvos não passa do maior |y| do treino."""
    horizon = settings["selection_horizon"]
    origins = next(iter(evaluations.values()))["origins"]
    targets = rollout_targets(test["teste_final_y"], origins, horizon)
    bound = float(np.abs(development["treino_y"]).max())
    inside = np.abs(targets).max(axis=1) <= bound
    groups = {}
    for name, evaluation in evaluations.items():
        members = []
        for member in evaluation["members"]:
            prediction = member["measured"]["prediction"][:, :horizon]
            row = {}
            for label, mask in (("dentro", inside), ("fora", ~inside)):
                with np.errstate(over="ignore", invalid="ignore"):
                    error = prediction[mask] - targets[mask]
                    value = float(np.sqrt(np.mean(error ** 2))) if mask.any() else None
                row[label] = value if value is None or np.isfinite(value) else None
            members.append(row)
        groups[name] = {"membros": members, "media_entre_membros": {
            label: (float(np.mean([m[label] for m in members])) if all(m[label] is not None for m in members)
                    else None) for label in ("dentro", "fora")}}
    return {"criterio": "dentro: max |y| dos alvos da janela <= max |y| medido no treino", "limite": bound,
            "unidade": units["signal"], "janelas_dentro": int(inside.sum()), "janelas_fora": int((~inside).sum()),
            "horizonte_passos": horizon, "descritivo": "sem bootstrap", "familias": groups}


def run(selection_path, output_path, justification=None, batch_size=None, code_root=ROOT):
    selection_path, out = Path(selection_path), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    selection = load_frozen_selection(selection_path, code_root=code_root)
    data_dir = selection_data_dir(selection, selection_path)
    development, manifest = load_development(data_dir)
    config_bytes = (data_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != selection["dados"]["configuracao_sha256"]:
        raise ValueError("A configuração dos dados não corresponde à seleção congelada.")
    config = json.loads(config_bytes)
    settings, units = evaluation_settings(config), units_of(config)
    if "layer_a" in config:
        check_layer_a_layout(manifest, config)
    # Emenda 2, item 14: especificação de H3 e melhor tradicional repetidos antes de abrir o teste.
    check_h3_spec(selection["cenario"], selection["familias"], selection["melhor_tradicional"],
                  selection.get("comparacoes", []), selection.get("h3"), settings["tie_tolerance_m"])
    context = {"selection_dir": selection_path.parent, "development": development, "config": config}
    families = {name: build_members(entry, context, code_sha256=selection["codigo_sha256"], code_root=code_root)
                for name, entry in selection["familias"].items()}
    rehearsal = rehearse(families, development, settings, config, batch_size)

    out.mkdir(parents=True)
    # Única leitura do teste final: tudo abaixo (camada B, H1, camada A, grupos) usa este `test`.
    test, usage = load_final_test(data_dir, selection_path, caller="avaliar_teste_final.py:run",
                                  justification=justification, code_root=code_root)
    # Cópia do registro de uso fora da pasta de dados, junto da avaliação, com todos os usos anteriores.
    log_lines = (data_dir / USAGE_LOG).read_text(encoding="utf-8")
    (out / "uso-teste-final.jsonl").write_text(log_lines, encoding="utf-8")
    previous_uses = [json.loads(line) for line in log_lines.splitlines() if line.strip()][:-1]
    y_clean = test.get("teste_final_y_limpo")
    limit = divergence_limit(development, settings["divergence_factor"])
    evaluations = {name: evaluate_members(members, test["teste_final_u"], test["teste_final_y"], settings,
                                          y_clean=y_clean, divergence_limit_m=limit, batch_size=batch_size,
                                          divergence_is_infinite=True)
                   for name, members in families.items()}

    def rows_for(target):
        rows = []
        for name, evaluation in evaluations.items():
            for seed, member in zip((m.get("semente") for m in selection["familias"][name]["membros"]),
                                    evaluation["members"]):
                rows += [{"family": name, "seed": seed, **row, "unit": units["signal"]}
                         for row in member[target]["rows"]]
        return rows

    write_csv(out / "metricas-teste-final.csv", rows_for("measured"))
    if y_clean is not None:
        write_csv(out / "metricas-teste-final-sem-ruido.csv", rows_for("clean"))

    declared, others = comparison_pairs(selection)
    boot = config["bootstrap"]
    origins = next(iter(evaluations.values()))["origins_per_episode"]
    targets = {"medida": "squared_errors"}
    if y_clean is not None:
        targets["sem_ruido"] = "squared_errors_clean"
    intervals = {}
    for target, key in targets.items():
        errors = {name: np.stack([m[key] for m in ev["members"]]) for name, ev in evaluations.items()}
        for kind in ("trajectory", "endpoint"):
            for horizon in settings["horizons"]:
                result = bootstrap_families(errors, origins, horizon, kind, boot["resamples"], boot["seed"],
                                            boot["confidence"], pairs=declared + others)
                for c in result["comparisons"]:
                    c["pre_registrada"] = (c["a"], c["b"]) in declared
                intervals[f"{target}/{kind}/{horizon}"] = strip_replicates(result)

    h3 = None
    if selection.get("h3"):
        spec = selection["h3"]
        competitors = [selection["melhor_tradicional"] if c == "melhor_tradicional" else c
                       for c in spec["competidores"]]
        errors = {name: np.stack([m["squared_errors"] for m in ev["members"]]) for name, ev in evaluations.items()}
        result = bootstrap_families(errors, origins, settings["selection_horizon"], "trajectory", boot["resamples"],
                                    boot["seed"], spec["confianca"],
                                    pairs=[(spec["rede"], c) for c in competitors])
        h3 = {**h3_verdict(result["comparisons"], spec["rede"], competitors), "confidence": spec["confianca"],
              "confirmatory": spec.get("confirmatorio"), "comparisons": result["comparisons"],
              "metric": "RMSE da trajetória no horizonte de escolha, contra a medição"}

    h1 = h1_check(evaluations, selection["cenario"], settings["selection_horizon"], h1_reference(test, manifest))
    layer_a = evaluate_layer_a(families, test, config, limit) if "layer_a" in config else None
    groups = amplitude_groups(evaluations, test, development, settings, units) if "layer_b" in config else None

    write_json(out / "intervalos-bootstrap.json", {"unit": units["signal"], "intervals": intervals, "h3": h3})
    write_json(out / "h1.json", h1)
    if layer_a is not None:
        write_json(out / "camada-a.json", layer_a)
    if groups is not None:
        write_json(out / "grupos-amplitude.json", groups)
    write_json(out / "avaliacao-teste-final.json", {
        name: [{"name": m["name"], "parameters": m["parameters"], "simulation_seconds": m["simulation_seconds"],
                "divergence": m["divergence"], "unit": units["signal"],
                "rows": m["measured"]["rows"], "rows_clean": m.get("clean", {}).get("rows"),
                "rows_before_divergence_rule": m["measured"].get("rows_before_divergence_rule"),
                "rmse_curve": m["measured"]["rmse_curve"]} for m in ev["members"]]
        for name, ev in evaluations.items()})
    write_json(out / "uso-teste-final.json", {**usage, "usos_anteriores": previous_uses})
    write_json(out / "ensaio-antes-do-teste.json", rehearsal)
    write_json(out / "execucao.json", {
        "status": "concluido", "created_at": now_iso(), "scenario": selection["cenario"],
        "python": sys.version, "platform": platform.platform(), "numpy": np.__version__,
        "selection_sha256": sha256_file(selection_path), "test_sha256": usage["teste_final_sha256"],
        "code_sha256": selection["codigo_sha256"], "test_use": usage["uso"], "units": units,
        "origins_per_trajectory": origins, "trajectories": int(len(test["teste_final_u"])),
        "layer_a": layer_a is not None, "amplitude_groups": groups is not None,
        "previous_test_uses": previous_uses, "rehearsal_members": len(rehearsal["membros"])})

    write_summary(out, selection, selection_path, usage, settings, boot, units, intervals, evaluations, h1, h3,
                  layer_a, groups, previous_uses)
    return out


def write_summary(out, selection, selection_path, usage, settings, boot, units, intervals, evaluations, h1, h3,
                  layer_a, groups, previous_uses=()):
    factor, unit = units["report_factor"], units["rmse_reported"]

    def value(x):
        if x is not None and np.isinf(x):
            return "infinito (divergência)" if x > 0 else "−infinito"
        return "indefinido" if x is None or not np.isfinite(x) else f"{factor * x:.3e}"

    main = intervals[f"medida/trajectory/{settings['selection_horizon']}"]
    text = [f"# Teste final: {selection['cenario']}", "",
            f"Leitura {usage['uso']} do teste final, em {usage['data']}. Seleção congelada: `{selection_path.name}`.",
            *(["", "**Usos anteriores do teste final:**"] +
              [f"- uso {p['uso']}, {p['data']}, {p['chamador']}, justificativa: {p.get('justificativa')}"
               for p in previous_uses] if previous_uses else ["Nenhum uso anterior do teste final."]), "",
            f"RMSE da trajetória de {settings['selection_horizon']} passos contra a medição, em {unit}; intervalo de "
            f"{boot['confidence']:.0%} por bootstrap ({boot['resamples']} reamostragens de trajetórias e sementes).", "",
            f"| Família | Membros | RMSE [{unit}] | Intervalo [{unit}] | Divergência |", "|---|---:|---:|---|---|"]
    for name, family in main["families"].items():
        interval = "indefinido" if family["interval"] is None else \
            f"{value(family['interval'][0])} a {value(family['interval'][1])}"
        diverged = sum(m["divergence"]["diverged"] for m in evaluations[name]["members"])
        text.append(f"| {name} | {len(family['members'])} | {value(family['point'])} | {interval} | "
                    f"{diverged} membro(s) |")
    text += ["", f"| a | b | a − b [{unit}] | Intervalo [{unit}] | Veredito |", "|---|---|---:|---|---|"]
    for c in main["comparisons"]:
        interval = "indefinido" if c["interval"] is None else f"{value(c['interval'][0])} a {value(c['interval'][1])}"
        mark = " (pré-registrada)" if c["pre_registrada"] else ""
        diff = value(c["difference"])
        text.append(f"| {c['a']} | {c['b']} | {diff} | {interval} | {c['verdict']}{mark} |")
    if h3:
        text += ["", f"H3 neste cenário ({'confirmatório' if h3.get('confirmatory') else 'descritivo'}, "
                 f"confiança {h3['confidence']:.4f}): {'sustentada' if h3['sustained'] else 'não sustentada'}; "
                 f"vereditos {h3['verdicts']}."]
    if h1:
        state = "sustentada" if h1["sustentada"] else "não sustentada"
        scope = "" if h1["aplicavel"] else " (só relatado; H1 não se aplica a este cenário)"
        text += ["", f"H1 ({h1['rede']}, referência: {h1['referencia']}): NRMSE médio de "
                 f"{100 * h1['nrmse_medio']:.2f} % contra o limiar de {100 * h1['limiar']:.0f} %; {state}{scope}."]
    if layer_a:
        tests = layer_a["testes"]
        text += ["", f"## Camada A: simulação livre, {layer_a['historico']} medições iniciais, RMSE a partir da "
                 f"amostra {layer_a['a_partir_da_amostra']}, em {layer_a['unidade']}", "",
                 "| Família | " + " | ".join(tests) + " |", "|---|" + "---:|" * len(tests)]
        for name, family in layer_a["familias"].items():
            cells = ["indefinido" if family["media_entre_membros"][t] is None
                     else f"{family['media_entre_membros'][t]:.3f}" for t in tests]
            text.append(f"| {name} | " + " | ".join(cells) + " |")
    if groups:
        text += ["", f"## Grupos de amplitude (camada B, descritivo): {groups['janelas_dentro']} janelas dentro e "
                 f"{groups['janelas_fora']} fora da faixa do treino", "",
                 f"| Família | Dentro [{unit}] | Fora [{unit}] |", "|---|---:|---:|"]
        for name, family in groups["familias"].items():
            mean = family["media_entre_membros"]
            text.append(f"| {name} | {value(mean['dentro'])} | {value(mean['fora'])} |")
    (out / "resumo.md").write_text("\n".join(text) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--selecao", type=Path, required=True, help="arquivo de seleção congelada")
    parser.add_argument("--saida", type=Path, required=True, help="pasta nova para os resultados")
    parser.add_argument("--justificativa", default=None, help="obrigatória a partir da segunda leitura")
    parser.add_argument("--lote", type=int, default=None, help="tamanho do lote de origens por chamada")
    args = parser.parse_args()
    print(f"Resultados em {run(args.selecao, args.saida, args.justificativa, args.lote).resolve()}")
