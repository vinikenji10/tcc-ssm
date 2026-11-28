"""Verificações de `avaliar_teste_final.py` a partir da revisão independente: determinismo das redes (B1), regra
de divergência na camada A e nos grupos de amplitude (B2), ensaio com as notas de validação congeladas antes de
abrir o teste (I1) e estado gravado depois das simulações, com `--recalcular` (I2). As regras de segunda leitura
(M1) estão em `test_protocolo_v2.py`. Tudo na CPU, com dados pequenos em pastas temporárias; a GRU é mínima
(estado de 4), gravada no formato de checkpoint de `treino_neural_v2.py`."""
import contextlib
import io
import json
import os
import pickle
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import avaliar_teste_final as av  # define CUBLAS_WORKSPACE_CONFIG antes do torch
import torch
import treino_neural_v2 as tn
from experimento_linear import Persistence, fit_arx, normalization_from_training
from protocolo_v2 import (DEFAULT_CODE_FILES, TEST_FILE, USAGE_LOG, StepModelAdapter, aprbs, duffing_plant,
                          evaluate_members, evaluation_settings, freeze_selection, generate_dataset, load_development,
                          read_json, save_dataset, validate_config, validation_score, write_json)

HERE = Path(__file__).resolve().parent
NETWORK_CODE = DEFAULT_CODE_FILES + ("experimentos/treino_neural_v2.py",)
OUTPUTS = ("resumo.md", "intervalos-bootstrap.json", "h1.json", "avaliacao-teste-final.json", "uso-teste-final.json",
           "uso-teste-final.jsonl", "ensaio-antes-do-teste.json", "metricas-teste-final.csv",
           "metricas-teste-final-sem-ruido.csv")


def small_config(noise=0.01, seed=7):
    config = json.loads((HERE / "config-duffing-v2.json").read_text(encoding="utf-8"))
    config["seed"] = seed
    config["data"].update(train_episodes=3, validation_episodes=2, test_episodes=4, steps=400,
                          measurement_noise_std=noise)
    config["bootstrap"]["resamples"] = 1000
    validate_config(config)
    return config


def make_dataset(directory, config):
    data, states, manifest = generate_dataset(duffing_plant(config), aprbs, config)
    return save_dataset(Path(directory) / "dados", data, states, manifest, json.dumps(config).encode())


def validation_rmse(model, development, settings):
    return validation_score([model], development, settings)["members"][0]["rmse_trajectory_m"]


class Workspace:
    """Dados, ARX e seleção com persistência e ARX (notas de validação verdadeiras)."""

    def __init__(self, root, noise=0.01):
        self.root = Path(root)
        self.config = small_config(noise)
        self.data_dir = make_dataset(self.root, self.config)
        self.development, _ = load_development(self.data_dir)
        self.settings = evaluation_settings(self.config)
        self.arx = fit_arx(self.development["treino_u"], self.development["treino_y"], 4, 4)
        write_json(self.root / "modelo-arx.json", self.arx.to_dict())

    def families(self):
        return {"persistencia": {"adaptador": "persistencia", "escolha": {},
                                 "nota_validacao": {"rmse_trajetoria_m": validation_rmse(
                                     StepModelAdapter(Persistence()), self.development, self.settings),
                                     "horizonte_passos": 50}, "membros": [{"semente": None}]},
                "arx": {"adaptador": "arx_medido", "escolha": {"output_order": 4, "input_order": 4},
                        "nota_validacao": {"rmse_trajetoria_m": validation_rmse(StepModelAdapter(self.arx),
                                                                                self.development, self.settings),
                                           "horizonte_passos": 50},
                        "membros": [{"semente": None, "artefatos": {"modelo": "modelo-arx.json"}}]}}

    def freeze(self, name, families=None, code_files=DEFAULT_CODE_FILES):
        path = self.root / name
        freeze_selection(path, scenario="teste", data_dir=self.data_dir, families=families or self.families(),
                         best_traditional="arx", comparisons=[("arx", "persistencia")], code_files=code_files)
        return path

    def usage_lines(self):
        log = self.data_dir / USAGE_LOG
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


# ---------------------------------------------------------------------------------------------------
# B1: determinismo das redes

class DeterminismChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(self.tmp.name)
        tn.configure_determinism(av.TORCH_THREADS)  # as notas abaixo saem nas mesmas condições do ensaio
        self.seeds = [1, 2]
        families = self.ws.families()
        normalization = normalization_from_training(self.ws.development)
        members, scores = [], {}
        for seed in self.seeds:
            torch.manual_seed(seed)
            network = tn.GRURegressor(2, 4)
            path = self.ws.root / f"gru-semente{seed}.pt"
            record = {"familia": "gru", "arquitetura": {"input_size": 2, "hidden_size": 4},
                      "normalizacao": normalization, "semente": seed,
                      "trajetorias_treino": len(self.ws.development["treino_u"]), "treino": {"loss": "one_step"},
                      "melhor_epoca": 1, "melhor_rmse_validacao_m": None}
            tn.save_checkpoint(path, record, network.state_dict())
            model = tn.load_checkpoint(path, device="cpu", development=self.ws.development)
            scores[str(seed)] = validation_rmse(model, self.ws.development, self.ws.settings)
            members.append({"semente": seed, "artefatos": {"modelo": path.name}})
        families["gru"] = {"adaptador": tn.ADAPTER_SPEC, "escolha": {"familia": "gru"},
                           "nota_validacao": {"rmse_trajetoria_m": float(np.mean(list(scores.values()))),
                                              "horizonte_passos": 50, "por_semente": scores},
                           "membros": members}
        self.families = families
        self.device = mock.patch.dict(os.environ, {"TCC_DEVICE": "cpu"})
        self.device.start()

    def tearDown(self):
        self.device.stop()
        self.tmp.cleanup()

    def test_workspace_variable_is_set_before_torch(self):
        self.assertEqual(os.environ["CUBLAS_WORKSPACE_CONFIG"], av.CUBLAS_WORKSPACE)

    def test_network_selection_calls_configure_determinism_and_records_the_flags(self):
        selection = self.ws.freeze("selecao-rede.json", self.families, NETWORK_CODE)
        torch.backends.cudnn.allow_tf32 = True  # o padrão do torch 2.14: tem de ser desligado pelo avaliador
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.use_deterministic_algorithms(False)
        with mock.patch.object(tn, "configure_determinism", wraps=tn.configure_determinism) as configure:
            out = av.run(selection, self.ws.root / "avaliacao")
        configure.assert_called_once_with(av.TORCH_THREADS)
        self.assertFalse(torch.backends.cudnn.allow_tf32)
        self.assertFalse(torch.backends.cuda.matmul.allow_tf32)
        self.assertTrue(torch.are_deterministic_algorithms_enabled())
        flags = read_json(out / "execucao.json")["determinismo"]
        self.assertEqual(flags["redes_na_selecao"], ["gru"])
        self.assertTrue(flags["configure_determinism_chamado"])
        self.assertFalse(flags["cudnn.allow_tf32"])
        self.assertFalse(flags["cuda.matmul.allow_tf32"])
        self.assertTrue(flags["are_deterministic_algorithms_enabled"])
        self.assertEqual(flags["CUBLAS_WORKSPACE_CONFIG"], ":4096:8")
        self.assertEqual(flags["dispositivos"], {"gru": ["cpu"]})
        rehearsal = read_json(out / "ensaio-antes-do-teste.json")
        gru = [m for m in rehearsal["membros"] if m["familia"] == "gru"]
        self.assertEqual([m["semente"] for m in gru], self.seeds)
        self.assertTrue(all(m["confere"] for m in gru))
        with np.load(out / av.PREDICTIONS_FILE) as f:
            self.assertTrue({"gru__m1", "gru__m2"} <= set(f.files))
            self.assertEqual(f["gru__m1"].dtype, np.float32)

    def test_network_seed_note_is_checked_before_the_test(self):
        """I1 nas redes: a nota de cada semente é conferida (aqui a da semente 2 foi adulterada)."""
        self.families["gru"]["nota_validacao"]["por_semente"]["2"] *= 1.001
        selection = self.ws.freeze("selecao-rede-adulterada.json", self.families, NETWORK_CODE)
        with self.assertRaisesRegex(RuntimeError, r"gru / GRU \(semente 2\).*NÃO foi aberto"):
            av.run(selection, self.ws.root / "avaliacao")
        self.assertEqual(self.ws.usage_lines(), [])
        self.assertFalse((self.ws.root / "avaliacao").exists())

    def test_without_networks_torch_is_not_configured(self):
        with mock.patch.object(tn, "configure_determinism") as configure:
            self.assertFalse(av.prepare_determinism(self.ws.families()))
        configure.assert_not_called()
        info = av.runtime_state(self.ws.families(), {}, False)
        self.assertEqual(info["redes_na_selecao"], [])
        av.check_runtime(info)  # sem redes, nada a exigir

    def test_tf32_or_nondeterminism_blocks_the_reading(self):
        good = {"redes_na_selecao": ["gru"], "configure_determinism_chamado": True, "cudnn.allow_tf32": False,
                "cuda.matmul.allow_tf32": False, "are_deterministic_algorithms_enabled": True,
                "CUBLAS_WORKSPACE_CONFIG": ":4096:8"}
        av.check_runtime(good)
        for change in ({"cudnn.allow_tf32": True}, {"cuda.matmul.allow_tf32": True},
                       {"are_deterministic_algorithms_enabled": False}, {"CUBLAS_WORKSPACE_CONFIG": ":16:8"},
                       {"configure_determinism_chamado": False}):
            with self.subTest(change), self.assertRaisesRegex(RuntimeError, "NÃO foi aberto"):
                av.check_runtime({**good, **change})


# ---------------------------------------------------------------------------------------------------
# B2: divergência na camada A e nos grupos de amplitude

class Follow:
    """Persistência: repete a última medição."""
    parameters = 1

    def __init__(self, name="segue"):
        self.name = name

    def simulate(self, y_past, u_past, u_future):
        return np.repeat(y_past[:, -1:], u_future.shape[1], axis=1)


class HighJump(Follow):
    """Persistência, mas salta para 50 (finito, acima do limite 10) quando a última medição passa de 1,2."""

    def simulate(self, y_past, u_past, u_future):
        out = super().simulate(y_past, u_past, u_future)
        out[y_past[:, -1] > 1.2] = 50.0
        return out


class LateBlowUp(Follow):
    """Persistência até o passo 1.400 da simulação; depois, infinito."""

    def simulate(self, y_past, u_past, u_future):
        out = super().simulate(y_past, u_past, u_future)
        out[:, 1400:] = np.inf
        return out


class DivergenceRuleChecks(unittest.TestCase):
    """Seção 1, no teste: previsão não finita ou acima do limite vale RMSE infinito, também na camada A (por
    teste, com a flecha sem extrapolação avaliada no seu trecho) e nos grupos de amplitude (no grupo da janela)."""

    LIMIT, BOUND = 10.0, 1.0

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)
        rng = np.random.default_rng(0)
        time = np.arange(2048)
        # Trajetórias 0 e 1 dentro da faixa do treino (|y| <= 1); a 2 fora dela (y perto de 1,5).
        self.y = np.stack([0.5 * np.sin(time / 30), 0.4 * np.cos(time / 25), 1.5 + 0.1 * np.sin(time / 20)])
        self.u = rng.uniform(-1, 1, (3, 2047))
        self.config = {"scenario": "E007-sintetico",
                       "evaluation": {"history": 256, "warmup": 256, "origin_stride": 16, "horizons": [1, 10, 50],
                                      "selection_horizon": 50, "divergence_factor": 10, "tie_tolerance_m": 1e-12},
                       "bootstrap": {"resamples": 1000, "confidence": 0.95, "seed": 3},
                       "units": {"signal": "V", "rmse_reported": "mV", "report_factor": 1000},
                       "layer_a": {"history": 50, "origin": 50, "metric_from_index": 51,
                                   "tests": ["multisseno", "flecha_completa", "flecha_sem_extrapolacao"]},
                       "layer_b": {}}
        self.settings = evaluation_settings(self.config)
        long_y = 0.5 * np.sin(np.arange(2000) / 40)
        long_u = rng.uniform(-1, 1, 2000)
        self.layer_a_test = {"camada_a_multisseno_u": long_u[:1200], "camada_a_multisseno_y": long_y[:1200],
                             "camada_a_flecha_completa_u": long_u, "camada_a_flecha_completa_y": long_y,
                             "camada_a_flecha_sem_extrapolacao_u": long_u[:1400],
                             "camada_a_flecha_sem_extrapolacao_y": long_y[:1400]}
        self.families = {"segue": [Follow()], "salto": [Follow("salto 1"), HighJump("salto 2")],
                         "tardio": [LateBlowUp("tardio")]}

    def tearDown(self):
        self.tmp.cleanup()

    def test_layer_a_divergence_is_infinite_per_test(self):
        layer_a = av.evaluate_layer_a(self.families, self.layer_a_test, self.config, self.LIMIT)
        late = layer_a["familias"]["tardio"]
        self.assertEqual(late["membros"][0]["divergencia_por_teste"],
                         {"multisseno": False, "flecha_completa": True, "flecha_sem_extrapolacao": False})
        self.assertTrue(np.isinf(late["media_entre_membros"]["flecha_completa"]))
        # A flecha sem extrapolação, trecho inicial da mesma simulação, é julgada só no seu trecho: finita.
        follow = layer_a["familias"]["segue"]["media_entre_membros"]
        self.assertEqual(late["media_entre_membros"]["flecha_sem_extrapolacao"], follow["flecha_sem_extrapolacao"])
        self.assertEqual(late["divergente_por_teste"]["flecha_sem_extrapolacao"], False)
        # Previsão finita acima do limite (demonstração da revisão): infinito, não um RMSE finito.
        class Explode(Follow):
            def simulate(self, y_past, u_past, u_future):
                out = super().simulate(y_past, u_past, u_future)
                out[:, 30:] = 50.0
                return out
        explode = av.evaluate_layer_a({"explode": [Explode()], "segue": [Follow()]}, self.layer_a_test, self.config,
                                      self.LIMIT)["familias"]["explode"]
        self.assertTrue(all(np.isinf(v) for v in explode["media_entre_membros"].values()))
        self.assertTrue(all(np.isfinite(v) for v in explode["membros"][0]["rmse_antes_da_regra_de_divergencia"]
                            .values()))

    def test_state_outputs_apply_the_rule_in_layer_a_groups_and_summary(self):
        evaluations = {name: evaluate_members(members, self.u, self.y, self.settings, divergence_limit_m=self.LIMIT,
                                              divergence_is_infinite=True) for name, members in self.families.items()}
        state = self.state(evaluations)
        av.compute_outputs(state, self.out)

        groups = read_json(self.out / "grupos-amplitude.json")
        jump = groups["familias"]["salto"]
        self.assertIsNone(jump["media_entre_membros"]["fora"])  # infinito vira null no JSON
        self.assertTrue(jump["divergente"]["fora"])
        self.assertFalse(jump["divergente"]["dentro"])
        follow = groups["familias"]["segue"]["media_entre_membros"]
        self.assertAlmostEqual(jump["media_entre_membros"]["dentro"], follow["dentro"], places=15)
        self.assertEqual(jump["membros"][1]["janelas_divergentes"]["dentro"], 0)
        self.assertEqual(jump["membros"][1]["janelas_divergentes"]["fora"], groups["janelas_fora"])
        self.assertGreater(groups["janelas_fora"], 0)
        # Na tabela principal o membro divergente vale infinito em tudo (mark_divergent_as_infinite).
        main = read_json(self.out / "intervalos-bootstrap.json")["intervals"]["medida/trajectory/50"]
        self.assertTrue(main["families"]["salto"]["diverged"])

        layer_a = read_json(self.out / "camada-a.json")
        late = layer_a["familias"]["tardio"]
        self.assertIsNone(late["media_entre_membros"]["flecha_completa"])
        self.assertTrue(late["divergente_por_teste"]["flecha_completa"])
        self.assertIsNotNone(late["media_entre_membros"]["flecha_sem_extrapolacao"])

        summary = (self.out / "resumo.md").read_text(encoding="utf-8")
        layer_a_part, groups_part = summary.split("## Camada A")[1].split("## Grupos de amplitude")
        late_row = next(line for line in layer_a_part.splitlines() if line.startswith("| tardio |"))
        self.assertEqual(late_row.count("infinito (divergência)"), 1)
        jump_row = next(line for line in groups_part.splitlines() if line.startswith("| salto |"))
        self.assertTrue(jump_row.endswith("| infinito (divergência) |"), jump_row)
        self.assertNotIn("indefinido", jump_row)

    def state(self, evaluations):
        names = {name: [m.name for m in members] for name, members in self.families.items()}
        return {"formato": av.STATE_FORMAT, "pasta_da_leitura": "sintetica",
                "selecao": {"cenario": "E007-sintetico", "familias": {n: {"membros": [{"semente": None}] * len(m)}
                                                                      for n, m in self.families.items()},
                            "melhor_tradicional": "segue", "comparacoes": [], "h3": None, "codigo_sha256": {}},
                "selecao_nome": "sintetica.json", "selecao_sha256": "0" * 64,
                "uso": {"uso": 1, "data": "hoje", "chamador": "teste", "teste_final_sha256": "1" * 64},
                "usos_anteriores": [], "registro_de_uso": "", "config": self.config, "settings": self.settings,
                "units": av.units_of(self.config), "h1_referencia": "medida", "limite_divergencia": self.LIMIT,
                "treino_y_max_abs": self.BOUND, "avaliacoes": av.without_targets(evaluations),
                "camada_a": {"previsoes": av.simulate_layer_a(self.families, self.layer_a_test, self.config),
                             "membros": names, "series": av.layer_a_series(self.layer_a_test, self.config)},
                "teste": {"teste_final_y": self.y, "teste_final_y_limpo": None, "trajetorias": len(self.y)},
                "ensaio": {"membros": []}, "ambiente": {}, "codigo_avaliacao_sha256": None}


# ---------------------------------------------------------------------------------------------------
# I1: ensaio com as notas congeladas

class RehearsalNoteChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_tampered_note_is_refused_before_the_test_is_opened(self):
        families = self.ws.families()
        families["arx"]["nota_validacao"]["rmse_trajetoria_m"] *= 1 + 1e-4
        selection = self.ws.freeze("selecao-adulterada.json", families)
        with self.assertRaisesRegex(RuntimeError, r"arx / ARX.*NÃO foi aberto"):
            av.run(selection, self.ws.root / "avaliacao")
        self.assertEqual(self.ws.usage_lines(), [])  # o registro de uso não ganhou linha
        self.assertFalse((self.ws.root / "avaliacao").exists())

    def test_difference_within_the_tolerance_is_accepted_and_recorded(self):
        families = self.ws.families()
        families["arx"]["nota_validacao"]["rmse_trajetoria_m"] *= 1 + 1e-8
        out = av.run(self.ws.freeze("selecao-tolerancia.json", families), self.ws.root / "avaliacao")
        rehearsal = read_json(out / "ensaio-antes-do-teste.json")
        self.assertEqual(rehearsal["tolerancia_relativa"], 1e-6)
        arx = next(m for m in rehearsal["membros"] if m["familia"] == "arx")
        self.assertTrue(arx["confere"])
        self.assertAlmostEqual(arx["diferenca_relativa"], 1e-8, delta=1e-12)
        self.assertEqual(rehearsal["origens_de_validacao"], 2 * 6)  # validação inteira: 2 trajetórias × 6 origens


# ---------------------------------------------------------------------------------------------------
# I2: estado depois das simulações e --recalcular

class StateAndRecomputeChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(self.tmp.name)
        self.selection = self.ws.freeze("selecao.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_state_and_predictions_are_written(self):
        out = av.run(self.selection, self.ws.root / "avaliacao")
        with (out / av.STATE_FILE).open("rb") as f:
            state = pickle.load(f)
        self.assertEqual(state["formato"], av.STATE_FORMAT)
        self.assertEqual(set(state["avaliacoes"]), {"persistencia", "arx"})
        self.assertNotIn("target", state["avaliacoes"]["arx"]["members"][0]["measured"])
        with np.load(self.ws.data_dir / TEST_FILE) as f:  # conferência independente, só neste teste
            y, y_clean = f["teste_final_y"], f["teste_final_y_limpo"]
        np.testing.assert_array_equal(state["teste"]["teste_final_y"], y)
        with np.load(out / av.PREDICTIONS_FILE, allow_pickle=False) as f:
            arrays = {k: f[k] for k in f.files}
        self.assertEqual(set(arrays), {"origens", "alvos", "alvos_sem_ruido", "persistencia__m1", "arx__m1"})
        n = 4 * 6  # 4 trajetórias de teste, origens 256, 272, ..., 336
        self.assertEqual(arrays["origens"].shape, (n, 2))
        for key in ("alvos", "alvos_sem_ruido", "arx__m1"):
            self.assertEqual(arrays[key].shape, (n, 50), key)
        self.assertEqual(arrays["arx__m1"].dtype, np.float32)
        for i, (trajectory, t) in enumerate(arrays["origens"]):
            np.testing.assert_array_equal(arrays["alvos"][i], y[trajectory, t + 1:t + 51])
            np.testing.assert_array_equal(arrays["alvos_sem_ruido"][i], y_clean[trajectory, t + 1:t + 51])
        prediction = state["avaliacoes"]["arx"]["members"][0]["measured"]["prediction"]
        np.testing.assert_array_equal(arrays["arx__m1"], prediction.astype(np.float32))
        self.assertEqual(sorted(set(arrays["origens"][:, 0])), [0, 1, 2, 3])

    def test_recompute_reproduces_the_outputs_without_a_new_reading(self):
        out = av.run(self.selection, self.ws.root / "avaliacao")
        lines = self.ws.usage_lines()
        with mock.patch.object(av, "load_final_test", side_effect=AssertionError("o recálculo leu o teste")), \
                contextlib.redirect_stdout(io.StringIO()):
            again = av.main(["--recalcular", str(out), "--saida", str(self.ws.root / "recalculo")])
        self.assertEqual(self.ws.usage_lines(), lines)
        for name in OUTPUTS:
            self.assertEqual((again / name).read_bytes(), (out / name).read_bytes(), name)
        with np.load(out / av.PREDICTIONS_FILE) as a, np.load(again / av.PREDICTIONS_FILE) as b:
            self.assertEqual(sorted(a.files), sorted(b.files))
            for key in a.files:
                np.testing.assert_array_equal(a[key], b[key])
        execution = read_json(again / "execucao.json")
        self.assertEqual(execution["tipo"], "recálculo das saídas, sem nova leitura")
        self.assertEqual(execution["recalculo"]["de"], str(out.resolve()))
        self.assertFalse(execution["recalculo"]["linha_de_uso_gravada"])
        self.assertEqual(read_json(out / "execucao.json")["tipo"], "leitura")
        with self.assertRaises(FileExistsError):
            av.recompute(out, again)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):  # recálculo: sem --selecao
            av.main(["--recalcular", str(out), "--selecao", str(self.selection), "--saida",
                     str(self.ws.root / "outra")])

    def test_failure_after_the_simulations_is_recovered_by_recompute(self):
        """Uma exceção no bootstrap não perde o cenário: as simulações estão gravadas, a segunda leitura é recusada
        e `--recalcular` refaz as saídas."""
        with mock.patch.object(av, "bootstrap_families", side_effect=ValueError("erro de código no bootstrap")):
            with self.assertRaisesRegex(RuntimeError, "--recalcular"):
                av.run(self.selection, self.ws.root / "avaliacao")
        first = self.ws.root / "avaliacao"
        self.assertTrue((first / av.STATE_FILE).exists())
        self.assertTrue((first / av.PREDICTIONS_FILE).exists())
        self.assertFalse((first / "resumo.md").exists())
        self.assertFalse((first / av.STATE_FILE.replace(".pkl", ".pkl.tmp")).exists())
        with self.assertRaisesRegex(PermissionError, "--recalcular"):
            av.run(self.selection, self.ws.root / "avaliacao-2", justification="erro no bootstrap")
        again = av.recompute(first, self.ws.root / "recalculo")
        self.assertTrue((again / "resumo.md").exists())
        self.assertTrue((again / "intervalos-bootstrap.json").exists())
        self.assertEqual(len(self.ws.usage_lines()), 1)
        self.assertIn("Leitura 1 do teste final", (again / "resumo.md").read_text(encoding="utf-8"))

    def test_recompute_needs_the_state(self):
        empty = self.ws.root / "sem-estado"
        empty.mkdir()
        with self.assertRaises(FileNotFoundError):
            av.recompute(empty, self.ws.root / "recalculo")
        self.assertFalse((self.ws.root / "recalculo").exists())


if __name__ == "__main__":
    unittest.main()
