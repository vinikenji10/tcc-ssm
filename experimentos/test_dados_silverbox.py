"""Verificações de `dados_silverbox.py` sem o arquivo real.

Um registro sintético pequeno imita a estrutura do Silverbox: trecho inicial de amplitude crescente, folgas
calmas com offset na entrada e realizações de multisseno com extensão periódica antes de cada período. Os
testes que dependem do arquivo real (em `dados-externos/silverbox/`) são pulados quando ele não existe; eles
nunca abrem o teste final.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import numpy as np
from scipy.io import savemat
from scipy.signal import lfilter

import dados_silverbox as ds
from protocolo_v2 import DEVELOPMENT_FILE, MANIFEST_FILE, TEST_FILE, load_development, load_final_test, sha256_file

HERE = Path(__file__).resolve().parent
REAL_CONFIG, _ = ds.read_config(ds.CONFIG_FILE)

PERIOD, EXTENSION, ZEROS, REALIZATIONS, ARROW = 256, 80, 100, 10, 3000
OFFSET, NOISE, SEGMENT = 0.006, 2e-4, 64
TEST_MARK = 1000.0  # somado à saída dentro dos testes sintéticos, para achar vazamento


def synthetic_record(seed=0):
    """(u, y, config) com a estrutura do registro real em escala pequena; a saída é um filtro de 1ª ordem."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(size=ARROW + 40)
    arrow = np.convolve(noise, np.ones(4) / 4, mode="same")[:ARROW] * np.linspace(0, 0.08, ARROW)
    pieces, starts, cursor = [arrow], [], ARROW
    harmonics = np.arange(1, PERIOD // 4, 2)
    n = np.arange(PERIOD)
    for _ in range(REALIZATIONS):
        phases = rng.uniform(0, 2 * np.pi, harmonics.size)
        period = np.cos(2 * np.pi * np.outer(n, harmonics) / PERIOD + phases).sum(axis=1)
        period *= 0.02 / period.std()
        pieces += [np.zeros(ZEROS), period[-EXTENSION:], period]
        starts.append(cursor + ZEROS + EXTENSION)
        cursor += ZEROS + EXTENSION + PERIOD
    pieces.append(np.zeros(400))
    clean = np.concatenate(pieces)
    u = OFFSET + clean + rng.normal(0, NOISE, clean.size)
    y = lfilter([0.0, 0.5], [1.0, -0.9], clean) + rng.normal(0, 1e-4, clean.size)
    train_start = ARROW + ZEROS + 30
    multisine_end = starts[-1] + PERIOD - 3
    train_end = train_start + int((multisine_end - train_start) * 0.75)
    config = copy.deepcopy(REAL_CONFIG)
    config["data"].update(
        record_samples_min=multisine_end, multisine_period=PERIOD, realization_starts=starts,
        train_val=[train_start, train_end], segment_length=SEGMENT, steps=SEGMENT - 1,
        tests={"multisseno": [train_end, multisine_end], "flecha_completa": [10, ARROW + 40],
               "flecha_sem_extrapolacao": [10, int(0.8 * ARROW)]})
    return u, y, config


def config_bytes(config):
    return json.dumps(config, ensure_ascii=False).encode("utf-8")


class SyntheticStructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.u, cls.y, cls.config = synthetic_record()
        cls.report = ds.structure_report(cls.u, cls.config)

    def test_detects_realizations_and_gaps(self):
        self.assertTrue(self.report["indices_batem"], self.report["verificacoes"])
        detected = [r["periodo_detectado"] for r in self.report["realizacoes"]]
        np.testing.assert_allclose(detected, self.config["data"]["realization_starts"], atol=1)
        self.assertTrue(all(r["refinado"] for r in self.report["realizacoes"]))
        for gap in self.report["folgas"]:
            self.assertLessEqual(abs(gap["folga_entre_periodos"] - (ZEROS + EXTENSION)), 2)
            self.assertLessEqual(abs(gap["amostras_calmas"] - ZEROS), 6)
        self.assertEqual(self.report["folgas_configuradas"], [ZEROS + EXTENSION] * (REALIZATIONS - 1))

    def test_detects_arrow(self):
        arrow = self.report["flecha"]
        self.assertLessEqual(abs(arrow["fim"] - ARROW), 3)
        self.assertLess(abs(arrow["inicio_estimado_pelo_envelope"]), 0.05 * ARROW)

    def test_structure_uses_only_the_input(self):
        """A conferência só recebe a entrada e a configuração: a saída não está na assinatura."""
        self.assertNotIn("y", ds.structure_report.__code__.co_varnames[:ds.structure_report.__code__.co_argcount])

    def test_wrong_indices_are_reported_not_corrected(self):
        config = copy.deepcopy(self.config)
        config["data"]["realization_starts"] = [k + 150 for k in config["data"]["realization_starts"]]
        report = ds.structure_report(self.u, config)
        self.assertFalse(report["indices_batem"])
        self.assertFalse(report["verificacoes"]["inicio_de_cada_realizacao"])
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                ds.assemble(self.u, self.y, config, config_bytes(config), Path(tmp) / "e007", report, {})
            self.assertFalse((Path(tmp) / "e007").exists())


class SegmentationTest(unittest.TestCase):
    def setUp(self):
        _, _, self.config = synthetic_record()
        self.data = self.config["data"]

    def test_segments_stay_inside_one_realization(self):
        plan = ds.plan_segments(self.data)
        self.assertEqual(ds.check_plan(plan, self.data), [])
        periods = [(k, k + PERIOD) for k in self.data["realization_starts"]]
        for split in ("treino", "validacao"):
            for s in plan[split]:
                inside = [i + 1 for i, (a, b) in enumerate(periods) if a <= s["inicio"] and s["fim"] <= b]
                self.assertEqual(len(inside), 1, s)
                allowed = self.data["train_realizations" if split == "treino" else "validation_realizations"]
                self.assertIn(inside[0], allowed)
        per = PERIOD // SEGMENT
        self.assertEqual(len(plan["treino"]), 6 * per)
        self.assertEqual(len(plan["validacao"]), per)

    def test_realization_8_and_gaps_unused(self):
        plan = ds.plan_segments(self.data)
        k8 = self.data["realization_starts"][7]
        used = [(s["inicio"], s["fim"]) for split in ("treino", "validacao") for s in plan[split]]
        self.assertFalse(any(a < k8 + PERIOD and k8 < b for a, b in used))
        self.assertEqual(plan["descartado_em_train_val"]["realizacoes_fora"], [8])

    def test_check_plan_flags_a_segment_across_a_gap(self):
        plan = ds.plan_segments(self.data)
        k2 = self.data["realization_starts"][1]
        plan["treino"].append({"id": "treino-ruim", "inicio": k2 - SEGMENT // 2, "fim": k2 + SEGMENT // 2})
        self.assertTrue(any("cruza folga" in p for p in ds.check_plan(plan, self.data)))

    def test_test_segments(self):
        plan = ds.plan_segments(self.data)
        multisine = [s for s in plan["teste_final"] if s["id"].startswith("teste-multisseno")]
        arrow = [s for s in plan["teste_final"] if s["id"].startswith("teste-flecha_completa")]
        a, b = self.data["tests"]["flecha_completa"]
        self.assertEqual(len(arrow), (b - a) // SEGMENT)
        r8 = self.data["realization_starts"][7] + PERIOD - self.data["train_val"][1]
        r10 = self.data["tests"]["multisseno"][1] - self.data["realization_starts"][9]
        self.assertEqual(len(multisine), r8 // SEGMENT + PERIOD // SEGMENT + r10 // SEGMENT)

    def test_real_layout_counts(self):
        """A divisão da configuração real, sem o arquivo: 24 treino, 4 validação, 9 + 19 de teste."""
        data = REAL_CONFIG["data"]
        plan = ds.plan_segments(data)
        self.assertEqual(ds.check_plan(plan, data), [])
        self.assertEqual((len(plan["treino"]), len(plan["validacao"])), (24, 4))
        names = [s["id"].split("-")[1] for s in plan["teste_final"]]
        self.assertEqual((names.count("multisseno"), names.count("flecha_completa")), (9, 19))
        self.assertEqual(REAL_CONFIG["data"]["train_val"][1] - REAL_CONFIG["data"]["train_val"][0], 65062)
        self.assertEqual([b - a for a, b in zip(data["realization_starts"], data["realization_starts"][1:])],
                         [8692] * 9)


class AssemblyTest(unittest.TestCase):
    def test_development_and_final_test_are_separate(self):
        u, y, config = synthetic_record()
        marked = y.copy()
        for a, b in config["data"]["tests"].values():
            marked[a:b] += TEST_MARK
        report = ds.structure_report(u, config)
        with tempfile.TemporaryDirectory() as tmp:
            out, development, plan = ds.assemble(u, marked, config, config_bytes(config), Path(tmp) / "e007",
                                                 report, {"teste": True})
            loaded, manifest = load_development(out)
            self.assertEqual(sorted(loaded), sorted(f"{s}_{k}" for s in ("treino", "validacao")
                                                    for k in ("u", "y", "ids")))
            self.assertLess(np.abs(loaded["treino_y"]).max(), TEST_MARK / 2)
            self.assertLess(np.abs(loaded["validacao_y"]).max(), TEST_MARK / 2)
            self.assertEqual(loaded["treino_u"].shape, (24, SEGMENT - 1))
            self.assertEqual(loaded["treino_y"].shape, (24, SEGMENT))
            first = plan["treino"][0]
            np.testing.assert_array_equal(loaded["treino_u"][0], u[first["inicio"]:first["fim"] - 1])
            np.testing.assert_array_equal(loaded["treino_y"][0], marked[first["inicio"]:first["fim"]])
            self.assertEqual(manifest["arquivos_sha256"][TEST_FILE], sha256_file(out / TEST_FILE))
            self.assertEqual(manifest["contagem"], {"treino": 24, "validacao": 4,
                                                    "teste_final": len(plan["teste_final"])})
            self.assertTrue((out / "config.json").is_file() and (out / "normalizacao-treino.json").is_file())
            with self.assertRaises(FileNotFoundError):
                load_final_test(out, Path(tmp) / "nao-existe.json")
            with np.load(out / TEST_FILE) as f:  # só no sintético: confere o que foi gravado no teste
                test = {k: f[k] for k in f.files}
            self.assertGreater(test["teste_final_y"].min(), TEST_MARK / 2)
            a, b = config["data"]["tests"]["multisseno"]
            np.testing.assert_array_equal(test["camada_a_multisseno_u"], u[a:b])
            np.testing.assert_array_equal(test["camada_a_multisseno_y"], marked[a:b])
            with self.assertRaises(FileExistsError):
                ds.assemble(u, marked, config, config_bytes(config), out, report, {})


class ZipTest(unittest.TestCase):
    def make_zip(self, folder, names):
        path = Path(folder) / "teste.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for name in names:
                archive.writestr(name, b"conteudo")
        return path

    def test_refuses_unsafe_or_unexpected_members(self):
        expected = {"SilverboxFiles/SNLS80mV.mat"}
        cases = ["../fora.mat", "/absoluto.mat", "C:/unidade.mat", "SilverboxFiles/../../fora.mat",
                 "SilverboxFiles/programa.py"]
        for bad in cases:
            with tempfile.TemporaryDirectory() as tmp:
                path = self.make_zip(tmp, ["SilverboxFiles/SNLS80mV.mat", bad])
                out = Path(tmp) / "saida"
                out.mkdir()
                with self.assertRaises(ValueError, msg=bad):
                    ds.extract_member(path, "SilverboxFiles/SNLS80mV.mat", out, None, None, expected)
                self.assertEqual(list(out.iterdir()), [])
        self.assertTrue(ds.unsafe_member("a\\b.mat"))
        with self.assertRaises(ValueError):
            ds.extract_member(Path("x.zip"), "../x.mat", Path("."), None, None, expected)

    def test_extracts_only_the_named_member(self):
        expected = {"SilverboxFiles/", "SilverboxFiles/SNLS80mV.mat", "SilverboxFiles/README.txt"}
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_zip(tmp, ["SilverboxFiles/SNLS80mV.mat", "SilverboxFiles/README.txt"])
            out = Path(tmp) / "saida"
            out.mkdir()
            info = ds.extract_member(path, "SilverboxFiles/SNLS80mV.mat", out, None, None, expected)
            self.assertEqual([p.name for p in out.iterdir()], ["SNLS80mV.mat"])
            self.assertEqual(info["sha256"], ds.sha256_bytes(b"conteudo"))
            with self.assertRaises(ValueError):  # hash diferente do fixado
                ds.extract_member(path, "SilverboxFiles/SNLS80mV.mat", out, None, "0" * 64, expected)

    def test_download_refuses_html_and_wrong_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "pagina.html"
            page.write_text("<html><body>Entre na sua conta</body></html>", encoding="utf-8")
            target = Path(tmp) / "baixado" / "SilverboxFiles.zip"
            with self.assertRaises(ValueError):
                ds.download(page.as_uri(), target, expected_size=None, expected_sha256=None)
            self.assertFalse(target.exists())
            good = self.make_zip(tmp, ["SilverboxFiles/SNLS80mV.mat"])
            with self.assertRaises(ValueError):
                ds.download(good.as_uri(), target, expected_size=None, expected_sha256="0" * 64)
            self.assertFalse(target.exists())
            info = ds.download(good.as_uri(), target, expected_size=good.stat().st_size,
                               expected_sha256=ds.sha256_path(good))
            self.assertTrue(target.exists())
            self.assertEqual(info["sha256"], ds.sha256_path(good))


class ConversionTest(unittest.TestCase):
    def write_mat(self, folder, **variables):
        path = Path(folder) / "registro.mat"
        savemat(path, variables)
        return path

    def test_valid_conversion(self):
        u, y = np.linspace(0, 1, 50), np.linspace(1, 2, 50)
        with tempfile.TemporaryDirectory() as tmp:
            mat = self.write_mat(tmp, V1=u[None, :], V2=y[None, :], Ovld1=np.array([[0.0]]))
            report = ds.convert(mat, Path(tmp) / "conv" / "s.npz", None, None)
            self.assertEqual(report["amostras"], 50)
            self.assertEqual(report["indicadores_de_sobrecarga"], {"Ovld1": 0.0})
            got_u, got_y = ds.load_converted(Path(tmp) / "conv" / "s.npz", report["conteudo_sha256"])
            np.testing.assert_array_equal(got_u, u)
            np.testing.assert_array_equal(got_y, y)
            with self.assertRaises(ValueError):
                ds.load_converted(Path(tmp) / "conv" / "s.npz", "0" * 64)
            with self.assertRaises(ValueError):  # hash do .mat diferente do fixado
                ds.convert(mat, Path(tmp) / "conv" / "t.npz", None, "0" * 64)

    def test_rejects_bad_contents(self):
        good = np.ones((1, 20))
        bad_nan = good.copy()
        bad_nan[0, 3] = np.nan
        cases = {"sem V2": ({"V1": good}, ValueError),
                 "não finito": ({"V1": good, "V2": bad_nan}, ValueError),
                 "comprimentos": ({"V1": good, "V2": np.ones((1, 19))}, ValueError),
                 "matriz": ({"V1": np.ones((3, 20)), "V2": np.ones((3, 20))}, ValueError),
                 "complexo": ({"V1": good + 1j, "V2": good}, TypeError),
                 "texto": ({"V1": "abc", "V2": good}, TypeError)}
        for label, (variables, error) in cases.items():
            with tempfile.TemporaryDirectory() as tmp:
                mat = self.write_mat(tmp, **variables)
                with self.assertRaises(error, msg=label):
                    ds.convert(mat, Path(tmp) / "s.npz", None, None)
                self.assertFalse((Path(tmp) / "s.npz").exists(), label)

    def test_conversion_runs_isolated_with_numpy_and_scipy_only(self):
        """`python -I`: sem a pasta do script no caminho; a conversão não importa o protocolo."""
        with tempfile.TemporaryDirectory() as tmp:
            mat = self.write_mat(tmp, V1=np.ones((1, 10)), V2=np.zeros((1, 10)))
            code = ("import importlib.util, sys\n"
                    "spec = importlib.util.spec_from_file_location('ds', sys.argv[1])\n"
                    "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
                    "m.convert(sys.argv[2], sys.argv[3], None, None)\n"
                    "bad = [k for k in sys.modules if k.split('.')[0] in "
                    "('protocolo_v2', 'experimento_linear', 'experimento_duffing', 'torch')]\n"
                    "assert not bad, bad\n"
                    "assert sys.flags.isolated\n")
            result = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code, str(HERE / "dados_silverbox.py"),
                                     str(mat), str(Path(tmp) / "s.npz")], capture_output=True, text=True, cwd=tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((Path(tmp) / "s.npz").exists())


@unittest.skipUnless(ds.CONVERTED_FILE.is_file(), "arquivo real do Silverbox ausente")
class RealFileTest(unittest.TestCase):
    """Só a entrada e o desenvolvimento; o teste final não é aberto."""

    def test_converted_content_and_structure(self):
        u, _ = ds.load_converted()  # confere o hash fixado
        self.assertEqual(len(u), 131072)
        report = ds.structure_report(u, REAL_CONFIG)
        self.assertTrue(report["indices_batem"], report["verificacoes"])
        self.assertTrue(all(r["raias_fortes"] == 1342 and r["raia_forte_maxima"] == 2683
                            for r in report["realizacoes"]))

    @unittest.skipUnless((ds.SCENARIO_DIR / MANIFEST_FILE).is_file(), "cenário E007 não montado")
    def test_scenario_reads_with_load_development(self):
        development, manifest = load_development(ds.SCENARIO_DIR)
        self.assertEqual(development["treino_u"].shape, (24, 2047))
        self.assertEqual(development["validacao_y"].shape, (4, 2048))
        self.assertEqual(manifest["contagem"]["teste_final"], 28)
        self.assertEqual(sha256_file(ds.SCENARIO_DIR / TEST_FILE), manifest["arquivos_sha256"][TEST_FILE])
        self.assertEqual(sha256_file(ds.SCENARIO_DIR / DEVELOPMENT_FILE),
                         manifest["arquivos_sha256"][DEVELOPMENT_FILE])
        self.assertEqual((ds.SCENARIO_DIR / "config.json").read_bytes(), ds.CONFIG_FILE.read_bytes())


if __name__ == "__main__":
    unittest.main()
