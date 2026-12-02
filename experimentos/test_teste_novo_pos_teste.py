"""Verificações de `teste_novo_pos_teste.py` (geração do teste novo, leitura única, `--recalcular` e latência).

Tudo na CPU, com dados temporários em pastas de `tempfile`: configurações copiadas de `config-duffing-v2.json` e de
`resultados/e008a-dados-v1/config.json` (só leitura), com tamanhos pequenos e sementes fora do pré-registro (a do
teste novo é 4242). As seleções temporárias têm persistência, ARX (adaptador `arx_medido` do protocolo) e duas GRUs
minúsculas treinadas por 1 época com `treino_neural_v2.train_run` (uma delas no papel do Mamba-3, só para exercitar
H1, H3 e as comparações entre redes). Um teste substitui `np.load` e `open` por versões que falham em qualquer caminho
com `teste-final`."""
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

import teste_novo_pos_teste as tnp  # importa avaliar_teste_final (CUBLAS_WORKSPACE_CONFIG) antes do torch
import avaliar_teste_final as av
import protocolo_v2
import treino_neural_v2 as tn
from experimento_linear import Persistence, evaluation_origins, fit_arx
from protocolo_v2 import (DEFAULT_CODE_FILES, EXCITATIONS, MANIFEST_FILE, PLANTS, StepModelAdapter, build_members,
                          bootstrap_families, evaluate_members, evaluation_settings, freeze_selection,
                          generate_dataset, json_safe, load_development, read_json, save_dataset, sha256_file,
                          validate_config, validation_score, write_json)

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "resultados"
NETWORK_CODE = DEFAULT_CODE_FILES + ("experimentos/treino_neural_v2.py",)
NEW_SEED = 4242
H3_CONFIDENCE = 1 - 0.05 / 3
OUTPUTS = (tnp.EVALUATION_FILE, tnp.INTERVALS_FILE, tnp.REPLICATION_FILE, tnp.REHEARSAL_FILE, tnp.USAGE_COPY)
NEW_TEST_FILES = {"config.json", MANIFEST_FILE, tnp.NEW_TEST_FILE, tnp.NEW_STATES_FILE}


def small_config(source=HERE / "config-duffing-v2.json", *, noise=0.01, seed=7, scenario="E006", steps=600,
                 sizes=(3, 2, 4)):
    config = json.loads(Path(source).read_text(encoding="utf-8"))
    config["scenario"], config["seed"] = scenario, seed
    config["data"].update(train_episodes=sizes[0], validation_episodes=sizes[1], test_episodes=sizes[2], steps=steps)
    if noise is not None:
        config["data"]["measurement_noise_std"] = noise
    config["bootstrap"]["resamples"] = 1000
    validate_config(config)
    return config


def make_original(directory, config):
    """Pasta de dados de um cenário, como `protocolo_v2.py gerar` (com `teste-final/`, que nunca é aberto)."""
    plant = PLANTS[config["plant"]["model"]](config)
    data, states, manifest = generate_dataset(plant, EXCITATIONS[config["excitation"]["type"]], config)
    return save_dataset(directory, data, states, manifest, (json.dumps(config, indent=2) + "\n").encode("utf-8"))


def load_npz(path):
    with np.load(path, allow_pickle=False) as f:
        return {k: f[k] for k in f.files}


def files_of(folder):
    return {p.relative_to(folder).as_posix() for p in Path(folder).rglob("*") if p.is_file()}


class NoFinalTest:
    """`np.load`, `open` e `io.open` que falham em caminhos com `teste-final`; guarda os caminhos abertos."""

    def __init__(self):
        self.seen = []

    def check(self, path):
        try:
            text = os.fsdecode(os.fspath(path))
        except TypeError:
            return
        self.seen.append(text.replace("\\", "/"))
        if "teste-final" in self.seen[-1]:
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
                      mock.patch.object(protocolo_v2, "load_final_test", side_effect=AssertionError("teste final")),
                      mock.patch.object(av, "load_final_test", side_effect=AssertionError("teste final"))):
            self.stack.enter_context(patch)
        return self

    def __exit__(self, *exc):
        self.stack.close()
        return False


# ---------------------------------------------------------------------------------------------------
# gerar

class GenerateChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.config = small_config(noise=0.02)
        self.original = make_original(self.root / "e006", self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def test_writes_only_the_new_test_and_is_reproducible(self):
        first = tnp.generate_new_test(self.original, NEW_SEED, self.root / "a")
        with contextlib.redirect_stdout(io.StringIO()):
            second = tnp.main(["gerar", "--dados-originais", str(self.original), "--semente", str(NEW_SEED),
                               "--saida", str(self.root / "b")])
        for folder in (first, second):
            self.assertEqual(files_of(folder), NEW_TEST_FILES)
        a, b = load_npz(first / tnp.NEW_TEST_FILE), load_npz(second / tnp.NEW_TEST_FILE)
        self.assertEqual(set(a), {"teste_novo_u", "teste_novo_y", "teste_novo_y_limpo", "teste_novo_ids"})
        self.assertEqual(a["teste_novo_u"].shape, (4, 600))
        self.assertEqual(a["teste_novo_y"].shape, (4, 601))
        self.assertEqual(list(a["teste_novo_ids"]), [f"teste_final-{i:03d}" for i in range(4)])
        for key in a:
            np.testing.assert_array_equal(a[key], b[key])
        states = load_npz(first / tnp.NEW_STATES_FILE)
        self.assertEqual(set(states), {"teste_novo_x"})
        self.assertEqual(states["teste_novo_x"].shape, (4, 601, 2))
        m1, m2 = read_json(first / MANIFEST_FILE), read_json(second / MANIFEST_FILE)
        self.assertEqual(m1["conteudo_sha256"], m2["conteudo_sha256"])
        self.assertEqual(len(m1["trajetorias"]), 4)
        self.assertEqual(m1["trajetorias_descartadas_sem_gravar"], {"treino": 3, "validacao": 2})
        self.assertFalse(any("treino" in k or "validacao" in k for k in a))
        new_config = read_json(first / "config.json")
        self.assertEqual(new_config["seed"], NEW_SEED)
        self.assertEqual(new_config["procedencia"]["semente_original"], self.config["seed"])
        self.assertEqual(new_config["procedencia"]["natureza"], "teste novo pós-teste")
        self.assertEqual(new_config["procedencia"]["config_original_sha256"],
                         read_json(self.original / MANIFEST_FILE)["configuracao_sha256"])
        self.assertEqual({k: v for k, v in new_config.items() if k not in ("seed", "procedencia")},
                         {k: v for k, v in self.config.items() if k != "seed"})
        with self.assertRaises(FileExistsError):
            tnp.generate_new_test(self.original, NEW_SEED, first)

    def test_new_test_is_the_test_block_of_generate_dataset(self):
        out = tnp.generate_new_test(self.original, NEW_SEED, self.root / "novo")
        config = {**self.config, "seed": NEW_SEED}
        data, states, _ = generate_dataset(PLANTS["duffing"](config), EXCITATIONS["aprbs"], config)
        test = load_npz(out / tnp.NEW_TEST_FILE)
        for key in ("u", "y", "y_limpo", "ids"):
            np.testing.assert_array_equal(test[f"teste_novo_{key}"], data[f"teste_final_{key}"], key)
        np.testing.assert_array_equal(load_npz(out / tnp.NEW_STATES_FILE)["teste_novo_x"], states["teste_final_x"])
        # E não é o teste final original (outra semente).
        original, _, _ = generate_dataset(PLANTS["duffing"](self.config), EXCITATIONS["aprbs"], self.config)
        self.assertFalse(np.array_equal(test["teste_novo_u"], original["teste_final_u"]))

    def test_configurations_that_differ_only_in_noise_share_the_clean_output(self):
        quiet = make_original(self.root / "e005", {**self.config, "scenario": "E005",
                                                   "data": {**self.config["data"], "measurement_noise_std": 0.0}})
        noisy = tnp.generate_new_test(self.original, NEW_SEED, self.root / "e006-novo")
        clean = tnp.generate_new_test(quiet, NEW_SEED, self.root / "e005-novo")
        a, b = load_npz(noisy / tnp.NEW_TEST_FILE), load_npz(clean / tnp.NEW_TEST_FILE)
        np.testing.assert_array_equal(a["teste_novo_u"], b["teste_novo_u"])
        np.testing.assert_array_equal(a["teste_novo_y_limpo"], b["teste_novo_y_limpo"])
        np.testing.assert_array_equal(b["teste_novo_y"], b["teste_novo_y_limpo"])  # E005: sem ruído
        self.assertFalse(np.array_equal(a["teste_novo_y"], a["teste_novo_y_limpo"]))
        np.testing.assert_array_equal(load_npz(noisy / tnp.NEW_STATES_FILE)["teste_novo_x"],
                                      load_npz(clean / tnp.NEW_STATES_FILE)["teste_novo_x"])
        self.assertTrue(read_json(noisy / MANIFEST_FILE)["ruido"])
        self.assertFalse(read_json(clean / MANIFEST_FILE)["ruido"])

    def test_manifest_records_hashes_spawn_keys_and_the_original_development(self):
        out = tnp.generate_new_test(self.original, NEW_SEED, self.root / "novo")
        manifest = read_json(out / MANIFEST_FILE)
        self.assertEqual(manifest["formato"], tnp.NEW_TEST_FORMAT)
        self.assertEqual(manifest["natureza"], "exploratória pós-teste; não muda H1–H3")
        self.assertEqual(set(manifest["arquivos_sha256"]), NEW_TEST_FILES - {MANIFEST_FILE})
        for name, digest in manifest["arquivos_sha256"].items():
            self.assertEqual(sha256_file(out / name), digest, name)
        original = read_json(self.original / MANIFEST_FILE)
        self.assertEqual(manifest["cenario_original"]["desenvolvimento_sha256"],
                         original["arquivos_sha256"]["dados-desenvolvimento.npz"])
        self.assertEqual(manifest["cenario_original"]["configuracao_sha256"], original["configuracao_sha256"])
        children = np.random.SeedSequence(NEW_SEED).spawn(3 + 2 + 4)
        self.assertEqual([t["spawn_key"] for t in manifest["trajetorias"]],
                         [list(c.spawn_key) for c in children[5:]])
        self.assertEqual(manifest["desvio_ruido_m"], 0.02)

    def test_refuses_the_original_and_the_reserved_seeds(self):
        for seed in (self.config["seed"], 20261121, 20261122, 20261123, 20261026, -1):
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                tnp.generate_new_test(self.original, seed, self.root / f"semente-{seed}")
            self.assertFalse((self.root / f"semente-{seed}").exists())

    def test_e008_plant_and_recorded_noise(self):
        """A planta do E008 vem do registro de `plantas_v2`; o desvio do ruído é o gravado (0,025 m no E008a)."""
        config = small_config(RESULTS / "e008a-dados-v1" / "config.json", noise=None, seed=11, scenario="E008a",
                              steps=400, sizes=(2, 1, 3))
        self.assertEqual(config["data"]["measurement_noise_std"], 0.025)
        original = make_original(self.root / "e008a", config)
        out = tnp.generate_new_test(original, NEW_SEED, self.root / "e008a-novo")
        expected, _, _ = generate_dataset(PLANTS["saturation_friction"]({**config, "seed": NEW_SEED}),
                                          EXCITATIONS["aprbs"], {**config, "seed": NEW_SEED})
        test = load_npz(out / tnp.NEW_TEST_FILE)
        np.testing.assert_array_equal(test["teste_novo_y"], expected["teste_final_y"])
        self.assertEqual(read_json(out / MANIFEST_FILE)["desvio_ruido_m"], 0.025)
        self.assertEqual(read_json(out / "config.json")["data"]["measurement_noise_std"], 0.025)


# ---------------------------------------------------------------------------------------------------
# ler e latencia

class Scenario:
    """Cenário pequeno com seleção congelada: persistência, ARX e duas GRUs minúsculas (1 época)."""

    TRAINING = {"loss": "one_step", "learning_rate": 1e-2, "max_epochs": 1, "max_minutes": 5, "batch_size": 32,
                "loss_settings": {"window": 128, "window_stride": 64, "loss_skip": 16}, "weight_decay": 0.0,
                "grad_clip": 1.0, "eval_every": 1, "patience_evaluations": 10}

    def __init__(self, root):
        self.root = Path(root)
        self.config = small_config(noise=0.01)
        self.data_dir = make_original(self.root / "dados", self.config)
        self.development, _ = load_development(self.data_dir)
        self.settings = evaluation_settings(self.config)
        arx = fit_arx(self.development["treino_u"], self.development["treino_y"], 4, 4)
        write_json(self.root / "modelo-arx.json", arx.to_dict())
        self.families = {
            "persistencia": {"adaptador": "persistencia", "escolha": {},
                             "nota_validacao": {"rmse_trajetoria_m": self.score(StepModelAdapter(Persistence())),
                                                "horizonte_passos": 50}, "membros": [{"semente": None}]},
            "arx": {"adaptador": "arx_medido",
                    "escolha": {"familia": "arx", "parametros": arx.parameters, "output_order": 4, "input_order": 4},
                    "nota_validacao": {"rmse_trajetoria_m": self.score(StepModelAdapter(arx)), "horizonte_passos": 50},
                    "membros": [{"semente": None, "artefatos": {"modelo": "modelo-arx.json"}}]},
            "mamba3": self.network("mamba3", 3),  # GRU minúscula no papel do Mamba-3 (só para o teste)
            "gru": self.network("gru", 4)}
        self.selection = self.freeze("selecao.json")

    def score(self, model):
        return validation_score([model], self.development, self.settings)["members"][0]["rmse_trajectory_m"]

    def network(self, label, hidden):
        members, scores = [], {}
        for seed in (1, 2):
            record, state = tn.train_run("gru", {"input_size": 2, "hidden_size": hidden}, self.TRAINING, seed,
                                         self.development, self.settings, "cpu")
            assert state is not None, "a GRU minúscula não teve ponto válido"
            path = self.root / f"{label}-semente{seed}.pt"
            tn.save_checkpoint(path, record, state)
            scores[str(seed)] = self.score(tn.load_checkpoint(path, device="cpu", development=self.development))
            members.append({"semente": seed, "artefatos": {"modelo": path.name}})
        return {"adaptador": tn.ADAPTER_SPEC, "escolha": {"familia": "gru", "rotulo": label},
                "nota_validacao": {"rmse_trajetoria_m": float(np.mean(list(scores.values()))), "horizonte_passos": 50,
                                   "por_semente": scores}, "membros": members}

    def freeze(self, name, families=None):
        path = self.root / name
        freeze_selection(path, scenario="E006", data_dir=self.data_dir, families=families or self.families,
                         best_traditional="arx", comparisons=[("mamba3", "melhor_tradicional"), ("mamba3", "gru")],
                         h3={"rede": "mamba3", "competidores": ["melhor_tradicional", "gru"],
                             "confianca": H3_CONFIDENCE, "confirmatorio": True}, code_files=NETWORK_CODE)
        return path

    def tampered(self, name, change):
        """Cópia da seleção (na mesma pasta, para os caminhos relativos) com uma alteração."""
        selection = read_json(self.selection)
        change(selection)
        path = self.root / name
        write_json(path, selection)
        return path


class ReadChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.device = mock.patch.dict(os.environ, {"TCC_DEVICE": "cpu"})
        cls.device.start()
        tn.configure_determinism(av.TORCH_THREADS)  # as notas saem nas mesmas condições do ensaio
        cls.scenario = Scenario(cls.tmp.name)
        cls.root = cls.scenario.root

    @classmethod
    def tearDownClass(cls):
        cls.device.stop()
        cls.tmp.cleanup()

    def new_test(self, label="teste", original=None):
        return tnp.generate_new_test(original or self.scenario.data_dir, NEW_SEED,
                                     self.root / f"{self._testMethodName}-{label}")

    def output(self, label="leitura"):
        return self.root / f"{self._testMethodName}-{label}"

    def read(self, test_dir, label="leitura", selection=None, **kwargs):
        return tnp.read_new_test(selection or self.scenario.selection, test_dir, self.output(label), **kwargs)

    def test_members_are_built_and_rehearsed_before_the_new_test_is_opened(self):
        test_dir = self.new_test()
        calls = []

        def spy(label, function):
            def wrapper(*args, **kwargs):
                calls.append(label)
                return function(*args, **kwargs)
            return wrapper
        real_load = np.load

        def load(file, *args, **kwargs):
            if str(file).endswith("teste-novo.npz"):  # a linha de uso já existe quando o arquivo é aberto
                calls.append(f"abre (linhas de uso: {len(tnp.read_usage_log(test_dir))})")
            return real_load(file, *args, **kwargs)
        with mock.patch.object(tnp, "build_members", spy("constrói", tnp.build_members)), \
                mock.patch.object(tnp, "rehearse", spy("ensaio", tnp.rehearse)), \
                mock.patch.object(tnp, "load_new_test", spy("load_new_test", tnp.load_new_test)), \
                mock.patch.object(np, "load", load):
            out = self.read(test_dir)
        self.assertEqual(calls, ["constrói"] * 4 + ["ensaio", "load_new_test", "abre (linhas de uso: 1)"])
        usage = tnp.read_usage_log(test_dir)
        self.assertEqual(len(usage), 1)
        self.assertEqual(usage[0]["selecao_sha256"], sha256_file(self.scenario.selection))
        self.assertEqual(usage[0]["teste_novo_sha256"], sha256_file(test_dir / tnp.NEW_TEST_FILE))
        self.assertEqual(usage[0]["chamador"], f"{tnp.CALLER} saida=../{out.name}")
        for name in OUTPUTS + (tnp.SUMMARY_FILE, tnp.EXECUTION_FILE, tnp.SIMULATIONS_FILE, tnp.SIMULATIONS_HASH_FILE):
            self.assertTrue((out / name).exists(), name)
        rehearsal = read_json(out / tnp.REHEARSAL_FILE)
        self.assertTrue(rehearsal["confere"])
        self.assertEqual({f["familia"] for f in rehearsal["familias"]}, {"persistencia", "arx", "mamba3", "gru"})
        intervals = read_json(out / tnp.INTERVALS_FILE)
        self.assertEqual(intervals["pares"], [["mamba3", "arx"], ["gru", "arx"], ["mamba3", "gru"]])
        self.assertEqual(intervals["natureza"], "exploratória pós-teste; não muda H1–H3")
        main = intervals["intervals"]["protocolo/medida/trajectory/50"]
        self.assertEqual(main["settings"]["confidence"], 0.95)
        self.assertEqual(main["settings"]["resamples"], 1000)
        self.assertEqual(main["settings"]["seed"], 20261129)
        h3 = intervals["intervalos_na_confianca_do_h3"]["protocolo/medida/trajectory/50"]
        self.assertAlmostEqual(h3["settings"]["confidence"], H3_CONFIDENCE, places=15)
        self.assertEqual([c["comparacao_do_h3"] for c in h3["comparisons"]], [True, False, True])
        self.assertEqual(len(intervals["intervals"]), 2 * 2 * (3 + 5))  # alvos × tipos × horizontes
        replication = read_json(out / tnp.REPLICATION_FILE)
        self.assertEqual(replication["familias_originais"], ["persistencia", "arx", "mamba3", "gru"])
        self.assertEqual(replication["h1"]["referencia"], "sem_ruido")
        self.assertEqual(set(replication["h3"]["verdicts"]), {"arx", "gru"})
        self.assertIsNone(replication["h2"])  # só no E005

    def test_rehearsal_only_does_not_open_nor_register(self):
        test_dir = self.new_test()
        with mock.patch.object(tnp, "load_new_test", side_effect=AssertionError("o teste novo foi aberto")), \
                contextlib.redirect_stdout(io.StringIO()):
            out = tnp.main(["ler", "--selecao", str(self.scenario.selection), "--teste", str(test_dir), "--saida",
                            str(self.output("ensaio")), "--ensaio"])
        self.assertEqual(files_of(out), {tnp.REHEARSAL_FILE, tnp.EXECUTION_FILE})
        self.assertTrue(read_json(out / tnp.REHEARSAL_FILE)["confere"])
        self.assertFalse(read_json(out / tnp.EXECUTION_FILE)["linha_de_uso_gravada"])
        self.assertFalse((test_dir / tnp.NEW_USAGE_LOG).exists())
        self.read(test_dir)  # o ensaio não consumiu a leitura
        self.assertEqual(len(tnp.read_usage_log(test_dir)), 1)

    def test_rehearsal_mismatch_stops_before_the_new_test(self):
        test_dir = self.new_test()
        selection = self.scenario.tampered("selecao-nota-adulterada.json", lambda s: s["familias"]["arx"][
            "nota_validacao"].update(rmse_trajetoria_m=s["familias"]["arx"]["nota_validacao"]["rmse_trajetoria_m"]
                                     * (1 + 1e-4)))
        with mock.patch.object(tnp, "load_new_test", side_effect=AssertionError("o teste novo foi aberto")):
            with self.assertRaisesRegex(RuntimeError, r"arx / ARX.*teste novo NÃO foi aberto"):
                self.read(test_dir, selection=selection)
        self.assertFalse((test_dir / tnp.NEW_USAGE_LOG).exists())
        self.assertFalse(self.output().exists())

    def test_second_reading_is_refused(self):
        test_dir = self.new_test()
        first = self.read(test_dir)
        with self.assertRaisesRegex(PermissionError, "já foi lido 1 vez"):
            self.read(test_dir, "segunda")
        with self.assertRaisesRegex(PermissionError, "--recalcular"):
            self.read(test_dir, "segunda", justification="falha técnica")
        with self.assertRaisesRegex(PermissionError, "justificativa"):  # a porta também recusa
            tnp.load_new_test(test_dir, self.scenario.selection)
        self.assertEqual(len(tnp.read_usage_log(test_dir)), 1)
        self.assertTrue((first / tnp.SIMULATIONS_FILE).exists())

    def test_changed_code_is_refused(self):
        test_dir = self.new_test()
        selection = self.scenario.tampered("selecao-codigo.json", lambda s: s["codigo_sha256"].update(
            {"experimentos/protocolo_v2.py": "0" * 64}))
        with mock.patch.object(tnp, "build_members", side_effect=AssertionError("construiu")):
            with self.assertRaisesRegex(ValueError, "Código alterado"):
                self.read(test_dir, selection=selection)
        with self.assertRaisesRegex(ValueError, "Código alterado"):
            tnp.load_new_test(test_dir, selection)
        self.assertFalse((test_dir / tnp.NEW_USAGE_LOG).exists())
        self.assertFalse(self.output().exists())

    def test_new_test_of_another_scenario_is_refused(self):
        other = make_original(self.root / f"{self._testMethodName}-outro", small_config(noise=0.02, seed=8))
        test_dir = self.new_test(original=other)
        with mock.patch.object(tnp, "build_members", side_effect=AssertionError("construiu")):
            with self.assertRaisesRegex(ValueError, "outro cenário"):
                self.read(test_dir)
        with self.assertRaisesRegex(ValueError, "outro cenário"):
            tnp.load_new_test(test_dir, self.scenario.selection)
        self.assertFalse((test_dir / tnp.NEW_USAGE_LOG).exists())
        self.assertFalse(self.output().exists())

    def test_protocol_metrics_match_evaluate_members_and_origin_counts(self):
        test_dir = self.new_test()
        out = self.read(test_dir)
        record = read_json(out / tnp.EVALUATION_FILE)
        test = load_npz(test_dir / tnp.NEW_TEST_FILE)  # conferência independente, só neste teste
        limit = protocolo_v2.divergence_limit(self.scenario.development, 10)
        self.assertEqual(record["limite_divergencia"], limit)
        context = {"selection_dir": self.root, "development": self.scenario.development,
                   "config": self.scenario.config}
        selection = read_json(self.scenario.selection)
        for name, entry in selection["familias"].items():
            members = build_members(entry, context)
            expected = evaluate_members(members, test["teste_novo_u"], test["teste_novo_y"], self.scenario.settings,
                                        y_clean=test["teste_novo_y_limpo"], divergence_limit_m=limit,
                                        divergence_is_infinite=True)
            stored = record["protocolo"]["familias"][name]
            self.assertEqual(len(stored), len(expected["members"]))
            for ours, theirs in zip(stored, expected["members"]):
                self.assertEqual(ours["rows"], json.loads(json.dumps(json_safe(theirs["measured"]["rows"]))))
                self.assertEqual(ours["rows_clean"], json.loads(json.dumps(json_safe(theirs["clean"]["rows"]))))
                self.assertEqual(ours["divergence"], json_safe(theirs["divergence"]))
            self.assertEqual(record["protocolo"]["origens_por_trajetoria"], expected["origins_per_episode"])
        # 600 entradas: origens 256..544 (19) no protocolo e 256..400 (10) no horizonte longo.
        self.assertEqual(record["protocolo"]["origens_por_trajetoria"], 19)
        self.assertEqual(record["horizonte_longo"]["origens_por_trajetoria"], 10)
        long_rows = record["horizonte_longo"]["familias"]["arx"][0]["rows"]
        self.assertEqual([r["horizon_steps"] for r in long_rows], [1, 10, 50, 100, 200])
        simulations = load_npz(out / tnp.SIMULATIONS_FILE)
        self.assertEqual(simulations["previsoes__longo__gru__m2"].shape, (4 * 10, 200))
        self.assertEqual(simulations["previsoes__protocolo__gru__m2"].dtype, np.float64)
        np.testing.assert_array_equal(simulations["teste_y"], test["teste_novo_y"])

    def test_recompute_reproduces_the_outputs(self):
        test_dir = self.new_test()
        out = self.read(test_dir)
        lines = tnp.read_usage_log(test_dir)
        with mock.patch.object(tnp, "load_new_test", side_effect=AssertionError("o recálculo leu o teste novo")), \
                contextlib.redirect_stdout(io.StringIO()):
            again = tnp.main(["ler", "--recalcular", str(out), "--saida", str(self.output("recalculo"))])
        self.assertEqual(tnp.read_usage_log(test_dir), lines)
        for name in OUTPUTS:
            self.assertEqual((again / name).read_bytes(), (out / name).read_bytes(), name)
        note, blank, *rest = (again / tnp.SUMMARY_FILE).read_bytes().splitlines(keepends=True)
        self.assertTrue(note.decode("utf-8").startswith("Recálculo das saídas da leitura 1"))
        self.assertEqual(blank.strip(), b"")
        self.assertEqual(b"".join(rest), (out / tnp.SUMMARY_FILE).read_bytes())
        execution = read_json(again / tnp.EXECUTION_FILE)
        self.assertFalse(execution["recalculo"]["linha_de_uso_gravada"])
        self.assertEqual(execution["recalculo"]["codigo_alterado_desde_o_congelamento"], [])
        self.assertEqual(len((out / tnp.RECOMPUTE_LOG).read_text(encoding="utf-8").splitlines()), 1)
        with self.assertRaises(FileExistsError):
            tnp.recompute(out, again)
        original = (out / tnp.SIMULATIONS_FILE).read_bytes()
        (out / tnp.SIMULATIONS_FILE).write_bytes(original + b"\0")
        with self.assertRaisesRegex(ValueError, "não confere"):
            tnp.recompute(out, self.output("recalculo-2"))
        (out / tnp.SIMULATIONS_FILE).write_bytes(original)
        self.assertFalse(self.output("recalculo-2").exists())

    def test_nothing_under_teste_final_is_opened(self):
        """Geração, leitura, recálculo e latência com `np.load` e `open` que falham em caminhos com `teste-final`
        (a pasta original tem `teste-final/`)."""
        self.assertTrue((self.scenario.data_dir / "teste-final").is_dir())
        with NoFinalTest() as guard:
            test_dir = self.new_test()
            out = self.read(test_dir)
            tnp.recompute(out, self.output("recalculo"))
            tnp.measure_latency(self.scenario.selection, self.output("latencia"), devices=("cpu",), repeats=1,
                                warmup=0)
        self.assertTrue(any(p.endswith("teste-novo/teste-novo.npz") for p in guard.seen))
        self.assertTrue(any(p.endswith("dados/dados-desenvolvimento.npz") for p in guard.seen))
        self.assertFalse(any("teste-final" in p for p in guard.seen))

    def test_latency_uses_validation_windows(self):
        calls = {}
        real_build = tnp.build_members

        class Recorder:
            """Repassa tudo ao modelo e guarda as entradas de cada `simulate`."""

            def __init__(self, inner, family):
                object.__setattr__(self, "_inner", inner)
                object.__setattr__(self, "_family", family)

            def __getattr__(self, name):
                return getattr(self._inner, name)

            def __setattr__(self, name, value):
                setattr(self._inner, name, value)

            def simulate(self, y_past, u_past, u_future):
                calls.setdefault(self._family, []).append((y_past.copy(), u_past.copy(), u_future.copy()))
                return self._inner.simulate(y_past, u_past, u_future)

        def build(entry, *args, **kwargs):
            family = next(n for n, e in read_json(self.scenario.selection)["familias"].items()
                          if e["adaptador"] == entry["adaptador"] and e["nota_validacao"] == entry["nota_validacao"])
            return [Recorder(m, family) for m in real_build(entry, *args, **kwargs)]
        with mock.patch.object(tnp, "build_members", build), \
                mock.patch.object(tnp, "load_new_test", side_effect=AssertionError("teste novo")):
            out = tnp.measure_latency(self.scenario.selection, self.output("latencia"), devices=("cpu",), repeats=2,
                                      warmup=1)
        validation_u = self.scenario.development["validacao_u"]
        validation_y = self.scenario.development["validacao_y"]
        self.assertEqual(set(calls), {"persistencia", "arx", "mamba3", "gru"})
        for family, inputs in calls.items():
            self.assertEqual(len(inputs), 2 * (2 + 1), family)  # K = 1 e K = 201, 2 repetições + 1 de aquecimento
            for y_past, u_past, u_future in inputs:
                np.testing.assert_array_equal(y_past, validation_y[:1, 1:257])
                np.testing.assert_array_equal(u_past, validation_u[:1, 0:256])
                np.testing.assert_array_equal(u_future, validation_u[:1, 256:256 + u_future.shape[1]])
                self.assertIn(u_future.shape[1], (1, 201))
        result = read_json(out / "latencia.json")
        self.assertEqual(result["janela"], {"conjunto": "validacao", "trajetoria": 0, "origem": 256,
                                            "historico": 256, "passos_simulados": [1, 201]})
        self.assertIn("GPU livre", result["aviso"])
        self.assertEqual((result["repeticoes"], result["aquecimento"]), (2, 1))
        records = {(r["familia"], r["dispositivo"]): r for r in result["familias"]}
        self.assertEqual(set(records), {("persistencia", "cpu"), ("arx", "cpu"), ("mamba3", "cpu"), ("gru", "cpu")})
        for (name, _), r in records.items():
            self.assertTrue(r["medido"])
            self.assertEqual(len(r["tempos_k1_s"]), 2)
            self.assertEqual(len(r["tempos_k201_s"]), 2)
            self.assertAlmostEqual(r["latencia_marginal_s"], (np.median(r["tempos_k201_s"]) -
                                                              np.median(r["tempos_k1_s"])) / 200, places=15)
            if name in ("mamba3", "gru"):
                self.assertEqual(r["semente"], 1)
                self.assertEqual(r["bloco_de_linhas"], 1)
                self.assertIsNotNone(r["latencia_step_s"])
            else:
                self.assertIsNone(r["latencia_step_s"])
        self.assertEqual(result["threads"]["torch"], av.TORCH_THREADS)
        self.assertTrue((out / "latencia.md").exists())


# ---------------------------------------------------------------------------------------------------
# Origens e divergência

class Follow:
    """Persistência: repete a última medição."""
    parameters = 1

    def __init__(self, name="segue"):
        self.name = name

    def simulate(self, y_past, u_past, u_future):
        return np.repeat(y_past[:, -1:], u_future.shape[1], axis=1)


class LateJump(Follow):
    """Persistência até o passo 100; depois, 50 (finito, acima do limite de 10)."""

    def simulate(self, y_past, u_past, u_future):
        out = super().simulate(y_past, u_past, u_future)
        out[:, 100:] = 50.0
        return out


class EarlyJump(Follow):
    """Persistência até o passo 30; depois, infinito."""

    def simulate(self, y_past, u_past, u_future):
        out = super().simulate(y_past, u_past, u_future)
        out[:, 30:] = np.inf
        return out


class OriginAndDivergenceChecks(unittest.TestCase):
    def test_origin_counts_with_2048_inputs(self):
        settings = evaluation_settings(json.loads((HERE / "config-duffing-v2.json").read_text(encoding="utf-8")))
        long = tnp.long_settings_of(settings)
        self.assertEqual(tnp.check_origins(2048, settings, long), {"protocolo": 109, "longo": 100})
        np.testing.assert_array_equal(evaluation_origins(2048, long), np.arange(256, 1841, 16))
        self.assertEqual(evaluation_origins(2048, settings)[-1], 1984)
        with self.assertRaisesRegex(ValueError, "longo"):
            tnp.check_origins(400, settings, long)

    def test_divergence_is_infinite(self):
        """Previsão acima do limite ou não finita vale RMSE infinito; no horizonte longo, a regra vale para os 200
        passos (o salto no passo 101 não aparece no protocolo de 50 passos), com a contagem por horizonte ao lado."""
        rng = np.random.default_rng(0)
        time = np.arange(601)
        y_clean = np.stack([0.5 * np.sin(time / 30 + k) for k in range(3)])
        y = y_clean + 0.01 * rng.standard_normal(y_clean.shape)
        u = rng.uniform(-1, 1, (3, 600))
        settings = evaluation_settings({"evaluation": {"history": 256, "warmup": 256, "origin_stride": 16,
                                                       "horizons": [1, 10, 50], "selection_horizon": 50,
                                                       "divergence_factor": 10, "tie_tolerance_m": 1e-12}})
        long = tnp.long_settings_of(settings)
        families = {"segue": [Follow()], "tardio": [Follow("tardio 1"), LateJump("tardio 2")],
                    "cedo": [EarlyJump("cedo")]}
        simulations = {"protocolo": av.simulate_test(families, u, y, settings),
                       "longo": av.simulate_test(families, u, y, long)}
        members, arrays = tnp.simulation_arrays(simulations, y, y_clean, True, {"protocolo": settings, "longo": long})
        meta = {"simulacoes": members, "trajetorias": 3, "ruido": True, "limite_divergencia": 10.0,
                "settings": {"protocolo": settings, "longo": long}}
        evaluations = tnp.evaluate_from_arrays(meta, arrays)
        protocol, long_ev = evaluations["protocolo"], evaluations["longo"]
        self.assertFalse(protocol["tardio"]["members"][1]["divergence"]["diverged"])
        late = long_ev["tardio"]["members"][1]
        self.assertTrue(late["divergence"]["rmse_infinite"])
        self.assertTrue(all(np.isinf(r["rmse_trajectory_m"]) for r in late["measured"]["rows"]))
        self.assertTrue(all(np.isinf(r["rmse_trajectory_m"]) for r in late["clean"]["rows"]))
        self.assertTrue(all(np.isfinite(r["rmse_trajectory_m"])
                            for r in late["measured"]["rows_before_divergence_rule"]))
        by_horizon = tnp.divergence_by_horizon(late["measured"]["prediction"], 10.0, long["horizons"])
        self.assertEqual(by_horizon["simulacoes_divergentes_ate_o_horizonte"],
                         {"1": 0, "10": 0, "50": 0, "100": 0, "200": 3 * 10})
        self.assertEqual(by_horizon["primeiro_passo_divergente"], 101)
        early = protocol["cedo"]["members"][0]
        self.assertTrue(early["divergence"]["rmse_infinite"])
        self.assertTrue(all(np.isinf(r["rmse_trajectory_m"]) for r in early["measured"]["rows"]))
        errors = tnp.errors_of(long_ev, "squared_errors")
        result = bootstrap_families(errors, 10, 50, "trajectory", 1000, 20261129, 0.95,
                                    pairs=[("tardio", "segue"), ("cedo", "tardio")])
        self.assertTrue(result["families"]["tardio"]["diverged"])
        self.assertTrue(np.isinf(result["families"]["tardio"]["point"]))
        self.assertEqual([c["verdict"] for c in result["comparisons"]], ["b_menor", "indeterminado"])
        # As métricas do protocolo a partir das previsões gravadas são as de evaluate_members no teste.
        for name, fam in families.items():
            expected = evaluate_members(fam, u, y, settings, y_clean=y_clean, divergence_limit_m=10.0,
                                        divergence_is_infinite=True)
            for a, b in zip(protocol[name]["members"], expected["members"]):
                self.assertEqual(json_safe(a["measured"]["rows"]), json_safe(b["measured"]["rows"]))
                np.testing.assert_array_equal(a["squared_errors"], b["squared_errors"])


if __name__ == "__main__":
    unittest.main()
