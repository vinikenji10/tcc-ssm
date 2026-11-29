"""Figuras e tabelas do relatório final (A3), a partir de arquivos já gravados pelos ensaios E005 a E010.

Só RECARREGA arquivos: não treina, não simula modelos, não importa o protocolo e nunca abre `teste-final/`
(qualquer caminho que passe por uma pasta com esse nome é recusado). O que se lê, por cenário:

- `trad`: pasta do executor dos tradicionais (`selecao-validacao.json`);
- `gru` e `mamba3`: pastas dos executores neurais (`selecao-validacao.json`, `treinos/<config>/semente<k>/`);
- `teste`: saída de `avaliar_teste_final.py` (`intervalos-bootstrap.json`, `h1.json`, `execucao.json` e, no E007,
  `camada-a.json` e `grupos-amplitude.json`; opcional `previsoes-teste-final.npz`).

Cenários: E005, E006, E007, E007 (camada B), E008a, E008b. Pastas ou arquivos ausentes viram aviso e o item é
pulado. As varreduras do E009 usam o teste do E006 (famílias `<família>_treino<n>`, varredura de dados) e uma
pasta de teste por ponto novo de ruído (`--ruido 0.005=pasta`; os pontos 0 e 0,02 vêm do E005 e do E006).

Uso (pastas por linha de comando ou por um JSON de mapa):

    python experimentos/figuras_relatorio_3.py \\
        --cenario E005 trad=... gru=... mamba3=... teste=... \\
        --cenario E006 trad=... gru=... mamba3=... teste=... \\
        --ruido 0.005=... --ruido 0.01=... --ruido 0.04=... --custo custo-registros.json
    python experimentos/figuras_relatorio_3.py --mapa mapa.json

Mapa (caminhos relativos valem a partir da pasta do próprio JSON):
    {"cenarios": {"E006": {"trad": "...", "gru": "...", "mamba3": "...", "teste": "..."}},
     "ruido": {"0.005": "pasta-do-teste"}, "custo": "custo-registros.json"}

Saídas: figuras em PDF e PNG (`--figuras`) e tabelas LaTeX com `booktabs` (`--tabelas`); padrão
`relatorio-3/figuras` e `relatorio-3/tabelas`. Nada é gravado se algum arquivo de saída já existir, a menos que
se passe `--sobrescrever`.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FINAL_TEST_DIR = "teste-final"
PREDICTIONS_FILE = "previsoes-teste-final.npz"
COST_FILE = "custo-registros.json"
HORIZON = 50

TRADITIONAL = ("arx", "narx_completo", "frols", "narx_se")
NETWORKS = ("gru", "mamba3")
FAMILY_ORDER = ("persistencia", *TRADITIONAL, *NETWORKS)
LABELS = {"persistencia": "Persistência", "arx": "ARX", "narx_completo": "NARX", "frols": "FROLS",
          "narx_se": "NARX-SE", "gru": "GRU", "mamba3": "Mamba-3"}
COLORS = {"persistencia": "#9CA3AF", "arx": "#3F72AF", "narx_completo": "#B91C1C", "frols": "#7C3AED",
          "narx_se": "#D97706", "gru": "#0E7490", "mamba3": "#059669"}
VERDICT_COLORS = {"a_menor": "#059669", "equivalentes": "#6B7280", "b_menor": "#B91C1C"}
VERDICT_TEXT = {"a_menor": "Mamba-3 melhor", "equivalentes": "equivalentes", "b_menor": "competidor melhor"}
SCENARIO_TITLES = {"E005": "E005: Duffing sem ruído", "E006": "E006: Duffing com ruído",
                   "E007": "E007: Silverbox (camada B)", "E008a": "E008a: saturação e atrito (APRBS)",
                   "E008b": "E008b: saturação e atrito (multisseno)"}
SCENARIO_ORDER = tuple(SCENARIO_TITLES)
CONFIRMATORY = ("E006", "E007", "E008a")
H1_SCENARIOS = ("E005", "E006", "E007", "E008a")
LAYER_A_TESTS = {"multisseno": "Multisseno", "flecha_completa": "Flecha completa",
                 "flecha_sem_extrapolacao": "Flecha sem extrapolação"}
DEFAULT_UNITS = {"signal": "m", "rmse_reported": "m", "report_factor": 1}
SCENARIO_UNITS = {"E007": {"signal": "V", "rmse_reported": "mV", "report_factor": 1000}}
SCENARIO_KEYS = ("trad", "gru", "mamba3", "teste")
DATA_SWEEP_POINTS = (2, 5, 10)
COST_RATIO = 100


# ---------------------------------------------------------------------------------------------------------------
# Leitura segura
# ---------------------------------------------------------------------------------------------------------------

class Report:
    """Avisos e itens gerados da execução."""

    def __init__(self, quiet=False):
        self.warnings, self.generated, self.quiet = [], [], quiet

    def warn(self, message):
        self.warnings.append(message)
        if not self.quiet:
            print(f"AVISO: {message}", file=sys.stderr)


def guard_final_test(path):
    """Recusa qualquer caminho que passe por `teste-final/`: este módulo nunca lê o teste final bruto."""
    if any(part.lower() == FINAL_TEST_DIR for part in Path(path).parts):
        raise ValueError(f"O caminho {path} passa por {FINAL_TEST_DIR}/, que este módulo nunca abre.")


def read_json(path, report, what):
    path = Path(path)
    guard_final_test(path)
    if not path.is_file():
        report.warn(f"{what}: arquivo ausente ({path}); item pulado.")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        report.warn(f"{what}: não foi possível ler {path} ({error}); item pulado.")
        return None


def finite(value):
    return value is not None and isinstance(value, (int, float)) and math.isfinite(value)


def ordered(names):
    known = [n for n in FAMILY_ORDER if n in names]
    return known + sorted(n for n in names if n not in FAMILY_ORDER)


def is_extra(name):
    """Família extra da varredura de dados do E009 (`gru_treino5`)."""
    return re.search(r"_treino\d+$", name) is not None


class Scenario:
    """Pastas de um cenário e leitura (com cache) dos arquivos gravados."""

    def __init__(self, name, paths, report):
        self.name, self.report, self._cache = name, report, {}
        self.paths = {key: Path(value) for key, value in paths.items() if key in SCENARIO_KEYS}
        for path in self.paths.values():
            guard_final_test(path)
        units = {**DEFAULT_UNITS, **SCENARIO_UNITS.get(name, {})}
        execution = self.test_json("execucao.json", quiet=True)
        if execution and execution.get("units"):
            units = {**units, **execution["units"]}
        self.unit, self.factor = units["rmse_reported"], units["report_factor"]

    @property
    def title(self):
        return SCENARIO_TITLES.get(self.name, self.name)

    def json(self, key, filename, quiet=False):
        if key not in self.paths:
            return None
        cache_key = (key, filename)
        if cache_key not in self._cache:
            path = self.paths[key] / filename
            if quiet and not path.is_file():
                self._cache[cache_key] = None
            else:
                self._cache[cache_key] = read_json(path, self.report, f"{self.name}/{key}/{filename}")
        return self._cache[cache_key]

    def test_json(self, filename, quiet=False):
        return self.json("teste", filename, quiet)

    def intervals(self, target="medida", horizon=HORIZON, kind="trajectory"):
        data = self.test_json("intervalos-bootstrap.json")
        return None if data is None else data.get("intervals", {}).get(f"{target}/{kind}/{horizon}")

    def h3(self):
        data = self.test_json("intervalos-bootstrap.json")
        return None if data is None else data.get("h3")

    def horizons(self):
        data = self.test_json("intervalos-bootstrap.json") or {}
        found = {int(m.group(1)) for key in data.get("intervals", {})
                 if (m := re.fullmatch(r"medida/trajectory/(\d+)", key))}
        return sorted(found)

    def network_dir(self, family):
        return self.paths.get(family)

    def base_families(self, block):
        return ordered([n for n in block["families"] if not is_extra(n)])

    def pre_registered(self):
        """Comparações da rede contra os competidores: do bloco H3 se existir, senão as pré-registradas do
        intervalo de 95 %. Devolve (comparações, confiança, confirmatório) ou None."""
        h3 = self.h3()
        if h3 and h3.get("comparisons"):
            network = h3.get("network", "mamba3")
            return ([c for c in h3["comparisons"] if c["a"] == network], h3.get("confidence", 0.95),
                    bool(h3.get("confirmatory", True)) and self.name in CONFIRMATORY)
        block = self.intervals()
        if block:
            found = [c for c in block["comparisons"] if c.get("pre_registrada") and c["a"] == "mamba3"]
            if found:
                return found, 0.95, self.name in CONFIRMATORY
        return None

    def best_traditional(self):
        data = self.json("trad", "selecao-validacao.json", quiet=True)
        if data and data.get("melhor_tradicional"):
            return data["melhor_tradicional"]
        found = self.pre_registered()
        if found:
            others = [c["b"] for c in found[0] if c["b"] in TRADITIONAL]
            return others[0] if others else None
        return None


# ---------------------------------------------------------------------------------------------------------------
# Saída: tudo em memória, gravado de uma vez só se nenhum arquivo for sobrescrito sem pedido
# ---------------------------------------------------------------------------------------------------------------

class Output:
    def __init__(self, figures_dir, tables_dir):
        self.figures_dir, self.tables_dir, self.files = Path(figures_dir), Path(tables_dir), {}

    def add_figure(self, fig, stem):
        import matplotlib.pyplot as plt
        for extension in ("pdf", "png"):
            buffer = io.BytesIO()
            fig.savefig(buffer, format=extension)
            self.files[self.figures_dir / f"{stem}.{extension}"] = buffer.getvalue()
        plt.close(fig)

    def add_table(self, text, stem):
        self.files[self.tables_dir / f"{stem}.tex"] = text.encode("utf-8")

    def write(self, overwrite=False):
        existing = sorted(str(p) for p in self.files if p.exists())
        if existing and not overwrite:
            raise FileExistsError("Arquivos de saída já existem (use --sobrescrever): " + "; ".join(existing[:5])
                                  + ("; ..." if len(existing) > 5 else ""))
        for path, content in self.files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        return sorted(self.files)


# ---------------------------------------------------------------------------------------------------------------
# Formatação
# ---------------------------------------------------------------------------------------------------------------

def num(x, sig=3):
    """Número com vírgula decimal, em texto LaTeX (notação científica em modo matemático)."""
    if not finite(x):
        return "n/d"
    if x == 0:
        return "0"
    mantissa, exponent = f"{abs(x):.{sig - 1}e}".split("e")
    exponent, sign = int(exponent), "-" if x < 0 else ""
    if -2 <= exponent < 3:
        text = f"{abs(x):.{max(sig - 1 - exponent, 0)}f}".replace(".", ",")
        return ("$-$" if sign else "") + text
    return f"${sign}{mantissa.replace('.', '{,}')}\\times10^{{{exponent}}}$"


def snum(x, factor=1, sig=3):
    return num(factor * x, sig) if finite(x) else "n/d"


def interval_text(interval, factor=1, sig=3):
    if not interval or not all(finite(v) for v in interval):
        return "n/d"
    return f"[{num(factor * interval[0], sig)}; {num(factor * interval[1], sig)}]"


def percent_text(confidence):
    return f"{100 * confidence:.2f}".rstrip("0").rstrip(".").replace(".", ",") + " %"


def tex(text):
    for old, new in (("\\", "\\textbackslash{}"), ("&", "\\&"), ("%", "\\%"), ("_", "\\_"), ("#", "\\#")):
        text = text.replace(old, new)
    return text


def rate_text(rate):
    mantissa, exponent = f"{rate:.0e}".split("e")
    return f"${mantissa}\\times10^{{{int(exponent)}}}$"


def latex_table(caption, label, header, rows, align, note=None):
    """`rows`: listas de células já escapadas; a string "---" insere um filete intermediário."""
    lines = ["% Gerado por experimentos/figuras_relatorio_3.py; não editar à mão (requer \\usepackage{booktabs}).",
             "\\begin{table}[htbp]", "\\centering", "\\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
             f"\\begin{{tabular}}{{{align}}}", "\\toprule", " & ".join(header) + " \\\\", "\\midrule"]
    for row in rows:
        lines.append("\\midrule" if row == "---" else " & ".join(row) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    if note:
        lines += ["\\par\\smallskip", f"{{\\footnotesize {note}}}"]
    lines.append("\\end{table}")
    return "\n".join(lines) + "\n"


def setup_matplotlib():
    os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "tcc-ssm-matplotlib"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": 0.2, "savefig.dpi": 200, "font.family": "DejaVu Sans",
                         "pdf.fonttype": 42})
    return plt


def comma_axis(ax, axis="x"):
    from matplotlib.ticker import FuncFormatter
    formatter = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(formatter)


def log_ticks(ax, axis="y"):
    """Rótulos também nos ticks menores de eixos logarítmicos de pouca extensão.

    No eixo x, os rótulos em notação científica dos ticks menores se sobrepõem; ali só os menores 2 e 5 de cada
    década ganham rótulo decimal curto (com vírgula), e só se o eixo cobrir até duas décadas."""
    from matplotlib.ticker import FuncFormatter, LogFormatterSciNotation
    if axis == "y":
        ax.yaxis.set_minor_formatter(LogFormatterSciNotation(minor_thresholds=(2, 0.4)))
        return

    def minor_label(value, _pos):
        low, high = sorted(ax.get_xlim())
        if value <= 0 or low <= 0 or math.log10(high / low) > 2:
            return ""
        mantissa = value / 10 ** math.floor(math.log10(value) + 1e-9)
        if not any(abs(mantissa - m) < 1e-6 for m in (2, 5)):
            return ""
        return f"{value:g}".replace(".", ",")

    ax.xaxis.set_minor_formatter(FuncFormatter(minor_label))


def integer_ticks(ax):
    from matplotlib.ticker import MaxNLocator
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))


def grid_axes(plt, count, columns=3, width=4.0, height=3.1, min_width=6.6, **kwargs):
    columns = min(count, columns)
    rows = math.ceil(count / columns)
    fig, axes = plt.subplots(rows, columns, figsize=(max(width * columns, min_width), height * rows),
                             layout="constrained", squeeze=False, **kwargs)
    flat = list(axes.ravel())
    for ax in flat[count:]:
        ax.set_visible(False)
    return fig, flat[:count]


# ---------------------------------------------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------------------------------------------

def read_curve(path):
    epochs, values = [], []
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            try:
                epoch, value = int(float(row["epoca"])), float(row["rmse_validacao_m"])
            except (KeyError, ValueError):
                continue
            if math.isfinite(value):
                epochs.append(epoch)
                values.append(value)
    return np.array(epochs), np.array(values)


def collect_runs(folder):
    """{rótulo da configuração: [(semente, épocas, RMSE, melhor época, melhor RMSE)]}."""
    runs = {}
    root = Path(folder) / "treinos"
    if not root.is_dir():
        return runs
    for config in sorted(p for p in root.iterdir() if p.is_dir()):
        for seed_dir in sorted(p for p in config.iterdir() if p.is_dir() and p.name.startswith("semente")):
            curve = seed_dir / "curvas.csv"
            if not curve.is_file():
                continue
            epochs, values = read_curve(curve)
            if not len(epochs):
                continue
            best_epoch, best_value = int(epochs[np.argmin(values)]), float(values.min())
            summary = seed_dir / "treino.json"
            if summary.is_file():
                try:
                    record = json.loads(summary.read_text(encoding="utf-8"))
                    if record.get("ponto_valido") and finite(record.get("melhor_rmse_validacao_m")):
                        best_epoch, best_value = int(record["melhor_epoca"]), float(record["melhor_rmse_validacao_m"])
                except (OSError, ValueError, KeyError):
                    pass
            runs.setdefault(config.name, []).append((int(re.sub(r"\D", "", seed_dir.name) or 0), epochs, values,
                                                     best_epoch, best_value))
    return runs


def config_parts(label):
    match = re.fullmatch(r"lr([0-9.e+-]+?)-(one_step|multi_step)", label)
    return (float(match.group(1)), match.group(2)) if match else (None, label)


def fig_validation_curves(plt, scn, out, report):
    panels = []
    for family in NETWORKS:
        folder = scn.network_dir(family)
        if folder is None:
            continue
        runs = collect_runs(folder)
        if not runs:
            report.warn(f"{scn.name}/{family}: sem curvas de treino em {folder}/treinos; painel pulado.")
            continue
        selection = scn.json(family, "selecao-validacao.json", quiet=True) or {}
        panels.append((family, runs, selection.get("escolhida")))
    if not panels:
        return
    fig, axes = grid_axes(plt, len(panels), columns=2, width=5.0, height=3.8, sharey=True)
    from matplotlib.lines import Line2D
    handles = {}
    palette = ["#1B6CA8", "#D97706", "#7C3AED", "#059669", "#B91C1C"]
    for ax, (family, runs, chosen) in zip(axes, panels):
        rates = sorted({config_parts(label)[0] for label in runs if config_parts(label)[0] is not None})
        for label, items in runs.items():
            rate, loss = config_parts(label)
            color = palette[rates.index(rate) % len(palette)] if rate in rates else "#444444"
            style = "-" if loss == "one_step" else "--"
            is_chosen = label == chosen
            for k, (seed, epochs, values, best_epoch, best_value) in enumerate(items):
                ax.plot(epochs, scn.factor * values, style, color=color, lw=1.4 if is_chosen else 0.9,
                        alpha=1 if is_chosen else 0.55, zorder=3 if is_chosen else 2)
                ax.plot(best_epoch, scn.factor * best_value, "*" if is_chosen else "o", ms=9 if is_chosen else 4,
                        color=color, mec="black" if is_chosen else color, mew=0.7, zorder=4)
        ax.set(yscale="log", xlabel="Época", title=LABELS[family])
        integer_ticks(ax)
        log_ticks(ax)
        for label in runs:
            rate, loss = config_parts(label)
            color = palette[rates.index(rate) % len(palette)] if rate in rates else "#444444"
            name = (f"taxa {rate:g}".replace(".", ",") + ", " if rate is not None else "") +                 ("um passo" if loss == "one_step" else "vários passos")
            handles.setdefault(name + (" (escolhida)" if label == chosen else ""),
                               Line2D([], [], color=color, ls="-" if loss == "one_step" else "--",
                                      lw=2.2 if label == chosen else 1.1))
    fig.legend(handles=list(handles.values()), labels=list(handles), loc="outside lower center", ncols=3,
               fontsize=7)
    axes[0].set_ylabel(f"RMSE de 50 passos na validação [{scn.unit}]")
    fig.suptitle(f"{scn.title}: curvas de validação\n(uma linha por semente; marcador: ponto escolhido)", fontsize=9)
    out.add_figure(fig, f"curvas-validacao-{scn.name}")


def traditional_axes(family):
    """(chave do grupo, chave do eixo x, rótulo do grupo, rótulo do eixo, escala do eixo x)."""
    return {"arx": ("input_order", "output_order", "nu", "ordem de saída ny", "log"),
            "narx_completo": ("degree", "order", "grau", "atrasos n", "linear"),
            "frols": (("dictionary_order", "dictionary_degree"), "n_terms", "dic.", "número de termos", "log"),
            "narx_se": (("dictionary_order", "dictionary_degree"), "n_terms", "dic.", "número de termos",
                        "linear")}[family]


def fig_traditional_scores(plt, scn, out, report):
    data = scn.json("trad", "selecao-validacao.json")
    if not data:
        return
    available = [f for f in TRADITIONAL if data.get("familias", {}).get(f, {}).get("candidatos")]
    if not available:
        report.warn(f"{scn.name}/trad: sem candidatos na seleção de validação; figura pulada.")
        return
    fig, axes = grid_axes(plt, len(available), columns=2, width=5.0, height=3.5)
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    from matplotlib.lines import Line2D
    from matplotlib.ticker import NullLocator, ScalarFormatter
    for ax, family in zip(axes, available):
        record = data["familias"][family]
        group_key, x_key, group_label, x_label, x_scale = traditional_axes(family)
        chosen = record.get("escolhido", {})
        groups = {}
        for cand in record["candidatos"]:
            if cand.get("discarded") or not finite(cand.get("score")):
                continue
            structure = cand["estrutura"]
            group = (tuple(structure[k] for k in group_key) if isinstance(group_key, tuple) else structure[group_key])
            groups.setdefault(group, {}).setdefault(cand["variante"], []).append((structure[x_key], cand["score"],
                                                                                  cand))
        for index, (group, variants) in enumerate(sorted(groups.items())):
            color = colors[index % len(colors)]
            name = (f"{group_label} ({group[0]}, {group[1]})" if isinstance(group, tuple)
                    else f"{group_label} = {group}")
            for variant, items in variants.items():
                items.sort(key=lambda item: item[0])
                ax.plot([i[0] for i in items], [scn.factor * i[1] for i in items], "-" if variant == "medido" else "--",
                        marker="o" if variant == "medido" else "s", ms=3.5, lw=1.1, color=color,
                        label=name if variant == "medido" or "medido" not in variants else None)
                for x, score, cand in items:
                    if (cand["variante"] == chosen.get("variante") and cand["estrutura"] == chosen.get("estrutura")):
                        ax.plot(x, scn.factor * score, "*", ms=13, color=color, mec="black", mew=0.8, zorder=5)
        ax.set(yscale="log", xscale=x_scale, xlabel=x_label, title=LABELS[family])
        log_ticks(ax)
        if groups:
            xs = sorted({i[0] for variants in groups.values() for items in variants.values() for i in items})
            if len(xs) <= 12:
                ax.set_xticks(xs)
                ax.get_xaxis().set_major_formatter(ScalarFormatter())
                ax.xaxis.set_minor_locator(NullLocator())
        ax.legend(fontsize=6.5, ncols=2 if len(groups) > 4 else 1)
    for ax in axes[::2]:
        ax.set_ylabel(f"RMSE de 50 passos na validação [{scn.unit}]")
    proxies = [Line2D([], [], color="#444", ls="-", marker="o", ms=3.5, label="variante medido"),
               Line2D([], [], color="#444", ls="--", marker="s", ms=3.5, label="variante janela"),
               Line2D([], [], color="#444", ls="", marker="*", ms=11, mec="black", label="escolhido")]
    fig.legend(handles=proxies, loc="outside lower center", ncols=3, fontsize=7.5)
    fig.suptitle(f"{scn.title}: notas de validação dos tradicionais", fontsize=9)
    out.add_figure(fig, f"notas-validacao-tradicionais-{scn.name}")


def draw_rmse_panel(ax, scn, target):
    block = scn.intervals(target)
    if not block:
        return False
    names = scn.base_families(block)
    factor = scn.factor
    for row, name in enumerate(names):
        fam, y = block["families"][name], len(names) - 1 - row
        members = [factor * m for m in fam.get("members", []) if finite(m)]
        if len(members) > 1:
            ax.plot(members, [y] * len(members), "|", color="#6B7280", ms=7, mew=0.9, zorder=2)
        if not finite(fam.get("point")):
            ax.annotate("divergiu", xy=(0.98, y), xycoords=ax.get_yaxis_transform(), ha="right", va="center",
                        fontsize=7, color="#B91C1C")
            continue
        if fam.get("interval") and all(finite(v) for v in fam["interval"]):
            ax.hlines(y, factor * fam["interval"][0], factor * fam["interval"][1], color=COLORS.get(name, "#333"),
                      lw=2.2, zorder=3)
        ax.plot(factor * fam["point"], y, "o", color=COLORS.get(name, "#333"), mec="white", ms=6, zorder=4)
    ax.set_yticks(range(len(names)), [LABELS.get(n, n) for n in reversed(names)])
    ax.set(xscale="log", xlabel=f"RMSE de 50 passos [{scn.unit}]", title=scn.title)
    log_ticks(ax, "x")
    ax.grid(axis="y", alpha=0)
    return True


def fig_rmse_by_family(plt, scenarios, out, target="medida"):
    usable = [s for s in scenarios if s.intervals(target)]
    if not usable:
        return
    fig, axes = grid_axes(plt, len(usable), columns=3, width=4.2, height=3.2)
    for ax, scn in zip(axes, usable):
        draw_rmse_panel(ax, scn, target)
    reference = "a medição" if target == "medida" else "a saída sem ruído"
    fig.suptitle(f"RMSE da trajetória de 50 passos no teste final contra {reference}"
                 f"\n(ponto: estimativa; barra: intervalo de 95 %; traço: sementes)", fontsize=9)
    out.add_figure(fig, "rmse-teste-por-familia" if target == "medida" else "rmse-teste-sem-ruido-por-familia")


def competitor_label(name):
    return LABELS.get(name, name)


def fig_h3_forest(plt, scenarios, out):
    usable = [(s, s.pre_registered()) for s in scenarios]
    usable = [(s, found) for s, found in usable if found and found[0]]
    if not usable:
        return
    fig, axes = grid_axes(plt, len(usable), columns=3, width=4.4, height=2.6)
    for ax, (scn, (comparisons, confidence, confirmatory)) in zip(axes, usable):
        for row, comp in enumerate(comparisons):
            y = len(comparisons) - 1 - row
            color = VERDICT_COLORS.get(comp.get("verdict"), "#444")
            if comp.get("interval") and all(finite(v) for v in comp["interval"]):
                ax.hlines(y, scn.factor * comp["interval"][0], scn.factor * comp["interval"][1], color=color, lw=2.4)
            if finite(comp.get("difference")):
                ax.plot(scn.factor * comp["difference"], y, "o", color=color, mec="white", ms=7, zorder=4)
            else:  # competidor (ou rede) divergiu no teste: diferença infinita, sem intervalo para desenhar
                ax.annotate(f"{competitor_label(comp['b'])} divergiu no teste\n"
                            f"({VERDICT_TEXT.get(comp.get('verdict'), '')})",
                            xy=(0.5, y), xycoords=ax.get_yaxis_transform(), ha="center", va="center", fontsize=7,
                            color=color)
        ax.axvline(0, color="black", lw=1)
        ax.set_yticks(range(len(comparisons)), [f"Mamba-3 − {competitor_label(c['b'])}" for c in reversed(comparisons)])
        ax.set_ylim(-0.6, len(comparisons) - 0.4)
        comma_axis(ax)
        ax.set(xlabel=f"diferença de RMSE [{scn.unit}]\n(negativo: Mamba-3 melhor)")
        ax.set_title(f"{scn.title}\nintervalo de {percent_text(confidence)} "
                     f"({'confirmatório' if confirmatory else 'descritivo'})", fontsize=8)
        ax.grid(axis="y", alpha=0)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], color=VERDICT_COLORS[k], lw=3, label=VERDICT_TEXT[k])
                        for k in ("a_menor", "equivalentes", "b_menor")],
               loc="outside lower center", ncols=3, fontsize=7.5)
    fig.suptitle("H3: diferenças pareadas de RMSE de 50 passos (teste final)", fontsize=9)
    out.add_figure(fig, "h3-diferencas-pareadas")


def fig_horizons(plt, scenarios, out):
    usable = [s for s in scenarios if len(s.horizons()) > 1 and s.intervals()]
    if not usable:
        return
    fig, axes = grid_axes(plt, len(usable), columns=3, width=4.0, height=3.2)
    for ax, scn in zip(axes, usable):
        horizons = scn.horizons()
        names = scn.base_families(scn.intervals())
        for name in names:
            points, lows, highs = [], [], []
            for h in horizons:
                fam = scn.intervals(horizon=h)["families"].get(name, {})
                points.append(scn.factor * fam["point"] if finite(fam.get("point")) else np.nan)
                interval = fam.get("interval")
                ok = interval and all(finite(v) for v in interval)
                lows.append(scn.factor * interval[0] if ok else np.nan)
                highs.append(scn.factor * interval[1] if ok else np.nan)
            color = COLORS.get(name, "#333")
            ax.plot(horizons, points, "-o", ms=4, lw=1.3, color=color, label=LABELS.get(name, name))
            ax.fill_between(horizons, lows, highs, color=color, alpha=0.12, lw=0)
        ax.set(yscale="log", xscale="log", xlabel="Horizonte [passos]", title=scn.title)
        ax.set_xticks(horizons, [str(h) for h in horizons])
        ax.minorticks_off()
        log_ticks(ax)
        ax.set_ylabel(f"RMSE da trajetória [{scn.unit}]")
    axes[0].legend(fontsize=6.5)
    fig.suptitle("RMSE por horizonte no teste final (faixa: intervalo de 95 %)", fontsize=9)
    out.add_figure(fig, "rmse-por-horizonte")


def sweep_series(points, target, families, factor_of):
    """points: {x: (cenário, prefixo/sufixo)}; devolve {família: [(x, ponto, intervalo)]}."""
    series = {}
    for x, (scn, suffix) in sorted(points.items()):
        block = scn.intervals(target)
        if not block and target == "sem_ruido":
            block = scn.intervals("medida") if scn.name == "E005" or x == 0 else None
        if not block:
            continue
        for family in families:
            fam = block["families"].get(family + suffix)
            if fam and finite(fam.get("point")):
                interval = fam.get("interval") if fam.get("interval") and all(finite(v) for v in fam["interval"]) \
                    else None
                series.setdefault(family, []).append((x, factor_of * fam["point"],
                                                      None if interval is None else [factor_of * v for v in interval]))
    return series


def draw_sweep(ax, series, xlabel, ylabel, title, xscale="linear"):
    for family, items in series.items():
        xs = np.array([i[0] for i in items], dtype=float)
        ys = np.array([i[1] for i in items])
        color = COLORS.get(family, "#333")
        ax.plot(xs, ys, "-o", ms=4, lw=1.3, color=color, label=LABELS.get(family, family))
        lows = np.array([i[2][0] if i[2] else np.nan for i in items])
        highs = np.array([i[2][1] if i[2] else np.nan for i in items])
        ax.fill_between(xs, lows, highs, color=color, alpha=0.12, lw=0)
    ax.set(yscale="log", xscale=xscale, xlabel=xlabel, ylabel=ylabel, title=title)


def fig_noise_sweep(plt, scenarios, noise_points, report, out):
    by_name = {s.name: s for s in scenarios}
    points = {}
    if "E005" in by_name:
        points[0.0] = (by_name["E005"], "")
    if "E006" in by_name:
        points[0.02] = (by_name["E006"], "")
    for level, scn in noise_points.items():
        points[level] = (scn, "")
    points = {x: v for x, v in points.items() if v[0].intervals()}
    if len(points) < 2:
        if noise_points or "E005" in by_name or "E006" in by_name:
            report.warn("E009 (ruído): menos de dois pontos com teste disponível; figura pulada.")
        return
    families = [f for f in (*TRADITIONAL, *NETWORKS)]
    unit, factor = next(iter(points.values()))[0].unit, 1
    panels = [("medida", "contra a medição")]
    if any(s.intervals("sem_ruido") for s, _ in points.values()):
        panels.append(("sem_ruido", "contra a saída sem ruído"))
    fig, axes = grid_axes(plt, len(panels), columns=2, width=5.0, height=3.6, sharey=True)
    for ax, (target, label) in zip(axes, panels):
        series = sweep_series(points, target, families, factor)
        draw_sweep(ax, series, "Desvio-padrão do ruído de medição [m]", f"RMSE de 50 passos [{unit}]", label)
        comma_axis(ax)
    axes[0].legend(fontsize=7)
    fig.suptitle("E009: RMSE no teste final em função do ruído de medição"+"\n"+"(Duffing; faixa: intervalo de 95 %)",
                 fontsize=9)
    out.add_figure(fig, "e009-ruido")


def fig_data_sweep(plt, scenarios, report, out):
    e006 = next((s for s in scenarios if s.name == "E006"), None)
    if e006 is None or not e006.intervals():
        return
    block = e006.intervals()
    available = [n for n in DATA_SWEEP_POINTS if any(name.endswith(f"_treino{n}") for name in block["families"])]
    if not available:
        report.warn("E009 (dados): o teste do E006 não tem famílias `_treino<n>`; figura pulada.")
        return
    points = {n: (e006, f"_treino{n}") for n in available}
    points[20] = (e006, "")
    families = [f for f in (*TRADITIONAL, *NETWORKS) if f != "narx_completo"]
    panels = [("medida", "contra a medição")]
    if e006.intervals("sem_ruido"):
        panels.append(("sem_ruido", "contra a saída sem ruído"))
    fig, axes = grid_axes(plt, len(panels), columns=2, width=5.0, height=3.6, sharey=True)
    for ax, (target, label) in zip(axes, panels):
        series = sweep_series(points, target, families, e006.factor)
        draw_sweep(ax, series, "Trajetórias de treino", f"RMSE de 50 passos [{e006.unit}]", label, xscale="log")
        ax.set_xticks(sorted(points), [str(n) for n in sorted(points)])
        ax.minorticks_off()
    axes[0].legend(fontsize=7)
    fig.suptitle("E009: RMSE no teste final do E006 em função do número de trajetórias de treino\n"
                 "(faixa: intervalo de 95 %)", fontsize=9)
    out.add_figure(fig, "e009-dados")


def fig_amplitude_groups(plt, scn, out):
    data = scn.test_json("grupos-amplitude.json")
    if not data or not data.get("familias"):
        return
    names = ordered(data["familias"])
    fig, ax = plt.subplots(figsize=(6.4, 3.4), layout="constrained")
    width, positions = 0.38, np.arange(len(names))
    for shift, key, color in ((-width / 2, "dentro", "#3F72AF"), (width / 2, "fora", "#D97706")):
        values = [data["familias"][n]["media_entre_membros"].get(key) for n in names]
        values = [scn.factor * v if finite(v) else np.nan for v in values]
        label = f"{key} da faixa do treino ({data.get('janelas_' + key, '?')} janelas)"
        ax.bar(positions + shift, values, width, color=color, label=label)
    ax.set_xticks(positions, [LABELS.get(n, n) for n in names])
    ax.set(yscale="log", ylabel=f"RMSE de 50 passos [{scn.unit}]", title=f"{scn.title}: grupos de amplitude")
    ax.grid(axis="x", alpha=0)
    ax.legend(fontsize=7)
    out.add_figure(fig, f"{scn.name.lower()}-grupos-amplitude")


def fig_examples(plt, scn, out, report):
    if "teste" not in scn.paths:
        return
    path = scn.paths["teste"] / PREDICTIONS_FILE
    guard_final_test(path)
    if not path.is_file():
        report.warn(f"{scn.name}: {PREDICTIONS_FILE} ausente; trajetórias de exemplo puladas.")
        return
    try:
        archive = np.load(path, allow_pickle=False)
        keys = set(archive.files)
        origins, targets = archive["origens"], archive["alvos"]
        clean = archive["alvos_sem_ruido"] if "alvos_sem_ruido" in keys else None
        predictions = {}
        for key in keys:
            if (match := re.fullmatch(r"(.+)__m(\d+)", key)):
                predictions.setdefault(match.group(1), []).append((int(match.group(2)), archive[key]))
    except (OSError, ValueError, KeyError) as error:
        report.warn(f"{scn.name}: não foi possível ler {path} ({error}); trajetórias de exemplo puladas.")
        return
    predictions = {f: np.stack([a for _, a in sorted(items, key=lambda i: i[0])]) for f, items in predictions.items()}
    reference = "mamba3" if "mamba3" in predictions else next(iter(sorted(predictions)), None)
    if reference is None or not len(targets):
        report.warn(f"{scn.name}: {PREDICTIONS_FILE} sem previsões; trajetórias de exemplo puladas.")
        return
    with np.errstate(invalid="ignore", over="ignore"):
        error = np.sqrt(np.mean((predictions[reference] - targets[None]) ** 2, axis=2)).mean(axis=0)
    candidates = np.argsort(np.where(np.isfinite(error), error, np.inf))
    candidates = candidates[np.isfinite(error[candidates])]
    if not len(candidates):
        report.warn(f"{scn.name}: erro não finito em todas as origens; trajetórias de exemplo puladas.")
        return
    picks = []
    for quantile, label in ((0.1, "erro baixo"), (0.5, "erro mediano"), (0.9, "erro alto")):
        index = int(candidates[int(quantile * (len(candidates) - 1))])
        if index not in [p[0] for p in picks]:
            picks.append((index, label))
    best = scn.best_traditional()
    shown = [best] if best in predictions else [f for f in TRADITIONAL if f in predictions]
    shown += [f for f in NETWORKS if f in predictions]
    fig, axes = grid_axes(plt, len(picks), columns=3, width=4.0, height=3.2, sharey=True)
    steps = np.arange(1, targets.shape[1] + 1)
    for ax, (index, label) in zip(axes, picks):
        ax.plot(steps, scn.factor * targets[index], ".", ms=3, color="#9CA3AF", label="medição")
        if clean is not None:
            ax.plot(steps, scn.factor * clean[index], color="#112D4E", lw=1.8, label="sem ruído")
        for family in shown:
            members = scn.factor * predictions[family][:, index, :]
            color = COLORS.get(family, "#333")
            ax.plot(steps, np.nanmean(members, axis=0), "--" if family in TRADITIONAL else "-", color=color,
                    lw=1.4, label=LABELS.get(family, family))
            if len(members) > 1:
                ax.fill_between(steps, np.nanmin(members, axis=0), np.nanmax(members, axis=0), color=color,
                                alpha=0.18, lw=0)
        ax.set(xlabel="Passo futuro", title=f"trajetória {int(origins[index][0])}, t = {int(origins[index][1])} "
                                            f"({label})")
        ax.title.set_fontsize(8)
    axes[0].set_ylabel(f"Saída [{scn.unit}]")
    axes[-1].legend(fontsize=6.5)
    fig.suptitle(f"{scn.title}: previsões de 50 passos em origens do teste final\n"
                 "(faixa: mínimo e máximo entre sementes)", fontsize=9)
    out.add_figure(fig, f"trajetorias-exemplo-{scn.name}")


# ---------------------------------------------------------------------------------------------------------------
# Tabelas
# ---------------------------------------------------------------------------------------------------------------

def table_rmse(scn, out):
    block = scn.intervals()
    if not block:
        return
    clean = scn.intervals("sem_ruido")
    names = scn.base_families(block)
    scored = {n: block["families"][n]["point"] for n in names if n != "persistencia"
              and finite(block["families"][n].get("point"))}
    best = min(scored, key=scored.get) if scored else None
    header = ["Família", "Membros", f"RMSE [{scn.unit}]", f"Intervalo de 95 \\% [{scn.unit}]",
              f"Desvio entre sementes [{scn.unit}]"] + ([f"RMSE sem ruído [{scn.unit}]"] if clean else [])
    rows = []
    for name in names:
        fam = block["families"][name]
        point = num(scn.factor * fam["point"]) if finite(fam.get("point")) else "diverge"
        if name == best and finite(fam.get("point")):
            point = f"\\textbf{{{point}}}"
        std = fam.get("seed_std")
        row = [tex(LABELS.get(name, name)), str(len(fam.get("members", []))), point,
               interval_text(fam.get("interval"), scn.factor), num(scn.factor * std) if finite(std) else "---"]
        if clean:
            other = clean["families"].get(name, {})
            row.append(num(scn.factor * other["point"]) if finite(other.get("point")) else "diverge")
        rows.append(row)
    caption = (f"{tex(scn.title)}: RMSE da trajetória de 50 passos no teste final, contra a medição "
               "(intervalo de 95 \\% por bootstrap; em negrito, o menor RMSE entre os modelos que competem).")
    out.add_table(latex_table(caption, f"tab:rmse-{scn.name.lower()}", header, rows, "lrrrrr" if clean else "lrrrr"),
                  f"tabela-rmse-teste-{scn.name}")


def table_h1(scenarios, out):
    rows = []
    for scn in scenarios:
        h1 = scn.test_json("h1.json")
        if not h1:
            continue
        reference = {"sem_ruido": "sem ruído", "medida": "medição"}.get(h1["referencia"], tex(h1["referencia"]))
        applicable = h1.get("aplicavel", scn.name in H1_SCENARIOS)
        verdict = ("sustentada" if h1.get("sustentada") else "não sustentada") if applicable else "só relatado"
        rows.append([tex(scn.title), reference, snum(h1["nrmse_medio"], 100), num(100 * h1["limiar"], 2),
                     str(int(sum(h1.get("valores_nao_finitos_por_semente", [])))), verdict])
    if rows:
        header = ["Cenário", "Referência do erro", "NRMSE médio [\\%]", "Limiar [\\%]", "Valores não finitos",
                  "Veredito"]
        out.add_table(latex_table("H1: NRMSE da trajetória de 50 passos do Mamba-3 no teste final (média entre as "
                                  "sementes).", "tab:h1", header, rows, "llrrrl"), "tabela-h1")


def normalize_name(text):
    text = re.sub(r"[\s-]+", "_", str(text).strip().lower())
    return {"mamba_3": "mamba3", "narx": "narx_completo"}.get(text, text)


def read_costs(path, report):
    """Tolerante: aceita lista de registros ou dicionário (aninhado por cenário e/ou família) com chaves de
    cenário, família e segundos. Devolve {(cenário ou None, família): segundos} (somando registros repetidos)."""
    data = read_json(path, report, "custo do E010")
    if data is None:
        return {}
    h2 = data.get("h2_custo") if isinstance(data, dict) else None
    if isinstance(h2, dict) and isinstance(h2.get("contra_todas_as_tradicionais"), dict):
        # Formato de `custo_e010.py registros`. Leitura primária proposta em 28/11 (antes de qualquer tempo do
        # Mamba-3 nos cenários): relógio do Mamba-3 contra o relógio da execução tradicional inteira, porque achar o
        # melhor tradicional exige a grade das quatro famílias.
        pair, scenario = h2["contra_todas_as_tradicionais"], data.get("cenario")
        best = normalize_name(h2.get("melhor_tradicional") or data.get("melhor_tradicional") or "")
        if finite(pair.get("numerador_s")) and finite(pair.get("denominador_s")) and best:
            return {(scenario, normalize_name(h2.get("rede", "mamba3"))): float(pair["numerador_s"]),
                    (scenario, best): float(pair["denominador_s"])}
    keys =("segundos_relogio", "segundos", "seconds", "tempo_s", "segundos_total", "tempo_segundos")
    costs = {}

    def add(scenario, family, record):
        if isinstance(record, (int, float)):
            seconds = float(record)
        elif isinstance(record, dict):
            seconds = next((float(record[k]) for k in keys if finite(record.get(k))), None)
        else:
            seconds = None
        if seconds is None:
            return False
        key = (scenario, normalize_name(family))
        costs[key] = costs.get(key, 0.0) + seconds
        return True

    def walk(node, scenario=None, family=None):
        if isinstance(node, list):
            for item in node:
                walk(item, scenario, family)
            return
        if not isinstance(node, dict):
            return
        scenario = node.get("cenario") or node.get("scenario") or scenario
        family = node.get("familia") or node.get("family") or family
        if family and add(scenario, family, node):
            return
        for key, value in node.items():
            if isinstance(value, bool) or not isinstance(value, (dict, list, int, float)):
                continue
            if re.fullmatch(r"E\d{3}[ab]?", str(key)):
                walk(value, str(key), family)
            elif normalize_name(key) in FAMILY_ORDER:
                if not add(scenario, key, value):
                    walk(value, scenario, key)
            else:
                walk(value, scenario, family)

    walk(data)
    return costs


def cost_of(costs, scenario, family):
    return costs.get((scenario, family), costs.get((None, family)))


def table_h2(scenarios, costs, out):
    scn = next((s for s in scenarios if s.name == "E005"), None)
    block = scn.intervals() if scn else None
    if not block:
        return
    best = scn.best_traditional()
    comp = next((c for c in block["comparisons"] if c["a"] == "mamba3" and c["b"] == best), None)
    flipped = comp is None
    if flipped:
        comp = next((c for c in block["comparisons"] if c["b"] == "mamba3" and c["a"] == best), None)
    if best is None or comp is None:
        scn.report.warn("E005: comparação Mamba-3 contra o melhor tradicional ausente; tabela de H2 pulada.")
        return
    verdict = comp["verdict"]
    if flipped:
        verdict = {"a_menor": "b_menor", "b_menor": "a_menor"}.get(verdict, verdict)
    difference, interval = comp["difference"], comp["interval"]
    if flipped:
        difference = None if difference is None else -difference
        interval = None if interval is None else [-interval[1], -interval[0]]
    rmse_ok = verdict == "b_menor"
    cost_net, cost_trad = cost_of(costs, "E005", "mamba3"), cost_of(costs, "E005", best)
    ratio = cost_net / cost_trad if finite(cost_net) and finite(cost_trad) and cost_trad > 0 else None
    cost_ok = None if ratio is None else ratio >= COST_RATIO
    final = ("sustentada" if rmse_ok and cost_ok else "não sustentada" if not rmse_ok or cost_ok is False
             else "RMSE sustenta; custo não avaliado (E010 ausente)")
    fam = block["families"]
    rows = [[f"RMSE do Mamba-3 [{scn.unit}]", snum(fam["mamba3"].get("point"), scn.factor)],
            [f"RMSE do melhor tradicional ({tex(LABELS.get(best, best))}) [{scn.unit}]",
             snum(fam[best].get("point"), scn.factor)],
            [f"Diferença Mamba-3 $-$ tradicional [{scn.unit}]", snum(difference, scn.factor)],
            [f"Intervalo de 95 \\% [{scn.unit}]", interval_text(interval, scn.factor)],
            ["Critério de RMSE (intervalo acima de zero)", "atendido" if rmse_ok else "não atendido"],
            ["Custo de ajuste do Mamba-3 [s]", num(cost_net)],
            ["Custo de ajuste dos tradicionais: execução inteira, quatro famílias (Emenda 3, item 6) [s]", num(cost_trad)],
            [f"Razão de custos (critério: pelo menos {COST_RATIO}) [adimensional]", num(ratio)],
            ["Critério de custo", "n/d" if cost_ok is None else "atendido" if cost_ok else "não atendido"],
            ["\\textbf{H2}", f"\\textbf{{{final}}}"]]
    out.add_table(latex_table("H2 no E005 (Duffing sem ruído): o melhor tradicional tem RMSE menor que o Mamba-3 e "
                              f"custo de ajuste pelo menos {COST_RATIO} vezes menor.", "tab:h2",
                              ["Quantidade", "Valor"], rows, "lr"), "tabela-h2")


def table_h3(scenarios, out):
    rows, sustained, seen = [], {}, []
    for scn in scenarios:
        found = scn.pre_registered()
        if not found or not found[0]:
            continue
        comparisons, confidence, confirmatory = found
        h3 = scn.h3()
        if confirmatory and scn.name in CONFIRMATORY:
            seen.append(scn.name)
            sustained[scn.name] = bool(h3 and h3.get("sustained")) if h3 else all(
                c["verdict"] == "a_menor" for c in comparisons)
        for comp in comparisons:
            rows.append([tex(scn.title), "confirmatório" if confirmatory else "descritivo", percent_text(confidence)
                         .replace("%", "\\%"), f"Mamba-3 $-$ {tex(competitor_label(comp['b']))}", scn.unit,
                         num(scn.factor * comp["difference"]) if finite(comp.get("difference")) else "n/d",
                         interval_text(comp.get("interval"), scn.factor),
                         VERDICT_TEXT.get(comp["verdict"], tex(str(comp["verdict"])))])
    if not rows:
        return
    missing = [n for n in CONFIRMATORY if n not in seen]
    if sustained:
        overall = ("sustentada no trabalho (vale em " + ", ".join(n for n, v in sustained.items() if v) + ")"
                   if any(sustained.values()) else "não sustentada nos cenários confirmatórios disponíveis")
    else:
        overall = "sem cenário confirmatório disponível"
    note = f"H3: {overall}."
    if missing:
        note += " Cenários confirmatórios ausentes: " + ", ".join(missing) + "."
    header = ["Cenário", "Natureza", "Confiança", "Comparação", "Unidade", "Diferença", "Intervalo", "Veredito"]
    out.add_table(latex_table("H3: diferenças pareadas de RMSE de 50 passos no teste final (Mamba-3 contra o melhor "
                              "tradicional e contra a GRU); veredito pelo intervalo inteiro de um lado do zero.",
                              "tab:h3", header, rows, "lllllrll", note=tex(note).replace("\\_", "\\_")), "tabela-h3")


def structure_text(family, structure):
    if family == "arx":
        return f"$n_y = {structure['output_order']}$, $n_u = {structure['input_order']}$"
    if family == "narx_completo":
        return f"$n = {structure['order']}$, grau {structure['degree']}"
    if family in ("frols", "narx_se"):
        return (f"dic. ({structure['dictionary_order']}, {structure['dictionary_degree']}), "
                f"{structure['n_terms']} termos")
    return "---"


def table_choices(scenarios, out):
    rows = []
    for scn in scenarios:
        entries = []
        trad = scn.json("trad", "selecao-validacao.json", quiet=True)
        if trad:
            for family in TRADITIONAL:
                chosen = trad.get("familias", {}).get(family, {}).get("escolhido")
                if chosen:
                    entries.append([tex(LABELS[family]), structure_text(family, chosen["estrutura"]),
                                    tex(chosen["variante"]), "---", "---", snum(chosen.get("score"), scn.factor)])
        for family in NETWORKS:
            data = scn.json(family, "selecao-validacao.json", quiet=True)
            entry = (data or {}).get("entrada_familia")
            if not entry:
                continue
            choice, note = entry["escolha"], entry.get("nota_validacao", {})
            dagger = "$^\\dagger$" if choice.get("taxa_na_borda") else ""
            parameters = (data.get("candidatos") or [{}])[0].get("parameters")
            entries.append([tex(LABELS[family]), f"{parameters} parâmetros" if parameters else "---", "---",
                            rate_text(choice["taxa"]) + dagger,
                            "um passo" if choice["perda"] == "one_step" else "vários passos",
                            snum(note.get("rmse_trajetoria_m"), scn.factor)])
        if entries:
            if rows:
                rows.append("---")
            rows.append([f"\\multicolumn{{6}}{{l}}{{\\textit{{{tex(scn.title)}; unidade da nota: {scn.unit}}}}}"])
            rows += entries
    if not rows:
        return
    header = ["Família", "Estrutura", "Variante", "Taxa", "Perda", "Nota de validação"]
    out.add_table(latex_table("Escolhas feitas na validação, por família e cenário (RMSE de 50 passos na validação, "
                              "contra a medição; redes: média entre as sementes).", "tab:escolhas", header, rows,
                              "lllllr", note="$^\\dagger$ taxa de aprendizado na borda da grade (limitação registrada)."),
                  "tabela-escolhas-validacao")


def table_layer_a(scn, out):
    data = scn.test_json("camada-a.json")
    if not data or not data.get("familias"):
        return
    tests = data.get("testes", list(LAYER_A_TESTS))
    unit = data.get("unidade", scn.unit)
    header = ["Família"] + [f"{LAYER_A_TESTS.get(t, tex(t))} [{unit}]" for t in tests]
    def cell(fam, t):  # divergência no teste vale RMSE infinito (null no JSON, com a marca da família)
        if fam.get("divergente_por_teste", {}).get(t):
            return "infinito (divergência)"
        return num(fam["media_entre_membros"].get(t))

    rows = [[tex(LABELS.get(n, n))] + [cell(data["familias"][n], t) for t in tests] for n in ordered(data["familias"])]
    note = (f"Simulação livre de cada teste inteiro a partir de {data.get('historico', 50)} medições; RMSE a partir da "
            f"amostra {data.get('a_partir_da_amostra', 51)}; redes: média entre as sementes. A flecha sem "
            "extrapolação é o trecho inicial da simulação da flecha completa.")
    out.add_table(latex_table("E007, camada A: RMSE de simulação livre nos três testes oficiais do Silverbox.",
                              "tab:e007-camada-a", header, rows, "l" + "r" * len(tests), note=tex(note)),
                  "tabela-e007-camada-a")


def table_groups(scn, out):
    data = scn.test_json("grupos-amplitude.json")
    if not data or not data.get("familias"):
        return
    unit = scn.unit
    header = ["Família", f"Dentro da faixa [{unit}]", f"Fora da faixa [{unit}]"]
    rows = []
    for name in ordered(data["familias"]):
        mean, flags = data["familias"][name]["media_entre_membros"], data["familias"][name].get("divergente", {})
        rows.append([tex(LABELS.get(name, name))] + ["infinito (divergência)" if flags.get(k) else
                                                    num(scn.factor * mean[k]) if finite(mean.get(k)) else "n/d"
                                                    for k in ("dentro", "fora")])
    note = (f"{data.get('janelas_dentro', '?')} janelas dentro e {data.get('janelas_fora', '?')} fora da faixa de "
            f"|y| do treino (limite de {num(data.get('limite'))} {data.get('unidade', 'V')}); descritivo, sem "
            "bootstrap; redes: média entre as sementes.")
    out.add_table(latex_table("E007, camada B: RMSE de 50 passos por grupo de amplitude.", "tab:e007-grupos",
                              header, rows, "lrr", note=note), "tabela-e007-grupos-amplitude")


# ---------------------------------------------------------------------------------------------------------------
# Orquestração
# ---------------------------------------------------------------------------------------------------------------

def build(scenario_paths, noise_paths, cost_path, out, report):
    """Gera todas as figuras e tabelas possíveis em `out` (memória)."""
    plt = setup_matplotlib()
    scenarios = [Scenario(n, scenario_paths[n], report) for n in SCENARIO_ORDER if n in scenario_paths]
    scenarios += [Scenario(n, p, report) for n, p in scenario_paths.items() if n not in SCENARIO_ORDER]
    noise = {float(level): Scenario(f"E009-ruido-{level}", {"teste": path}, report)
             for level, path in noise_paths.items()}
    for scn in scenarios:
        fig_validation_curves(plt, scn, out, report)
        fig_traditional_scores(plt, scn, out, report)
        fig_examples(plt, scn, out, report)
        table_rmse(scn, out)
    fig_rmse_by_family(plt, scenarios, out, "medida")
    fig_rmse_by_family(plt, scenarios, out, "sem_ruido")
    fig_h3_forest(plt, scenarios, out)
    fig_horizons(plt, scenarios, out)
    fig_noise_sweep(plt, scenarios, noise, report, out)
    fig_data_sweep(plt, scenarios, report, out)
    for scn in scenarios:
        if scn.name == "E007":
            fig_amplitude_groups(plt, scn, out)
            table_layer_a(scn, out)
            table_groups(scn, out)
    costs = read_costs(cost_path, report) if cost_path and Path(cost_path).is_file() else {}
    if cost_path and not Path(cost_path).is_file():
        report.warn(f"Custo do E010: {cost_path} ausente; H2 sai sem o critério de custo.")
    table_h1(scenarios, out)
    table_h2(scenarios, costs, out)
    table_h3(scenarios, out)
    table_choices(scenarios, out)
    if not scenarios and not noise:
        report.warn("Nenhum cenário informado.")
    return out


def resolve(value, base):
    path = Path(value)
    return path if path.is_absolute() else Path(base) / path


def parse_arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cenario", nargs="+", action="append", default=[], metavar="NOME chave=pasta",
                        help="E005, E006, E007, E008a ou E008b seguido de trad=, gru=, mamba3=, teste=")
    parser.add_argument("--ruido", action="append", default=[], metavar="DESVIO=pasta",
                        help="E009: pasta do teste de um ponto novo da varredura de ruído (0.005, 0.01, 0.04)")
    parser.add_argument("--custo", type=Path, default=None, help=f"{COST_FILE} do E010 (opcional)")
    parser.add_argument("--mapa", type=Path, default=None, help="JSON com cenarios, ruido e custo")
    parser.add_argument("--figuras", type=Path, default=ROOT / "relatorio-3" / "figuras")
    parser.add_argument("--tabelas", type=Path, default=ROOT / "relatorio-3" / "tabelas")
    parser.add_argument("--sobrescrever", action="store_true", help="permite sobrescrever arquivos existentes")
    return parser.parse_args(argv)


def collect_inputs(args):
    scenarios, noise, cost = {}, {}, args.custo
    if args.mapa:
        base = args.mapa.resolve().parent
        data = json.loads(args.mapa.read_text(encoding="utf-8"))
        for name, paths in data.get("cenarios", {}).items():
            scenarios[name] = {k: resolve(v, base) for k, v in paths.items()}
        noise.update({str(k): resolve(v, base) for k, v in data.get("ruido", {}).items()})
        if cost is None and data.get("custo"):
            cost = resolve(data["custo"], base)
    for group in args.cenario:
        name, pairs = group[0], group[1:]
        for pair in pairs:
            key, sep, value = pair.partition("=")
            if not sep or key not in SCENARIO_KEYS:
                raise SystemExit(f"--cenario {name}: argumento inválido '{pair}' (use {', '.join(SCENARIO_KEYS)}=pasta)")
            scenarios.setdefault(name, {})[key] = Path(value)
    for pair in args.ruido:
        key, sep, value = pair.partition("=")
        if not sep:
            raise SystemExit(f"--ruido: argumento inválido '{pair}' (use desvio=pasta)")
        noise[key] = Path(value)
    return scenarios, noise, cost


def main(argv=None):
    args = parse_arguments(argv)
    scenarios, noise, cost = collect_inputs(args)
    report = Report()
    out = Output(args.figuras, args.tabelas)
    try:
        build(scenarios, noise, cost, out, report)
        written = out.write(args.sobrescrever)
    except (FileExistsError, ValueError) as error:
        print(f"ERRO: {error}", file=sys.stderr)
        return 1
    print(f"{len(written)} arquivo(s) gravado(s) em {args.figuras} e {args.tabelas}; {len(report.warnings)} aviso(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
