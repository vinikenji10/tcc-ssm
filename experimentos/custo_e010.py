"""E010 (custo computacional) do pré-registro da A3: tempos de escolha e de ajuste por família.

Dois subcomandos:

`registros` lê as pastas de saída de um cenário (tradicionais, Mamba-3, GRU) e grava `custo-registros.json` e
`custo-registros.md` numa pasta nova. Só lê `execucao.json`, `selecao-validacao.json` e os `treino.json` das redes;
não abre dados, modelos nem nenhuma pasta `teste-final/`. Calcula as razões Mamba-3/tradicional, com as duas leituras
do tempo (relógio e tempo somado), e diz se cada razão atinge 100. Não decide H2: H2 também exige o RMSE do teste.

`medir` é a medição dedicada, para rodar com a GPU livre: tempo de reajuste do candidato escolhido de cada família
tradicional (CPU) e tempo de simulação de 50 passos por origem, em lote, de cada família (tradicionais na CPU; redes
na CPU e em `cuda`, a partir dos `modelo.pt`), com repetições e mediana. Usa só `dados-desenvolvimento.npz`.

Exemplos:
    python experimentos/custo_e010.py registros --tradicionais resultados/e005-tradicionais-v1 \\
        --mamba3 resultados/e005-mamba3-v1 --gru resultados/e005-gru-v1 --saida resultados/e010-registros-e005-v1
    python experimentos/custo_e010.py medir --dados resultados/e005-dados-v1 --tradicionais ... --mamba3 ... --gru ... \\
        --dispositivos cpu,cuda --saida resultados/e010-medicoes-e005-v1
"""
from __future__ import annotations

import argparse
import os
import platform
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from time import perf_counter

import numpy as np

from protocolo_v2 import (evaluation_settings, load_development, now_iso, read_json, rollout_windows,
                          simulate_checked, write_json)

REGISTROS_FORMAT = "tcc-ssm/custo-registros/v1"
MEDICOES_FORMAT = "tcc-ssm/custo-medicoes/v1"
LIMIAR = 100.0   # H2: "custo de ajuste ao menos 100 vezes menor"
TRADITIONAL_FAMILIES = ("arx", "narx_completo", "frols", "narx_se")
TRADITIONAL_LABELS = {"arx": "ARX", "narx_completo": "NARX completo", "frols": "FROLS", "narx_se": "NARX-SE"}
NETWORKS = ("mamba3", "gru")
NETWORK_LABELS = {"mamba3": "Mamba-3", "gru": "GRU"}
PROTECTED = "teste-final"


# ---------------------------------------------------------------------------------------------------
# Leitura segura

def guarded(path):
    """Recusa qualquer caminho dentro de uma pasta `teste-final/`: este script nunca lê o teste final."""
    path = Path(path)
    if any(part.lower() == PROTECTED for part in path.parts):
        raise ValueError(f"{path}: este script não lê nada dentro de '{PROTECTED}/'.")
    return path


def read_guarded(path):
    return read_json(guarded(path))


def parse_time(text):
    return datetime.fromisoformat(text)


def median_or_none(values):
    values = [v for v in values if v is not None]
    return float(statistics.median(values)) if values else None


def fmt(value, digits=1):
    """Número no formato brasileiro (vírgula decimal); `—` para ausente."""
    if value is None:
        return "—"
    return f"{value:,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def duration(seconds):
    if seconds is None:
        return "—"
    if seconds < 1:
        return f"{seconds * 1000:.2f} ms".replace(".", ",")
    if seconds >= 3600:
        return f"{seconds / 3600:.2f} h".replace(".", ",")
    if seconds >= 120:
        return f"{seconds / 60:.1f} min".replace(".", ",")
    return f"{seconds:.2f} s".replace(".", ",")


# ---------------------------------------------------------------------------------------------------
# `registros`: tradicionais

def read_traditional(root):
    root = guarded(root)
    execution = read_guarded(root / "execucao.json")
    selection = read_guarded(root / "selecao-validacao.json")
    warnings = []
    if execution.get("status") != "concluido":
        warnings.append(f"tradicionais: status da execução é '{execution.get('status')}', não 'concluido'.")
    total = execution.get("total_relogio_s")
    if total is None and execution.get("inicio") and execution.get("fim"):
        total = (parse_time(execution["fim"]) - parse_time(execution["inicio"])).total_seconds()
    if execution.get("modo") == "smoke" or selection.get("modo") == "smoke":
        warnings.append("tradicionais: execução em modo smoke; não usar como resultado.")
    families = {}
    for family in TRADITIONAL_FAMILIES:
        record = (selection.get("familias") or {}).get(family)
        if record is None:
            continue
        timing = record.get("tempo")
        chosen = record.get("escolhido")
        families[family] = {
            "familia": family, "tipo": "tradicional", "dispositivo": "cpu",
            "falhou": bool(record.get("falhou")),
            "candidatos": len(record.get("candidatos") or []),
            "descartados": (record.get("selecao") or {}).get("descartados"),
            "tarefas": None if timing is None else timing["tarefas"],
            "relogio_familia_s": None if timing is None else timing["segundos_relogio_do_primeiro_inicio_ao_ultimo_fim"],
            "somado_s": None if timing is None else timing["segundos_somados"],
            "maior_tarefa_s": None if timing is None else timing["maior_tarefa_s"],
            "paralelismo": {"processos": execution.get("processos"),
                            "threads_blas_por_processo": execution.get("threads_blas_por_processo"),
                            "nota": "processos compartilhados por todas as famílias, na mesma fila de tarefas"},
            "escolhido": None if chosen is None else {"modelo": chosen["modelo"], "variante": chosen["variante"],
                                                      "nota_validacao_m": chosen["score"],
                                                      "parametros": chosen["parameters"]},
            "origem": {"relogio_familia_s": "selecao-validacao.json: familias.<f>.tempo."
                                            "segundos_relogio_do_primeiro_inicio_ao_ultimo_fim",
                       "somado_s": "selecao-validacao.json: familias.<f>.tempo.segundos_somados"}}
        if record.get("falhou"):
            warnings.append(f"tradicionais: a família {family} falhou ({record.get('motivo')}).")
    somados = [f["somado_s"] for f in families.values() if f["somado_s"] is not None]
    return {
        "pasta": str(root), "cenario": selection.get("cenario"), "modo": selection.get("modo"),
        "desenvolvimento_sha256": (selection.get("dados") or {}).get("desenvolvimento_sha256"),
        "inicio": execution.get("inicio"), "fim": execution.get("fim"), "relogio_s": total,
        "somado_s": float(sum(somados)) if somados else None, "tarefas": execution.get("tarefas"),
        "processos": execution.get("processos"), "threads_blas_por_processo": execution.get("threads_blas_por_processo"),
        "python": execution.get("python"), "numpy": execution.get("numpy"), "scipy": execution.get("scipy"),
        "plataforma": execution.get("platform"), "dispositivo": "cpu",
        "melhor_tradicional_registrado": selection.get("melhor_tradicional"),
        "familias": families,
        "origem": {"relogio_s": "execucao.json: total_relogio_s (do início ao fim da execução, todas as famílias, "
                                "com carga dos dados, grade, borda e validação)",
                   "somado_s": "soma de selecao-validacao.json: familias.<f>.tempo.segundos_somados"},
    }, warnings


def resolve_best_family(name, families):
    """`melhor_tradicional` pode vir com sufixo (`narx_se_treino2`); acha a família pelo prefixo mais longo."""
    if name is None:
        return None
    matches = [f for f in TRADITIONAL_FAMILIES if name == f or name.startswith(f + "_")]
    return max(matches, key=len) if matches else None


# ---------------------------------------------------------------------------------------------------
# `registros`: redes

def stage_records(selection):
    """Registros de sementes por etapa: `candidatos` (etapa 1) e `etapa_2` (inclui tentativas descartadas)."""
    stage_one = [(c["rotulo"], s) for c in selection.get("candidatos") or [] for s in c["sementes"]]
    stage_two = [(c["rotulo"], s) for c in selection.get("etapa_2") or [] for s in c["sementes"]]
    return stage_one, stage_two


def completion_time(root, seed_record):
    """`concluido_em` do `treino.json` da semente (o caminho vem do campo `modelo` da seleção)."""
    model = seed_record.get("modelo")
    if not model:
        return None
    path = guarded(root / Path(model).parent / "treino.json")
    if not path.exists():
        return None
    return parse_time(read_json(path)["concluido_em"])


def read_network(root, name):
    root = guarded(root)
    execution = read_guarded(root / "execucao.json")
    selection = read_guarded(root / "selecao-validacao.json")
    warnings = []
    if execution.get("status") != "concluido":
        warnings.append(f"{name}: status da execução é '{execution.get('status')}', não 'concluido'.")
    if execution.get("smoke") or selection.get("smoke"):
        warnings.append(f"{name}: execução smoke; não usar como resultado.")
    invocations = execution.get("invocacoes") or []
    relogio = float(sum(i["segundos"] for i in invocations)) if invocations else None
    # `inicio_fim` é o instante em que a invocação gravou o registro, isto é, o fim dela.
    ends = [parse_time(i["inicio_fim"]) for i in invocations]
    begins = [e.timestamp() - i["segundos"] for e, i in zip(ends, invocations)]
    span = (max(e.timestamp() for e in ends) - min(begins)) if invocations else None
    one_shot = len(invocations) == 1
    if len(invocations) > 1:
        warnings.append(f"{name}: execução retomada ({len(invocations)} invocações); o relógio é a soma delas, sem as "
                        "pausas, e o relógio por etapa não é estimado.")
    stage_one, stage_two = stage_records(selection)

    def summed(records):
        return float(sum(s["segundos_total"] for _, s in records))

    def wall_until(records):
        """Do início da invocação até o `concluido_em` do último treino do conjunto (só com uma invocação)."""
        if not one_shot or not records:
            return None
        finished = [completion_time(root, s) for _, s in records]
        if any(f is None for f in finished):
            return None
        return float(max(f.timestamp() for f in finished) - begins[0])

    wall_one = wall_until(stage_one)
    wall_both = wall_until(stage_one + stage_two) if stage_two else wall_one
    chosen = selection.get("escolhida")
    chosen_seeds = [s for label, s in stage_one + stage_two if label == chosen]
    trainings = execution.get("treinos") or []
    somado = execution.get("segundos_gpu_somados")
    environment = execution.get("ambiente") or {}
    return {
        "pasta": str(root), "familia": name, "tipo": "rede", "modo": execution.get("modo"),
        "smoke": bool(execution.get("smoke")),
        "desenvolvimento_sha256": (execution.get("dados") or {}).get("desenvolvimento_sha256"),
        "dispositivo": environment.get("dispositivo"), "gpu": environment.get("gpu"),
        "torch": environment.get("torch"), "cuda": environment.get("cuda"), "python": environment.get("python"),
        "plataforma": environment.get("platform"),
        "invocacoes": len(invocations), "relogio_s": relogio, "relogio_primeiro_inicio_ao_ultimo_fim_s": span,
        "somado_s": None if somado is None else float(somado),
        "treinos": len(trainings),
        "treinos_etapa_1": len(stage_one), "treinos_etapa_2": len(stage_two),
        "candidatos": len(selection.get("candidatos") or []),
        "etapa_1": {"somado_s": summed(stage_one) if stage_one else None, "relogio_estimado_s": wall_one},
        "etapa_2": {"somado_s": summed(stage_two) if stage_two else None},
        "etapas_1_2": {"somado_s": summed(stage_one + stage_two) if stage_one else None,
                       "relogio_estimado_s": wall_both},
        "treino_mediano_s": median_or_none([t["segundos_total"] for t in trainings]),
        "treino_escolhida_mediano_s": median_or_none([s["segundos_total"] for s in chosen_seeds]),
        "escolhida": chosen,
        "paralelismo": {"treinos_ao_mesmo_tempo": sorted({i.get("paralelo") for i in invocations}),
                        "threads_por_treino": sorted({i.get("threads") for i in invocations})},
        "origem": {
            "relogio_s": "execucao.json: soma de invocacoes[].segundos (relógio de cada invocação do executor, da "
                         "leitura dos dados à gravação da seleção, sem pausas entre invocações)",
            "relogio_primeiro_inicio_ao_ultimo_fim_s": "execucao.json: de (invocacoes[0].inicio_fim - segundos) até "
                                                       "o maior invocacoes[].inicio_fim",
            "somado_s": "execucao.json: segundos_gpu_somados (soma de segundos_total de todos os treinos; com "
                        "treinos simultâneos, cada um em tempo de parede)",
            "etapa_1.somado_s": "selecao-validacao.json: soma de candidatos[].sementes[].segundos_total",
            "etapa_2.somado_s": "selecao-validacao.json: soma de etapa_2[].sementes[].segundos_total",
            "relogio_estimado_s": "do início da invocação (inicio_fim - segundos) até o maior concluido_em de "
                                  "treinos/<config>/semente<k>/treino.json do conjunto de treinos da etapa; "
                                  "estimativa, só com uma invocação"}}, warnings


# ---------------------------------------------------------------------------------------------------
# Razões

def ratio_entry(numerator, denominator):
    ratio = None
    if numerator is not None and denominator is not None and denominator > 0:
        ratio = float(numerator / denominator)
    return {"numerador_s": numerator, "denominador_s": denominator, "razao": ratio,
            "atinge_100": None if ratio is None else bool(ratio >= LIMIAR)}


def network_numerators(network):
    return {"completo": network["relogio_s"], "etapas_1_2": network["etapas_1_2"]["relogio_estimado_s"],
            "etapa_1": network["etapa_1"]["relogio_estimado_s"]}, \
           {"completo": network["somado_s"], "etapas_1_2": network["etapas_1_2"]["somado_s"],
            "etapa_1": network["etapa_1"]["somado_s"]}


def traditional_denominators(traditional, best):
    """Denominadores por leitura: relógio e tempo somado, para o conjunto e para cada família."""
    wall = {"todas_as_tradicionais": traditional["relogio_s"]}
    summed = {"todas_as_tradicionais": traditional["somado_s"]}
    for family, record in traditional["familias"].items():
        wall[family] = record["relogio_familia_s"]
        summed[family] = record["somado_s"]
    return wall, summed


def compute_ratios(networks, traditional, best):
    result = {}
    wall_den, sum_den = traditional_denominators(traditional, best)
    for name, network in networks.items():
        wall_num, sum_num = network_numerators(network)
        matrix = {"relogio": {}, "somado": {}}
        for reading, numerators, denominators in (("relogio", wall_num, wall_den), ("somado", sum_num, sum_den)):
            for den_name, den in denominators.items():
                matrix[reading][den_name] = {num_name: ratio_entry(num, den) for num_name, num in numerators.items()}
        result[name] = matrix
    return result


def h2_cost_block(ratios, best):
    """Resumo do custo de H2: Mamba-3, relógio do procedimento completo, contra as duas leituras do denominador."""
    if "mamba3" not in ratios:
        return None
    matrix = ratios["mamba3"]["relogio"]
    block = {"rede": "mamba3", "leitura_do_pre_registro": "relogio",
             "numerador": "relogio_s do Mamba-3 (procedimento completo: etapas 1 e 2)",
             "contra_todas_as_tradicionais": matrix["todas_as_tradicionais"]["completo"],
             "contra_a_familia_do_melhor_tradicional": None if best is None else matrix[best]["completo"],
             "melhor_tradicional": best,
             "nota": "Parte do custo de H2. H2 também exige o RMSE do teste (rede − tradicional acima de zero), "
                     "que este script não lê."}
    verdicts = [block["contra_todas_as_tradicionais"]["atinge_100"]]
    if block["contra_a_familia_do_melhor_tradicional"] is not None:
        verdicts.append(block["contra_a_familia_do_melhor_tradicional"]["atinge_100"])
    block["atinge_100_nas_duas_leituras_do_denominador"] = None if None in verdicts else bool(all(verdicts))
    block["atinge_100_em_alguma"] = None if None in verdicts else bool(any(verdicts))
    return block


# ---------------------------------------------------------------------------------------------------
# `registros`: texto

def ratio_cell(entry):
    if entry["razao"] is None:
        return "—"
    return f"{fmt(entry['razao'], 1)} ({'sim' if entry['atinge_100'] else 'não'})"


def registros_markdown(report):
    lines = ["# Custo computacional (E010): registros de execução", ""]
    lines.append(f"Gerado em {report['criado_em']}. Cenário: {report['cenario'] or 'não informado'}.")
    lines.append("")
    if report["avisos"]:
        lines += ["## Avisos", ""] + [f"- {w}" for w in report["avisos"]] + [""]
    lines += [
        "## Leitura do pré-registro",
        "",
        "H2 mede o custo pelo **tempo de relógio do procedimento completo de escolha da família (grade e "
        "validação), no mesmo PC, redes na GPU e tradicionais na CPU**. Esta é a leitura \"relógio\". Como os "
        "tradicionais rodam em vários processos ao mesmo tempo e as redes em até 3 treinos ao mesmo tempo, o "
        "relógio não é igual ao tempo somado das tarefas; as duas leituras são relatadas, e só a do relógio é a do "
        "pré-registro. Este arquivo não decide H2: falta o RMSE do teste.", ""]
    trad = report.get("tradicionais")
    if trad:
        lines += ["## Tradicionais (CPU)", "",
                  f"Execução inteira: relógio {duration(trad['relogio_s'])} ({fmt(trad['relogio_s'], 1)} s), "
                  f"{trad['processos']} processos x {trad['threads_blas_por_processo']} threads de BLAS, "
                  f"{trad['tarefas']} tarefas, tempo somado das famílias {duration(trad['somado_s'])}.", "",
                  "| Família | Candidatos | Tarefas | Relógio da família | Tempo somado das tarefas | Maior tarefa |",
                  "|---|---:|---:|---:|---:|---:|"]
        for family, rec in trad["familias"].items():
            mark = " (melhor)" if family == report.get("melhor_tradicional") else ""
            lines.append(f"| {TRADITIONAL_LABELS[family]}{mark} | {rec['candidatos']} | {fmt(rec['tarefas'], 0)} | "
                         f"{duration(rec['relogio_familia_s'])} | {duration(rec['somado_s'])} | "
                         f"{duration(rec['maior_tarefa_s'])} |")
        lines += ["", "O relógio da família vai do primeiro início ao último fim das suas tarefas; as famílias "
                      "dividem os mesmos processos e se sobrepõem no tempo, então esses relógios não se somam "
                      f"(melhor tradicional: {report.get('melhor_tradicional') or 'não identificado'}).", ""]
    if report["redes"]:
        lines += ["## Redes (GPU)", "",
                  "| Rede | Treinos (etapa 1 + 2) | Relógio completo | Relógio até a etapa 1 (estim.) | "
                  "Relógio até a etapa 2 (estim.) | Tempo somado dos treinos | Treinos ao mesmo tempo | Dispositivo |",
                  "|---|---:|---:|---:|---:|---:|---:|---|"]
        for name, net in report["redes"].items():
            lines.append(f"| {NETWORK_LABELS[name]} | {net['treinos']} ({net['treinos_etapa_1']} + "
                         f"{net['treinos_etapa_2']}) | {duration(net['relogio_s'])} | "
                         f"{duration(net['etapa_1']['relogio_estimado_s'])} | "
                         f"{duration(net['etapas_1_2']['relogio_estimado_s'])} | {duration(net['somado_s'])} | "
                         f"{', '.join(str(p) for p in net['paralelismo']['treinos_ao_mesmo_tempo'])} | "
                         f"{net['dispositivo']} ({net['gpu'] or 'sem GPU'}) |")
        lines += ["", "O tempo somado é a soma dos `segundos_total` de todos os treinos; com treinos simultâneos na "
                      "mesma GPU, cada um conta o seu tempo de parede, e a soma passa do tempo de GPU exclusivo. "
                      "O relógio por etapa é estimado pelos carimbos `concluido_em` (só com uma invocação).", ""]
    for name, matrix in report["razoes"].items():
        for reading, title in (("relogio", "relógio (leitura do pré-registro)"), ("somado", "tempo somado")):
            lines += [f"## Razões {NETWORK_LABELS[name]} / tradicional: {title}", "",
                      "Cada célula: razão (atinge 100? sim/não). Colunas: o tempo da rede considerado.", "",
                      "| Denominador (tradicional) | Rede completa | Etapas 1 e 2 | Só etapa 1 |", "|---|---:|---:|---:|"]
            for den_name, cells in matrix[reading].items():
                label = "Todas as famílias tradicionais" if den_name == "todas_as_tradicionais" else \
                    TRADITIONAL_LABELS[den_name] + (" (melhor)" if den_name == report.get("melhor_tradicional") else "")
                lines.append(f"| {label} | {ratio_cell(cells['completo'])} | {ratio_cell(cells['etapas_1_2'])} | "
                             f"{ratio_cell(cells['etapa_1'])} |")
            lines.append("")
    h2 = report.get("h2_custo")
    if h2:
        lines += ["## Parte do custo de H2 (Mamba-3, relógio do procedimento completo)", ""]
        for key, label in (("contra_todas_as_tradicionais", "contra todas as famílias tradicionais"),
                           ("contra_a_familia_do_melhor_tradicional", "contra a família do melhor tradicional")):
            entry = h2[key]
            if entry is not None:
                lines.append(f"- {label}: razão {fmt(entry['razao'], 1)}; "
                             f"{'atinge' if entry['atinge_100'] else 'não atinge'} 100.")
        lines += ["", h2["nota"], ""]
    lines += ["## Origem dos campos", ""]
    if trad:
        lines += [f"- Tradicionais, relógio da execução: {trad['origem']['relogio_s']}.",
                  f"- Tradicionais, relógio da família: {next(iter(trad['familias'].values()))['origem']['relogio_familia_s']}.",
                  f"- Tradicionais, tempo somado: {next(iter(trad['familias'].values()))['origem']['somado_s']}."]
    for name, net in report["redes"].items():
        for key, text in net["origem"].items():
            lines.append(f"- {NETWORK_LABELS[name]}, {key}: {text}.")
    lines.append("")
    return "\n".join(lines)


def registros(args):
    out = Path(args.saida)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha uma pasta nova para preservar os registros.")
    if args.tradicionais is None and args.mamba3 is None and args.gru is None:
        raise ValueError("Informe ao menos uma pasta de saída (--tradicionais, --mamba3, --gru).")
    warnings = []
    trad = None
    if args.tradicionais:
        trad, w = read_traditional(Path(args.tradicionais))
        warnings += w
    networks = {}
    for name in NETWORKS:
        root = getattr(args, name)
        if root:
            networks[name], w = read_network(Path(root), name)
            warnings += w
    hashes = {k: v for k, v in [("tradicionais", trad and trad["desenvolvimento_sha256"])] +
              [(n, r["desenvolvimento_sha256"]) for n, r in networks.items()] if v}
    if len(set(hashes.values())) > 1:
        warnings.append(f"As pastas não usam os mesmos dados de desenvolvimento: {hashes}.")
    best = None
    if trad:
        registered = trad["melhor_tradicional_registrado"]
        if args.selecao:
            frozen = read_guarded(Path(args.selecao))
            from_selection = frozen.get("melhor_tradicional")
            if from_selection != registered:
                warnings.append(f"melhor tradicional da seleção congelada ({from_selection}) difere do registrado "
                                f"nos tradicionais ({registered}); vale a seleção congelada.")
            chosen_name, source = from_selection, f"{args.selecao}: melhor_tradicional"
        else:
            chosen_name, source = registered, "tradicionais/selecao-validacao.json: melhor_tradicional"
        best = resolve_best_family(chosen_name, trad["familias"])
        if best is None:
            warnings.append(f"Não foi possível identificar a família do melhor tradicional ({chosen_name!r}).")
        trad["melhor_tradicional_fonte"] = source
    ratios = compute_ratios(networks, trad, best) if trad and networks else {}
    report = {
        "formato": REGISTROS_FORMAT, "criado_em": now_iso(), "cenario": args.cenario or (trad and trad["cenario"]),
        "entradas": {"tradicionais": args.tradicionais and str(args.tradicionais),
                     "mamba3": args.mamba3 and str(args.mamba3), "gru": args.gru and str(args.gru),
                     "selecao": args.selecao and str(args.selecao)},
        "avisos": warnings,
        "definicao_do_custo": {
            "leitura_do_pre_registro": "relogio",
            "relogio": "tempo de relógio do procedimento completo de escolha da família, do início ao fim da execução",
            "somado": "soma dos tempos das tarefas (tradicionais: segundos de cada tarefa; redes: segundos_total de "
                      "cada treino)",
            "regra_dos_100": "razão rede/tradicional >= 100 (\"ao menos 100 vezes menor\")",
            "h2": "este arquivo informa só o custo; H2 também exige o RMSE do teste, que não é lido aqui"},
        "melhor_tradicional": best, "tradicionais": trad, "redes": networks, "razoes": ratios,
        "h2_custo": h2_cost_block(ratios, best) if ratios else None}
    out.mkdir(parents=True)
    write_json(out / "custo-registros.json", report)
    (out / "custo-registros.md").write_text(registros_markdown(report), encoding="utf-8")
    return out, report


# ---------------------------------------------------------------------------------------------------
# `medir`

def cpu_load_percent(interval=0.5):
    """Uso de CPU do sistema inteiro durante `interval` segundos (Windows: GetSystemTimes; senão, load average)."""
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            class FileTime(ctypes.Structure):
                _fields_ = [("low", wintypes.DWORD), ("high", wintypes.DWORD)]

            def read():
                idle, kernel, user = FileTime(), FileTime(), FileTime()
                if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel),
                                                             ctypes.byref(user)):
                    raise OSError("GetSystemTimes falhou")
                return [(t.high << 32) | t.low for t in (idle, kernel, user)]

            before = read()
            time.sleep(interval)
            after = read()
            idle = after[0] - before[0]
            total = (after[1] - before[1]) + (after[2] - before[2])   # o tempo do núcleo inclui o ocioso
            return None if total <= 0 else float(100.0 * (1.0 - idle / total))
        return float(os.getloadavg()[0] / (os.cpu_count() or 1) * 100.0)
    except Exception:
        return None


def gpu_load():
    """Uso e memória da GPU por `nvidia-smi` (só consulta; não usa a GPU para computar)."""
    try:
        text = subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,memory.total",
                               "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20,
                              check=True).stdout.strip().splitlines()
        rows = []
        for line in text:
            name, util, used, total = [p.strip() for p in line.split(",")]
            rows.append({"gpu": name, "utilizacao_percentual": float(util), "memoria_usada_MiB": float(used),
                         "memoria_total_MiB": float(total)})
        return rows
    except Exception:
        return None


def load_snapshot(with_gpu):
    snapshot = {"quando": now_iso(), "cpu_percentual": cpu_load_percent()}
    if with_gpu:
        snapshot["gpu"] = gpu_load()
    return snapshot


def environment_info(torch_module):
    info = {"python": sys.version, "plataforma": platform.platform(), "processador": platform.processor(),
            "cpus_logicas": os.cpu_count(), "numpy": np.__version__,
            "variaveis_de_threads": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS",
                                                                    "OPENBLAS_NUM_THREADS", "CUDA_VISIBLE_DEVICES")}}
    try:
        import scipy
        info["scipy"] = scipy.__version__
    except Exception:
        pass
    if torch_module is not None:
        info.update(torch=torch_module.__version__, torch_threads=torch_module.get_num_threads(),
                    cuda_disponivel=bool(torch_module.cuda.is_available()), cuda=torch_module.version.cuda)
        if torch_module.cuda.is_available():
            info["gpu"] = torch_module.cuda.get_device_name(0)
    return info


def time_calls(function, repetitions, warmup=1, synchronize=None):
    """Tempos de `repetitions` chamadas (depois de `warmup` chamadas descartadas); mediana e extremos."""
    for _ in range(warmup):
        function()
    if synchronize:
        synchronize()
    seconds = []
    for _ in range(repetitions):
        start = perf_counter()
        function()
        if synchronize:
            synchronize()
        seconds.append(perf_counter() - start)
    return {"repeticoes": repetitions, "aquecimentos_descartados": warmup, "mediana_s": float(statistics.median(seconds)),
            "minimo_s": float(min(seconds)), "maximo_s": float(max(seconds)), "segundos": seconds}


def training_arrays(development, count):
    u, y = development["treino_u"], development["treino_y"]
    return (u, y) if count is None else (u[:count], y[:count])


def refit_callables(family, chosen, grid, root, development, count):
    """Funções que refazem o ajuste do candidato escolhido, na ordem em que o executor as chama.

    Devolve [(rótulo, função)] e uma função que devolve o modelo reajustado (para conferir contra o gravado).
    O reajuste inclui o que a escolha custou a esse candidato: no FROLS, o caminho de termos e o prefixo; no NARX-SE,
    o FROLS do ponto de partida e o refinamento (medidos em separado). A variante (`medido`/`janela`) não muda o ajuste.
    """
    import tradicionais_v2 as tv
    u, y = training_arrays(development, count)
    structure = chosen["estrutura"]
    state = {}

    def run_frols(order, degree, n_terms):
        spec = grid["frols"]
        path = tv.frols(u, y, order, degree, max_terms=spec["max_termos"], esr_tolerance=spec["tolerancia_esr"],
                        dependence_tolerance=spec["tolerancia_dependencia"])
        return tv.frols_prefix_model(path, n_terms)

    if family == "arx":
        def fit():
            state["model"] = tv.arx_model(u, y, structure["output_order"], structure["input_order"])
        return [("ajuste", fit)], state
    if family == "narx_completo":
        def fit():
            state["model"] = tv.narx_model(u, y, structure["order"], structure["degree"])
        return [("ajuste", fit)], state
    if family == "frols":
        def fit():
            state["model"] = run_frols(structure["dictionary_order"], structure["dictionary_degree"],
                                       structure["n_terms"])
        return [("ajuste", fit)], state
    if family == "narx_se":
        start_spec = read_guarded(root / structure["start_artifact"])
        start_structure = start_spec["structure"]

        def fit_start():
            state["start"] = run_frols(start_structure["dictionary_order"], start_structure["dictionary_degree"],
                                       start_structure["n_terms"])

        def fit_refine():
            state["model"], _ = tv.fit_simulation_error(state.get("start") or tv.model_from_dict(start_spec), u, y,
                                                        grid["narx_se"])
        return [("ponto_de_partida_frols", fit_start), ("refinamento_erro_de_simulacao", fit_refine)], state
    raise KeyError(family)


def measure_traditional(root, selection, development, settings, windows, args):
    import tradicionais_v2 as tv
    grid = selection["grade"]
    count = (selection.get("dados") or {}).get("trajetorias_treino")
    results = {}
    for family in TRADITIONAL_FAMILIES:
        record = (selection.get("familias") or {}).get(family)
        if not record or not record.get("escolhido"):
            continue
        chosen = record["escolhido"]
        stored = tv.model_from_dict(read_guarded(root / chosen["artefato"]))
        steps, state = refit_callables(family, chosen, grid, root, development, count)
        fit = {}
        for label, function in steps:
            fit[label] = time_calls(function, args.repeticoes_ajuste, warmup=0)
        total = float(sum(f["mediana_s"] for f in fit.values()))
        refit = state.get("model")
        difference = None
        if refit is not None and refit.coefficients.shape == stored.coefficients.shape:
            difference = float(np.max(np.abs(refit.coefficients - stored.coefficients))) if refit.coefficients.size else 0.0
        variant = chosen["variante"]
        adapter = tv.TraditionalAdapter(stored, variant, grid.get("estado_inicial") if variant == "janela" else None)
        simulation = time_calls(lambda: simulate_checked(adapter, *windows), args.repeticoes_simulacao,
                                warmup=args.aquecimentos)
        results[family] = {
            "familia": family, "modelo": chosen["modelo"], "variante": variant, "parametros": chosen["parameters"],
            "dispositivo": "cpu", "ajuste": {**fit, "total_mediana_s": total},
            "diferenca_max_coeficientes_contra_o_gravado": difference,
            "simulacao": {**simulation, "origens_por_chamada": int(len(windows[0])),
                          "horizonte_passos": int(windows[2].shape[1]),
                          "mediana_por_origem_s": simulation["mediana_s"] / len(windows[0])}}
    return results


def measure_network(name, root, selection, development, windows, devices, args, torch_module):
    import treino_neural_v2 as tn
    entry = selection.get("entrada_familia")
    if not entry:
        return {"familia": name, "erro": "seleção sem entrada de família (nenhuma configuração válida)"}
    member = entry["membros"][0]
    path = guarded(root / member["artefatos"]["modelo"])
    results = {"familia": name, "escolhida": selection.get("escolhida"), "semente": member.get("semente"),
               "modelo": member["artefatos"]["modelo"], "simulacao": {}}
    for device in devices:
        if device == "cuda" and not torch_module.cuda.is_available():
            results["simulacao"][device] = {"erro": "cuda indisponível"}
            continue
        model = tn.load_checkpoint(path, device=device, development=development)
        synchronize = (lambda: torch_module.cuda.synchronize()) if device == "cuda" else None
        before = load_snapshot(device == "cuda")
        timing = time_calls(lambda: simulate_checked(model, *windows), args.repeticoes_simulacao,
                            warmup=args.aquecimentos, synchronize=synchronize)
        after = load_snapshot(device == "cuda")
        results["simulacao"][device] = {**timing, "dispositivo": device, "parametros": int(model.parameters),
                                        "origens_por_chamada": int(len(windows[0])),
                                        "horizonte_passos": int(windows[2].shape[1]),
                                        "mediana_por_origem_s": timing["mediana_s"] / len(windows[0]),
                                        "carga_antes": before, "carga_depois": after}
    return results


def medicoes_markdown(report):
    lines = ["# Custo computacional (E010): medição dedicada", "",
             f"Gerado em {report['criado_em']}. Dados: `{report['dados']}` (só desenvolvimento; o teste final não é "
             "aberto).", ""]
    env = report["ambiente"]
    lines += [f"Ambiente: Python {env['python'].split()[0]}, NumPy {env['numpy']}, SciPy {env.get('scipy', '—')}, "
              f"PyTorch {env.get('torch', '—')}; threads: {env['variaveis_de_threads']}; "
              f"threads do PyTorch: {env.get('torch_threads', '—')}; GPU: {env.get('gpu', 'não usada')}.", "",
              f"Carga do sistema no início: CPU {fmt(report['carga_inicial']['cpu_percentual'], 1)} %"
              + (f"; GPU {report['carga_inicial'].get('gpu')}" if "gpu" in report["carga_inicial"] else "") + ".", ""]
    if report["tradicionais"]:
        lines += ["## Tradicionais: reajuste do candidato escolhido (CPU) e simulação",
                  "", f"Mediana de {report['repeticoes_ajuste']} reajustes e de {report['repeticoes_simulacao']} "
                      "simulações (depois de aquecimento).", "",
                  "| Família | Modelo | Ajuste (mediana) | Simulação do lote (mediana) | Por origem | Origens |",
                  "|---|---|---:|---:|---:|---:|"]
        for family, rec in report["tradicionais"].items():
            sim = rec["simulacao"]
            lines.append(f"| {TRADITIONAL_LABELS[family]} | {rec['modelo']} | {duration(rec['ajuste']['total_mediana_s'])} | "
                         f"{duration(sim['mediana_s'])} | {fmt(sim['mediana_por_origem_s'] * 1000, 3)} ms | "
                         f"{sim['origens_por_chamada']} |")
        lines.append("")
    if report["redes"]:
        lines += ["## Redes: simulação do lote", "",
                  "| Rede | Dispositivo | Simulação do lote (mediana) | Por origem | Origens |", "|---|---|---:|---:|---:|"]
        for name, rec in report["redes"].items():
            for device, sim in (rec.get("simulacao") or {}).items():
                if "erro" in sim:
                    lines.append(f"| {NETWORK_LABELS[name]} | {device} | {sim['erro']} | — | — |")
                    continue
                lines.append(f"| {NETWORK_LABELS[name]} | {device} | {duration(sim['mediana_s'])} | "
                             f"{fmt(sim['mediana_por_origem_s'] * 1000, 3)} ms | {sim['origens_por_chamada']} |")
        lines.append("")
    lines += ["O tempo de ajuste das redes é o de treino e vem dos registros (`registros`), não desta medição.", ""]
    return "\n".join(lines)


def medir(args):
    out = Path(args.saida)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha uma pasta nova para preservar as medições.")
    devices = [d.strip() for d in args.dispositivos.split(",") if d.strip()]
    if not devices or any(d not in ("cpu", "cuda") for d in devices):
        raise ValueError("--dispositivos aceita 'cpu' e 'cuda', separados por vírgula.")
    data_dir = guarded(Path(args.dados))
    development, _ = load_development(data_dir)   # só dados-desenvolvimento.npz; nunca `load_final_test`
    settings = evaluation_settings(read_json(data_dir / "config.json"))
    from experimento_linear import evaluation_origins
    origins = evaluation_origins(development["validacao_u"].shape[1], settings)
    windows = rollout_windows(development["validacao_u"], development["validacao_y"], origins, settings["history"],
                              settings["selection_horizon"])
    torch_module = None
    if any(getattr(args, n) for n in NETWORKS):
        import torch as torch_module
        if args.threads:
            torch_module.set_num_threads(args.threads)
    report = {"formato": MEDICOES_FORMAT, "criado_em": now_iso(), "dados": str(data_dir),
              "dispositivos": devices, "repeticoes_ajuste": args.repeticoes_ajuste,
              "repeticoes_simulacao": args.repeticoes_simulacao, "aquecimentos": args.aquecimentos,
              "lote": {"origens_por_trajetoria": int(len(origins)), "trajetorias": int(len(development["validacao_u"])),
                       "historico": int(settings["history"]), "horizonte_passos": int(settings["selection_horizon"])},
              "ambiente": environment_info(torch_module), "carga_inicial": load_snapshot("cuda" in devices),
              "tradicionais": {}, "redes": {}}
    if args.tradicionais:
        root = guarded(Path(args.tradicionais))
        selection = read_guarded(root / "selecao-validacao.json")
        report["tradicionais"] = measure_traditional(root, selection, development, settings, windows, args)
    for name in NETWORKS:
        root = getattr(args, name)
        if root:
            root = guarded(Path(root))
            report["redes"][name] = measure_network(name, root, read_guarded(root / "selecao-validacao.json"),
                                                    development, windows, devices, args, torch_module)
    report["carga_final"] = load_snapshot("cuda" in devices)
    report["definicao"] = {
        "ajuste_tradicional": "tempo de relógio (perf_counter) do reajuste do candidato escolhido, na CPU, com os "
                              "dados de treino do desenvolvimento; FROLS inclui o caminho de termos; NARX-SE soma o "
                              "FROLS do ponto de partida e o refinamento",
        "simulacao": "tempo de relógio de uma chamada `simulate_checked` com todas as origens de validação em um só "
                     "lote (50 passos por origem, histórico de medições do protocolo), mediana das repetições",
        "redes_na_gpu": "inclui a cópia dos dados para a GPU e de volta, com sincronização"}
    out.mkdir(parents=True)
    write_json(out / "custo-medicoes.json", report)
    (out / "custo-medicoes.md").write_text(medicoes_markdown(report), encoding="utf-8")
    return out, report


# ---------------------------------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="comando", required=True)
    reg = commands.add_parser("registros", help="custo a partir dos registros de execução (sem treinar nem medir)")
    reg.add_argument("--tradicionais", type=Path, help="saída de experimento_tradicionais_v2.py")
    reg.add_argument("--mamba3", type=Path, help="saída de experimento_neural_v2.py --familia mamba3")
    reg.add_argument("--gru", type=Path, help="saída de experimento_neural_v2.py --familia gru")
    reg.add_argument("--selecao", type=Path, help="seleção congelada (melhor_tradicional); senão, a dos tradicionais")
    reg.add_argument("--cenario", help="rótulo do cenário (padrão: o da seleção dos tradicionais)")
    reg.add_argument("--saida", type=Path, required=True, help="pasta nova")
    med = commands.add_parser("medir", help="medição dedicada de ajuste e simulação (rodar com a GPU livre)")
    med.add_argument("--dados", type=Path, required=True, help="pasta de dados do cenário (só o desenvolvimento é lido)")
    med.add_argument("--tradicionais", type=Path, help="saída dos tradicionais (modelo escolhido e grade)")
    med.add_argument("--mamba3", type=Path)
    med.add_argument("--gru", type=Path)
    med.add_argument("--dispositivos", default="cpu", help="para as redes: cpu, cuda ou cpu,cuda (padrão: cpu)")
    med.add_argument("--repeticoes-ajuste", type=int, default=3)
    med.add_argument("--repeticoes-simulacao", type=int, default=5)
    med.add_argument("--aquecimentos", type=int, default=1, help="chamadas de simulação descartadas antes de medir")
    med.add_argument("--threads", type=int, default=None, help="threads do PyTorch (exporte OMP_NUM_THREADS também)")
    med.add_argument("--saida", type=Path, required=True, help="pasta nova")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.comando == "medir" and (args.repeticoes_ajuste < 1 or args.repeticoes_simulacao < 1 or args.aquecimentos < 0):
        parser.error("as repetições precisam ser pelo menos 1 e os aquecimentos, pelo menos 0.")
    out, _ = (registros if args.comando == "registros" else medir)(args)
    print(f"Gravado em {Path(out).resolve()}")
    return out


if __name__ == "__main__":
    main()
