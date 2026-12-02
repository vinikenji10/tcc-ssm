"""Verificações de `congelar_pos_teste.py` (seleção pós-teste do adendo de 02/12/2026, seção 4.3).

Tudo na CPU, com dados temporários numa pasta de `tempfile` (fora do repositório): cópia de config-duffing-v2.json
com a semente 4242 (fora do pré-registro), ruído de 0,01 m e 3/2/2 trajetórias de 600 entradas. A seleção "original"
temporária tem persistência, ARX (adaptador `arx_medido`) e uma GRU de `experimento_neural_v2.py --smoke` (escolha
levada à borda de cima, lr1e-2-one_step, pela nota). As execuções extras são de `experimento_pos_teste.py --smoke`,
em processos próprios: `mamba1` (busca sem extensão), `gru_taxa` (extensão sobre a GRU original, sem mudança e com
mudança) e `gru_600ep` (treino longo). Ponta a ponta, `teste_novo_pos_teste.py ler --ensaio` e uma leitura completa
num teste novo temporário (semente 4343) aceitam a seleção gravada. Leva alguns minutos.

    cd experimentos && PYTHONUTF8=1 python -m unittest test_congelar_pos_teste -v   (tudo com --device cpu e TCC_DEVICE=cpu)
"""
import builtins
import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import numpy as np

import congelar_pos_teste as cpt  # importa avaliar_teste_final (CUBLAS_WORKSPACE_CONFIG) antes do torch
import teste_novo_pos_teste as tnp
import avaliar_teste_final as av
import experimento_neural_v2
import experimento_pos_teste as ept
import protocolo_v2
import torch
import treino_neural_v2 as tn
from experimento_linear import Persistence, fit_arx
from protocolo_v2 import (DEFAULT_CODE_FILES, StepModelAdapter, build_members, evaluation_settings, freeze_selection,
                          generate_from_config, load_development, load_frozen_selection, read_json, sha256_file,
                          validation_score, write_json)

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
NEW_SEED = 4343
ORIGINAL_CODE = sorted(set(DEFAULT_CODE_FILES) | set(tn.NETWORK_CODE_FILES))
ORIGINAL_H3 = {"rede": "mamba3", "competidores": ["melhor_tradicional", "gru"], "confianca": 0.95,
               "confirmatorio": False}


def make_data(root):
    config = json.loads((HERE / "config-duffing-v2.json").read_text(encoding="utf-8"))
    config["seed"] = 4242
    config["scenario"] = "temporário (testes do congelador pós-teste)"
    config["data"].update(train_episodes=3, validation_episodes=2, test_episodes=2, steps=600,
                          measurement_noise_std=0.01)
    config["bootstrap"]["resamples"] = 1000
    path = Path(root) / "config-temporaria.json"
    path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return generate_from_config(path, Path(root) / "resultados" / "dados")


def override_scores(module, scores):
    """Troca a nota da etapa 1 de alguns candidatos: muda só a escolha, nenhum treino."""
    real = module.candidate_entry

    def patched(plan, lr, loss, records, stage, *rest, **kwargs):
        entry = real(plan, lr, loss, records, stage, *rest, **kwargs)
        if stage == 1 and entry["rotulo"] in scores:
            entry["nota"] = scores[entry["rotulo"]]
        return entry
    return mock.patch.object(module, "candidate_entry", patched)


class NoFinalTest:
    """`np.load` e `open` que falham em caminhos com `teste-final`; guarda os caminhos abertos."""

    def __init__(self):
        self.seen = []

    def check(self, path):
        try:
            text = os.fsdecode(os.fspath(path)).replace("\\", "/")
        except TypeError:
            return
        self.seen.append(text)
        if "teste-final" in text:
            raise AssertionError(f"tentou abrir {text}")

    def __enter__(self):
        real_load, real_open = np.load, builtins.open

        def guarded_load(file, *args, **kwargs):
            self.check(file)
            return real_load(file, *args, **kwargs)

        def guarded_open(file, *args, **kwargs):
            self.check(file)
            return real_open(file, *args, **kwargs)
        self.stack = contextlib.ExitStack()
        for patch in (mock.patch.object(np, "load", guarded_load), mock.patch("builtins.open", guarded_open),
                      mock.patch("io.open", guarded_open),
                      mock.patch.object(protocolo_v2, "load_final_test", side_effect=AssertionError("teste final"))):
            self.stack.enter_context(patch)
        return self

    def __exit__(self, *exc):
        self.stack.close()
        return False


class PostTestSelectionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = (torch.get_num_threads(), torch.are_deterministic_algorithms_enabled())
        cls.device = mock.patch.dict(os.environ, {"TCC_DEVICE": "cpu"})
        cls.device.start()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name).resolve()
        cls.results = cls.root / "resultados"
        cls.data_dir = make_data(cls.root).resolve()
        cls.development, _ = load_development(cls.data_dir)
        cls.settings = evaluation_settings(read_json(cls.data_dir / "config.json"))
        quiet = contextlib.redirect_stdout(io.StringIO())
        with quiet:
            cls.base = cls.results / "base-gru"  # busca original da GRU, escolha levada à borda de cima
            with override_scores(experimento_neural_v2, {"lr1e-2-one_step": 1e-6}):
                experimento_neural_v2.main(["--dados", str(cls.data_dir), "--familia", "gru", "--saida",
                                            str(cls.base), "--device", "cpu", "--smoke"])
            tn.configure_determinism(av.TORCH_THREADS)  # as notas da original saem nas condições da conferência
            cls.original = cls.freeze_original()
            cls.mamba1 = cls.results / "mamba1"
            assert ept.main(cls.arguments("busca", cls.mamba1, "--sem-estender-borda", family="mamba1")) == 0
            cls.gru_600ep = cls.results / "gru-600ep"
            assert ept.main(cls.arguments("longo", cls.gru_600ep, "--taxa", "0.003")) == 0
            cls.gru_taxa_same = cls.results / "gru-taxa"  # empate exato: a escolha não muda
            with override_scores(ept, {"lr3e-2-one_step": 1e-6, "lr3e-2-multi_step": 1e-6}):
                assert ept.main(cls.arguments("extensao", cls.gru_taxa_same, "--base", str(cls.base),
                                              "--taxa-extra", "0.03")) == 0
            cls.gru_taxa_changed = cls.results / "gru-taxa-muda"
            shutil.copytree(cls.gru_taxa_same, cls.gru_taxa_changed)
            with override_scores(ept, {"lr3e-2-multi_step": 1e-7}):
                assert ept.main(cls.arguments("extensao", cls.gru_taxa_changed, "--base", str(cls.base),
                                              "--taxa-extra", "0.03")) == 0
        assert read_json(cls.gru_taxa_same / "selecao-validacao.json")["extensao"]["mudou"] is False
        assert read_json(cls.gru_taxa_changed / "selecao-validacao.json")["extensao"]["mudou"] is True

    @classmethod
    def tearDownClass(cls):
        cls.device.stop()
        threads, deterministic = cls.saved
        torch.set_num_threads(threads)
        torch.use_deterministic_algorithms(deterministic)
        cls.tmp.cleanup()

    @classmethod
    def arguments(cls, mode, out, *extra, family="gru"):
        return [mode, "--dados", str(cls.data_dir), "--familia", family, "--saida", str(out), "--device", "cpu",
                "--smoke", *extra]

    @classmethod
    def score(cls, model):
        return validation_score([model], cls.development, cls.settings)["members"][0]["rmse_trajectory_m"]

    @classmethod
    def freeze_original(cls):
        arx = fit_arx(cls.development["treino_u"], cls.development["treino_y"], 4, 4)
        write_json(cls.results / "modelo-arx.json", arx.to_dict())
        families = {
            "persistencia": {"adaptador": "persistencia", "escolha": {},
                             "nota_validacao": {"rmse_trajetoria_m": cls.score(StepModelAdapter(Persistence())),
                                                "horizonte_passos": 50}, "membros": [{"semente": None}]},
            "arx": {"adaptador": "arx_medido", "escolha": {"familia": "arx", "parametros": arx.parameters},
                    "nota_validacao": {"rmse_trajetoria_m": cls.score(StepModelAdapter(arx)), "horizonte_passos": 50},
                    "membros": [{"semente": None, "artefatos": {"modelo": "modelo-arx.json"}}]},
            "gru": experimento_neural_v2.family_entry(cls.base, cls.results)}
        path = cls.results / "selecao-original.json"
        freeze_selection(path, scenario="temporário (testes do congelador pós-teste)", data_dir=cls.data_dir,
                         families=families, best_traditional="arx",
                         comparisons=[("mamba3", "melhor_tradicional"), ("mamba3", "gru")], h3=ORIGINAL_H3,
                         code_files=ORIGINAL_CODE, notes={"execucoes": {"gru": "base-gru"}})
        return path

    def output(self, label, folder=None):
        return (folder or self.results) / f"{self._testMethodName}-{label}.json"

    def freeze(self, extras, label="selecao", folder=None, **kwargs):
        return cpt.build_post_test_selection(self.original, extras, self.output(label, folder), allow_smoke=True,
                                             **kwargs)

    def copy_run(self, source, label, change_plan=None, change_record=None):
        """Cópia de uma execução na mesma pasta (os caminhos relativos à base continuam valendo), com alterações."""
        target = self.results / f"{self._testMethodName}-{label}"
        shutil.copytree(source, target)
        for name, change in (("plano.json", change_plan), ("selecao-validacao.json", change_record)):
            if change:
                value = read_json(target / name)
                change(value)
                write_json(target / name, value)
        return target

    # -------------------------------------------------------------------------------------------------

    def test_outside_the_repository(self):
        self.assertNotIn(REPO, self.root.parents)

    def test_selection_with_extras_is_frozen_and_reloads(self):
        folder = self.root / "outra-pasta"  # pasta diferente da original: os caminhos são reescritos
        extras = {"gru_600ep": self.gru_600ep, "mamba1": self.mamba1, "gru_taxa": self.gru_taxa_changed}
        with NoFinalTest() as guard:
            self.freeze(extras, folder=folder)
        self.assertFalse(any("teste-final" in p for p in guard.seen))
        path = self.output("selecao", folder)
        selection = load_frozen_selection(path, check_code=True)
        original = load_frozen_selection(self.original, check_code=True)
        self.assertEqual(list(selection["familias"]), ["persistencia", "arx", "gru", "mamba1", "gru_taxa", "gru_600ep"])
        self.assertEqual(selection["cenario"], original["cenario"])
        self.assertEqual(selection["melhor_tradicional"], "arx")
        self.assertIsNone(selection["h3"])
        self.assertEqual(protocolo_v2.selection_data_dir(selection, path), self.data_dir)
        self.assertEqual({k: v for k, v in selection["dados"].items() if k != "diretorio"},
                         {k: v for k, v in original["dados"].items() if k != "diretorio"})
        # As famílias originais, sem mudança: só o caminho dos artefatos muda; arquivo e SHA-256 são os mesmos.
        for name, entry in original["familias"].items():
            copied = selection["familias"][name]
            self.assertEqual({k: v for k, v in copied.items() if k != "membros"},
                             {k: v for k, v in entry.items() if k != "membros"}, name)
            self.assertEqual(len(copied["membros"]), len(entry["membros"]))
            for a, b in zip(copied["membros"], entry["membros"]):
                self.assertEqual(a["semente"], b["semente"])
                self.assertEqual(set(a["artefatos"]), set(b["artefatos"]))
                for label, artifact in a["artefatos"].items():
                    self.assertEqual(artifact["sha256"], b["artefatos"][label]["sha256"])
                    self.assertEqual((folder / artifact["caminho"]).resolve(),
                                     (self.results / b["artefatos"][label]["caminho"]).resolve())
                    if label == "modelo" and name == "gru":
                        self.assertTrue(artifact["caminho"].startswith("../resultados/"))
        # Código: as chaves da original (mesmo hash) e os arquivos desta fase.
        code = selection["codigo_sha256"]
        for key, digest in original["codigo_sha256"].items():
            self.assertEqual(code[key], digest, key)
        self.assertTrue(set(cpt.POST_TEST_CODE) <= set(code))
        self.assertIn("experimentos/congelar_pos_teste.py", code)
        self.assertIn("experimentos/mamba1_referencia.py", code)
        # Extras: adaptador pós-teste, reconhecidos como redes pela leitura, nota conferida.
        for name in ("mamba1", "gru_taxa", "gru_600ep"):
            entry = selection["familias"][name]
            self.assertEqual(entry["adaptador"], "redes_pos_teste:load_member")
            self.assertTrue(entry["exploratoria"])
            self.assertEqual(entry["pos_teste"]["nome"], name)
            self.assertEqual(tnp.family_role(name, entry), "rede")
            members = build_members(entry, {"selection_dir": folder, "development": self.development},
                                    code_sha256=code)
            result = validation_score(members, self.development, self.settings)
            note = entry["nota_validacao"]
            self.assertEqual(result["score"], note["rmse_trajetoria_m"])
            self.assertEqual(note["por_semente"], {str(m["semente"]): r["rmse_trajectory_m"]
                                                   for m, r in zip(entry["membros"], result["members"])})
            self.assertTrue(note["recalculada_no_congelamento"])
            self.assertEqual(note["dispositivo_do_congelamento"], ["cpu"])
            self.assertEqual(note["maquina_do_congelamento"]["hostname"], ept.machine_info()["hostname"])
            run = {"mamba1": self.mamba1, "gru_taxa": self.gru_taxa_changed, "gru_600ep": self.gru_600ep}[name]
            search = read_json(run / "selecao-validacao.json")["entrada_familia"]["nota_validacao"]
            self.assertEqual(note["nota_validacao_da_busca"], search)
            self.assertEqual(note["nota_da_busca_m"], search["rmse_trajetoria_m"])
            self.assertEqual(note["por_semente_da_busca"], search["por_semente"])
            self.assertEqual(note["diferenca_relativa_congelamento_busca"], 0.0)  # mesma máquina e dispositivo
            self.assertEqual(sorted(note["maquina_de_treino_por_semente"]), ["1", "2", "3", "4", "5"])
            for seed, training in note["maquina_de_treino_por_semente"].items():
                record = read_json((folder / entry["membros"][int(seed) - 1]["artefatos"]["modelo"]["caminho"])
                                   .parent / "treino.json")
                self.assertEqual(training["maquina"], record["maquina"])
                self.assertEqual(training["dispositivo"], "cpu")
            check = selection["notas"]["familias_extras"][name]["nota_validacao"]
            self.assertEqual(check["nota_congelada_m"], note["rmse_trajetoria_m"])
            self.assertEqual(check["avisos"], [])
            self.assertEqual(check["dispositivo"], ["cpu"])
        self.assertEqual(selection["familias"]["mamba1"]["escolha"]["familia"], "mamba1")
        self.assertEqual(selection["familias"]["gru_taxa"]["escolha"]["taxa"], 0.03)
        self.assertEqual(selection["familias"]["gru_600ep"]["escolha"]["modo"], "longo")
        self.assertEqual(selection["comparacoes"], [["gru", "arx"], ["mamba1", "arx"], ["gru_taxa", "arx"],
                                                    ["gru_600ep", "arx"], ["gru", "mamba1"], ["gru", "gru_taxa"],
                                                    ["gru", "gru_600ep"], ["mamba1", "gru_taxa"],
                                                    ["mamba1", "gru_600ep"], ["gru_taxa", "gru_600ep"]])
        notes = selection["notas"]
        for text in ("adendo de 02/12/2026", "Exploratória", "não muda H1, H2 nem H3",
                     "Nunca usada para ler o teste final antigo", "testes novos", "E007"):
            self.assertIn(text, notes["uso"])
        self.assertEqual(notes["selecao_original"]["h3"], ORIGINAL_H3)
        self.assertEqual(notes["selecao_original"]["sha256"], sha256_file(self.original))
        self.assertEqual(notes["familias_originais"]["ausentes_entre_as_sete"],
                         ["narx_completo", "frols", "narx_se", "mamba3"])
        self.assertEqual(notes["extensoes_sem_mudanca"], {})
        self.assertEqual(sorted(notes["execucoes_smoke"]), ["gru_600ep", "gru_taxa", "mamba1"])
        self.assertEqual(notes["conferencia_antes_de_gravar"]["membros_reconstruidos"],
                         {"persistencia": 1, "arx": 1, "gru": 5, "mamba1": 5, "gru_taxa": 5, "gru_600ep": 5})
        before = path.read_bytes()
        with self.assertRaises(FileExistsError):  # recusa sobrescrever
            self.freeze(extras, folder=folder)
        self.assertEqual(path.read_bytes(), before)

    def test_unchanged_extension_is_a_note_not_a_family(self):
        selection = self.freeze({"gru_taxa": self.gru_taxa_same})
        self.assertEqual(list(selection["familias"]), ["persistencia", "arx", "gru"])
        note = selection["notas"]["extensoes_sem_mudanca"]["gru_taxa"]
        self.assertIn("não mudou", note["registro"])
        self.assertEqual(note["extensao"]["mudou"], False)
        self.assertEqual(note["base_da_extensao"]["escolhida"], "lr1e-2-one_step")
        self.assertEqual(selection["notas"]["familias_extras"], {})
        reloaded = load_frozen_selection(self.output("selecao"), check_code=True)
        self.assertEqual(reloaded["familias"]["gru"]["membros"],
                         load_frozen_selection(self.original)["familias"]["gru"]["membros"])

    def test_search_note_does_not_change_the_frozen_note(self):
        """A nota gravada é a recalculada no congelamento (outra GPU no treino não muda nada aqui): uma nota da busca
        alterada artificialmente fica registrada, com a diferença e um aviso, sem mudar a nota congelada."""
        def inflate(record):
            note = record["entrada_familia"]["nota_validacao"]
            note["rmse_trajetoria_m"] *= 1 + 1e-4
            note["por_semente"] = {seed: value * (1 + 1e-4) for seed, value in note["por_semente"].items()}
        altered = self.copy_run(self.gru_600ep, "busca-alterada", change_record=inflate)
        reference = self.freeze({"gru_600ep": self.gru_600ep}, "referencia")["familias"]["gru_600ep"]["nota_validacao"]
        selection = self.freeze({"gru_600ep": altered}, "alterada")
        note = selection["familias"]["gru_600ep"]["nota_validacao"]
        self.assertEqual(note["rmse_trajetoria_m"], reference["rmse_trajetoria_m"])
        self.assertEqual(note["por_semente"], reference["por_semente"])
        self.assertEqual(note["nota_da_busca_m"], reference["rmse_trajetoria_m"] * (1 + 1e-4))
        self.assertAlmostEqual(note["diferenca_relativa_congelamento_busca"], 1e-4 / (1 + 1e-4), places=12)
        for seed, difference in note["diferenca_relativa_congelamento_busca_por_semente"].items():
            self.assertAlmostEqual(difference, 1e-4 / (1 + 1e-4), places=12, msg=seed)
        warnings_ = selection["notas"]["conferencia_antes_de_gravar"]["avisos"]
        self.assertEqual(len(warnings_), 5)
        self.assertTrue(all(text.startswith("gru_600ep: semente") for text in warnings_))
        # A leitura reconfere a nota gravada (recalculada) com 1e-6: o ensaio passa.
        test_dir = tnp.generate_new_test(self.data_dir, NEW_SEED, self.root / f"{self._testMethodName}-teste-novo")
        with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
            warnings.simplefilter("ignore", RuntimeWarning)
            out = tnp.read_new_test(self.output("alterada"), test_dir, self.root / f"{self._testMethodName}-ensaio",
                                    rehearsal_only=True)
        self.assertTrue(read_json(out / tnp.REHEARSAL_FILE)["confere"])

    def test_rehearsal_writes_nothing(self):
        out = self.output("ensaio")
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            result = cpt.main(["--selecao-original", str(self.original), "--extra", f"gru_600ep={self.gru_600ep}",
                               "--extra", f"gru_taxa={self.gru_taxa_same}", "--saida", str(out), "--ensaio",
                               "--permitir-smoke"])
        self.assertTrue(result["ensaio"])
        self.assertFalse(out.exists())
        self.assertEqual(list(result["familias"]), ["persistencia", "arx", "gru", "gru_600ep"])
        self.assertIn("Ensaio (nada gravado)", printed.getvalue())
        self.assertIn("gru_taxa", printed.getvalue())

    def test_refusals(self):
        out = self.output("recusada")
        for value in ("mamba2=x", "gru=x", "persistencia=x", "mamba3=x", "mamba1", "=x", "mamba1="):
            with self.subTest(value=value), self.assertRaises(ValueError):
                cpt.parse_extras([value])
        with self.assertRaisesRegex(ValueError, "repetida"):
            cpt.parse_extras([f"mamba1={self.mamba1}", f"mamba1={self.mamba1}"])
        with self.assertRaisesRegex(ValueError, "smoke"):
            cpt.build_post_test_selection(self.original, {"gru_600ep": self.gru_600ep}, out)
        cases = {
            "família": ({"mamba3_600ep": self.gru_600ep}, ValueError, "família"),
            "modo": ({"gru_taxa": self.gru_600ep}, ValueError, "modo"),
            "executor original": ({"gru_600ep": self.base}, ValueError, "não é uma execução pós-teste"),
            "dados": ({"gru_600ep": self.copy_run(self.gru_600ep, "dados", change_plan=lambda p: p["dados"].update(
                desenvolvimento_sha256="0" * 64))}, ValueError, "outros dados"),
            "entrada nula": ({"gru_600ep": self.copy_run(self.gru_600ep, "nula", change_record=lambda r: r.update(
                entrada_familia=None))}, ValueError, "nula"),
            "código": ({"gru_600ep": self.copy_run(self.gru_600ep, "codigo", change_plan=lambda p: p["codigo_sha256"]
                       .update({"experimentos/treino_neural_v2.py": "0" * 64}))}, ValueError, "código alterado"),
            "nota da busca nula": ({"gru_600ep": self.copy_run(self.gru_600ep, "nota-nula", change_record=lambda r: r[
                "entrada_familia"]["nota_validacao"].update(rmse_trajetoria_m=None))}, ValueError, "nula"),
            "base de outra escolha": ({"gru_taxa": self.copy_run(self.gru_taxa_same, "base", change_plan=lambda p: p[
                "extensao"]["base"].update(escolhida="lr3e-3-one_step"))}, ValueError, "busca da seleção original"),
        }
        tampered = self.copy_run(self.gru_600ep, "treino")
        record_path = tampered / "treinos" / "longo-2ep-lr3e-3-multi_step" / "semente1" / "treino.json"
        record = read_json(record_path)
        record["modelo_sha256"] = "0" * 64
        write_json(record_path, record)
        cases["checkpoint diferente do treino"] = ({"gru_600ep": tampered}, ValueError, "SHA-256 diferente")
        for label, (extras, error, pattern) in cases.items():
            with self.subTest(caso=label), self.assertRaisesRegex(error, pattern):
                cpt.build_post_test_selection(self.original, extras, out, allow_smoke=True)
            self.assertFalse(out.exists())
        out.write_text("{}", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            cpt.build_post_test_selection(self.original, {"gru_600ep": self.gru_600ep}, out, allow_smoke=True)
        self.assertEqual(out.read_text(encoding="utf-8"), "{}")

    def test_new_test_reading_accepts_the_selection(self):
        """Ponta a ponta: a seleção pós-teste (na mesma pasta da original) passa por `ler --ensaio` e por uma leitura
        completa de um teste novo temporário, com as famílias extras reconhecidas como redes."""
        extras = {"mamba1": self.mamba1, "gru_taxa": self.gru_taxa_changed, "gru_600ep": self.gru_600ep}
        self.freeze(extras)
        path = self.output("selecao")
        test_dir = tnp.generate_new_test(self.data_dir, NEW_SEED, self.root / "teste-novo")
        with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
            warnings.simplefilter("ignore", RuntimeWarning)  # ambiente numérico (OPENBLAS_NUM_THREADS) só avisa
            with mock.patch.object(tnp, "load_new_test", side_effect=AssertionError("o ensaio abriu o teste novo")):
                rehearsal = tnp.main(["ler", "--selecao", str(path), "--teste", str(test_dir), "--saida",
                                      str(self.root / "leitura-ensaio"), "--ensaio"])
            record = read_json(rehearsal / tnp.REHEARSAL_FILE)
            self.assertTrue(record["confere"])
            self.assertEqual([f["familia"] for f in record["familias"]],
                             ["persistencia", "arx", "gru", "mamba1", "gru_taxa", "gru_600ep"])
            self.assertFalse((test_dir / tnp.NEW_USAGE_LOG).exists())
            reading = tnp.read_new_test(path, test_dir, self.root / "leitura")
        self.assertEqual(len(tnp.read_usage_log(test_dir)), 1)
        evaluation = read_json(reading / tnp.EVALUATION_FILE)
        self.assertEqual(evaluation["papeis"], {"persistencia": "persistencia", "arx": "tradicional", "gru": "rede",
                                                "mamba1": "rede", "gru_taxa": "rede", "gru_600ep": "rede"})
        self.assertEqual(list(evaluation["protocolo"]["familias"]),
                         ["persistencia", "arx", "gru", "mamba1", "gru_taxa", "gru_600ep"])
        intervals = read_json(reading / tnp.INTERVALS_FILE)
        self.assertEqual(intervals["pares"], read_json(path)["comparacoes"])
        replication = read_json(reading / tnp.REPLICATION_FILE)
        self.assertEqual(replication["familias_originais"], ["persistencia", "arx", "gru"])
        execution = read_json(reading / tnp.EXECUTION_FILE)
        self.assertEqual(execution["status"], "concluido")
        self.assertEqual(execution["codigo_sha256"], read_json(path)["codigo_sha256"])


if __name__ == "__main__":
    unittest.main()
