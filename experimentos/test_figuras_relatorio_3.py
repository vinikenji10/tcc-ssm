"""Testes de `figuras_relatorio_3.py` com saídas sintéticas mínimas (criadas aqui, num diretório temporário).

Conferem: arquivos gerados, cenários e arquivos ausentes pulados, recusa de sobrescrever, e que o gerador nunca abre
`teste-final/` (a pasta existe, com arquivo ilegível, e o acesso a ela é interceptado).
"""
import builtins
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import figuras_relatorio_3 as fr

FAMILIES = ["persistencia", "arx", "narx_completo", "frols", "narx_se", "gru", "mamba3"]
BASE = {"persistencia": 0.40, "arx": 0.21, "narx_completo": 0.21, "frols": 0.21, "narx_se": 0.11, "gru": 0.23,
        "mamba3": 0.25}


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def family_block(scale, names=FAMILIES):
    return {n: {"point": BASE[n.split("_treino")[0]] * scale, "members": [BASE[n.split("_treino")[0]] * scale] * (
        5 if n.startswith(("gru", "mamba3")) else 1), "diverged": False,
        "seed_std": 0.002 if n.startswith(("gru", "mamba3")) else None,
        "interval": [BASE[n.split("_treino")[0]] * scale * 0.9, BASE[n.split("_treino")[0]] * scale * 1.1]}
        for n in names}


def comparison(a, b, difference, interval, verdict, pre=True):
    return {"a": a, "b": b, "difference": difference, "interval": interval, "verdict": verdict,
            "pre_registrada": pre}


def make_test_folder(folder, scale=1.0, extras=(), mamba_better=False, layer_a=False, predictions=False,
                     no_clean=False):
    names = FAMILIES + [f"{f}_treino{n}" for n in extras for f in ("arx", "frols", "narx_se", "gru", "mamba3")]
    sign = -1 if mamba_better else 1
    comps = [comparison("mamba3", "narx_se", sign * 0.14, [sign * 0.12, sign * 0.16] if sign > 0 else [-0.16, -0.12],
                        "b_menor" if sign > 0 else "a_menor"),
             comparison("mamba3", "gru", 0.0, [-0.01, 0.01], "equivalentes")]
    intervals = {}
    for target in ("medida",) if no_clean else ("medida", "sem_ruido"):
        for kind in ("trajectory", "endpoint"):
            for horizon in (1, 10, 50):
                intervals[f"{target}/{kind}/{horizon}"] = {
                    "families": family_block(scale * (1 + horizon / 50), names), "comparisons": comps,
                    "settings": {"confidence": 0.95}}
    h3 = {"network": "mamba3", "verdicts": {"narx_se": comps[0]["verdict"], "gru": "equivalentes"},
          "sustained": False, "confidence": 0.9833333333333333, "confirmatory": True,
          "comparisons": [{k: v for k, v in c.items() if k != "pre_registrada"} for c in comps]}
    write(folder / "intervalos-bootstrap.json", {"unit": "m", "intervals": intervals, "h3": h3})
    write(folder / "h1.json", {"rede": "mamba3", "aplicavel": True, "referencia": "sem_ruido", "horizonte_passos": 50,
                               "limiar": 0.1, "nrmse_por_semente": [0.2] * 5, "nrmse_medio": 0.2,
                               "valores_nao_finitos_por_semente": [0] * 5, "sustentada": False})
    units = {"signal": "V", "rmse_reported": "mV", "report_factor": 1000} if layer_a else \
        {"signal": "m", "rmse_reported": "m", "report_factor": 1}
    write(folder / "execucao.json", {"status": "concluido", "units": units})
    if layer_a:
        tests = list(fr.LAYER_A_TESTS)
        write(folder / "camada-a.json", {
            "testes": tests, "unidade": "mV", "historico": 50, "origem": 50, "a_partir_da_amostra": 51,
            "familias": {n: {"membros": [], "media_entre_membros": {t: 7.0 + i for i, t in enumerate(tests)}}
                         for n in FAMILIES}})
        write(folder / "grupos-amplitude.json", {
            "limite": 0.2, "unidade": "V", "janelas_dentro": 100, "janelas_fora": 20, "familias": {
                n: {"membros": [], "media_entre_membros": {"dentro": 0.004, "fora": None if n == "gru" else 0.02}}
                for n in FAMILIES}})
    if predictions:
        rng = np.random.default_rng(0)
        n_origins, horizon = 30, 50
        targets = rng.normal(size=(n_origins, horizon))
        arrays = {"origens": np.stack([np.arange(n_origins) % 3, 256 + 16 * np.arange(n_origins)], axis=1),
                  "alvos": targets, "alvos_sem_ruido": targets * 0.9}
        for family in FAMILIES:
            members = 5 if family in fr.NETWORKS else 1
            for k in range(members):
                arrays[f"{family}__m{k}"] = targets * 0.9 + 0.05 * rng.normal(size=targets.shape)
        np.savez(folder / fr.PREDICTIONS_FILE, **arrays)


def make_network_folder(folder, family, rates=(1e-3, 1e-2), chosen="lr1e-2-one_step"):
    candidates = []
    for rate in rates:
        for loss in ("one_step", "multi_step"):
            label = f"lr{rate:.0e}".replace("e-0", "e-") + f"-{loss}"
            candidates.append({"rotulo": label, "taxa": rate, "perda": loss, "parameters": 35087})
            for seed in (1, 2):
                run = folder / "treinos" / label / f"semente{seed}"
                run.mkdir(parents=True)
                epochs = np.arange(1, 21)
                values = 0.5 / np.sqrt(epochs) + 0.01 * seed + rate
                lines = ["epoca,perda_treino,segundos_treino,rmse_validacao_m,divergiu,melhorou"] + [
                    f"{e},1.0,0.1,{v},False,True" for e, v in zip(epochs, values)]
                (run / "curvas.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
                write(run / "treino.json", {"ponto_valido": True, "melhor_epoca": 20,
                                            "melhor_rmse_validacao_m": float(values[-1])})
    write(folder / "selecao-validacao.json", {
        "familia": family, "candidatos": candidates, "escolhida": chosen,
        "entrada_familia": {"escolha": {"familia": family, "rotulo": chosen, "taxa": 1e-2, "perda": "one_step",
                                        "taxa_na_borda": True},
                            "nota_validacao": {"rmse_trajetoria_m": 0.22}}})


def make_traditional_folder(folder):
    def cand(structure, variant, score, **extra):
        return {"estrutura": structure, "variante": variant, "score": score, "discarded": False, "parameters": 5,
                **extra}

    arx = [cand({"output_order": ny, "input_order": nu}, v, 0.3 / ny + (0.01 if v == "janela" else 0))
           for ny in (1, 2, 4) for nu in (1, 2) for v in ("medido", "janela")]
    narx = [cand({"order": n, "degree": g}, v, 0.3 / (n + g)) for n in (1, 2, 3) for g in (2, 3)
            for v in ("medido", "janela")]
    frols = [cand({"dictionary_order": 3, "dictionary_degree": 2, "n_terms": k, "output_lags": 3, "input_lags": 3},
                  v, 0.3 / k) for k in (1, 2, 4, 6) for v in ("medido", "janela")]
    frols.append(cand({"dictionary_order": 3, "dictionary_degree": 2, "n_terms": 8}, "medido", None))  # descartado
    frols[-1]["discarded"] = True
    se = [cand({"start_model": "x", "dictionary_order": 3, "dictionary_degree": 2, "n_terms": 6}, v, 0.1)
          for v in ("medido", "janela")]
    families = {}
    for name, items in (("arx", arx), ("narx_completo", narx), ("frols", frols), ("narx_se", se)):
        best = min((c for c in items if c["score"] is not None), key=lambda c: c["score"])
        families[name] = {"escolhido": {**best, "modelo": name}, "candidatos": items}
    write(folder / "selecao-validacao.json", {"cenario": "E006", "familias": families,
                                              "melhor_tradicional": "narx_se"})


def make_scenario(root, name, **kwargs):
    paths = {"teste": root / name / "teste", "trad": root / name / "trad", "gru": root / name / "gru",
             "mamba3": root / name / "mamba3"}
    make_test_folder(paths["teste"], **kwargs)
    make_traditional_folder(paths["trad"])
    make_network_folder(paths["gru"], "gru")
    make_network_folder(paths["mamba3"], "mamba3")
    return paths


def arguments(paths_by_scenario, root, extra=()):
    argv = []
    for name, paths in paths_by_scenario.items():
        argv += ["--cenario", name] + [f"{k}={v}" for k, v in paths.items()]
    return argv + ["--figuras", str(root / "saida" / "figuras"), "--tabelas", str(root / "saida" / "tabelas"),
                   *extra]


def run_main(argv):
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        code = fr.main(argv)
    return code, err.getvalue()


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def full_inputs(self):
        scenarios = {"E005": make_scenario(self.root, "E005", scale=0.1, no_clean=True),
                     "E006": make_scenario(self.root, "E006", extras=(2, 5, 10), predictions=True),
                     "E007": make_scenario(self.root, "E007", layer_a=True, mamba_better=True)}
        noise = []
        for level in ("0.005", "0.01", "0.04"):
            folder = self.root / f"ruido-{level}"
            make_test_folder(folder, scale=1 + float(level) * 10)
            noise += ["--ruido", f"{level}={folder}"]
        write(self.root / "custo-registros.json", {"E005": {"mamba3": {"segundos_relogio": 5000.0},
                                                            "narx_se": {"segundos_relogio": 20.0}}})
        return scenarios, noise + ["--custo", str(self.root / "custo-registros.json")]

    def test_gera_todos_os_arquivos(self):
        scenarios, extra = self.full_inputs()
        code, err = run_main(arguments(scenarios, self.root, extra))
        self.assertEqual(code, 0, err)
        figures, tables = self.root / "saida" / "figuras", self.root / "saida" / "tabelas"
        stems = ["curvas-validacao-E005", "curvas-validacao-E006", "curvas-validacao-E007",
                 "notas-validacao-tradicionais-E006", "rmse-teste-por-familia", "rmse-teste-sem-ruido-por-familia",
                 "h3-diferencas-pareadas", "rmse-por-horizonte", "e009-ruido", "e009-dados",
                 "e007-grupos-amplitude", "trajetorias-exemplo-E006"]
        for stem in stems:
            for extension in ("pdf", "png"):
                self.assertTrue((figures / f"{stem}.{extension}").stat().st_size > 1000, f"{stem}.{extension}")
        for stem in ["tabela-rmse-teste-E005", "tabela-rmse-teste-E006", "tabela-rmse-teste-E007", "tabela-h1",
                     "tabela-h2", "tabela-h3", "tabela-escolhas-validacao", "tabela-e007-camada-a",
                     "tabela-e007-grupos-amplitude"]:
            self.assertTrue((tables / f"{stem}.tex").is_file(), stem)
        self.assertIn("previsoes-teste-final.npz ausente", err)  # E005 e E007 não têm o arquivo
        # E007: valores em mV; vírgula decimal; booktabs.
        camada_a = (tables / "tabela-e007-camada-a.tex").read_text(encoding="utf-8")
        self.assertIn("\\toprule", camada_a)
        self.assertIn("[mV]", camada_a)
        self.assertIn("7,00", camada_a)
        # E007: diferença (V) de 0,14 convertida para mV no H3.
        h3 = (tables / "tabela-h3.tex").read_text(encoding="utf-8")
        self.assertIn("98,33", h3)
        self.assertIn("Mamba-3 melhor", h3)
        self.assertIn("competidor melhor", h3)
        self.assertIn("Cenários confirmatórios ausentes: E008a", h3)

    def test_h2_com_custo(self):
        scenarios, extra = self.full_inputs()
        run_main(arguments(scenarios, self.root, extra))
        h2 = (self.root / "saida" / "tabelas" / "tabela-h2.tex").read_text(encoding="utf-8")
        self.assertIn("250", h2)  # 5000 / 20
        self.assertIn("\\textbf{sustentada}", h2)

    def test_h2_sem_custo(self):
        paths = {"E005": make_scenario(self.root, "E005", scale=0.1)}
        code, err = run_main(arguments(paths, self.root, ["--custo", str(self.root / "nao-existe.json")]))
        self.assertEqual(code, 0, err)
        h2 = (self.root / "saida" / "tabelas" / "tabela-h2.tex").read_text(encoding="utf-8")
        self.assertIn("custo não avaliado", h2)
        self.assertIn("nao-existe.json", err)

    def test_pula_cenarios_e_arquivos_ausentes(self):
        paths = make_scenario(self.root, "E006")
        for sub in ("gru", "mamba3"):
            for child in sorted((paths[sub]).rglob("*"), reverse=True):
                child.unlink() if child.is_file() else child.rmdir()
            paths[sub].rmdir()
        (paths["teste"] / "h1.json").unlink()
        missing = {"E005": {"teste": self.root / "E005" / "teste", "trad": self.root / "E005" / "trad"},
                   "E006": paths}
        report = fr.Report(quiet=True)
        out = fr.Output(self.root / "f", self.root / "t")
        fr.build(missing, {}, None, out, report)
        names = {p.name for p in out.files}
        self.assertIn("notas-validacao-tradicionais-E006.png", names)
        self.assertIn("rmse-teste-por-familia.png", names)
        self.assertNotIn("curvas-validacao-E006.png", names)
        self.assertNotIn("curvas-validacao-E005.png", names)
        self.assertNotIn("tabela-rmse-teste-E005.tex", names)
        self.assertNotIn("tabela-h1.tex", names)
        self.assertTrue(any("h1.json" in w for w in report.warnings))
        self.assertTrue(any("E005" in w and "intervalos-bootstrap.json" in w for w in report.warnings))

    def test_sem_nenhum_cenario_nao_falha(self):
        code, err = run_main(arguments({}, self.root))
        self.assertEqual(code, 0, err)
        self.assertIn("Nenhum cenário", err)

    def test_recusa_sobrescrever(self):
        scenarios = {"E006": make_scenario(self.root, "E006")}
        argv = arguments(scenarios, self.root)
        self.assertEqual(run_main(argv)[0], 0)
        target = self.root / "saida" / "tabelas" / "tabela-h3.tex"
        target.write_text("conteúdo anterior", encoding="utf-8")
        before = {p: p.read_bytes() for p in (self.root / "saida").rglob("*") if p.is_file()}
        code, err = run_main(argv)
        self.assertEqual(code, 1)
        self.assertIn("--sobrescrever", err)
        self.assertEqual(before, {p: p.read_bytes() for p in (self.root / "saida").rglob("*") if p.is_file()})
        code, err = run_main(argv + ["--sobrescrever"])
        self.assertEqual(code, 0, err)
        self.assertNotEqual(target.read_text(encoding="utf-8"), "conteúdo anterior")

    def test_nunca_abre_teste_final(self):
        scenarios = {"E006": make_scenario(self.root, "E006", predictions=True)}
        final = self.root / "E006" / "dados" / fr.FINAL_TEST_DIR
        final.mkdir(parents=True)
        (final / "teste-final.npz").write_bytes(os.urandom(256))
        (final / "uso-teste-final.jsonl").write_bytes(b"\xff\xfe\x00 ilegivel")
        forbidden = []

        def guard(function):
            def wrapper(path, *args, **kwargs):
                if isinstance(path, (str, bytes, os.PathLike)) and FINAL in os.fsdecode(path).replace("\\", "/"):
                    forbidden.append(os.fsdecode(path))
                    raise AssertionError(f"acesso proibido a {path}")
                return function(path, *args, **kwargs)
            return wrapper

        FINAL = f"/{fr.FINAL_TEST_DIR}"
        with mock.patch.object(builtins, "open", guard(builtins.open)), mock.patch.object(io, "open", guard(io.open)), \
                mock.patch.object(os, "scandir", guard(os.scandir)), mock.patch.object(os, "listdir", guard(os.listdir)), \
                mock.patch.object(os, "stat", guard(os.stat)):
            code, err = run_main(arguments(scenarios, self.root))
        self.assertEqual(code, 0, err)
        self.assertEqual(forbidden, [])

    def test_recusa_caminho_que_passa_por_teste_final(self):
        paths = make_scenario(self.root, "E006")
        bad = self.root / "E006" / "dados" / fr.FINAL_TEST_DIR
        bad.mkdir(parents=True)
        paths["teste"] = bad
        code, err = run_main(arguments({"E006": paths}, self.root))
        self.assertEqual(code, 1)
        self.assertIn(fr.FINAL_TEST_DIR, err)
        self.assertFalse((self.root / "saida").exists())

    def test_divergencia_e_valores_nao_finitos(self):
        paths = make_scenario(self.root, "E006")
        path = paths["teste"] / "intervalos-bootstrap.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for block in data["intervals"].values():
            block["families"]["gru"].update({"point": None, "interval": None, "diverged": True})
        write(path, data)
        code, err = run_main(arguments({"E006": paths}, self.root))
        self.assertEqual(code, 0, err)
        table = (self.root / "saida" / "tabelas" / "tabela-rmse-teste-E006.tex").read_text(encoding="utf-8")
        self.assertIn("diverge", table)


class HelperTests(unittest.TestCase):
    def test_numeros_com_virgula(self):
        self.assertEqual(fr.num(0.2134), "0,213")
        self.assertEqual(fr.num(12.345), "12,3")
        self.assertEqual(fr.num(-0.0191), "$-$0,0191")
        self.assertEqual(fr.num(0.0009), "$9{,}00\\times10^{-4}$")
        self.assertEqual(fr.num(None), "n/d")
        self.assertEqual(fr.percent_text(0.9833333333333333), "98,33 %")
        self.assertEqual(fr.percent_text(0.95), "95 %")

    def test_leitor_de_custos_tolerante(self):
        report = fr.Report(quiet=True)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "custo-registros.json"
            write(path, [{"cenario": "E005", "familia": "Mamba-3", "segundos": 10.0},
                         {"cenario": "E005", "familia": "ARX", "segundos_relogio": 0.5},
                         {"cenario": "E005", "familia": "ARX", "segundos_relogio": 0.5}])
            self.assertEqual(fr.read_costs(path, report), {("E005", "mamba3"): 10.0, ("E005", "arx"): 1.0})
            write(path, {"E005": {"gru": 3, "mamba3": {"segundos": 4}}})
            self.assertEqual(fr.read_costs(path, report), {("E005", "gru"): 3.0, ("E005", "mamba3"): 4.0})
            self.assertEqual(fr.read_costs(Path(tmp) / "x.json", report), {})

    def test_leitor_de_custos_formato_do_custo_e010(self):
        report = fr.Report(quiet=True)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "custo-registros.json"
            write(path, {"formato": "x", "cenario": "E005", "melhor_tradicional": "narx_se",
                         "h2_custo": {"rede": "mamba3", "melhor_tradicional": "narx_se",
                                      "contra_todas_as_tradicionais": {"numerador_s": 9000.0, "denominador_s": 70.0},
                                      "contra_a_familia_do_melhor_tradicional": {"numerador_s": 9000.0,
                                                                                 "denominador_s": 2.0}}})
            self.assertEqual(fr.read_costs(path, report), {("E005", "mamba3"): 9000.0, ("E005", "narx_se"): 70.0})


if __name__ == "__main__":
    unittest.main()
