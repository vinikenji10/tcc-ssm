# figuras_slides.py -- figuras novas dos slides (fase pós-teste), a partir de dados-figuras.json, que
# dados_figuras_slides.py extrai dos JSON de resultados/ e confere com o relatório 3.
#
# Uso (de qualquer pasta; caminhos absolutos):
#   python dados_figuras_slides.py <tcc-ssm>/resultados <tcc-ssm>/apresentacao/figuras/dados-figuras.json
#   <tcc-ssm>/.venv/Scripts/python.exe figuras_slides.py <tcc-ssm>/apresentacao/figuras/dados-figuras.json \
#       <tcc-ssm>/apresentacao/figuras
#
# Estilo: o de experimentos/figuras_relatorio_3.py (mesmas cores por família, DejaVu Sans, sem bordas de cima e da
# direita, ponto com intervalo de 95 % e traços das sementes). Cor nova: Mamba-1 (#C0399A, a da página de
# situação). As redes também têm marcador próprio (GRU círculo, Mamba-1 quadrado, Mamba-3 losango), porque o verde
# do Mamba-3 e o azul-petróleo da GRU, herdados das figuras do relatório, ficam próximos. Figuras do tamanho final
# no slide (largura útil de cerca de 14 cm), com fonte de 9 pt.
import json
import math
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "tcc-ssm-matplotlib"))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator  # noqa: E402

COLORS = {"narx_completo": "#B91C1C", "narx_se": "#D97706", "gru": "#0E7490", "mamba1": "#C0399A",
          "mamba3": "#059669"}
MARKERS = {"narx_completo": "o", "narx_se": "o", "gru": "o", "mamba1": "s", "mamba3": "D"}
LABELS = {"narx_completo": "NARX completo", "narx_se": "NARX-SE", "gru": "GRU", "mamba1": "Mamba-1",
          "mamba3": "Mamba-3"}
INK, MUTED = "#1F2937", "#6B7280"

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.2, "savefig.dpi": 200, "font.family": "DejaVu Sans", "pdf.fonttype": 42,
                     "axes.titlesize": 9, "xtick.labelsize": 8.5, "ytick.labelsize": 9, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})


def virgula(v):
    texto = f"{v:g}"
    return texto.replace(".", ",")


def eixo_log(ax, ticks, lim):
    ax.set_xscale("log")
    ax.set_xlim(*lim)
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: virgula(v)))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y", alpha=0)


def salvar(fig, pasta, nome):
    for ext in ("pdf", "png"):
        fig.savefig(pasta / f"{nome}.{ext}", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------------
# Figura 1: testes novos, RMSE de 50 passos contra a medição, com intervalo de 95 % (mm)
# ---------------------------------------------------------------------------------------------------------------
TITULOS_TN = {"E005": "E005\nsem ruído", "E006": "E006\ncom ruído", "E008a": "E008a\npatamares",
              "E008b": "E008b\nmultisseno"}
EIXO_TN = {"E005": ([1, 3, 10, 30], (0.45, 75)), "E006": ([20, 22, 24], (19.5, 24.4)),
           "E008a": ([25, 30, 40], (24.5, 50)), "E008b": ([12, 15, 20, 25], (11.0, 27))}


def figura_teste_novo(dados, pasta):
    cenarios = ["E005", "E006", "E008a", "E008b"]
    fig, axes = plt.subplots(1, 4, figsize=(5.6, 2.05), layout="constrained", sharey=True)
    linhas = ["trad", "gru", "mamba1", "mamba3"]  # de cima para baixo
    for ax, c in zip(axes, cenarios):
        tn = dados["teste_novo"][c]
        ticks, lim = EIXO_TN[c]
        for i, chave in enumerate(linhas):
            y = len(linhas) - 1 - i
            nome = tn["melhor_tradicional"] if chave == "trad" else chave
            fam = tn["familias"][nome]
            cor = COLORS[nome]
            if chave == "trad":
                if fam["diverged"]:
                    ax.text(0.5, y, f"{LABELS[nome]}\ndivergiu", transform=ax.get_yaxis_transform(), ha="center",
                            va="center", fontsize=7.5, color=INK, linespacing=1.3)
                    continue
                ponto_mm = 1000 * fam["point"]
                if ponto_mm < lim[0]:  # fora da escala (E005: NARX completo quase exato)
                    mantissa, expoente = f"{fam['point']:.1e}".split("e")
                    ax.plot([lim[0] * 1.15], [y], marker="<", color=cor, ms=7, zorder=5)
                    ax.text(lim[0] * 1.55, y, f"{LABELS[nome]}:\n{mantissa.replace('.', ',')}"
                            f"$\\times$10$^{{{int(expoente)}}}$ m", ha="left", va="center", fontsize=7,
                            color=INK, linespacing=1.35)
                    continue
                # rótulo acima do intervalo, sem sair do painel: perto da borda esquerda, alinhado pela esquerda
                # do intervalo; perto da direita, pela direita
                def fracao(v):  # posição em fração da largura do painel (eixo logarítmico)
                    return math.log(v / lim[0]) / math.log(lim[1] / lim[0])

                lo, hi = 1000 * fam["interval"][0], 1000 * fam["interval"][1]
                meio = fracao(math.sqrt(lo * hi))
                if meio < 0.3:
                    x_rot, ha = max(fracao(lo), 0.06), "left"
                elif meio > 0.7:
                    x_rot, ha = min(fracao(hi), 0.94), "right"
                else:
                    x_rot, ha = meio, "center"
                ax.text(x_rot, y + 0.32, LABELS[nome], transform=ax.get_yaxis_transform(), ha=ha, va="bottom",
                        fontsize=7, color=INK)
            membros = [1000 * m for m in fam["members"] if m is not None and math.isfinite(m)]
            if len(membros) > 1:
                ax.plot(membros, [y] * len(membros), "|", color=MUTED, ms=7, mew=0.9, zorder=2)
            ax.hlines(y, 1000 * fam["interval"][0], 1000 * fam["interval"][1], color=cor, lw=2.2, zorder=3)
            ax.plot(1000 * fam["point"], y, MARKERS[nome], color=cor, mec="white", mew=0.8, ms=6.5, zorder=4)
        eixo_log(ax, ticks, lim)
        ax.set_title(TITULOS_TN[c], fontsize=8.5, linespacing=1.0)
        ax.set_ylim(-0.6, len(linhas) - 0.3)
    axes[0].set_yticks(range(4), ["Mamba-3", "Mamba-1", "GRU", "Melhor\ntradicional"][::1])
    axes[0].set_yticklabels(["Mamba-3", "Mamba-1", "GRU", "Melhor\ntradicional"])
    for lab in axes[0].get_yticklabels():
        lab.set_linespacing(0.95)
    fig.supxlabel("RMSE de 50 passos contra a medição [mm], escala logarítmica", fontsize=8.5)
    salvar(fig, pasta, "teste-novo-redes")


# ---------------------------------------------------------------------------------------------------------------
# Figura 2: registros de treino, taxa 3e-3, perda de vários passos, sementes 1 e 2 (mm; E007 em mV)
# ---------------------------------------------------------------------------------------------------------------
TITULOS_TR = {"E005": "E005", "E006": "E006", "E007": "E007 [mV]", "E008a": "E008a", "E008b": "E008b"}
# Limites com pelo menos 11 % do painel livres de cada lado (em escala log), para nenhum marcador tocar a moldura.
EIXO_TR = {"E005": ([1, 3, 10], (0.4, 25)), "E006": ([20, 24, 28], (19.3, 28.6)),
           "E007": ([0.5, 1, 2], (0.42, 2.3)), "E008a": ([25, 30, 40], (24.0, 45.5)),
           "E008b": ([12, 15, 20], (10.4, 23))}


def figura_treino(dados, pasta):
    cenarios = ["E005", "E006", "E007", "E008a", "E008b"]
    redes = ["gru", "mamba1", "mamba3"]  # de cima para baixo
    fig, axes = plt.subplots(1, 5, figsize=(5.6, 1.8), layout="constrained", sharey=True)
    for ax, c in zip(axes, cenarios):
        linha = dados["treino"][f"{c}|3e-3"]
        fator = 1.0 if c == "E007" else 1000.0  # E007 já está em mV
        ticks, lim = EIXO_TR[c]
        for i, rede in enumerate(redes):
            y = len(redes) - 1 - i
            tr, va = fator * linha[rede]["treino"], fator * linha[rede]["validacao"]
            ax.plot([tr, va], [y, y], color=MUTED, lw=0.9, zorder=2)
            ax.plot(tr, y, MARKERS[rede], color=COLORS[rede], mec="white", mew=0.8, ms=6.5, zorder=4)
            ax.plot(va, y, MARKERS[rede], mfc="white", mec=COLORS[rede], mew=1.6, ms=6.5, zorder=3)
        eixo_log(ax, ticks, lim)
        ax.set_title(TITULOS_TR[c], fontsize=8.5)
        ax.set_ylim(-0.6, len(redes) - 0.4)
    axes[0].set_yticks(range(3), [LABELS[r] for r in reversed(redes)])
    marcas = [Line2D([], [], ls="", marker="o", color=MUTED, mec="white", ms=6.5,
                     label="RMSE aproximado no treino"),
              Line2D([], [], ls="", marker="o", mfc="white", mec=MUTED, mew=1.6, ms=6.5,
                     label="nota de validação do mesmo treino")]
    fig.legend(handles=marcas, loc="outside upper center", ncols=2, fontsize=8, frameon=False)
    fig.supxlabel("RMSE de 50 passos [mm] (E007: [mV]), escala logarítmica", fontsize=8.5)
    salvar(fig, pasta, "registros-treino-redes")


if __name__ == "__main__":
    dados = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    pasta = Path(sys.argv[2])
    figura_teste_novo(dados, pasta)
    figura_treino(dados, pasta)
    print("figuras gravadas em", pasta)
