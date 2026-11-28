"""Avaliação única no teste final (Onda 5 do plano A3).

Lê a seleção congelada, constrói os modelos pelos adaptadores registrados, carrega o teste final uma vez
(o carregamento fica no registro de uso) e grava métricas e intervalos de bootstrap. Nada é ajustado nem
escolhido aqui: os modelos são construídos e exercitados antes de abrir o teste, e um erro de adaptador ou de
simulação não consome o uso.

Ordem de uma leitura:
1. conferências da seleção, dos dados, da camada A e da especificação de H3;
2. usos anteriores (decisão 5): a segunda leitura exige justificativa e só é aceita se nenhuma leitura anterior
   chegou a produzir métricas ou simulações gravadas (a pasta de saída de cada uso fica no chamador do registro);
3. determinismo das redes: `CUBLAS_WORKSPACE_CONFIG` é definido antes de qualquer import do torch e, havendo
   família de rede, `treino_neural_v2.configure_determinism` (FP32 sem TF32, algoritmos determinísticos) é chamado
   antes de construir os modelos, como no treino e na nota de validação;
4. ensaio (Emenda 2, item 14): cada membro avalia a validação inteira, com as mesmas configurações, e o RMSE de 50
   passos tem de conferir com a nota de validação congelada (tolerância relativa de 1e-6); no E007, também uma
   simulação com o H da camada A e um K longo. Qualquer falha ou diferença aborta antes de abrir o teste;
5. leitura do teste e simulações (camada B e, no E007, camada A), só as previsões;
6. `estado-apos-simulacao.pkl` (previsões, origens, alvos do teste e tudo o mais que as saídas usam), o seu hash em
   `estado-apos-simulacao.sha256` e no `execucao.json`, e `previsoes-teste-final.npz`;
7. a partir do estado gravado (relido do disco): métricas de cada membro refeitas das previsões e dos alvos, com a
   regra de divergência, bootstrap, H1, H3, camada A, grupos de amplitude e resumo.

Se o passo 7 falhar, ou se depois aparecer um erro no código das métricas (seção 9, item 7: corrigido, relatado e
mostrado ao lado do original), as saídas são refeitas com `--recalcular <pasta da leitura>`, numa pasta nova, a
partir do `.pkl`, sem abrir o teste e sem gravar linha de uso. O recálculo confere o hash do estado, refaz as
métricas pelas mesmas funções do passo 7 (com o mesmo código, as saídas são iguais byte a byte às da leitura, fora a
primeira linha do resumo), grava os hashes atuais do código congelado e acrescenta uma linha a
`recalculos.jsonl` na pasta da leitura.

Ambiente: rode a leitura com `OPENBLAS_NUM_THREADS=2` e `OMP_NUM_THREADS=2` exportados antes de iniciar o Python e
sem `--lote`, como nas notas de validação; outra configuração só gera aviso (os valores ficam no `execucao.json`).
Com dados medidos de terceiros (Silverbox), a pasta de saída ganha um `.gitignore` para o estado e as previsões.

Na mesma leitura, conforme a configuração do cenário:
- H1 (seção 8): NRMSE da trajetória de 50 passos do Mamba-3, contra a saída sem ruído nos cenários simulados e
  contra a medição no Silverbox;
- E007, camada A (seção 3.3; Emenda 2, item 7): simulação livre de cada teste oficial inteiro com H = 50 medições,
  RMSE a partir da amostra 51, na unidade de relato (mV); a flecha sem extrapolação é o trecho inicial da
  simulação da flecha completa, avaliado à parte;
- E007, grupos de amplitude da camada B (Emenda 2, item 8): janelas dentro e fora da faixa de |y| do treino,
  descritivo, sem bootstrap.
Divergência (seção 1): no teste, previsão não finita ou com |ŷ| acima do limite vale RMSE infinito, também na
camada A (por teste) e nos grupos de amplitude (no grupo da janela divergente).

Uso (a partir da raiz do repositório, com PYTHONUTF8=1):

    .venv\\Scripts\\python.exe experimentos/avaliar_teste_final.py --selecao <seleção congelada> --saida <pasta nova>
    .venv\\Scripts\\python.exe experimentos/avaliar_teste_final.py --recalcular <pasta da leitura> --saida <pasta nova>
"""
from __future__ import annotations

import os

# Antes de qualquer import do torch (o adaptador das redes o importa): o mesmo espaço de trabalho do cuBLAS do
# treino (`experimento_neural_v2.run_jobs`), exigido pelos algoritmos determinísticos.
CUBLAS_WORKSPACE = ":4096:8"
os.environ["CUBLAS_WORKSPACE_CONFIG"] = CUBLAS_WORKSPACE

import argparse  # noqa: E402
import json  # noqa: E402
import pickle  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
import warnings  # noqa: E402
from itertools import combinations  # noqa: E402
from pathlib import Path  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402

from congelar_selecao_v2 import check_h3_spec  # noqa: E402
from experimento_linear import evaluation_origins, write_csv  # noqa: E402
from protocolo_v2 import (ROOT, USAGE_LOG, bootstrap_families, build_members, divergence_limit,  # noqa: E402
                          divergence_report, evaluate_members, evaluation_settings, h3_verdict, load_development,
                          load_final_test, load_frozen_selection, mark_divergent_as_infinite, metric_result, now_iso,
                          read_json, relative_path, rollout_targets, rollout_windows, selection_data_dir,
                          sha256_file, sha256_text, simulate_checked, trajectory_squared_errors, write_json)

THIS_FILE = "experimentos/avaliar_teste_final.py"
H1_NETWORK = "mamba3"
H1_SCENARIOS = ("E005", "E006", "E007", "E008a")  # seção 8: nos demais o NRMSE é só relatado
H1_THRESHOLD = 0.10
DEFAULT_UNITS = {"signal": "m", "rmse_reported": "m", "report_factor": 1}
# Camada A: testes que saem da simulação de outro (Emenda 2, item 7).
LAYER_A_PREFIX_OF = {"flecha_sem_extrapolacao": "flecha_completa"}
# Ensaio antes da leitura (Emenda 2, item 14): K da simulação longa da camada A e tolerância da nota de validação.
REHEARSAL_LONG_HORIZON = 1000
REHEARSAL_RELATIVE_TOLERANCE = 1e-6
# Redes: módulo do adaptador e threads de CPU do treino e da nota de validação (`--threads` de
# experimento_neural_v2.py).
NETWORK_ADAPTER_MODULE = "treino_neural_v2"
TORCH_THREADS = 2
# Registro de uso: o chamador inclui a pasta de saída, relativa à pasta de dados (decisão 5).
CALLER = "avaliar_teste_final.py:run"
CALLER_PATTERN = re.compile(rf"{re.escape(CALLER)} saida=(.+)")
METRICS_FILE = "metricas-teste-final.csv"
STATE_FILE = "estado-apos-simulacao.pkl"
# v2: o estado guarda as previsões (não as métricas), que leitura e recálculo transformam pelas mesmas funções.
STATE_FORMAT = "tcc-ssm/estado-teste-final/v2"
STATE_HASH_FILE = "estado-apos-simulacao.sha256"
PREDICTIONS_FILE = "previsoes-teste-final.npz"
USAGE_COPY = "uso-teste-final.jsonl"
EXECUTION_FILE = "execucao.json"
SUMMARY_FILE = "resumo.md"
RECOMPUTE_LOG = "recalculos.jsonl"  # na pasta da leitura: uma linha por recálculo
# Arquivos que mostram que uma leitura anterior já passou das simulações: uma nova leitura não é permitida.
PRODUCED_FILES = (METRICS_FILE, STATE_FILE)
# Dados medidos de terceiros (Emenda 1, item 2): o estado e as previsões contêm as medições e ficam fora do Git.
GITIGNORE_FILE = ".gitignore"
THIRD_PARTY_IGNORED = (STATE_FILE, STATE_FILE + ".tmp", PREDICTIONS_FILE)
# Threads da álgebra linear das notas de validação (`experimento_tradicionais_v2.py`, roteiro da Onda 5). Outra
# configuração muda os últimos dígitos: o ensaio do `narx_completo` do E005 (nota de 2,5e-10 m) varia até 1,1e-7
# relativo, ainda dentro da tolerância; por isso só há aviso.
BLAS_THREAD_VARIABLES = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")
RECORDED_THREAD_VARIABLES = BLAS_THREAD_VARIABLES + ("MKL_NUM_THREADS",)
EXPECTED_BLAS_THREADS = "2"


# ---------------------------------------------------------------------------------------------------
# Usos anteriores (decisão 5)

def caller_for(out, data_dir):
    """Chamador gravado no registro de uso: este script e a pasta de saída, relativa à pasta de dados."""
    return f"{CALLER} saida={relative_path(out, data_dir)}"


def previous_output_dir(entry, data_dir):
    """Pasta de saída de um uso anterior, lida do chamador; None se o uso não for deste script com a pasta."""
    match = CALLER_PATTERN.fullmatch(str(entry.get("chamador") or ""))
    return (Path(data_dir) / match.group(1)).resolve() if match else None


def check_previous_uses(data_dir, justification):
    """Antes de construir os modelos e de abrir o teste: confere os usos anteriores do registro.

    Decisão 5: a segunda leitura só vale por falha técnica antes de existirem métricas. Havendo usos anteriores,
    exige justificativa e recusa se a pasta de saída de algum deles não puder ser conferida ou já tiver métricas
    ou o estado das simulações (nesse caso, as saídas se refazem com `--recalcular`). Devolve os usos anteriores.
    """
    log = Path(data_dir) / USAGE_LOG
    previous = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()] \
        if log.exists() else []
    if not previous:
        return []
    if not justification:
        raise PermissionError(f"O teste final já foi lido {len(previous)} vez(es), a primeira em "
                              f"{previous[0]['data']}. Nova leitura só com justificativa, que fica registrada.")
    for entry in previous:
        folder = previous_output_dir(entry, data_dir)
        if folder is None:
            raise PermissionError(f"O uso {entry.get('uso')} do teste final (chamador {entry.get('chamador')!r}) não "
                                  "registra a pasta de saída: não dá para conferir que ele não produziu métricas. "
                                  "Nova leitura recusada (decisão 5).")
        if not folder.is_dir():
            raise PermissionError(f"A pasta de saída do uso {entry.get('uso')} ({folder}) não existe: não dá para "
                                  "conferir que ele não produziu métricas. Nova leitura recusada (decisão 5).")
        produced = [name for name in PRODUCED_FILES if (folder / name).exists()]
        if produced:
            raise PermissionError(f"O uso {entry.get('uso')} do teste final já produziu {', '.join(produced)} em "
                                  f"{folder}: uma nova leitura não é permitida (decisão 5). Para refazer as saídas "
                                  f"sem ler o teste, use --recalcular {folder} --saida <pasta nova>.")
    return previous


# ---------------------------------------------------------------------------------------------------
# Determinismo das redes

def is_network(entry):
    return str(entry.get("adaptador", "")).partition(":")[0] == NETWORK_ADAPTER_MODULE


def prepare_determinism(entries, threads=TORCH_THREADS):
    """Havendo família de rede, configura o torch como no treino e na nota de validação (`configure_determinism`).

    Chamada antes de construir os modelos. Devolve se a configuração foi feita.
    """
    if not any(is_network(entry) for entry in entries.values()):
        return False
    import treino_neural_v2 as tn
    tn.configure_determinism(threads)
    return True


def runtime_state(entries, families, configured):
    """Flags efetivas do torch e dispositivo de cada família de rede (gravados no `execucao.json`)."""
    networks = sorted(name for name, entry in entries.items() if is_network(entry))
    info = {"redes_na_selecao": networks, "configure_determinism_chamado": bool(configured),
            "CUBLAS_WORKSPACE_CONFIG": os.environ.get("CUBLAS_WORKSPACE_CONFIG")}
    torch = sys.modules.get("torch")
    if torch is None or not networks:
        return {**info, "torch": None if torch is None else torch.__version__}
    devices = {name: sorted({str(getattr(m, "device", "desconhecido")) for m in families.get(name, [])})
               for name in networks}
    info.update({
        "torch": torch.__version__, "cuda": torch.version.cuda, "cuda_disponivel": bool(torch.cuda.is_available()),
        "cudnn.allow_tf32": bool(torch.backends.cudnn.allow_tf32),
        "cuda.matmul.allow_tf32": bool(torch.backends.cuda.matmul.allow_tf32),
        "float32_matmul_precision": torch.get_float32_matmul_precision(),
        "are_deterministic_algorithms_enabled": bool(torch.are_deterministic_algorithms_enabled()),
        "cudnn.deterministic": bool(torch.backends.cudnn.deterministic),
        "cudnn.benchmark": bool(torch.backends.cudnn.benchmark),
        "threads": torch.get_num_threads(), "dispositivos": devices,
        "gpu": {d: torch.cuda.get_device_name(d) for d in sorted({d for ds in devices.values() for d in ds})
                if d.startswith("cuda") and torch.cuda.is_available()}})
    return info


def check_runtime(info):
    """Com redes na seleção: FP32 sem TF32, algoritmos determinísticos e o cuBLAS do treino, ou nada é lido."""
    if not info["redes_na_selecao"]:
        return
    problems = []
    if not info.get("configure_determinism_chamado"):
        problems.append("configure_determinism não foi chamado")
    if info.get("cudnn.allow_tf32") or info.get("cuda.matmul.allow_tf32"):
        problems.append("TF32 ligado")
    if not info.get("are_deterministic_algorithms_enabled"):
        problems.append("algoritmos determinísticos desligados")
    if info.get("CUBLAS_WORKSPACE_CONFIG") != CUBLAS_WORKSPACE:
        problems.append(f"CUBLAS_WORKSPACE_CONFIG = {info.get('CUBLAS_WORKSPACE_CONFIG')!r}")
    if problems:
        raise RuntimeError("Determinismo das redes diferente do treino e da nota de validação: "
                           + "; ".join(problems) + ". O teste final NÃO foi aberto.")


# ---------------------------------------------------------------------------------------------------
# Ambiente numérico e dados de terceiros

def numeric_environment(batch_size=None, threads=TORCH_THREADS):
    """Threads da álgebra linear, lote e threads do torch da leitura (gravados no `execucao.json`).

    As notas de validação saíram com 2 threads de BLAS e sem lote. Outra configuração não é recusada (o ensaio já
    confere a tolerância de 1e-6), mas fica em `avisos`: o `narx_completo` do E005 varia até 1,1e-7 relativo.
    As variáveis valem quando exportadas antes de iniciar o Python (o OpenBLAS as lê ao carregar o NumPy).
    """
    values = {name: os.environ.get(name) for name in RECORDED_THREAD_VARIABLES}
    notices = [f"{name} = {values[name]!r} (as notas de validação saíram com {EXPECTED_BLAS_THREADS})"
               for name in BLAS_THREAD_VARIABLES if values[name] != EXPECTED_BLAS_THREADS]
    if batch_size is not None:
        notices.append(f"--lote {batch_size} (as notas de validação saíram sem lote)")
    return {"variaveis": values, "esperado": EXPECTED_BLAS_THREADS, "lote": batch_size, "threads_torch": threads,
            "avisos": notices}


def warn_numeric_environment(info):
    """Aviso (não recusa) quando a leitura não roda com a configuração numérica das notas de validação."""
    if info["avisos"]:
        warnings.warn("Leitura com configuração numérica diferente da das notas de validação: "
                      + "; ".join(info["avisos"]) + ". Não é recusa (o ensaio confere a tolerância de "
                      f"{REHEARSAL_RELATIVE_TOLERANCE:g}), mas o narx_completo do E005 varia até 1,1e-7 relativo "
                      "com outra configuração. Para repetir a das notas, exporte OPENBLAS_NUM_THREADS=2 e "
                      "OMP_NUM_THREADS=2 antes de iniciar o Python e rode sem --lote.", RuntimeWarning, stacklevel=2)


def third_party_markers(manifest, config):
    """Marcas de dados medidos de terceiros: `dados_medidos` e `fonte` no manifesto (gravados por
    `dados_silverbox.assemble`) e `source` na configuração (`config-silverbox-v2.json`). Vazio nos simulados."""
    markers = [f"manifesto: {key}" for key in ("dados_medidos", "fonte") if manifest.get(key)]
    if config.get("source"):
        markers.append("configuração: source")
    return markers


def write_third_party_gitignore(out, markers):
    """Com dados de terceiros (Emenda 1, item 2), `<saída>/.gitignore` deixa o estado e as previsões, que contêm as
    medições, fora do Git. Gravado antes desses arquivos. Devolve se gravou."""
    if not markers:
        return False
    lines = [f"# Dados medidos de terceiros ({'; '.join(markers)}): o estado e as previsões contêm as medições e "
             "ficam fora do Git (Emenda 1, item 2).", *THIRD_PARTY_IGNORED]
    (Path(out) / GITIGNORE_FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return True


def shown_path(path, root=ROOT):
    """Caminho para o resumo e os registros: relativo à raiz do repositório quando estiver dentro dela."""
    path = Path(path).resolve()
    try:
        return path.relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def code_changes(frozen, code_root=ROOT):
    """Hashes atuais dos arquivos de `codigo_sha256` da seleção e os que mudaram desde o congelamento."""
    current = {name: sha256_file(Path(code_root) / name) if (Path(code_root) / name).is_file() else None
               for name in frozen}
    return current, sorted(name for name, digest in frozen.items() if current[name] != digest)


# ---------------------------------------------------------------------------------------------------
# Ensaio antes da leitura (Emenda 2, item 14)

def frozen_member_scores(entry, n_members):
    """Notas de validação congeladas por membro e a base da comparação.

    Redes: `nota_validacao.por_semente`; família de um membro: `rmse_trajetoria_m`; nos demais casos só a média
    da família é comparada.
    """
    note = entry.get("nota_validacao") or {}
    if "por_semente" in note:
        return [note["por_semente"].get(str(m.get("semente"))) for m in entry["membros"]], "por semente"
    if n_members == 1:
        return [note.get("rmse_trajetoria_m")], "família de um membro"
    return [None] * n_members, "média da família"


def relative_difference(value, reference):
    if value is None or reference is None or not (np.isfinite(value) and np.isfinite(reference)):
        return None
    return abs(value - reference) / abs(reference) if reference else (0.0 if value == reference else np.inf)


def agrees(value, reference, tolerance=REHEARSAL_RELATIVE_TOLERANCE):
    difference = relative_difference(value, reference)
    return difference is not None and difference <= tolerance


def rehearse(families, entries, development, settings, config, batch_size=None):
    """Antes de abrir o teste: cada membro avalia a validação inteira (`evaluate_members`, as mesmas configurações e
    o mesmo processo, logo o mesmo dispositivo) e o RMSE da trajetória no horizonte de escolha tem de conferir com
    a nota de validação congelada, com tolerância relativa de 1e-6. No E007, cada membro também simula com o H da
    camada A e um K longo (mas curto). Qualquer erro ou diferença aborta a avaliação sem consumir a leitura.

    Nota por semente (`por_semente`) sem alguma das sementes da família: recusa antes de qualquer simulação."""
    u, y = development["validacao_u"], development["validacao_y"]
    horizon = settings["selection_horizon"]
    long_case = None
    if "layer_a" in config:
        h, t = config["layer_a"]["history"], config["layer_a"]["origin"]
        k = min(REHEARSAL_LONG_HORIZON, u.shape[1] - t)
        long_case = (y[:1, t - h + 1:t + 1], u[:1, t - h:t], u[:1, t:t + k])
    notes = {name: frozen_member_scores(entries[name], len(members)) for name, members in families.items()}
    missing = [f"{name} / semente {member.get('semente')}" for name, (frozen, basis) in notes.items()
               if basis == "por semente" for member, reference in zip(entries[name]["membros"], frozen)
               if reference is None]
    if missing:
        raise RuntimeError("Ensaio antes do teste: nota de validação ausente em nota_validacao.por_semente para "
                           + ", ".join(missing) + ". O teste final NÃO foi aberto.")
    members_record, families_record, mismatches = [], [], []
    for name, members in families.items():
        entry = entries[name]
        frozen, basis = notes[name]
        recomputed = []
        for model, member, reference in zip(members, entry["membros"], frozen):
            try:
                evaluation = evaluate_members([model], u, y, settings, batch_size=batch_size)
                if long_case is not None:
                    simulate_checked(model, *long_case)
            except Exception as error:
                raise RuntimeError(f"Ensaio antes do teste falhou em {name} / {model.name}: {error}. "
                                   "O teste final NÃO foi aberto.") from error
            row = next(r for r in evaluation["members"][0]["measured"]["rows"] if r["horizon_steps"] == horizon)
            value = float(row["rmse_trajectory_m"])
            recomputed.append(value)
            only_mean = reference is None and basis == "média da família"  # conferida abaixo, pela média
            item = {"familia": name, "modelo": model.name, "semente": member.get("semente"),
                    "rmse_validacao_recalculado_m": value, "nota_congelada_m": reference,
                    "diferenca_relativa": relative_difference(value, reference),
                    "confere": None if only_mean else agrees(value, reference)}
            if item["confere"] is False:
                mismatches.append(f"{name} / {model.name}: congelada {reference}, recalculada {value}")
            members_record.append(item)
        note = (entry.get("nota_validacao") or {}).get("rmse_trajetoria_m")
        mean = float(np.mean(recomputed))
        family = {"familia": name, "base": basis, "nota_congelada_m": note, "media_recalculada_m": mean,
                  "diferenca_relativa": relative_difference(mean, note), "confere": agrees(mean, note)}
        if not family["confere"]:
            mismatches.append(f"{name} (média da família): congelada {note}, recalculada {mean}")
        families_record.append(family)
    if mismatches:
        raise RuntimeError("Ensaio antes do teste: a validação recalculada não confere com a nota congelada na "
                           f"seleção (tolerância relativa {REHEARSAL_RELATIVE_TOLERANCE:g}) em "
                           + "; ".join(mismatches) + ". O teste final NÃO foi aberto. Confira o dispositivo "
                           "(TCC_DEVICE), o determinismo e os artefatos.")
    origins = evaluation_origins(u.shape[1], settings)
    return {"criterio": f"RMSE da trajetória de {horizon} passos na validação inteira, recalculado com os modelos "
                        "construídos para o teste, contra a nota de validação congelada",
            "tolerancia_relativa": REHEARSAL_RELATIVE_TOLERANCE, "horizonte_passos": horizon,
            "origens_de_validacao": int(len(u) * len(origins)), "historico": settings["history"],
            "horizonte": max(settings["horizons"]), "camada_a": None if long_case is None else
            {"historico": long_case[0].shape[1], "horizonte": long_case[2].shape[1]},
            "confere": True, "membros": members_record, "familias": families_record}


# ---------------------------------------------------------------------------------------------------
# Comparações, unidades e H1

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
    nrmse, nonfinite, diverged = [], [], []
    for member in evaluation["members"]:
        row = next(r for r in member[key]["rows"] if r["horizon_steps"] == horizon)
        nrmse.append(row["nrmse_trajectory"])
        nonfinite.append(int(member["measured"]["nonfinite_values"]))
        diverged.append(bool(member.get("divergence", {}).get("diverged", False)))
    mean = float(np.mean(nrmse))
    sustained = bool(np.isfinite(mean) and mean <= H1_THRESHOLD and not any(nonfinite) and not any(diverged))
    return {"rede": H1_NETWORK, "aplicavel": scenario in H1_SCENARIOS, "referencia": reference,
            "horizonte_passos": horizon, "limiar": H1_THRESHOLD, "nrmse_por_semente": nrmse,
            "nrmse_medio": mean, "valores_nao_finitos_por_semente": nonfinite,
            "divergencia_por_semente": diverged, "sustentada": sustained}


# ---------------------------------------------------------------------------------------------------
# Camada A do E007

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


def simulate_layer_a(families, test, config):
    """Uma simulação livre por teste oficial que não é trecho de outro (H = 50, uma origem).

    Devolve {família: [{teste: ŷ[origem+1 .. L-1]} por membro]}.
    """
    spec = config["layer_a"]
    history, origin = spec["history"], spec["origin"]
    simulated = [name for name in spec["tests"] if name not in LAYER_A_PREFIX_OF]
    for child, parent in LAYER_A_PREFIX_OF.items():
        if child in spec["tests"]:
            n = len(test[f"camada_a_{child}_y"])
            if not (np.array_equal(test[f"camada_a_{child}_y"], test[f"camada_a_{parent}_y"][:n])
                    and np.array_equal(test[f"camada_a_{child}_u"], test[f"camada_a_{parent}_u"][:n])):
                raise ValueError(f"Camada A: {child} não é o trecho inicial de {parent} nos dados.")
    predictions = {}
    for name, members in families.items():
        predictions[name] = []
        for model in members:
            runs = {}
            for test_name in simulated:
                u, y = test[f"camada_a_{test_name}_u"], test[f"camada_a_{test_name}_y"]
                runs[test_name] = simulate_checked(model, y[None, origin - history + 1:origin + 1],
                                                   u[None, origin - history:origin], u[None, origin:len(y) - 1])[0]
            predictions[name].append(runs)
    return predictions


def layer_a_series(test, config):
    """As medições de cada teste da camada A (as únicas que as métricas usam)."""
    return {name: test[f"camada_a_{name}_y"] for name in config["layer_a"]["tests"]}


def layer_a_metrics(predictions, member_names, series, config, limit):
    """Camada A: RMSE por teste e membro, na unidade de relato, a partir da amostra origem + 1.

    Seção 1, no teste: se a previsão de um membro num teste não for finita ou passar do limite de divergência, o
    RMSE dele nesse teste é infinito (null no JSON, com `divergencia_por_teste`), e a média da família também. A
    flecha sem extrapolação é o trecho inicial da simulação da flecha completa, julgada só no seu trecho.
    """
    spec, units = config["layer_a"], units_of(config)
    origin, factor = spec["origin"], units["report_factor"]
    result = {}
    for name, runs in predictions.items():
        rows = []
        for model_name, run in zip(member_names[name], runs):
            rmse, raw, divergent = {}, {}, {}
            for test_name in spec["tests"]:
                y = series[test_name]
                y_hat = run[LAYER_A_PREFIX_OF.get(test_name, test_name)][:len(y) - origin - 1]
                with np.errstate(over="ignore", invalid="ignore"):
                    finite = bool(np.isfinite(y_hat).all())
                    above = finite and bool(np.abs(y_hat).max() > limit)
                    raw[test_name] = factor * float(np.sqrt(np.mean((y[origin + 1:] - y_hat) ** 2))) if finite \
                        else None
                divergent[test_name] = (not finite) or above
                rmse[test_name] = np.inf if divergent[test_name] else raw[test_name]
            rows.append({"modelo": model_name, "rmse": rmse, "divergencia": any(divergent.values()),
                         "divergencia_por_teste": divergent, "rmse_antes_da_regra_de_divergencia": raw})
        mean = {t: np.inf if any(np.isinf(r["rmse"][t]) for r in rows) else float(np.mean([r["rmse"][t] for r in rows]))
                for t in spec["tests"]}
        result[name] = {"membros": rows, "media_entre_membros": mean,
                        "divergente_por_teste": {t: bool(np.isinf(mean[t])) for t in spec["tests"]}}
    return {"testes": spec["tests"], "unidade": units["rmse_reported"], "historico": spec["history"],
            "origem": origin, "a_partir_da_amostra": origin + 1,
            "amostra_oficial": spec.get("official_metric_from_index"),
            "flecha_sem_extrapolacao": "trecho inicial da simulação da flecha completa",
            "limite_divergencia": limit, "unidade_do_limite": units["signal"],
            "regra_de_divergencia": ("seção 1: previsão não finita ou |ŷ| acima do limite vale RMSE infinito (null no "
                                     "JSON; veja divergencia_por_teste e divergente_por_teste)"),
            "familias": result}


def evaluate_layer_a(families, test, config, limit):
    """Camada A do E007: simulação e métricas numa chamada (o avaliador separa as duas para gravar o estado)."""
    names = {name: [m.name for m in members] for name, members in families.items()}
    return layer_a_metrics(simulate_layer_a(families, test, config), names, layer_a_series(test, config), config,
                           limit)


# ---------------------------------------------------------------------------------------------------
# Grupos de amplitude da camada B (E007)

def amplitude_groups(evaluations, test_y, train_bound, settings, units, limit):
    """Emenda 2, item 8: janela "dentro" se o maior |y| dos seus 50 alvos não passa do maior |y| do treino.

    Seção 1, no teste: janela de um membro com previsão não finita ou acima do limite de divergência faz o RMSE
    desse membro valer infinito no grupo dela; a média da família é infinita se algum membro for.
    """
    horizon = settings["selection_horizon"]
    origins = next(iter(evaluations.values()))["origins"]
    targets = rollout_targets(test_y, origins, horizon)
    inside = np.abs(targets).max(axis=1) <= train_bound
    groups = {}
    for name, evaluation in evaluations.items():
        members = []
        for member in evaluation["members"]:
            prediction = member["measured"]["prediction"][:, :horizon]
            with np.errstate(over="ignore", invalid="ignore"):
                bad = (~np.isfinite(prediction) | (np.abs(prediction) > limit)).any(axis=1)
            row, divergent = {"modelo": member["name"]}, {}
            for label, mask in (("dentro", inside), ("fora", ~inside)):
                divergent[label] = int(bad[mask].sum())
                if not mask.any():
                    row[label] = None
                elif divergent[label]:
                    row[label] = np.inf
                else:
                    with np.errstate(over="ignore", invalid="ignore"):
                        row[label] = float(np.sqrt(np.mean((prediction[mask] - targets[mask]) ** 2)))
            row["janelas_divergentes"] = divergent
            members.append(row)
        mean = {}
        for label in ("dentro", "fora"):
            values = [m[label] for m in members]
            mean[label] = None if any(v is None for v in values) else \
                np.inf if any(np.isinf(v) for v in values) else float(np.mean(values))
        groups[name] = {"membros": members, "media_entre_membros": mean,
                        "divergente": {label: bool(mean[label] is not None and np.isinf(mean[label]))
                                       for label in ("dentro", "fora")}}
    return {"criterio": "dentro: max |y| dos alvos da janela <= max |y| medido no treino", "limite": train_bound,
            "unidade": units["signal"], "janelas_dentro": int(inside.sum()), "janelas_fora": int((~inside).sum()),
            "horizonte_passos": horizon, "descritivo": "sem bootstrap", "limite_divergencia": limit,
            "regra_de_divergencia": ("seção 1: janela divergente de um membro (não finita ou |ŷ| acima do limite) faz o "
                                     "RMSE dele no grupo valer infinito (null no JSON; veja divergente)"),
            "familias": groups}


# ---------------------------------------------------------------------------------------------------
# Leitura

def run(selection_path, output_path, justification=None, batch_size=None, code_root=ROOT, threads=TORCH_THREADS):
    """Leitura única do teste final de um cenário. Devolve a pasta de saída."""
    selection_path, out = Path(selection_path), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    numeric = numeric_environment(batch_size, threads)
    warn_numeric_environment(numeric)  # antes de qualquer custo: dá para interromper e rodar de novo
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
    markers = third_party_markers(manifest, config)
    check_previous_uses(data_dir, justification)  # decisão 5, antes de qualquer custo
    configured = prepare_determinism(selection["familias"], threads)  # antes de construir as redes
    context = {"selection_dir": selection_path.parent, "development": development, "config": config}
    families = {name: build_members(entry, context, code_sha256=selection["codigo_sha256"], code_root=code_root)
                for name, entry in selection["familias"].items()}
    rehearsal = rehearse(families, selection["familias"], development, settings, config, batch_size)
    runtime = runtime_state(selection["familias"], families, configured)
    check_runtime(runtime)

    out.mkdir(parents=True)
    write_third_party_gitignore(out, markers)  # antes de existir qualquer arquivo com as medições
    write_json(out / "ensaio-antes-do-teste.json", rehearsal)
    # Única leitura do teste final: tudo abaixo (camada B, H1, camada A, grupos) usa este `test`.
    test, usage = load_final_test(data_dir, selection_path, caller=caller_for(out, data_dir),
                                  justification=justification, code_root=code_root)
    # Cópia do registro de uso fora da pasta de dados, junto da avaliação, com todos os usos anteriores.
    log_lines = (data_dir / USAGE_LOG).read_text(encoding="utf-8")
    (out / USAGE_COPY).write_text(log_lines, encoding="utf-8")
    previous_uses = [json.loads(line) for line in log_lines.splitlines() if line.strip()][:-1]
    y_clean = test.get("teste_final_y_limpo")
    limit = divergence_limit(development, settings["divergence_factor"])
    simulations = simulate_test(families, test["teste_final_u"], test["teste_final_y"], settings, batch_size)
    layer_a = None
    if "layer_a" in config:
        layer_a = {"previsoes": simulate_layer_a(families, test, config),
                   "membros": {name: [m.name for m in members] for name, members in families.items()},
                   "series": layer_a_series(test, config)}

    state = {
        "formato": STATE_FORMAT, "criado_em": now_iso(), "pasta_da_leitura": str(out.resolve()),
        "selecao": selection, "selecao_nome": selection_path.name, "selecao_sha256": sha256_file(selection_path),
        "uso": usage, "usos_anteriores": previous_uses, "registro_de_uso": log_lines,
        "config": config, "settings": settings, "units": units, "h1_referencia": h1_reference(test, manifest),
        "limite_divergencia": limit, "treino_y_max_abs": float(np.abs(development["treino_y"]).max()),
        "simulacoes": simulations, "camada_a": layer_a,
        "teste": {"teste_final_y": test["teste_final_y"], "teste_final_y_limpo": y_clean,
                  "trajetorias": int(len(test["teste_final_u"]))},
        "ensaio": rehearsal, "ambiente": runtime, "ambiente_numerico": numeric, "dados_de_terceiros": markers,
        "codigo_avaliacao_sha256": sha256_file(Path(__file__))}
    digest = save_state(out, state)
    try:
        write_json(out / EXECUTION_FILE, {
            "status": "simulações gravadas; saídas em cálculo", "created_at": now_iso(),
            "scenario": selection["cenario"], "test_use": usage["uso"], "estado_apos_simulacao": STATE_FILE,
            "estado_apos_simulacao_sha256": digest, "determinismo": runtime, "ambiente_numerico_da_leitura": numeric,
            "dados_de_terceiros": markers})
        # As saídas saem do estado relido do disco, pelas mesmas funções do recálculo.
        state, digest = load_state(out)
        write_predictions(out, state)
        compute_outputs(state, out, state_sha256=digest)
    except Exception as error:
        raise RuntimeError(f"Falha depois das simulações do teste final ({error}). As simulações estão em "
                           f"{out / STATE_FILE}; corrija o código e refaça as saídas com --recalcular {out} "
                           "--saida <pasta nova>, sem nova leitura do teste.") from error
    return out


def recompute(previous_output, output_path, code_root=ROOT):
    """Refaz todas as saídas de uma leitura a partir de `estado-apos-simulacao.pkl`, numa pasta nova.

    Confere o hash do estado (recusa se divergir), refaz as métricas de cada membro a partir das previsões gravadas
    e dos alvos, com a regra de divergência, e segue as mesmas saídas da leitura. Não chama `load_final_test`, não
    abre `teste-final/` e não grava linha no registro de uso. Registra os hashes atuais do código congelado (e o
    que mudou desde o congelamento) no `execucao.json`, na primeira linha do resumo e em `recalculos.jsonl`, na
    pasta da leitura (seção 9, item 7: o resultado original não é apagado).
    """
    previous, out = Path(previous_output), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    state, digest = load_state(previous)
    current, changed = code_changes(state["selecao"]["codigo_sha256"], code_root)
    evaluator = sha256_file(Path(__file__))
    out.mkdir(parents=True)
    write_third_party_gitignore(out, state.get("dados_de_terceiros", []))
    (out / USAGE_COPY).write_text(state["registro_de_uso"], encoding="utf-8")
    write_predictions(out, state)
    compute_outputs(state, out, state_sha256=digest, recalculation={
        "de": str(previous.resolve()), "leitura": state["uso"]["uso"], "pasta_da_leitura": shown_path(previous),
        "estado": STATE_FILE, "estado_sha256": digest, "estado_sha256_conferido": True,
        "nova_leitura_do_teste": False, "linha_de_uso_gravada": False,
        "metricas": "refeitas das previsões gravadas e dos alvos do teste, com a regra de divergência",
        "codigo_avaliacao_sha256_na_leitura": state.get("codigo_avaliacao_sha256"),
        "codigo_avaliacao_sha256_no_recalculo": evaluator,
        "codigo_sha256_no_congelamento": state["selecao"]["codigo_sha256"], "codigo_sha256_atual": current,
        "codigo_alterado_desde_o_congelamento": changed})
    with (previous / RECOMPUTE_LOG).open("a", encoding="utf-8") as f:
        f.write(json.dumps({"data": now_iso(), "pasta": shown_path(out), "estado_sha256": digest,
                            "codigo_avaliacao_sha256": evaluator, "codigo_alterado_desde_o_congelamento": changed},
                           ensure_ascii=False) + "\n")
    return out


# ---------------------------------------------------------------------------------------------------
# Simulações do teste, métricas a partir das previsões e estado

def simulate_test(families, u, y, settings, batch_size=None):
    """Camada B: as simulações de `protocolo_v2.evaluate_members` (mesmas origens e janelas), sem as métricas.

    Devolve {família: {"origins", "origins_per_episode", "trajectories", "members": [{"name", "parameters",
    "simulation_seconds", "prediction"}]}}, com `prediction` (trajetórias × origens, K), na ordem trajetória e
    depois origem: tudo o que `evaluations_from_predictions` precisa, além dos alvos.
    """
    history, horizon = settings["history"], max(settings["horizons"])
    origins = evaluation_origins(u.shape[1], settings)
    windows = rollout_windows(u, y, origins, history, horizon)
    simulations = {}
    for name, members in families.items():
        runs = []
        for model in members:
            start = perf_counter()
            prediction = simulate_checked(model, *windows, batch_size=batch_size)
            runs.append({"name": model.name, "parameters": model.parameters,
                         "simulation_seconds": perf_counter() - start, "prediction": prediction})
        simulations[name] = {"origins": origins, "origins_per_episode": len(origins), "trajectories": len(u),
                             "members": runs}
    return simulations


def member_metrics(member, targets, clean_targets, settings, origins_per_episode, n_trajectories, limit):
    """Métricas de um membro a partir das suas previsões: o que `protocolo_v2.evaluate_members` faz depois da
    simulação, com a regra de divergência do teste (seção 1; `mark_divergent_as_infinite`), pelas mesmas funções
    do protocolo. O formato é o de um membro de `evaluate_members`."""
    name, parameters, predictions = member["name"], member["parameters"], member["prediction"]
    entry = {"name": name, "parameters": parameters, "simulation_seconds": member["simulation_seconds"],
             "measured": metric_result(name, parameters, predictions, targets, settings, origins_per_episode),
             "squared_errors": trajectory_squared_errors(predictions, targets, n_trajectories)}
    if clean_targets is not None:
        entry["clean"] = metric_result(name, parameters, predictions, clean_targets, settings, origins_per_episode)
        entry["squared_errors_clean"] = trajectory_squared_errors(predictions, clean_targets, n_trajectories)
    entry["divergence"] = divergence_report(predictions, limit, n_trajectories)
    if entry["divergence"]["diverged"]:
        mark_divergent_as_infinite(entry)
    return entry


def evaluations_from_predictions(simulations, test, settings, limit):
    """Camada B: métricas de todos os membros a partir das previsões gravadas e dos alvos (`rollout_targets` sobre
    `teste_final_y` e, se houver, `teste_final_y_limpo`, nas origens gravadas). A leitura e o recálculo passam por
    aqui; o resultado tem o formato de `evaluate_members` com `divergence_is_infinite=True`."""
    horizon = max(settings["horizons"])
    y, y_clean = test["teste_final_y"], test.get("teste_final_y_limpo")
    evaluations = {}
    for name, simulation in simulations.items():
        origins = np.asarray(simulation["origins"])
        n_trajectories, per_trajectory = simulation["trajectories"], simulation["origins_per_episode"]
        if n_trajectories != len(y) or per_trajectory != len(origins):
            raise ValueError(f"{name}: {n_trajectories} trajetórias e {per_trajectory} origens gravadas; o teste "
                             f"tem {len(y)} trajetórias e a lista, {len(origins)} origens.")
        targets = rollout_targets(y, origins, horizon)
        clean_targets = rollout_targets(y_clean, origins, horizon) if y_clean is not None else None
        members = []
        for member in simulation["members"]:
            if np.shape(member["prediction"]) != targets.shape:
                raise ValueError(f"{name} / {member['name']}: previsões com formato {np.shape(member['prediction'])}; "
                                 f"os alvos têm {targets.shape}.")
            members.append(member_metrics(member, targets, clean_targets, settings, per_trajectory, n_trajectories,
                                          limit))
        evaluations[name] = {"origins": origins, "origins_per_episode": per_trajectory, "members": members}
    return evaluations


def save_state(out, state):
    """`estado-apos-simulacao.pkl`, gravado por inteiro ou não gravado (arquivo temporário e troca), e logo depois
    `estado-apos-simulacao.sha256` (no formato do `sha256sum`). Devolve o hash."""
    out = Path(out)
    temporary = out / (STATE_FILE + ".tmp")
    with temporary.open("wb") as f:
        pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)
    os.replace(temporary, out / STATE_FILE)
    digest = sha256_file(out / STATE_FILE)
    (out / STATE_HASH_FILE).write_text(f"{digest}  {STATE_FILE}\n", encoding="utf-8")
    return digest


def load_state(folder):
    """Estado de uma leitura, só depois de conferir o hash do `.pkl` com `estado-apos-simulacao.sha256` e com o
    `execucao.json` da leitura (quando existe). Recusa se algum divergir. Devolve (estado, hash)."""
    folder = Path(folder)
    state_path, hash_path = folder / STATE_FILE, folder / STATE_HASH_FILE
    if not state_path.is_file():
        raise FileNotFoundError(f"{state_path} não existe: só se recalcula uma leitura que gravou as simulações.")
    if not hash_path.is_file():
        raise ValueError(f"{hash_path} não existe: sem o hash gravado na leitura, o estado não é usado.")
    recorded = (hash_path.read_text(encoding="utf-8").split() or [None])[0]
    digest = sha256_file(state_path)
    if digest != recorded:
        raise ValueError(f"O hash de {state_path} ({digest}) não confere com o gravado na leitura em {hash_path} "
                         f"({recorded}): o estado mudou depois da leitura. Recálculo recusado.")
    execution = folder / EXECUTION_FILE
    if execution.is_file():
        noted = read_json(execution).get("estado_apos_simulacao_sha256")
        if noted != digest:
            raise ValueError(f"O hash de {state_path} ({digest}) não confere com o do {execution} ({noted}). "
                             "Recálculo recusado.")
    with state_path.open("rb") as f:
        state = pickle.load(f)
    if not isinstance(state, dict) or state.get("formato") != STATE_FORMAT:
        raise ValueError(f"{state_path} não é um estado no formato {STATE_FORMAT}.")
    return state, digest


def write_predictions(out, state):
    """`previsoes-teste-final.npz` no formato de `figuras_relatorio_3.py`: `origens` (n, 2) com trajetória e t,
    `alvos` (n, K) medidos, `alvos_sem_ruido` (n, K) quando houver e `<família>__m<k>` (n, K) em float32, k a partir
    de 1 na ordem dos membros; K é o maior horizonte (50)."""
    simulations, test = state["simulacoes"], state["teste"]
    horizon = max(state["settings"]["horizons"])
    origins = np.asarray(next(iter(simulations.values()))["origins"], dtype=np.int64)
    n_trajectories = len(test["teste_final_y"])
    arrays = {"origens": np.stack([np.repeat(np.arange(n_trajectories), len(origins)),
                                   np.tile(origins, n_trajectories)], axis=1),
              "alvos": rollout_targets(test["teste_final_y"], origins, horizon)}
    if test.get("teste_final_y_limpo") is not None:
        arrays["alvos_sem_ruido"] = rollout_targets(test["teste_final_y_limpo"], origins, horizon)
    for name, simulation in simulations.items():
        for k, member in enumerate(simulation["members"], start=1):
            with np.errstate(over="ignore", invalid="ignore"):
                arrays[f"{name}__m{k}"] = member["prediction"][:, :horizon].astype(np.float32)
    np.savez_compressed(Path(out) / PREDICTIONS_FILE, **arrays)


# ---------------------------------------------------------------------------------------------------
# Saídas (as mesmas na leitura e no recálculo)

def compute_outputs(state, out, recalculation=None, state_sha256=None):
    """Todas as saídas a partir do estado: as métricas da camada B são refeitas das previsões gravadas
    (`evaluations_from_predictions`), depois vêm bootstrap, H1, H3, camada A, grupos e resumo."""
    selection, settings, config, units = state["selecao"], state["settings"], state["config"], state["units"]
    usage, previous_uses = state["uso"], state["usos_anteriores"]
    rehearsal, limit = state["ensaio"], state["limite_divergencia"]
    y_clean = state["teste"]["teste_final_y_limpo"]
    evaluations = evaluations_from_predictions(state["simulacoes"], state["teste"], settings, limit)

    def rows_for(target):
        rows = []
        for name, evaluation in evaluations.items():
            for seed, member in zip((m.get("semente") for m in selection["familias"][name]["membros"]),
                                    evaluation["members"]):
                rows += [{"family": name, "seed": seed, **row, "unit": units["signal"]}
                         for row in member[target]["rows"]]
        return rows

    write_csv(out / METRICS_FILE, rows_for("measured"))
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

    h1 = h1_check(evaluations, selection["cenario"], settings["selection_horizon"], state["h1_referencia"])
    layer_a = None
    if state["camada_a"] is not None:
        layer_a = layer_a_metrics(state["camada_a"]["previsoes"], state["camada_a"]["membros"],
                                  state["camada_a"]["series"], config, limit)
    groups = amplitude_groups(evaluations, state["teste"]["teste_final_y"], state["treino_y_max_abs"], settings,
                              units, limit) if "layer_b" in config else None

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
    markers = state.get("dados_de_terceiros", [])
    write_json(out / EXECUTION_FILE, {
        "status": "concluido", "tipo": "recálculo das saídas, sem nova leitura" if recalculation else "leitura",
        "recalculo": recalculation, "created_at": now_iso(), "scenario": selection["cenario"],
        "python": sys.version, "platform": platform.platform(), "numpy": np.__version__,
        "selection_sha256": state["selecao_sha256"], "test_sha256": usage["teste_final_sha256"],
        "code_sha256": selection["codigo_sha256"], "test_use": usage["uso"], "units": units,
        "origins_per_trajectory": origins, "trajectories": state["teste"]["trajetorias"],
        "divergence_limit": limit, "layer_a": layer_a is not None, "amplitude_groups": groups is not None,
        "previous_test_uses": previous_uses, "rehearsal_members": len(rehearsal["membros"]),
        "determinismo": state["ambiente"], "ambiente_numerico_da_leitura": state.get("ambiente_numerico"),
        "estado_apos_simulacao": STATE_FILE, "estado_apos_simulacao_sha256": state_sha256,
        "previsoes": PREDICTIONS_FILE, "dados_de_terceiros": markers,
        "fora_do_git": list(THIRD_PARTY_IGNORED) if markers else [], "leitura_original": state["pasta_da_leitura"]})

    write_summary(out, selection, state["selecao_nome"], usage, settings, boot, units, intervals, evaluations, h1,
                  h3, layer_a, groups, previous_uses, note=recalculation_note(recalculation))
    return out


def recalculation_note(recalculation):
    """Primeira linha do resumo de um recálculo (o resto do resumo é o da leitura)."""
    if not recalculation:
        return None
    changed = recalculation["codigo_alterado_desde_o_congelamento"]
    listed = ", ".join(f"`{name}`" for name in changed) if changed else "nenhum"
    return (f"Recálculo das saídas da leitura {recalculation['leitura']}, a partir de "
            f"`{recalculation['pasta_da_leitura']}`; código alterado desde o congelamento: {listed}.")


def write_summary(out, selection, selection_name, usage, settings, boot, units, intervals, evaluations, h1, h3,
                  layer_a, groups, previous_uses=(), note=None):
    factor, unit = units["report_factor"], units["rmse_reported"]
    infinite = "infinito (divergência)"

    def value(x):
        if x is not None and np.isinf(x):
            return infinite if x > 0 else "−infinito"
        return "indefinido" if x is None or not np.isfinite(x) else f"{factor * x:.3e}"

    main = intervals[f"medida/trajectory/{settings['selection_horizon']}"]
    text = [f"# Teste final: {selection['cenario']}", "",
            f"Leitura {usage['uso']} do teste final, em {usage['data']}. Seleção congelada: `{selection_name}`.",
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
        mean = f"{100 * h1['nrmse_medio']:.2f} %" if np.isfinite(h1["nrmse_medio"]) else infinite
        text += ["", f"H1 ({h1['rede']}, referência: {h1['referencia']}): NRMSE médio de "
                 f"{mean} contra o limiar de {100 * h1['limiar']:.0f} %; {state}{scope}."]
    if layer_a:
        tests = layer_a["testes"]
        text += ["", f"## Camada A: simulação livre, {layer_a['historico']} medições iniciais, RMSE a partir da "
                 f"amostra {layer_a['a_partir_da_amostra']}, em {layer_a['unidade']}", "",
                 "| Família | " + " | ".join(tests) + " |", "|---|" + "---:|" * len(tests)]
        for name, family in layer_a["familias"].items():
            means = family["media_entre_membros"]
            cells = ["indefinido" if means[t] is None else infinite if np.isinf(means[t]) else f"{means[t]:.3f}"
                     for t in tests]
            text.append(f"| {name} | " + " | ".join(cells) + " |")
    if groups:
        text += ["", f"## Grupos de amplitude (camada B, descritivo): {groups['janelas_dentro']} janelas dentro e "
                 f"{groups['janelas_fora']} fora da faixa do treino", "",
                 f"| Família | Dentro [{unit}] | Fora [{unit}] |", "|---|---:|---:|"]
        for name, family in groups["familias"].items():
            mean = family["media_entre_membros"]
            text.append(f"| {name} | {value(mean['dentro'])} | {value(mean['fora'])} |")
    if note:
        text = [note, ""] + text
    (out / SUMMARY_FILE).write_text("\n".join(text) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--selecao", type=Path, default=None, help="arquivo de seleção congelada (leitura do teste)")
    parser.add_argument("--saida", type=Path, required=True, help="pasta nova para os resultados")
    parser.add_argument("--justificativa", default=None, help="obrigatória a partir da segunda leitura")
    parser.add_argument("--lote", type=int, default=None, help="tamanho do lote de origens por chamada")
    parser.add_argument("--threads", type=int, default=TORCH_THREADS,
                        help="threads de CPU do torch, como no treino (só com redes)")
    parser.add_argument("--recalcular", type=Path, default=None, metavar="PASTA",
                        help="refaz as saídas de uma leitura anterior a partir do seu estado-apos-simulacao.pkl, "
                             "sem abrir o teste nem gravar uso")
    args = parser.parse_args(argv)
    if args.recalcular is not None:
        if args.selecao is not None or args.justificativa is not None:
            parser.error("--recalcular não lê o teste: não combine com --selecao nem com --justificativa.")
        out = recompute(args.recalcular, args.saida)
    elif args.selecao is None:
        parser.error("informe --selecao (leitura do teste) ou --recalcular (refazer as saídas de uma leitura).")
    else:
        out = run(args.selecao, args.saida, args.justificativa, args.lote, threads=args.threads)
    print(f"Resultados em {out.resolve()}")
    return out


if __name__ == "__main__":
    main()
