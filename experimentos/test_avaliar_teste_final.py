"""Verificações de `avaliar_teste_final.py` a partir das revisões independentes: determinismo das redes (B1), regra
de divergência na camada A e nos grupos de amplitude (B2), ensaio com as notas de validação congeladas antes de
abrir o teste (I1), estado gravado depois das simulações, com `--recalcular` (I2), métricas refeitas das previsões
no recálculo (I-A), hash do estado e registro dos recálculos (M-1), `.gitignore` com dados de terceiros (M-3) e
aviso de threads e de lote. As regras de segunda leitura (M1) estão em `test_protocolo_v2.py`. Tudo na CPU, com
dados pequenos em pastas temporárias; a GRU é mínima (estado de 4), gravada no formato de checkpoint de
`treino_neural_v2.py`."""
import contextlib
import hashlib
import io
import json
import os
import pickle
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import numpy as np

import avaliar_teste_final as av  # define CUBLAS_WORKSPACE_CONFIG antes do torch
import torch
import treino_neural_v2 as tn
from experimento_linear import Persistence, fit_arx, normalization_from_training
from protocolo_v2 import (DEFAULT_CODE_FILES, MANIFEST_FILE, TEST_FILE, USAGE_LOG, StepModelAdapter, aprbs,
                          duffing_plant, evaluate_members, evaluation_settings, freeze_selection, generate_dataset,
                          load_development, read_json, save_dataset, sha256_file, validate_config, validation_score,
                          write_json)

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

    def mark_third_party(self):
        """Marca os dados como medidos por terceiros, como `dados_silverbox.assemble` grava no manifesto."""
        path = self.data_dir / MANIFEST_FILE
        write_json(path, {**read_json(path), "dados_medidos": True, "fonte": {"zip": "medicoes-de-terceiros.zip"}})


# ---------------------------------------------------------------------------------------------------
# B1: determinismo das redes

class WorkspaceVariableChecks(unittest.TestCase):
    def test_workspace_variable_is_set_on_import_before_torch(self):
        """Num processo novo, sem a variável: importar o avaliador a define, e o torch ainda não foi importado."""
        script = ("import json, os, sys\n"
                  "assert 'CUBLAS_WORKSPACE_CONFIG' not in os.environ\n"
                  "import avaliar_teste_final\n"
                  "print(json.dumps({'cublas': os.environ.get('CUBLAS_WORKSPACE_CONFIG'), "
                  "'torch': 'torch' in sys.modules}))\n")
        env = {k: v for k, v in os.environ.items() if k != "CUBLAS_WORKSPACE_CONFIG"}
        env.update(PYTHONUTF8="1", CUDA_VISIBLE_DEVICES="")
        result = subprocess.run([sys.executable, "-c", script], cwd=HERE, env=env, capture_output=True, text=True,
                                encoding="utf-8", timeout=300)
        self.assertEqual(result.returncode, 0, result.stderr)
        info = json.loads(result.stdout.strip().splitlines()[-1])
        self.assertEqual(info, {"cublas": av.CUBLAS_WORKSPACE, "torch": False})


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

    def test_network_selection_calls_configure_determinism_and_records_the_flags(self):
        selection = self.ws.freeze("selecao-rede.json", self.families, NETWORK_CODE)
        torch.backends.cudnn.allow_tf32 = True  # o padrão do torch 2.14: tem de ser desligado pelo avaliador
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.use_deterministic_algorithms(False)
        seen = []

        def spy(label, function):
            def wrapper(*args, **kwargs):  # as flags no momento em que os modelos são construídos e exercitados
                seen.append({"chamada": label, "cudnn.allow_tf32": torch.backends.cudnn.allow_tf32,
                             "cuda.matmul.allow_tf32": torch.backends.cuda.matmul.allow_tf32,
                             "deterministicos": torch.are_deterministic_algorithms_enabled()})
                return function(*args, **kwargs)
            return wrapper
        with mock.patch.object(tn, "configure_determinism", wraps=tn.configure_determinism) as configure, \
                mock.patch.object(av, "build_members", spy("build_members", av.build_members)), \
                mock.patch.object(av, "rehearse", spy("rehearse", av.rehearse)):
            out = av.run(selection, self.ws.root / "avaliacao")
        configure.assert_called_once_with(av.TORCH_THREADS)
        self.assertEqual([s["chamada"] for s in seen], ["build_members"] * len(self.families) + ["rehearse"])
        for state in seen:
            self.assertIs(state["cudnn.allow_tf32"], False, state)
            self.assertIs(state["cuda.matmul.allow_tf32"], False, state)
            self.assertIs(state["deterministicos"], True, state)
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

    def test_missing_seed_note_is_refused_before_the_test(self):
        """I1 nas redes: semente sem nota em `por_semente` é recusada antes de simular e de abrir o teste."""
        del self.families["gru"]["nota_validacao"]["por_semente"]["2"]
        selection = self.ws.freeze("selecao-rede-sem-semente.json", self.families, NETWORK_CODE)
        with mock.patch.object(av, "load_final_test", side_effect=AssertionError("o teste foi aberto")), \
                mock.patch.object(av, "evaluate_members", side_effect=AssertionError("simulou antes de conferir")):
            with self.assertRaisesRegex(RuntimeError, r"ausente em nota_validacao\.por_semente para gru / semente 2"
                                                      r".*NÃO foi aberto"):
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

    def test_metrics_from_predictions_match_evaluate_members(self):
        """I-A: as métricas refeitas das previsões gravadas são as de `evaluate_members` no teste (regra de
        divergência incluída), contra a medição e contra a saída sem ruído."""
        y_measured = self.y + 0.01 * np.random.default_rng(1).standard_normal(self.y.shape)
        test = {"teste_final_y": y_measured, "teste_final_y_limpo": self.y, "trajetorias": len(self.y)}
        simulations = av.simulate_test(self.families, self.u, y_measured, self.settings)
        ours = av.evaluations_from_predictions(simulations, test, self.settings, self.LIMIT)
        for name, members in self.families.items():
            expected = evaluate_members(members, self.u, y_measured, self.settings, y_clean=self.y,
                                        divergence_limit_m=self.LIMIT, divergence_is_infinite=True)
            np.testing.assert_array_equal(ours[name]["origins"], expected["origins"])
            self.assertEqual(ours[name]["origins_per_episode"], expected["origins_per_episode"])
            self.assertEqual(len(ours[name]["members"]), len(expected["members"]))
            for a, b in zip(ours[name]["members"], expected["members"]):
                self.assertEqual(set(a), set(b))
                for key in ("name", "parameters", "divergence"):
                    self.assertEqual(a[key], b[key], (name, key))
                for key in ("squared_errors", "squared_errors_clean"):
                    np.testing.assert_array_equal(a[key], b[key])
                for part in ("measured", "clean"):
                    self.assertEqual(set(a[part]), set(b[part]))
                    for key, value in a[part].items():
                        if isinstance(value, np.ndarray):
                            np.testing.assert_array_equal(value, b[part][key])
                        else:
                            self.assertEqual(value, b[part][key], (name, part, key))
        self.assertTrue(ours["salto"]["members"][1]["divergence"]["rmse_infinite"])  # a regra foi exercitada
        self.assertNotIn("rmse_infinite", ours["segue"]["members"][0]["divergence"])
        broken = {**simulations, "segue": {**simulations["segue"], "trajectories": 2}}
        with self.assertRaisesRegex(ValueError, "trajetórias"):
            av.evaluations_from_predictions(broken, test, self.settings, self.LIMIT)

    def test_state_outputs_apply_the_rule_in_layer_a_groups_and_summary(self):
        state = self.state()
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

    def state(self):
        names = {name: [m.name for m in members] for name, members in self.families.items()}
        return {"formato": av.STATE_FORMAT, "pasta_da_leitura": "sintetica",
                "selecao": {"cenario": "E007-sintetico", "familias": {n: {"membros": [{"semente": None}] * len(m)}
                                                                      for n, m in self.families.items()},
                            "melhor_tradicional": "segue", "comparacoes": [], "h3": None, "codigo_sha256": {}},
                "selecao_nome": "sintetica.json", "selecao_sha256": "0" * 64,
                "uso": {"uso": 1, "data": "hoje", "chamador": "teste", "teste_final_sha256": "1" * 64},
                "usos_anteriores": [], "registro_de_uso": "", "config": self.config, "settings": self.settings,
                "units": av.units_of(self.config), "h1_referencia": "medida", "limite_divergencia": self.LIMIT,
                "treino_y_max_abs": self.BOUND,
                "simulacoes": av.simulate_test(self.families, self.u, self.y, self.settings),
                "camada_a": {"previsoes": av.simulate_layer_a(self.families, self.layer_a_test, self.config),
                             "membros": names, "series": av.layer_a_series(self.layer_a_test, self.config)},
                "teste": {"teste_final_y": self.y, "teste_final_y_limpo": None, "trajetorias": len(self.y)},
                "ensaio": {"membros": []}, "ambiente": {}, "ambiente_numerico": {}, "dados_de_terceiros": [],
                "codigo_avaliacao_sha256": None}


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

    def two_member_families(self):
        """Persistência com dois membros e sem `por_semente`: só a média da família tem nota congelada."""
        families = self.ws.families()
        families["persistencia"]["membros"] = [{"semente": 1}, {"semente": 2}]
        return families

    def test_family_mean_is_checked_when_there_are_no_seed_notes(self):
        families = self.two_member_families()
        families["persistencia"]["nota_validacao"]["rmse_trajetoria_m"] *= 1 + 1e-4
        selection = self.ws.freeze("selecao-media-adulterada.json", families)
        with mock.patch.object(av, "load_final_test", side_effect=AssertionError("o teste foi aberto")):
            with self.assertRaisesRegex(RuntimeError, r"persistencia \(média da família\).*NÃO foi aberto"):
                av.run(selection, self.ws.root / "avaliacao")
        self.assertEqual(self.ws.usage_lines(), [])
        self.assertFalse((self.ws.root / "avaliacao").exists())

    def test_family_mean_within_the_tolerance_is_accepted(self):
        out = av.run(self.ws.freeze("selecao-media.json", self.two_member_families()), self.ws.root / "avaliacao")
        rehearsal = read_json(out / "ensaio-antes-do-teste.json")
        family = next(f for f in rehearsal["familias"] if f["familia"] == "persistencia")
        self.assertEqual(family["base"], "média da família")
        self.assertTrue(family["confere"])
        self.assertEqual(family["diferenca_relativa"], 0.0)
        members = [m for m in rehearsal["membros"] if m["familia"] == "persistencia"]
        self.assertEqual([m["semente"] for m in members], [1, 2])
        self.assertEqual([m["confere"] for m in members], [None, None])  # sem nota por membro: só a média
        self.assertEqual([m["nota_congelada_m"] for m in members], [None, None])


# ---------------------------------------------------------------------------------------------------
# I2, I-A e M-1: estado depois das simulações, métricas refeitas e --recalcular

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
        self.assertEqual(set(state["simulacoes"]), {"persistencia", "arx"})
        arx = state["simulacoes"]["arx"]
        # Só as previsões, com origens e trajetórias: as métricas são refeitas a partir delas.
        self.assertEqual(set(arx["members"][0]), {"name", "parameters", "simulation_seconds", "prediction"})
        self.assertEqual((arx["trajectories"], arx["origins_per_episode"]), (4, 6))
        np.testing.assert_array_equal(arx["origins"], np.arange(256, 337, 16))
        self.assertEqual(arx["members"][0]["parameters"], self.ws.arx.parameters)
        with np.load(self.ws.data_dir / TEST_FILE) as f:  # conferência independente, só neste teste
            y, y_clean = f["teste_final_y"], f["teste_final_y_limpo"]
        np.testing.assert_array_equal(state["teste"]["teste_final_y"], y)
        np.testing.assert_array_equal(state["teste"]["teste_final_y_limpo"], y_clean)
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
        prediction = arx["members"][0]["prediction"]
        np.testing.assert_array_equal(arrays["arx__m1"], prediction.astype(np.float32))
        self.assertEqual(sorted(set(arrays["origens"][:, 0])), [0, 1, 2, 3])
        self.assertFalse((out / av.GITIGNORE_FILE).exists())  # cenário simulado: nada de terceiros

    def test_recompute_reproduces_the_outputs_without_a_new_reading(self):
        """Com o mesmo código, o recálculo é igual à leitura byte a byte, fora a primeira linha do resumo (e os
        arquivos de registro: execucao.json, recalculos.jsonl)."""
        out = av.run(self.selection, self.ws.root / "avaliacao")
        lines = self.ws.usage_lines()
        with mock.patch.object(av, "load_final_test", side_effect=AssertionError("o recálculo leu o teste")), \
                contextlib.redirect_stdout(io.StringIO()):
            again = av.main(["--recalcular", str(out), "--saida", str(self.ws.root / "recalculo")])
        self.assertEqual(self.ws.usage_lines(), lines)
        for name in OUTPUTS:
            if name != av.SUMMARY_FILE:
                self.assertEqual((again / name).read_bytes(), (out / name).read_bytes(), name)
        note, blank, *rest = (again / av.SUMMARY_FILE).read_bytes().splitlines(keepends=True)
        self.assertEqual(note.decode("utf-8").rstrip("\r\n"),
                         f"Recálculo das saídas da leitura 1, a partir de `{av.shown_path(out)}`; "
                         "código alterado desde o congelamento: nenhum.")
        self.assertEqual(blank.strip(), b"")
        self.assertEqual(b"".join(rest), (out / av.SUMMARY_FILE).read_bytes())
        with np.load(out / av.PREDICTIONS_FILE) as a, np.load(again / av.PREDICTIONS_FILE) as b:
            self.assertEqual(sorted(a.files), sorted(b.files))
            for key in a.files:
                np.testing.assert_array_equal(a[key], b[key])
        execution = read_json(again / "execucao.json")
        self.assertEqual(execution["tipo"], "recálculo das saídas, sem nova leitura")
        self.assertEqual(execution["recalculo"]["de"], str(out.resolve()))
        self.assertFalse(execution["recalculo"]["linha_de_uso_gravada"])
        self.assertEqual(execution["recalculo"]["codigo_alterado_desde_o_congelamento"], [])
        self.assertEqual(execution["recalculo"]["codigo_sha256_atual"], read_json(self.selection)["codigo_sha256"])
        self.assertEqual(read_json(out / "execucao.json")["tipo"], "leitura")
        self.assertNotIn("Recálculo", (out / av.SUMMARY_FILE).read_text(encoding="utf-8"))
        with self.assertRaises(FileExistsError):
            av.recompute(out, again)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):  # recálculo: sem --selecao
            av.main(["--recalcular", str(out), "--selecao", str(self.selection), "--saida",
                     str(self.ws.root / "outra")])
        log = [json.loads(line) for line in (out / av.RECOMPUTE_LOG).read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(log), 1)

    def test_recompute_recomputes_the_metrics_from_the_predictions(self):
        """I-A: o recálculo refaz as métricas a partir das previsões gravadas; uma função de métrica ou a regra de
        divergência trocadas no recálculo mudam a saída."""
        out = av.run(self.selection, self.ws.root / "avaliacao")
        real_errors, real_report = av.trajectory_squared_errors, av.divergence_report
        with mock.patch.object(av, "trajectory_squared_errors", lambda p, t, n: 4 * real_errors(p, t, n)):
            tampered = av.recompute(out, self.ws.root / "recalculo-erros")
        self.assertNotEqual((tampered / "intervalos-bootstrap.json").read_bytes(),
                            (out / "intervalos-bootstrap.json").read_bytes())
        before = read_json(out / "intervalos-bootstrap.json")["intervals"]["medida/trajectory/50"]["families"]
        after = read_json(tampered / "intervalos-bootstrap.json")["intervals"]["medida/trajectory/50"]["families"]
        for family in ("arx", "persistencia"):
            self.assertAlmostEqual(after[family]["point"] / before[family]["point"], 2.0, places=12)
        # As linhas do CSV vêm de metric_result, que não foi trocada.
        self.assertEqual((tampered / av.METRICS_FILE).read_bytes(), (out / av.METRICS_FILE).read_bytes())

        with mock.patch.object(av, "divergence_report", lambda p, limit, n: real_report(p, 0.0, n)):
            strict = av.recompute(out, self.ws.root / "recalculo-divergencia")
        stored = read_json(strict / "avaliacao-teste-final.json")["arx"][0]
        self.assertTrue(stored["divergence"]["diverged"] and stored["divergence"]["rmse_infinite"])
        self.assertIsNone(stored["rows"][-1]["rmse_trajectory_m"])  # infinito vira null no JSON
        self.assertIsNotNone(stored["rows_before_divergence_rule"][-1]["rmse_trajectory_m"])
        self.assertNotEqual((strict / av.METRICS_FILE).read_bytes(), (out / av.METRICS_FILE).read_bytes())

    def test_state_hash_is_recorded_and_checked_by_recompute(self):
        """M-1: o hash do estado fica ao lado do `.pkl` e no `execucao.json` da leitura; o recálculo recusa um
        estado que não confere."""
        out = av.run(self.selection, self.ws.root / "avaliacao")
        state_path, hash_path, execution_path = out / av.STATE_FILE, out / av.STATE_HASH_FILE, out / "execucao.json"
        digest = hashlib.sha256(state_path.read_bytes()).hexdigest()
        self.assertEqual(hash_path.read_text(encoding="utf-8"), f"{digest}  {av.STATE_FILE}\n")
        self.assertEqual(read_json(execution_path)["estado_apos_simulacao_sha256"], digest)
        originals = {path: path.read_bytes() for path in (state_path, hash_path, execution_path)}
        cases = {"estado alterado": lambda: state_path.write_bytes(originals[state_path] + b"\0"),
                 "hash alterado": lambda: hash_path.write_text(f"{'0' * 64}  {av.STATE_FILE}\n", encoding="utf-8"),
                 "hash ausente": hash_path.unlink,
                 "execucao.json com outro hash": lambda: write_json(
                     execution_path, {**read_json(execution_path), "estado_apos_simulacao_sha256": "0" * 64})}
        for label, tamper in cases.items():
            with self.subTest(label):
                tamper()
                with self.assertRaisesRegex(ValueError, "não confere|não existe"):
                    av.recompute(out, self.ws.root / "recalculo")
                self.assertFalse((self.ws.root / "recalculo").exists())
                for path, data in originals.items():
                    path.write_bytes(data)
        self.assertFalse((out / av.RECOMPUTE_LOG).exists())
        again = av.recompute(out, self.ws.root / "recalculo")
        execution = read_json(again / "execucao.json")
        self.assertEqual(execution["estado_apos_simulacao_sha256"], digest)
        self.assertEqual(execution["recalculo"]["estado_sha256"], digest)
        self.assertTrue(execution["recalculo"]["estado_sha256_conferido"])

    def test_recompute_records_the_code_changed_since_the_freeze(self):
        """M-1: hashes atuais do código congelado no `execucao.json`, os arquivos mudados na primeira linha do resumo
        e uma linha por recálculo em `recalculos.jsonl`, na pasta da leitura."""
        out = av.run(self.selection, self.ws.root / "avaliacao")
        frozen = read_json(self.selection)["codigo_sha256"]
        code = self.ws.root / "codigo"
        for name in frozen:
            (code / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(av.ROOT / name, code / name)
        evaluator = code / "experimentos/avaliar_teste_final.py"
        evaluator.write_text(evaluator.read_text(encoding="utf-8") + "\n# correção depois da leitura\n",
                             encoding="utf-8")
        (code / "experimentos/experimento_duffing.py").unlink()  # ausente: também conta como mudado
        again = av.recompute(out, self.ws.root / "recalculo", code_root=code)
        changed = ["experimentos/avaliar_teste_final.py", "experimentos/experimento_duffing.py"]
        record = read_json(again / "execucao.json")["recalculo"]
        self.assertEqual(record["codigo_alterado_desde_o_congelamento"], changed)
        self.assertEqual(record["codigo_sha256_no_congelamento"], frozen)
        self.assertEqual(set(record["codigo_sha256_atual"]), set(frozen))
        self.assertEqual(record["codigo_sha256_atual"]["experimentos/avaliar_teste_final.py"], sha256_file(evaluator))
        self.assertIsNone(record["codigo_sha256_atual"]["experimentos/experimento_duffing.py"])
        self.assertEqual(record["codigo_sha256_atual"]["experimentos/protocolo_v2.py"],
                         frozen["experimentos/protocolo_v2.py"])
        first = (again / av.SUMMARY_FILE).read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(first, f"Recálculo das saídas da leitura 1, a partir de `{av.shown_path(out)}`; código "
                                "alterado desde o congelamento: `experimentos/avaliar_teste_final.py`, "
                                "`experimentos/experimento_duffing.py`.")
        log = [json.loads(line) for line in (out / av.RECOMPUTE_LOG).read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(log), 1)
        self.assertEqual(set(log[0]), {"data", "pasta", "estado_sha256", "codigo_avaliacao_sha256",
                                       "codigo_alterado_desde_o_congelamento"})
        self.assertEqual(log[0]["pasta"], av.shown_path(again))
        self.assertEqual(log[0]["codigo_avaliacao_sha256"], sha256_file(av.__file__))
        self.assertEqual(log[0]["codigo_alterado_desde_o_congelamento"], changed)
        self.assertEqual(log[0]["estado_sha256"], sha256_file(out / av.STATE_FILE))
        second = av.recompute(out, self.ws.root / "recalculo-2")  # código do repositório: nada mudou
        log = [json.loads(line) for line in (out / av.RECOMPUTE_LOG).read_text(encoding="utf-8").splitlines()]
        self.assertEqual([entry["pasta"] for entry in log], [av.shown_path(again), av.shown_path(second)])
        self.assertEqual(log[1]["codigo_alterado_desde_o_congelamento"], [])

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
        provisional = read_json(first / "execucao.json")
        self.assertEqual(provisional["status"], "simulações gravadas; saídas em cálculo")
        self.assertEqual(provisional["estado_apos_simulacao_sha256"], sha256_file(first / av.STATE_FILE))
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


# ---------------------------------------------------------------------------------------------------
# M-3: dados medidos de terceiros

class ThirdPartyDataChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_markers(self):
        self.assertEqual(av.third_party_markers({"dados_medidos": False, "ruido": {}}, {"scenario": "E005"}), [])
        self.assertEqual(av.third_party_markers({}, {"source": {"benchmark": "Silverbox"}}), ["configuração: source"])
        self.assertEqual(av.third_party_markers({"dados_medidos": True, "fonte": {"zip": "x.zip"}}, {}),
                         ["manifesto: dados_medidos", "manifesto: fonte"])

    def test_reading_and_recompute_keep_the_measurements_out_of_git(self):
        """Cenário sintético marcado como no Silverbox: a leitura e o recálculo gravam `<saída>/.gitignore` com o
        estado e as previsões (antes de abrir o teste, na leitura)."""
        self.ws.mark_third_party()
        selection = self.ws.freeze("selecao.json")
        seen = {}
        real_load = av.load_final_test

        def load_after_checking(data_dir, selection_path, caller=None, **kwargs):
            out = Path(data_dir) / caller.partition("saida=")[2]
            seen["gitignore_antes_do_teste"] = (out / av.GITIGNORE_FILE).is_file()
            return real_load(data_dir, selection_path, caller=caller, **kwargs)
        with mock.patch.object(av, "load_final_test", load_after_checking):
            out = av.run(selection, self.ws.root / "avaliacao")
        self.assertTrue(seen["gitignore_antes_do_teste"])
        again = av.recompute(out, self.ws.root / "recalculo")
        markers = ["manifesto: dados_medidos", "manifesto: fonte"]
        for folder in (out, again):
            lines = (folder / av.GITIGNORE_FILE).read_text(encoding="utf-8").splitlines()
            self.assertTrue(lines[0].startswith("#"), lines)
            self.assertLessEqual({av.STATE_FILE, av.PREDICTIONS_FILE}, set(lines[1:]))
            self.assertTrue((folder / av.PREDICTIONS_FILE).exists())
            execution = read_json(folder / "execucao.json")
            self.assertEqual(execution["dados_de_terceiros"], markers)
            self.assertIn(av.STATE_FILE, execution["fora_do_git"])


# ---------------------------------------------------------------------------------------------------
# Threads da álgebra linear e lote: aviso, não recusa

class NumericEnvironmentChecks(unittest.TestCase):
    EXPECTED = {"OPENBLAS_NUM_THREADS": "2", "OMP_NUM_THREADS": "2"}

    def test_expected_configuration_has_no_warning(self):
        with mock.patch.dict(os.environ, self.EXPECTED):
            info = av.numeric_environment()
        self.assertEqual(info["avisos"], [])
        self.assertEqual({k: info["variaveis"][k] for k in self.EXPECTED}, self.EXPECTED)
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            av.warn_numeric_environment(info)
        with mock.patch.dict(os.environ, {**self.EXPECTED, "OMP_NUM_THREADS": "8"}):
            info = av.numeric_environment(batch_size=64)
        self.assertEqual(len(info["avisos"]), 2)
        self.assertIn("OMP_NUM_THREADS = '8'", info["avisos"][0])
        self.assertIn("--lote 64", info["avisos"][1])

    def test_reading_warns_and_records_the_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace(tmp)
            selection = ws.freeze("selecao.json")
            with mock.patch.dict(os.environ, {"OMP_NUM_THREADS": "4"}):
                os.environ.pop("OPENBLAS_NUM_THREADS", None)
                with self.assertWarnsRegex(RuntimeWarning, r"OPENBLAS_NUM_THREADS = None.*OMP_NUM_THREADS = '4'"
                                                           r".*--lote 5"):
                    out = av.run(selection, ws.root / "avaliacao", batch_size=5)
            recorded = read_json(out / "execucao.json")["ambiente_numerico_da_leitura"]
            self.assertIsNone(recorded["variaveis"]["OPENBLAS_NUM_THREADS"])
            self.assertEqual(recorded["variaveis"]["OMP_NUM_THREADS"], "4")
            self.assertEqual((recorded["lote"], recorded["threads_torch"]), (5, av.TORCH_THREADS))
            self.assertEqual(len(recorded["avisos"]), 3)
            self.assertEqual(len(ws.usage_lines()), 1)  # aviso, não recusa: a leitura aconteceu
            self.assertTrue((out / av.SUMMARY_FILE).exists())


if __name__ == "__main__":
    unittest.main()
