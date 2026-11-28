"""Verificações das redes do pré-registro (treino_neural_v2 e experimento_neural_v2): contrato, perdas, laço de
treino, checkpoint e executor em --smoke. Rodam na CPU com dados pequenos em pastas temporárias; os testes de GPU
só rodam com `torch.cuda.is_available()`."""
import json
import os
import shutil
import tempfile
import unittest
from itertools import count
from pathlib import Path
from unittest import mock

import numpy as np
import torch

import experimento_mamba3
import experimento_neural_v2
import treino_neural_v2 as tn
from experimento_linear import evaluation_origins, normalization_from_training
from protocolo_v2 import (DEFAULT_CODE_FILES, aprbs, build_members, duffing_plant, evaluation_settings,
                          freeze_selection, generate_dataset, load_development, load_frozen_selection,
                          rollout_targets, rollout_windows, save_dataset, validate_config, validation_score)

HERE = Path(__file__).resolve().parent
ARCH = tn.PRE_REGISTERED["families"]


def small_config(seed=7, train=3, validation=2, steps=600, noise=0.01):
    config = json.loads((HERE / "config-duffing-ruido-v2.json").read_text(encoding="utf-8"))
    config["seed"] = seed
    config["data"].update(train_episodes=train, validation_episodes=validation, test_episodes=1, steps=steps,
                          measurement_noise_std=noise)
    config["bootstrap"]["resamples"] = 1000
    validate_config(config)
    return config


def make_dataset(directory, config):
    data, states, manifest = generate_dataset(duffing_plant(config), aprbs, config)
    return save_dataset(Path(directory) / "dados", data, states, manifest, json.dumps(config).encode())


def development_of(config):
    data, _, _ = generate_dataset(duffing_plant(config), aprbs, config)
    return {k: v for k, v in data.items() if k.startswith(("treino_", "validacao_"))}


def network(family, seed=3):
    torch.manual_seed(seed)
    return tn.build_network(family, ARCH[family]).eval()


class ArchitectureChecks(unittest.TestCase):
    def test_parameter_counts_match_the_pre_registration(self):
        self.assertEqual(tn.count_parameters(network("mamba3")), 34949)
        self.assertEqual(tn.count_parameters(network("gru")), 35087)
        self.assertEqual(tn.PRE_REGISTERED["expected_parameters"], {"mamba3": 34949, "gru": 35087})

    def test_gru_step_continues_the_sequence(self):
        model = network("gru")
        x = torch.randn(3, 40, 2)
        with torch.no_grad():
            whole = model(x)
            first, state = model(x[:, :25], return_states=True)
            rest = []
            for j in range(25, 40):
                out, state = model.step(x[:, j:j + 1], state)
                rest.append(out[:, -1])
        torch.testing.assert_close(torch.cat([first, torch.stack(rest, 1)], 1), whole, rtol=1e-5, atol=1e-6)


class AdapterChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = small_config()
        cls.development = development_of(cls.config)
        cls.normalization = normalization_from_training(cls.development)
        cls.u, cls.y = cls.development["validacao_u"], cls.development["validacao_y"]
        cls.models = {f: tn.NetworkModel(network(f), cls.normalization, "cpu", f) for f in ("mamba3", "gru")}

    def test_simulation_matches_experimento_mamba3(self):
        net = self.models["mamba3"]
        norm = experimento_mamba3.Normalizer(self.normalization)
        # 2 trajetórias × 64 origens = 128 linhas: o mesmo formato de tensor nos dois caminhos.
        origins = np.arange(256, 256 + 64 * 4, 4)
        expected = experimento_mamba3.simulate(net.model, self.u, self.y, origins, 256, 50, norm, "cpu")
        ours = net.simulate(*rollout_windows(self.u, self.y, origins, 256, 50))
        self.assertEqual(ours.dtype, np.float64)
        np.testing.assert_array_equal(ours, expected)
        # Outro tamanho de lote no E002 (sem blocos): mesma conta, a menos do arredondamento em float32.
        few = origins[:7]
        expected = experimento_mamba3.simulate(net.model, self.u, self.y, few, 256, 50, norm, "cpu")
        np.testing.assert_allclose(net.simulate(*rollout_windows(self.u, self.y, few, 256, 50)), expected,
                                   rtol=1e-5, atol=1e-7)

    def test_no_measurement_after_origin_reaches_the_model(self):
        for family, model in self.models.items():
            for t in (256, 304, 549):
                hidden = self.y.copy()
                hidden[:, t + 1:] = np.nan
                original = model.simulate(*rollout_windows(self.u, self.y, [t], 256, 50))
                masked = model.simulate(*rollout_windows(self.u, hidden, [t], 256, 50))
                self.assertTrue(np.isfinite(masked).all(), family)
                np.testing.assert_array_equal(original, masked)

    def test_result_does_not_depend_on_batch_composition(self):
        origins = evaluation_origins(self.u.shape[1], {"warmup": 256, "origin_stride": 2, "horizons": [50]})
        windows = rollout_windows(self.u, self.y, origins, 256, 50)  # 2 × 148 = 296 linhas
        rng = np.random.default_rng(0)
        for family, model in self.models.items():
            whole = model.simulate(*windows)
            order = rng.permutation(len(whole))
            np.testing.assert_array_equal(model.simulate(*(w[order] for w in windows)), whole[order])
            for rows in ([5], [0, 200, 3], list(range(129))):
                np.testing.assert_array_equal(model.simulate(*(w[rows] for w in windows)), whole[rows])

    def test_history_of_50_pairs_matches_experimento_mamba3(self):
        """Camada A do Silverbox (Emenda 2, item 7): H = 50."""
        norm = experimento_mamba3.Normalizer(self.normalization)
        origins = np.arange(50, 50 + 64 * 4, 4)  # 2 × 64 = 128 linhas
        for family, model in self.models.items():
            expected = experimento_mamba3.simulate(model.model, self.u, self.y, origins, 50, 250, norm, "cpu")
            np.testing.assert_array_equal(model.simulate(*rollout_windows(self.u, self.y, origins, 50, 250)), expected)
            hidden = self.y.copy()
            hidden[:, 51:] = np.nan
            masked = model.simulate(*rollout_windows(self.u, hidden, [50], 50, 540))
            self.assertTrue(np.isfinite(masked).all(), family)
            np.testing.assert_array_equal(masked, model.simulate(*rollout_windows(self.u, self.y, [50], 50, 540)))

    def test_long_horizon_matches_the_simulation_in_pieces(self):
        """K longo numa só origem: igual a um prefixo mais curto e à mesma trajetória processada em pedaços.

        Em pedaços: a sequência fechada (aquecimento e depois os pares (u, y previsto) realimentados) passa pela
        rede em blocos de 100 amostras, levando o estado de um bloco ao seguinte; a saída de cada posição deve
        repetir a previsão da simulação livre.
        """
        t, history, horizon = 50, 50, 540
        windows = rollout_windows(self.u[:1], self.y[:1], [t], history, horizon)
        for family, model in self.models.items():
            long = model.simulate(*windows)
            short = model.simulate(windows[0], windows[1], windows[2][:, :50])
            np.testing.assert_array_equal(long[:, :50], short)
            warm, future = tn.contract_inputs(model.norm, *windows)
            fed_back = np.stack([future[0], model.norm.y(long[0, :-1])], axis=-1)[None]
            sequence = torch.tensor(np.concatenate([warm, fed_back], axis=1), dtype=torch.float32)
            outputs, states = [], None
            with torch.no_grad():
                for start in range(0, sequence.shape[1], 100):
                    out, states = model.model(sequence[:, start:start + 100], states=states, return_states=True)
                    outputs.append(out)
            pieces = model.norm.y_physical(torch.cat(outputs, 1)[0, history - 1:].double().numpy())
            np.testing.assert_allclose(pieces, long[0], rtol=1e-4, atol=1e-5 * np.abs(long).max(), err_msg=family)

    def test_validation_score_uses_the_adapter(self):
        settings = evaluation_settings(self.config)
        result = validation_score([self.models["gru"]], self.development, settings)
        self.assertEqual(result["horizon_steps"], 50)
        self.assertTrue(np.isfinite(result["members"][0]["rmse_trajectory_m"]))


class LossChecks(unittest.TestCase):
    def test_training_origins_of_the_multi_step_loss(self):
        loss = tn.PRE_REGISTERED["losses"]["multi_step"]
        origins = tn.multi_step_origins(2048, loss)
        np.testing.assert_array_equal(origins, np.arange(256, 1985, 64))
        self.assertEqual(len(origins), 28)
        rng = np.random.default_rng(1)
        u, y = rng.normal(size=(20, 2048)), rng.normal(size=(20, 2049))
        norm = experimento_mamba3.Normalizer(normalization_from_training({"treino_u": u, "treino_y": y}))
        examples, _ = tn.prepare_training_data("multi_step", loss, u, y, norm, "cpu")
        self.assertEqual(examples, 560)
        self.assertEqual(len(tn.batches_for_epoch(rng, examples, 32)), 18)
        examples, _ = tn.prepare_training_data("one_step", tn.PRE_REGISTERED["losses"]["one_step"], u, y, norm, "cpu")
        self.assertEqual(examples, 260)  # 13 janelas de 512 por trajetória
        batches = tn.batches_for_epoch(rng, examples, 32)
        self.assertEqual([len(b) for b in batches], [32] * 8 + [4])
        self.assertEqual(sorted(np.concatenate(batches)), list(range(260)))

    def test_multi_step_targets_and_inputs_follow_the_contract(self):
        loss = dict(tn.PRE_REGISTERED["losses"]["multi_step"])
        u = np.tile(np.arange(600.0), (2, 1)) + 1000 * np.arange(2)[:, None]
        y = np.tile(np.arange(601.0), (2, 1)) + 1000 * np.arange(2)[:, None] + 0.5
        origins = tn.multi_step_origins(600, loss)
        y_past, u_past, u_future = rollout_windows(u, y, origins, 256, 50)
        norm = experimento_mamba3.Normalizer({"u": {"mean": 0.0, "std": 1.0}, "y": {"mean": 0.0, "std": 1.0}})
        warm, future = tn.contract_inputs(norm, y_past, u_past, u_future)
        for b, (e, t) in enumerate((e, t) for e in range(2) for t in origins):
            np.testing.assert_array_equal(warm[b, :, 0], u[e, t - 255:t + 1])
            np.testing.assert_array_equal(warm[b, :, 1], y[e, t - 255:t + 1])
            np.testing.assert_array_equal(future[b], u[e, t + 1:t + 50])
        np.testing.assert_array_equal(rollout_targets(y, origins, 50)[0], y[0, origins[0] + 1:origins[0] + 51])

    def test_gradient_flows_through_the_feedback(self):
        config = small_config()
        development = development_of(config)
        norm = experimento_mamba3.Normalizer(normalization_from_training(development))
        y_past, u_past, u_future = rollout_windows(development["treino_u"], development["treino_y"],
                                                   [256, 320, 448], 256, 50)
        warm, future = (torch.tensor(a, dtype=torch.float32) for a in tn.contract_inputs(norm, y_past, u_past, u_future))
        target = torch.tensor(norm.y(rollout_targets(development["treino_y"], [256, 320, 448], 50)), dtype=torch.float32)
        for family in ("mamba3", "gru"):
            model = network(family)
            grads = {}
            for detach in (False, True):
                model.zero_grad()
                (tn.free_run(model, warm, future, detach_feedback=detach) - target).square().mean().backward()
                grads[detach] = torch.cat([p.grad.flatten() for p in model.parameters()])
            self.assertTrue(torch.isfinite(grads[False]).all(), family)
            self.assertGreater((grads[False] - grads[True]).abs().max().item(), 1e-6, family)

    def test_multi_step_loss_equals_the_adapter_simulation(self):
        config = small_config()
        development = development_of(config)
        normalization = normalization_from_training(development)
        norm = experimento_mamba3.Normalizer(normalization)
        loss = tn.PRE_REGISTERED["losses"]["multi_step"]
        u, y = development["treino_u"], development["treino_y"]
        model = network("gru")
        count_, loss_fn = tn.prepare_training_data("multi_step", loss, u, y, norm, "cpu")
        with torch.no_grad():
            value = loss_fn(model, torch.arange(count_)).item()
        origins = tn.multi_step_origins(u.shape[1], loss)
        predicted = tn.NetworkModel(model, normalization, "cpu", "gru").simulate(*rollout_windows(u, y, origins, 256, 50))
        expected = np.mean((norm.y(predicted) - norm.y(rollout_targets(y, origins, 50))) ** 2)
        self.assertAlmostEqual(value, expected, delta=1e-5 * expected)


class TrainingLoopChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = small_config(train=2, validation=1)
        cls.settings = evaluation_settings(cls.config)
        cls.development = development_of(cls.config)

    def training(self, **changes):
        training = tn.training_settings("one_step", 1e-3)
        training.update(changes)
        return training

    def test_time_caps_of_amendment_2(self):
        self.assertEqual(tn.training_settings("one_step", 1e-3)["max_minutes"], 90)
        self.assertEqual(tn.training_settings("multi_step", 1e-3)["max_minutes"], 120)

    def test_data_sweep_uses_the_statistics_of_its_own_trajectories(self):
        """Emenda 2, item 10: normalização e limite de divergência da validação das n trajetórias do ponto."""
        seen = []

        def spy(members, development, settings, batch_size=None):
            seen.append(development)
            return validation_score(members, development, settings, batch_size)
        with mock.patch.object(tn, "validation_score", spy):
            record, _ = tn.train_run("gru", ARCH["gru"], self.training(max_epochs=1, eval_every=1), 1,
                                     self.development, self.settings, "cpu", n_train=1)
        first = {k: self.development[k][:1] for k in ("treino_u", "treino_y")}
        self.assertEqual(record["normalizacao"], normalization_from_training(first))
        self.assertNotEqual(record["normalizacao"], normalization_from_training(self.development))
        self.assertEqual(record["trajetorias_treino"], 1)
        np.testing.assert_array_equal(seen[0]["treino_y"], self.development["treino_y"][:1])
        np.testing.assert_array_equal(seen[0]["validacao_y"], self.development["validacao_y"])

    def test_stops_after_ten_evaluations_without_improvement(self):
        scores = iter([5.0, 4.0, 3.0] + [3.5] * 100)

        def evaluator(model, epoch):
            return {"score": next(scores), "rmse_m": None, "diverged": False}
        record, state = tn.train_run("gru", ARCH["gru"], self.training(max_epochs=100, eval_every=1), 1,
                                     self.development, self.settings, "cpu", evaluator=evaluator)
        self.assertEqual(record["status"], "parada pela validação")
        self.assertEqual(record["epocas_executadas"], 13)
        self.assertEqual((record["melhor_epoca"], record["melhor_rmse_validacao_m"]), (3, 3.0))
        self.assertIsNotNone(state)

    def test_evaluations_every_ten_epochs(self):
        seen = []

        def evaluator(model, epoch):
            seen.append(epoch)
            return {"score": 1.0 / epoch, "rmse_m": 1.0 / epoch, "diverged": False}
        record, _ = tn.train_run("gru", ARCH["gru"], self.training(max_epochs=30), 1, self.development,
                                 self.settings, "cpu", evaluator=evaluator)
        self.assertEqual(seen, [10, 20, 30])
        self.assertEqual(record["status"], "máximo de épocas")

    def test_divergent_evaluations_leave_no_valid_point(self):
        def evaluator(model, epoch):
            return {"score": None, "rmse_m": None, "diverged": True}
        record, state = tn.train_run("gru", ARCH["gru"], self.training(max_epochs=50, eval_every=1), 1,
                                     self.development, self.settings, "cpu", evaluator=evaluator)
        self.assertFalse(record["ponto_valido"])
        self.assertIsNone(state)
        self.assertEqual(record["epocas_executadas"], 10)

    def test_time_cap_with_a_fake_clock(self):
        minutes = count()
        evaluated = []

        def evaluator(model, epoch):
            evaluated.append(epoch)
            return {"score": 10.0 - epoch, "rmse_m": None, "diverged": False}
        record, state = tn.train_run("gru", ARCH["gru"], self.training(max_epochs=1000, eval_every=2, max_minutes=5),
                                     1, self.development, self.settings, "cpu", evaluator=evaluator,
                                     clock=lambda: 60.0 * next(minutes))
        self.assertEqual(record["status"], "limite de tempo")
        self.assertEqual(record["epocas_executadas"], 5)
        self.assertEqual(evaluated, [2, 4])
        self.assertEqual(record["melhor_epoca"], 4)
        self.assertIsNotNone(state)

    def test_same_seed_same_result(self):
        runs = [tn.train_run("gru", ARCH["gru"], self.training(max_epochs=3, eval_every=1), seed, self.development,
                             self.settings, "cpu") for seed in (4, 4, 5)]
        (a, sa), (b, sb), (c, _) = runs
        self.assertEqual([e["perda_treino"] for e in a["epocas"]], [e["perda_treino"] for e in b["epocas"]])
        self.assertEqual(a["avaliacoes"][-1]["rmse_validacao_m"], b["avaliacoes"][-1]["rmse_validacao_m"])
        for key in sa:
            torch.testing.assert_close(sa[key], sb[key], rtol=0, atol=0)
        self.assertNotEqual(a["epocas"][0]["perda_treino"], c["epocas"][0]["perda_treino"])

    def test_checkpoint_reload_gives_the_same_predictions(self):
        for family, loss in (("gru", "multi_step"), ("mamba3", "one_step")):
            training = tn.training_settings(loss, 3e-3)
            training.update(max_epochs=1, eval_every=1)
            record, state = tn.train_run(family, ARCH[family], training, 2, self.development, self.settings, "cpu")
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "modelo.pt"
                tn.save_checkpoint(path, record, state)
                loaded = tn.load_checkpoint(path, device="cpu", development=self.development)
                entry = {"adaptador": tn.ADAPTER_SPEC, "escolha": {"familia": family}}
                member = {"semente": 2, "artefatos": {"modelo": {"caminho": "modelo.pt"}}}
                with mock.patch.dict(os.environ, {"TCC_DEVICE": "cpu"}):  # o adaptador escolhe o dispositivo
                    rebuilt = build_members({**entry, "membros": [member]},
                                            {"selection_dir": tmp, "development": self.development})[0]
            model = tn.build_network(family, ARCH[family])
            model.load_state_dict(state)
            direct = tn.NetworkModel(model.eval(), record["normalizacao"], "cpu", "direto")
            windows = rollout_windows(self.development["validacao_u"], self.development["validacao_y"],
                                      [256, 400, 512], 256, 50)
            np.testing.assert_array_equal(loaded.simulate(*windows), direct.simulate(*windows))
            np.testing.assert_array_equal(rebuilt.simulate(*windows), direct.simulate(*windows))
            score = validation_score([loaded], self.development, self.settings)["score"]
            self.assertEqual(score, record["melhor_rmse_validacao_m"])
            self.assertEqual(loaded.name, f"{tn.FAMILY_LABELS[family]} (semente 2)")


class ExecutorChecks(unittest.TestCase):
    """O executor em --smoke, na CPU, com a GRU (a Mamba-3 roda em --smoke --device cuda, fora dos testes)."""

    @classmethod
    def setUpClass(cls):
        cls.saved = (os.environ.get("TCC_DEVICE"), torch.get_num_threads(),
                     torch.are_deterministic_algorithms_enabled())
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.data_dir = make_dataset(cls.root, small_config(train=2, validation=1))
        cls.out = cls.root / "busca"
        experimento_neural_v2.main(cls.arguments(cls.out))

    @classmethod
    def tearDownClass(cls):
        device, threads, deterministic = cls.saved
        if device is None:
            os.environ.pop("TCC_DEVICE", None)
        else:
            os.environ["TCC_DEVICE"] = device
        torch.set_num_threads(threads)
        torch.use_deterministic_algorithms(deterministic)
        cls.tmp.cleanup()

    @classmethod
    def arguments(cls, out, *extra):
        return ["--dados", str(cls.data_dir), "--familia", "gru", "--saida", str(out), "--device", "cpu",
                "--smoke", *extra]

    def test_smoke_search_gives_a_family_entry_for_freeze_selection(self):
        selection = json.loads((self.out / "selecao-validacao.json").read_text(encoding="utf-8"))
        self.assertEqual(len(selection["candidatos"]), 6)
        self.assertEqual({len(c["sementes"]) for c in selection["candidatos"]}, {2})
        self.assertEqual([len(a["sementes"]) for a in selection["etapa_2"]][-1], 3)
        records = list((self.out / "treinos").glob("*/semente*/treino.json"))
        self.assertEqual(len(records), 12 + 3 * len(selection["etapa_2"]))
        execution = json.loads((self.out / "execucao.json").read_text(encoding="utf-8"))
        self.assertEqual(execution["ambiente"]["dispositivo"], "cpu")
        self.assertTrue((self.out / "plano.json").exists())

        selection_dir = self.root / "selecao"
        entry = experimento_neural_v2.family_entry(self.out, selection_dir)
        self.assertEqual([m["semente"] for m in entry["membros"]], [1, 2, 3, 4, 5])
        families = {"gru": entry, "persistencia": {"adaptador": "persistencia", "escolha": {},
                                                   "nota_validacao": {"rmse_trajetoria_m": 1.0},
                                                   "membros": [{"semente": None}]}}
        path = selection_dir / "selecao-congelada.json"
        freeze_selection(path, scenario="smoke", data_dir=self.data_dir, families=families,
                         best_traditional="persistencia",
                         code_files=sorted(set(DEFAULT_CODE_FILES) | set(tn.NETWORK_CODE_FILES)))
        frozen = load_frozen_selection(path)
        development, _ = load_development(self.data_dir)
        members = build_members(frozen["familias"]["gru"], {"selection_dir": selection_dir,
                                                            "development": development})
        self.assertEqual([m.name for m in members], [f"GRU (semente {s})" for s in range(1, 6)])
        settings = evaluation_settings(json.loads((self.data_dir / "config.json").read_text(encoding="utf-8")))
        score = validation_score(members, development, settings)["score"]
        self.assertEqual(score, entry["nota_validacao"]["rmse_trajetoria_m"])
        self.assertEqual(entry["nota_validacao"]["maior_diferenca_relativa_treino_recalculo"], 0.0)

    def test_plan_records_the_time_caps(self):
        plan = json.loads((self.out / "plano.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["redes"]["losses"]["one_step"]["max_minutes"], 90)
        self.assertEqual(plan["redes"]["losses"]["multi_step"]["max_minutes"], 120)
        self.assertEqual(plan["modo"], "busca")
        self.assertTrue(plan["natureza"].startswith("confirmatória"))
        record = json.loads(next((self.out / "treinos").glob("*multi_step/semente1/treino.json")).read_text(
            encoding="utf-8"))
        self.assertEqual(record["treino"]["max_minutes"], 120)

    def test_sensitivity_mode_is_labelled_descriptive(self):
        development, manifest = load_development(self.data_dir)
        config = json.loads((self.data_dir / "config.json").read_text(encoding="utf-8"))

        def plan_for(*extra):
            args = experimento_neural_v2.parse_args(["--dados", str(self.data_dir), "--familia", "mamba3",
                                                     "--saida", "nao-criada", "--device", "cpu", *extra])
            return experimento_neural_v2.make_plan(args, development, manifest, config)
        plan = plan_for("--sensibilidade", "--taxa", "0.003")
        self.assertEqual(plan["sensibilidade"], {"taxa": 0.003, "perda": "multi_step", "max_epocas": 600,
                                                 "sementes": [1, 2, 3, 4, 5]})
        self.assertEqual(plan["redes"]["losses"]["multi_step"]["max_epochs"], 600)
        self.assertEqual(plan["redes"]["losses"]["one_step"]["max_epochs"], 1000)
        self.assertEqual(plan_for()["redes"]["losses"]["multi_step"]["max_epochs"], 300)
        for wrong in (["--perda", "one_step"], ["--varredura", "--perda", "multi_step"],
                      ["--trajetorias-treino", "5"]):
            with self.assertRaises(ValueError):
                plan_for("--sensibilidade", "--taxa", "0.003", *wrong)
        with self.assertRaises(ValueError):
            plan_for("--sensibilidade")

        out = self.root / "sensibilidade"
        experimento_neural_v2.main(self.arguments(out, "--sensibilidade", "--taxa", "0.003", "--paralelo", "3"))
        for name in ("plano.json", "selecao-validacao.json", "execucao.json"):
            stored = json.loads((out / name).read_text(encoding="utf-8"))
            self.assertEqual(stored["modo"], "sensibilidade", name)
            self.assertTrue(stored["natureza"].startswith("DESCRITIVA"), name)
        selection = json.loads((out / "selecao-validacao.json").read_text(encoding="utf-8"))
        self.assertIn("DESCRITIVA", selection["aviso"])
        entry = selection["entrada_familia"]
        self.assertTrue(entry["escolha"]["natureza"].startswith("DESCRITIVA"))
        self.assertEqual([m["semente"] for m in entry["membros"]], [1, 2, 3, 4, 5])
        self.assertTrue(all("/sensibilidade-2ep-lr3e-3-multi_step/" in m["artefatos"]["modelo"]
                            for m in entry["membros"]))

    def test_resume_runs_only_what_is_missing(self):
        out = self.root / "retomada"
        shutil.copytree(self.out, out)
        removed = next((out / "treinos").glob("*/semente1/treino.json"))
        before = torch.load(removed.parent / "modelo.pt", weights_only=True)["estado"]
        removed.unlink()
        experimento_neural_v2.main(self.arguments(out, "--retomar"))
        runs = json.loads((out / "execucao.json").read_text(encoding="utf-8"))["invocacoes"]
        self.assertEqual(runs[-1]["treinos_rodados"], [f"{removed.parent.parent.name}/semente1"])
        after = torch.load(removed.parent / "modelo.pt", weights_only=True)["estado"]
        for key in before:
            torch.testing.assert_close(after[key], before[key], rtol=0, atol=0)

    def test_existing_output_and_changed_plan_are_refused(self):
        with self.assertRaises(FileExistsError):
            experimento_neural_v2.main(self.arguments(self.out))
        with self.assertRaises(ValueError):
            experimento_neural_v2.main(["--dados", str(self.data_dir), "--familia", "gru", "--saida", str(self.out),
                                        "--device", "cpu", "--retomar"])

    def test_one_or_three_processes_give_the_same_result(self):
        states = {}
        for parallel in ("1", "3"):
            out = self.root / f"varredura-p{parallel}"
            experimento_neural_v2.main(self.arguments(out, "--varredura", "--taxa", "0.003", "--perda", "multi_step",
                                                      "--paralelo", parallel))
            selection = json.loads((out / "selecao-validacao.json").read_text(encoding="utf-8"))
            self.assertEqual([m["semente"] for m in selection["entrada_familia"]["membros"]], [1, 2, 3])
            states[parallel] = {s: torch.load(out / "treinos" / "lr3e-3-multi_step" / f"semente{s}" / "modelo.pt",
                                              weights_only=True)["estado"] for s in (1, 2, 3)}
        for seed in (1, 2, 3):
            for key in states["1"][seed]:
                torch.testing.assert_close(states["3"][seed][key], states["1"][seed][key], rtol=0, atol=0)


@unittest.skipUnless(torch.cuda.is_available(), "sem GPU CUDA")
class CudaChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = small_config(train=2, validation=1)
        cls.settings = evaluation_settings(cls.config)
        cls.development = development_of(cls.config)
        cls.normalization = normalization_from_training(cls.development)

    def test_cuda_adapter_is_independent_of_the_batch_and_close_to_cpu(self):
        u, y = self.development["validacao_u"], self.development["validacao_y"]
        windows = rollout_windows(u, y, np.arange(256, 551, 2), 256, 50)
        for family in ("mamba3", "gru"):
            model = network(family)
            cpu = tn.NetworkModel(model, self.normalization, "cpu", family).simulate(*windows)
            gpu_model = tn.NetworkModel(network(family).cuda(), self.normalization, "cuda", family)
            whole = gpu_model.simulate(*windows)
            order = np.random.default_rng(0).permutation(len(whole))
            np.testing.assert_array_equal(gpu_model.simulate(*(w[order] for w in windows)), whole[order])
            np.testing.assert_array_equal(gpu_model.simulate(*(w[:3] for w in windows)), whole[:3])
            np.testing.assert_allclose(whole, cpu, rtol=1e-4, atol=1e-6)

    def test_cuda_training_is_deterministic(self):
        tn.configure_determinism()
        for family, loss in (("gru", "multi_step"), ("mamba3", "one_step"), ("mamba3", "multi_step")):
            training = tn.training_settings(loss, 3e-3)
            training.update(max_epochs=2, eval_every=1)
            (a, sa), (b, sb) = [tn.train_run(family, ARCH[family], training, 1, self.development, self.settings,
                                             "cuda") for _ in range(2)]
            self.assertEqual([e["perda_treino"] for e in a["epocas"]], [e["perda_treino"] for e in b["epocas"]])
            for key in sa:
                torch.testing.assert_close(sa[key], sb[key], rtol=0, atol=0)


if __name__ == "__main__":
    unittest.main()
