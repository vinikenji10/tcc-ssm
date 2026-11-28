"""Congela a seleção de um cenário (pré-registro da A3, seção 9, item 3).

Junta, num arquivo de seleção congelada (`protocolo_v2.freeze_selection`), as escolhas feitas só com a validação:
persistência, cada família tradicional (saída de `experimento_tradicionais_v2.py`), Mamba-3 e GRU (saídas de
`experimento_neural_v2.py`), o melhor tradicional (decisão 2), as comparações pré-registradas de H3 com a confiança
do cenário (decisão 3) e os hashes de todo o código usado. No E006 aceita também as famílias extras da varredura de
dados do E009 (seção 3.4), para que o teste do E006 continue sendo lido uma única vez.

Antes de gravar, confere: os dados de cada execução são os do cenário (hashes do desenvolvimento e da
configuração); o código registrado por cada execução é o código atual; a família de cada rede é a esperada; o modo
de cada execução (famílias principais: busca da seção 6.4 nas redes e grade completa nos tradicionais, nunca a
sensibilidade da Emenda 2, item 5, nem a varredura; extras do E009: só a varredura da seção 7); todos os
artefatos existem; execuções `--smoke` são recusadas, a não ser com `--permitir-smoke` (só para testes).
Não lê nada em `teste-final/`.

Uso (a partir da raiz do repositório, com PYTHONUTF8=1):

    .venv\\Scripts\\python.exe experimentos/congelar_selecao_v2.py --dados <pasta do cenário>
        --tradicionais <saída dos tradicionais> --mamba3 <saída da rede> --gru <saída da rede>
        --selecao <arquivo novo .json>
        [--extra-tradicionais 5=<saída> ...] [--extra-rede mamba3:5=<saída> ...]   (só no E006)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from experimento_linear import Persistence
from protocolo_v2 import (DEFAULT_CODE_FILES, DEVELOPMENT_FILE, ROOT, StepModelAdapter, evaluation_settings,
                          freeze_selection, load_development, read_json, relative_path, select_candidate,
                          sha256_file, sha256_text, validation_score)

THIS_FILE = "experimentos/congelar_selecao_v2.py"
TRADITIONAL_FORMAT = "tcc-ssm/selecao-validacao-tradicionais/v1"
NETWORK_FORMAT = "tcc-ssm/selecao-validacao-neural/v1"
NETWORK_PLAN_FORMAT = "tcc-ssm/execucao-neural/v1"
NETWORKS = ("mamba3", "gru")
CONFIRMATORY = ("E006", "E007", "E008a")               # seção 8: cenários confirmatórios de H3
H3_CONFIDENCE_CONFIRMATORY = 1 - 0.05 / len(CONFIRMATORY)  # decisão 3 (Bonferroni): 98,33 %
H3_CONFIDENCE_DESCRIPTIVE = 0.95
SWEEP_SCENARIO = "E006"                                # seção 3.4: a varredura de dados entra na seleção do E006
# Código que não participa do ajuste nem da escolha: se mudou depois de uma execução, a mudança é registrada nas
# notas, mas não impede o congelamento (o hash gravado na seleção é o do código que vai ler o teste).
EVALUATION_ONLY_CODE = ("experimentos/avaliar_teste_final.py", THIS_FILE)
# Código que constrói e simula os modelos: entra sempre na seleção (Emenda 2, item 14), além do que cada execução
# declarar.
MODEL_CODE = ("experimentos/tradicionais_v2.py", "experimentos/experimento_tradicionais_v2.py",
              "experimentos/treino_neural_v2.py", "experimentos/experimento_neural_v2.py",
              "experimentos/experimento_mamba3.py", "experimentos/mamba3_referencia.py")
TRADITIONAL_FAMILIES = ("arx", "narx_completo", "frols", "narx_se")
# Modos aceitos (`modo` de `selecao-validacao.json`): as famílias principais vêm da busca da seção 6.4 (redes) e da
# grade completa das seções 5.1 a 5.4 (tradicionais); a sensibilidade (Emenda 2, item 5) e a varredura (seção 7)
# não entram como principais. As extras do E009 vêm só da varredura. "smoke" só com --permitir-smoke.
MAIN_NETWORK_MODE, MAIN_TRADITIONAL_MODE, SWEEP_MODE = "busca", "completo", "varredura"
H3_NETWORK, H3_COMPETITORS = "mamba3", ["melhor_tradicional", "gru"]
H3_COMPARISONS = [["mamba3", "melhor_tradicional"], ["mamba3", "gru"]]


def expected_h3(scenario):
    """Especificação pré-registrada de H3 (seção 8 e decisão 3)."""
    return {"rede": H3_NETWORK, "competidores": list(H3_COMPETITORS), "confianca": h3_confidence(scenario),
            "confirmatorio": scenario in CONFIRMATORY}


def main_traditional_families(families):
    """As famílias tradicionais do cenário (sem as extras do E009), na ordem da seção 5."""
    found = {entry["escolha"]["familia"]: name for name, entry in families.items()
             if (entry.get("escolha") or {}).get("familia") in TRADITIONAL_FAMILIES
             and name == entry["escolha"]["familia"]}
    return [found[f] for f in TRADITIONAL_FAMILIES if f in found]


def check_h3_spec(scenario, families, best_traditional, comparisons, h3, tie_tolerance):
    """Confere a especificação de H3 e o melhor tradicional (Emenda 2, item 14). Levanta ValueError se divergir.

    Cenário confirmatório (E006, E007, E008a): exige Mamba-3 contra o melhor tradicional e contra a GRU, com
    confiança 1 − 0,05/3. Nos demais, se houver especificação, ela tem de ser a do cenário (95 %). O melhor
    tradicional tem de ser o de menor nota de validação entre as famílias tradicionais presentes (desempate da
    seção 1: tolerância numérica, menos parâmetros, ordem da seção 5).
    """
    if h3 is None:
        if scenario in CONFIRMATORY:
            raise ValueError(f"{scenario} é confirmatório: a seleção precisa da especificação de H3 pré-registrada.")
        return
    expected = expected_h3(scenario)
    if h3.get("rede") != expected["rede"] or list(h3.get("competidores", [])) != expected["competidores"] \
            or not isinstance(h3.get("confianca"), (int, float)) \
            or abs(h3["confianca"] - expected["confianca"]) > 1e-12:
        raise ValueError(f"Especificação de H3 de {scenario} diferente da pré-registrada: {h3}; esperado "
                         f"rede {expected['rede']}, competidores {expected['competidores']}, "
                         f"confiança {expected['confianca']}.")
    declared = [list(pair) for pair in comparisons]
    if any(pair not in declared for pair in H3_COMPARISONS):
        raise ValueError(f"Comparações pré-registradas ausentes: esperado {H3_COMPARISONS}, gravado {declared}.")
    for name in ("mamba3", "gru"):
        if name not in families:
            raise ValueError(f"H3 exige a família {name} na seleção.")
    traditional = main_traditional_families(families)
    if not traditional:
        raise ValueError("H3 exige famílias tradicionais na seleção.")
    candidates = [{"score": families[n]["nota_validacao"]["rmse_trajetoria_m"],
                   "parameters": families[n]["escolha"]["parametros"], "discarded": False} for n in traditional]
    chosen, _ = select_candidate(candidates, tie_tolerance)
    if traditional[chosen] != best_traditional:
        raise ValueError(f"Melhor tradicional gravado ({best_traditional}) difere do de menor nota de validação "
                         f"({traditional[chosen]}).")


def scenario_code_files(config):
    """Código específico do cenário: a planta do E008 (Emenda 1, item 4) e o carregador do Silverbox (E007)."""
    files = []
    if config.get("plant", {}).get("model") == "saturation_friction" or \
            config.get("excitation", {}).get("type") == "multisine":
        files.append("experimentos/plantas_v2.py")
    if "layer_a" in config or "source" in config:
        files.append("experimentos/dados_silverbox.py")
    return files


def h3_confidence(scenario):
    return H3_CONFIDENCE_CONFIRMATORY if scenario in CONFIRMATORY else H3_CONFIDENCE_DESCRIPTIVE


def check_code(recorded, code_root, origin, notes):
    """O código registrado pela execução precisa ser o atual (fora o que só avalia, que fica anotado)."""
    changed = sorted(f for f, digest in recorded.items()
                     if not (Path(code_root) / f).is_file() or sha256_file(Path(code_root) / f) != digest)
    blocking = [f for f in changed if f not in EVALUATION_ONLY_CODE]
    if blocking:
        raise ValueError(f"{origin}: código alterado depois da execução: {', '.join(blocking)}. "
                         "Rode a execução de novo (pasta nova) antes de congelar.")
    if changed:
        notes.setdefault("codigo_de_avaliacao_alterado_depois_da_execucao", {})[origin] = changed


def check_data(recorded, manifest, origin):
    expected = {"desenvolvimento_sha256": manifest["arquivos_sha256"][DEVELOPMENT_FILE],
                "configuracao_sha256": manifest["configuracao_sha256"]}
    for key, value in expected.items():
        if (recorded or {}).get(key) != value:
            raise ValueError(f"{origin}: a execução foi feita com outros dados ({key}).")


def check_smoke(is_smoke, allow_smoke, origin, notes):
    if is_smoke and not allow_smoke:
        raise ValueError(f"{origin}: execução --smoke (só verifica o fluxo); não serve para congelar.")
    if is_smoke:
        notes.setdefault("execucoes_smoke", []).append(origin)


def check_traditional_mode(record, sweep, label):
    """Principal: grade completa (ou "smoke" fora da varredura). Extra do E009: varredura (ou o "smoke" dela)."""
    mode, is_sweep = record.get("modo"), bool(record.get("varredura"))
    if sweep:
        accepted = mode == SWEEP_MODE or (mode == "smoke" and is_sweep)
        expected = f"'{SWEEP_MODE}' (grade reduzida da seção 7)"
    else:
        accepted = (mode == MAIN_TRADITIONAL_MODE and not is_sweep) or (mode == "smoke" and not is_sweep)
        expected = f"'{MAIN_TRADITIONAL_MODE}' (grade das seções 5.1 a 5.4)"
    if not accepted:
        raise ValueError(f"{label}: modo {mode!r}{' (varredura)' if is_sweep else ''}; esperado {expected}.")


def traditional_families(run_dir, selection_dir, manifest, train_episodes, allow_smoke, code_root, notes, label,
                         sweep=False):
    """Famílias tradicionais de uma saída de `experimento_tradicionais_v2.py` (`sweep`: extra do E009)."""
    import experimento_tradicionais_v2 as et
    run_dir = Path(run_dir)
    record = read_json(run_dir / "selecao-validacao.json")
    if record.get("formato") != TRADITIONAL_FORMAT:
        raise ValueError(f"{run_dir}: não é uma saída de experimento_tradicionais_v2.py.")
    check_traditional_mode(record, sweep, label)
    check_data(record.get("dados"), manifest, label)
    if record["dados"].get("trajetorias_treino") != train_episodes:
        raise ValueError(f"{label}: ajustada com {record['dados'].get('trajetorias_treino')} trajetórias de "
                         f"treino; esperado {train_episodes}.")
    check_smoke(record.get("modo") == "smoke", allow_smoke, label, notes)
    check_code(record["codigo_sha256"], code_root, label, notes)
    families, best = et.families_for_selection(run_dir, selection_dir)
    return families, best, record


def network_family(run_dir, family, selection_dir, manifest, train_episodes, allow_smoke, code_root, notes, label,
                   mode):
    """Entrada de família de uma saída de `experimento_neural_v2.py` (sem importar o torch).

    `mode`: "busca" (seção 6.4) nas famílias principais, "varredura" (seção 7) nas extras do E009; a sensibilidade
    (Emenda 2, item 5) nunca entra. O "smoke" das redes é marcado à parte (`smoke`), não no modo.
    """
    from experimento_neural_v2 import family_entry
    run_dir = Path(run_dir)
    record, plan = read_json(run_dir / "selecao-validacao.json"), read_json(run_dir / "plano.json")
    if record.get("formato") != NETWORK_FORMAT or plan.get("formato") != NETWORK_PLAN_FORMAT:
        raise ValueError(f"{run_dir}: não é uma saída de experimento_neural_v2.py.")
    if record.get("familia") != family or plan.get("familia") != family:
        raise ValueError(f"{label}: a execução é da família {record.get('familia')}, esperado {family}.")
    if record.get("modo") != mode or plan.get("modo") != mode:
        raise ValueError(f"{label}: modo {record.get('modo')!r} (plano: {plan.get('modo')!r}), esperado {mode!r}.")
    check_data(plan.get("dados"), manifest, label)
    trained = plan.get("trajetorias_treino")
    if (trained if trained is not None else train_episodes) != train_episodes:
        raise ValueError(f"{label}: treinada com {trained} trajetórias; esperado {train_episodes}.")
    check_smoke(bool(record.get("smoke") or plan.get("smoke")), allow_smoke, label, notes)
    check_code(plan["codigo_sha256"], code_root, label, notes)
    entry = family_entry(run_dir, selection_dir)
    seeds = [m["semente"] for m in entry["membros"]]
    if len(set(seeds)) != len(seeds):
        raise ValueError(f"{label}: sementes repetidas {seeds}.")
    return entry, record


def missing_artifacts(families, selection_dir):
    return [f"{name}: {path}" for name, entry in families.items() for member in entry["membros"]
            for path in member.get("artefatos", {}).values() if not (Path(selection_dir) / path).is_file()]


def parse_extra(values, with_family):
    """'5=pasta' ou 'mamba3:5=pasta' -> {(família,) n: pasta}."""
    extras = {}
    for value in values or []:
        key, sep, path = value.partition("=")
        if not sep:
            raise ValueError(f"Extra inválido: {value}")
        if with_family:
            family, sep, n = key.partition(":")
            if not sep or family not in NETWORKS:
                raise ValueError(f"Extra de rede inválido: {value} (use mamba3:5=pasta)")
            extras[(family, int(n))] = Path(path)
        else:
            extras[int(key)] = Path(path)
    return extras


def build_selection(data_dir, traditional_dir, network_dirs, selection_path, extra_traditional=None,
                    extra_networks=None, allow_smoke=False, code_root=ROOT):
    """Monta e grava a seleção congelada. Devolve o dicionário gravado.

    network_dirs: {"mamba3": pasta, "gru": pasta}; extra_traditional: {n: pasta}; extra_networks: {(família, n): pasta}.
    """
    selection_path, data_dir = Path(selection_path), Path(data_dir)
    if selection_path.exists():
        raise FileExistsError(f"{selection_path} já existe. Uma seleção congelada não é sobrescrita.")
    selection_dir = selection_path.parent.resolve()
    development, manifest = load_development(data_dir)
    config_bytes = (data_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != manifest["configuracao_sha256"]:
        raise ValueError("config.json não corresponde ao manifesto dos dados.")
    config = json.loads(config_bytes)
    scenario, settings = config["scenario"], evaluation_settings(config)
    train_episodes = len(development["treino_u"])
    if set(network_dirs) != set(NETWORKS):
        raise ValueError(f"Informe as duas redes: {NETWORKS}.")
    if (extra_traditional or extra_networks) and scenario != SWEEP_SCENARIO:
        raise ValueError(f"Famílias extras da varredura de dados só entram na seleção do {SWEEP_SCENARIO}.")
    notes = {"execucoes": {}}

    persistence = validation_score([StepModelAdapter(Persistence())], development, settings)
    families = {"persistencia": {"adaptador": "persistencia", "escolha": {},
                                 "nota_validacao": {"rmse_trajetoria_m": persistence["score"],
                                                    "horizonte_passos": settings["selection_horizon"],
                                                    "criterio": "persistência; relatada, não compete"},
                                 "membros": [{"semente": None}]}}
    code_files = set(DEFAULT_CODE_FILES) | {THIS_FILE} | set(MODEL_CODE) | set(scenario_code_files(config))

    traditional, best, record = traditional_families(traditional_dir, selection_dir, manifest, train_episodes,
                                                     allow_smoke, code_root, notes, "tradicionais")
    families.update(traditional)
    code_files |= set(record["arquivos_de_codigo_para_congelar"])
    notes["execucoes"]["tradicionais"] = relative_path(traditional_dir, selection_dir)

    for family in NETWORKS:
        entry, record = network_family(network_dirs[family], family, selection_dir, manifest, train_episodes,
                                       allow_smoke, code_root, notes, family, mode=MAIN_NETWORK_MODE)
        families[family] = entry
        code_files |= set(record["codigo_para_congelar"])
        notes["execucoes"][family] = relative_path(network_dirs[family], selection_dir)

    sweep = {}
    for n, run_dir in sorted((extra_traditional or {}).items()):
        extra, extra_best, record = traditional_families(run_dir, selection_dir, manifest, n, allow_smoke, code_root,
                                                         notes, f"tradicionais_treino{n}", sweep=True)
        suffix = f"_treino{n}"
        renamed = {(name if name.endswith(suffix) else name + suffix): entry for name, entry in extra.items()}
        families.update(_no_collision(families, renamed))
        sweep[f"tradicionais_treino{n}"] = {"familias": sorted(renamed), "melhor_tradicional":
                                            extra_best if extra_best.endswith(suffix) else extra_best + suffix}
        code_files |= set(record["arquivos_de_codigo_para_congelar"])
        notes["execucoes"][f"tradicionais_treino{n}"] = relative_path(run_dir, selection_dir)
    for (family, n), run_dir in sorted((extra_networks or {}).items()):
        name = f"{family}_treino{n}"
        entry, record = network_family(run_dir, family, selection_dir, manifest, n, allow_smoke, code_root, notes,
                                       name, mode=SWEEP_MODE)
        families.update(_no_collision(families, {name: entry}))
        sweep[name] = {"familias": [name]}
        code_files |= set(record["codigo_para_congelar"])
        notes["execucoes"][name] = relative_path(run_dir, selection_dir)

    missing = missing_artifacts(families, selection_dir)
    if missing:
        raise FileNotFoundError("Artefatos ausentes: " + "; ".join(missing))
    absent = sorted(f for f in code_files if not (Path(code_root) / f).is_file())
    if absent:
        raise FileNotFoundError("Arquivos de código ausentes: " + ", ".join(absent))

    confidence = h3_confidence(scenario)
    layer_b = config.get("layer_b", {})
    if "h3_confidence" in layer_b and abs(layer_b["h3_confidence"] - confidence) > 1e-12:
        raise ValueError(f"Confiança de H3 da configuração ({layer_b['h3_confidence']}) difere de {confidence}.")
    comparisons = [tuple(pair) for pair in H3_COMPARISONS]
    h3 = {**expected_h3(scenario),
          "regra": "decisão 3: Bonferroni sobre E006, E007 (camada B) e E008a; 95 % nos descritivos"}
    # Decisão 2 e Emenda 2, item 14: especificação de H3 e melhor tradicional conferidos antes de gravar.
    check_h3_spec(scenario, families, best, comparisons, h3, settings["tie_tolerance_m"])
    if sweep:
        notes["varredura_de_dados_E009"] = sweep
    return freeze_selection(selection_path, scenario=scenario, data_dir=data_dir, families=families,
                            best_traditional=best, comparisons=comparisons, h3=h3, code_files=sorted(code_files),
                            code_root=code_root, notes=notes)


def _no_collision(families, new):
    clash = sorted(set(families) & set(new))
    if clash:
        raise ValueError(f"Nomes de família repetidos: {clash}")
    return new


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dados", type=Path, required=True, help="pasta de dados do cenário")
    parser.add_argument("--tradicionais", type=Path, required=True, help="saída de experimento_tradicionais_v2.py")
    parser.add_argument("--mamba3", type=Path, required=True, help="saída de experimento_neural_v2.py (Mamba-3)")
    parser.add_argument("--gru", type=Path, required=True, help="saída de experimento_neural_v2.py (GRU)")
    parser.add_argument("--selecao", type=Path, required=True, help="arquivo de seleção a criar")
    parser.add_argument("--extra-tradicionais", action="append", metavar="N=PASTA",
                        help="E009 no E006: tradicionais treinados com N trajetórias (repetível)")
    parser.add_argument("--extra-rede", action="append", metavar="FAMILIA:N=PASTA",
                        help="E009 no E006: rede treinada com N trajetórias, ex. mamba3:5=pasta (repetível)")
    parser.add_argument("--permitir-smoke", action="store_true", help="aceita execuções --smoke (só para testes)")
    args = parser.parse_args(argv)
    selection = build_selection(args.dados, args.tradicionais, {"mamba3": args.mamba3, "gru": args.gru},
                                args.selecao, parse_extra(args.extra_tradicionais, False),
                                parse_extra(args.extra_rede, True), allow_smoke=args.permitir_smoke)
    print(f"Seleção congelada em {args.selecao.resolve()}: cenário {selection['cenario']}, "
          f"{len(selection['familias'])} famílias, melhor tradicional {selection['melhor_tradicional']}, "
          f"confiança de H3 {selection['h3']['confianca']:.4f}.")


if __name__ == "__main__":
    sys.exit(main())
