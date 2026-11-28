"""Verificações das famílias tradicionais v2 (pré-registro da A3, seções 4 e 5) e do executor.

Tudo roda com dados pequenos, em memória ou em pastas temporárias, com sementes que não são as do pré-registro.
"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

import experimento_tradicionais_v2 as executor
import tradicionais_v2 as tv
from experimento_duffing import fit_narx
from experimento_linear import fit_arx
from protocolo_v2 import (StepModelAdapter, aprbs, build_members, duffing_plant, evaluation_settings,
                          freeze_selection, generate_dataset, load_development, load_frozen_selection, read_json,
                          resolve_adapter, rollout_targets, rollout_windows, save_dataset, validate_config,
                          validation_score)

HERE = Path(__file__).resolve().parent


def small_config(noise=0.02, seed=31, train=3, validation=2, test=2, steps=400):
    config = json.loads((HERE / "config-duffing-ruido-v2.json").read_text(encoding="utf-8"))
    config["seed"] = seed
    config["data"].update(train_episodes=train, validation_episodes=validation, test_episodes=test, steps=steps,
                          measurement_noise_std=noise)
    validate_config(config)
    return config


def duffing_data(**kwargs):
    config = small_config(**kwargs)
    data, _, _ = generate_dataset(duffing_plant(config), aprbs, config)
    return config, data


def linear_arx(ny, nu, coefficients, family="arx"):
    return tv.LagPolynomial(ny, nu, np.arange(ny + nu + 1)[:, None], coefficients, name=f"ARX({ny},{nu})",
                            family=family)


def simulate_true(step, u, y0, noise_std, rng):
    """Planta discreta de teste: y[k+1] = step(y[k], y[k-1], u[k], u[k-1]); medição com ruído branco."""
    clean = np.zeros((u.shape[0], u.shape[1] + 1))
    clean[:, 0] = y0
    for k in range(u.shape[1]):
        previous = clean[:, k - 1] if k else clean[:, 0]
        u_previous = u[:, k - 1] if k else np.zeros(len(u))
        clean[:, k + 1] = step(clean[:, k], previous, u[:, k], u_previous)
    return clean, clean + rng.normal(0, noise_std, clean.shape)


def windows(u, y, stride=16, history=256, horizon=50):
    origins = np.arange(history, u.shape[1] - horizon + 1, stride)
    return origins, rollout_windows(u, y, origins, history, horizon)


class VectorizedSimulationChecks(unittest.TestCase):
    def setUp(self):
        self.config, self.data = duffing_data()
        self.u, self.y = self.data["treino_u"], self.data["treino_y"]
        _, self.windows = windows(self.data["validacao_u"], self.data["validacao_y"])

    def test_matches_step_model_adapter_for_arx_and_narx(self):
        for model, converted in ((fit_arx(self.u, self.y, 3, 5), tv.lag_polynomial_from_arx),
                                 (fit_arx(self.u, self.y, 6, 2), tv.lag_polynomial_from_arx),
                                 (fit_narx(self.u, self.y, 2, 3), tv.lag_polynomial_from_narx)):
            expected = StepModelAdapter(model).simulate(*self.windows)
            ours = tv.TraditionalAdapter(converted(model), "medido").simulate(*self.windows)
            np.testing.assert_allclose(ours, expected, rtol=1e-10, atol=1e-13)

    def test_rows_are_independent(self):
        model = tv.TraditionalAdapter(tv.narx_model(self.u, self.y, 2, 2), "janela")
        whole = model.simulate(*self.windows)
        parts = np.concatenate([model.simulate(*(w[i:i + 7] for w in self.windows))
                                for i in range(0, len(whole), 7)])
        np.testing.assert_allclose(whole, parts, rtol=1e-12, atol=1e-15)

    def test_compact_model_is_equivalent(self):
        terms = np.array([[0, 6], [5, 6], [1, 1], [0, 5]])  # y[t], u[t-2], y[t-1]^2, y[t]u[t-2] com n = 3
        model = tv.LagPolynomial(3, 3, terms, [0.9, 0.2, -0.1, 0.05])
        compact = model.compact()
        self.assertEqual((compact.ny, compact.nu), (2, 3))
        np.testing.assert_allclose(tv.TraditionalAdapter(compact, "medido").simulate(*self.windows),
                                   tv.TraditionalAdapter(model, "medido").simulate(*self.windows), rtol=1e-13)

    def test_analytical_sensitivities_match_finite_differences(self):
        model = tv.frols_prefix_model(tv.frols(self.u, self.y, 2, 3), 6)
        rng = np.random.default_rng(0)
        y_init = rng.normal(0, 0.1, (4, model.ny))
        u_seq = rng.uniform(-1, 1, (4, model.nu - 1 + 30))
        y, g_init, g_theta = model.simulate(y_init, u_seq, 30, initial_sensitivity=True,
                                            coefficient_sensitivity=True)
        eps = 1e-6
        for j in range(model.ny):
            step = np.zeros_like(y_init)
            step[:, j] = eps
            numeric = (model.simulate(y_init + step, u_seq, 30) - model.simulate(y_init - step, u_seq, 30)) / (2 * eps)
            np.testing.assert_allclose(g_init[:, :, j], numeric, rtol=1e-5, atol=1e-8)
        for j in range(model.parameters):
            theta = model.coefficients.copy()
            theta[j] += eps
            plus = model.with_coefficients(theta).simulate(y_init, u_seq, 30)
            theta[j] -= 2 * eps
            minus = model.with_coefficients(theta).simulate(y_init, u_seq, 30)
            np.testing.assert_allclose(g_theta[:, :, j], (plus - minus) / (2 * eps), rtol=1e-5, atol=1e-8)


class NoFutureMeasurementChecks(unittest.TestCase):
    def test_no_measurement_after_origin_reaches_the_model(self):
        _, data = duffing_data()
        u, y = data["treino_u"], data["treino_y"]
        path = tv.frols(u, y, 2, 2)
        models = [tv.arx_model(u, y, 2, 4), tv.narx_model(u, y, 2, 2), tv.frols_prefix_model(path, 4)]
        uv, yv = data["validacao_u"], data["validacao_y"]
        for t in (256, 304, 336):
            hidden = yv.copy()
            hidden[:, t + 1:] = np.nan
            self.assertTrue(np.isnan(rollout_targets(hidden, [t], 50)).all())
            for model in models:
                for variant in tv.VARIANTS:
                    adapter = tv.TraditionalAdapter(model, variant)
                    original = adapter.simulate(*rollout_windows(uv, yv, [t], 256, 50))
                    masked = adapter.simulate(*rollout_windows(uv, hidden, [t], 256, 50))
                    self.assertTrue(np.isfinite(masked).all(), adapter.name)
                    np.testing.assert_array_equal(original, masked)


class WindowStateChecks(unittest.TestCase):
    """Variante `janela` (seção 4) num sistema linear de segunda ordem com ruído de medição sintético."""

    def setUp(self):
        rng = np.random.default_rng(11)
        self.true = [1.5, -0.7, 0.1, 0.05, 0.0, 0.02, 0.0]  # y[t], y[t-1]; u[t], u[t-1], u[t-2], u[t-3]; 1
        u = rng.uniform(-1, 1, (4, 600))

        def step(y1, y0, u1, u0):
            return 1.5 * y1 - 0.7 * y0 + 0.1 * u1 + 0.05 * u0

        u3 = np.concatenate([np.zeros((4, 3)), u], axis=1)
        clean = np.zeros((4, 601))
        for k in range(600):
            clean[:, k + 1] = (1.5 * clean[:, k] - 0.7 * (clean[:, k - 1] if k else 0) + 0.1 * u3[:, k + 3]
                               + 0.05 * u3[:, k + 2] + 0.02 * u3[:, k])
        self.u, self.clean = u, clean
        self.y = clean + rng.normal(0, 0.05, clean.shape)
        self.model = linear_arx(2, 4, self.true)

    def explicit(self, y_past, u_past):
        """Solução fechada escrita à parte: ŷ = A z + b montado passo a passo, z por mínimos quadrados."""
        ny, nu, history = 2, 4, len(y_past)
        m = max(ny, nu - 1)
        first = m - ny
        coefficients = np.array(self.true)

        def simulate(z):
            y_hat = np.zeros(history)
            y_hat[first:m] = z
            for i in range(m, history):
                regressors = [y_hat[i - 1 - lag] for lag in range(ny)] + [u_past[i - lag] for lag in range(nu)]
                y_hat[i] = coefficients @ np.r_[regressors, 1.0]
            return y_hat[first:]

        b = simulate(np.zeros(ny))
        a = np.stack([simulate(np.eye(ny)[j]) - b for j in range(ny)], axis=1)
        z = np.linalg.lstsq(a, y_past[first:] - b, rcond=None)[0]
        return simulate(z)[-ny:]

    def test_arx_window_matches_the_closed_form(self):
        _, (y_past, u_past, _) = windows(self.u, self.y)
        estimate, ok, stats = tv.estimate_window_state(self.model, y_past, u_past)
        self.assertTrue(ok.all())
        self.assertEqual(stats["metodo"], "lstsq (exato)")
        for b in range(0, len(y_past), 5):
            np.testing.assert_allclose(estimate[b], self.explicit(y_past[b], u_past[b]), rtol=1e-9, atol=1e-12)
        # O Levenberg-Marquardt dos NARX chega ao mesmo mínimo neste problema quadrático.
        as_narx = linear_arx(2, 4, self.true, family="frols")
        lm_estimate, lm_ok, lm_stats = tv.estimate_window_state(as_narx, y_past, u_past)
        self.assertEqual(lm_stats["metodo"], "levenberg-marquardt")
        self.assertTrue(lm_ok.all())
        np.testing.assert_allclose(lm_estimate, estimate, rtol=1e-6, atol=1e-8)

    def test_window_reduces_the_simulation_error(self):
        _, inputs = windows(self.u, self.y, stride=8)
        origins = np.arange(256, self.u.shape[1] - 50 + 1, 8)
        measured_targets, clean_targets = rollout_targets(self.y, origins, 50), rollout_targets(self.clean, origins, 50)
        rmse = {}
        for variant in tv.VARIANTS:
            prediction = tv.TraditionalAdapter(self.model, variant).simulate(*inputs)
            rmse[variant] = [float(np.sqrt(np.mean((prediction - t) ** 2))) for t in (measured_targets, clean_targets)]
        self.assertLess(rmse["janela"][0], rmse["medido"][0])
        self.assertLess(rmse["janela"][1], 0.5 * rmse["medido"][1])

    def test_nonfinite_window_falls_back_to_measured_and_is_counted(self):
        explosive = tv.LagPolynomial(1, 1, [[0, 0], [2, 2]], [1.0, 2.0], family="frols")  # y^2 + 2
        _, (y_past, u_past, u_future) = windows(self.u, self.y)
        adapter = tv.TraditionalAdapter(explosive, "janela")
        prediction = adapter.simulate(y_past, u_past, u_future)
        self.assertEqual(adapter.last_stats["origens_medido"], len(y_past))
        self.assertEqual(adapter.last_stats["medido_no_inicio"], len(y_past))
        measured = tv.TraditionalAdapter(explosive, "medido").simulate(y_past, u_past, u_future)
        np.testing.assert_array_equal(np.isfinite(prediction), np.isfinite(measured))
        np.testing.assert_array_equal(prediction[np.isfinite(prediction)], measured[np.isfinite(measured)])

    def test_nonfinite_trial_step_is_rejected_not_a_fallback(self):
        """Emenda 2, item 2: passo de tentativa não finito é rejeitado; a origem fica na variante `janela`."""

        class Fenced(tv.LagPolynomial):
            """y[k+1] = 0.9 y[k], mas a simulação deixa de ser finita se |y_init| > 1.5."""

            def simulate(self, y_init, u_seq, steps, **options):
                out = super().simulate(y_init, u_seq, steps, **options)
                trajectory = out[0] if isinstance(out, tuple) else out
                trajectory[(np.abs(y_init) > 1.5).any(axis=1)] = np.nan
                return out

        model = Fenced(1, 1, [[0], [2]], [0.9, 0.0], family="frols")
        rng = np.random.default_rng(3)
        y_past = 1.0 + rng.normal(0, 1e-3, (3, 256))   # ótimo sem a cerca: z perto de 1,9
        u_past, u_future = np.zeros((3, 256)), np.zeros((3, 50))
        estimate, ok, stats = tv.estimate_window_state(model, y_past, u_past)
        self.assertTrue(ok.all())
        self.assertEqual(stats["origens_medido"], 0)
        self.assertGreater(stats["passos_nao_finitos_rejeitados"], 0)
        self.assertEqual(stats["origens_com_passo_nao_finito"], 3)
        self.assertLess(stats["custo_final_medio"], stats["custo_inicial_medio"])
        # Emenda 2, item 13: só passos aceitos contam como iteração; as tentativas têm teto de 60.
        self.assertGreater(stats["tentativas_max"], stats["iteracoes_max"])
        self.assertLessEqual(stats["iteracoes_max"], 20)
        self.assertLessEqual(stats["tentativas_max"], 60)
        _, _, capped = tv.estimate_window_state(model, y_past, u_past, {"max_tentativas": 3})
        self.assertLessEqual(capped["tentativas_max"], 3)
        _, _, one = tv.estimate_window_state(model, y_past, u_past, {"max_iteracoes": 1})
        self.assertEqual(one["iteracoes_max"], 1)
        self.assertGreater(one["tentativas_max"], 1)
        self.assertTrue(np.isfinite(tv.TraditionalAdapter(model, "janela").simulate(y_past, u_past, u_future)).all())


class ContractLengthChecks(unittest.TestCase):
    """Emenda 2, item 7: qualquer H do contrato (H = 50 na camada A do Silverbox) e simulações longas."""

    def setUp(self):
        self.config, self.data = duffing_data()
        u, y = self.data["treino_u"], self.data["treino_y"]
        self.models = {"arx": fit_arx(u, y, 3, 5), "narx": fit_narx(u, y, 2, 3)}
        self.lag = {"arx": tv.arx_model(u, y, 3, 5), "narx": tv.narx_model(u, y, 2, 3)}
        _, self.short = windows(self.data["validacao_u"], self.data["validacao_y"], history=50)

    def test_history_of_50_in_both_variants(self):
        for name in ("arx", "narx"):
            expected = StepModelAdapter(self.models[name]).simulate(*self.short)
            measured = tv.TraditionalAdapter(self.lag[name], "medido").simulate(*self.short)
            np.testing.assert_allclose(measured, expected, rtol=1e-10, atol=1e-13)
            window = tv.TraditionalAdapter(self.lag[name], "janela")
            prediction = window.simulate(*self.short)
            self.assertTrue(np.isfinite(prediction).all(), name)
            self.assertEqual(window.last_stats["passos_janela"], 50 - max(self.lag[name].ny, self.lag[name].nu - 1))
            self.assertFalse(np.array_equal(prediction, measured))
            uv, yv = self.data["validacao_u"], self.data["validacao_y"]
            hidden = yv.copy()
            hidden[:, 301:] = np.nan
            np.testing.assert_array_equal(window.simulate(*rollout_windows(uv, hidden, [300], 50, 50)),
                                          window.simulate(*rollout_windows(uv, yv, [300], 50, 50)))

    def test_arx_window_of_50_matches_the_closed_form(self):
        case = WindowStateChecks("test_arx_window_matches_the_closed_form")
        case.setUp()
        _, (y_past, u_past, _) = windows(case.u, case.y, history=50)
        estimate, ok, _ = tv.estimate_window_state(case.model, y_past, u_past)
        self.assertTrue(ok.all())
        for b in range(0, len(y_past), 7):
            np.testing.assert_allclose(estimate[b], case.explicit(y_past[b], u_past[b]), rtol=1e-9, atol=1e-12)

    def test_too_short_history_is_a_clear_error(self):
        model = linear_arx(32, 32, np.zeros(65))
        rng = np.random.default_rng(0)
        for history, variant, fails in ((31, "medido", True), (32, "medido", False), (32, "janela", True),
                                        (33, "janela", False)):
            inputs = (rng.normal(size=(2, history)), rng.normal(size=(2, history)), rng.normal(size=(2, 10)))
            adapter = tv.TraditionalAdapter(model, variant)
            if fails:
                with self.assertRaisesRegex(ValueError, "precisa de pelo menos"):
                    adapter.simulate(*inputs)
            else:
                self.assertEqual(adapter.simulate(*inputs).shape, (2, 10))

    def test_long_horizon_matches_the_step_simulation(self):
        config, data = duffing_data(steps=3400, train=3, validation=1)
        u, y = data["treino_u"], data["treino_y"]
        reference, model = fit_narx(u, y, 2, 3), tv.narx_model(u, y, 2, 3)
        inputs = rollout_windows(data["validacao_u"], data["validacao_y"], [300], 50, 3000)
        expected = StepModelAdapter(reference).simulate(*inputs)
        self.assertTrue(np.isfinite(expected).all())
        np.testing.assert_allclose(tv.TraditionalAdapter(model, "medido").simulate(*inputs), expected,
                                   rtol=1e-9, atol=1e-12)
        long_window = tv.TraditionalAdapter(model, "janela").simulate(*inputs)
        short_inputs = rollout_windows(data["validacao_u"], data["validacao_y"], [300], 50, 50)
        np.testing.assert_array_equal(long_window[:, :50],
                                      tv.TraditionalAdapter(model, "janela").simulate(*short_inputs))


class FrolsChecks(unittest.TestCase):
    def test_recovers_a_known_sparse_polynomial_map(self):
        rng = np.random.default_rng(23)
        u = rng.uniform(-1, 1, (3, 600))

        def step(y1, y0, u1, u0):
            return 0.6 * y1 - 0.2 * y0 + 0.5 * u0 + 0.3 * y1 * u1 - 0.4 * y0 ** 2

        _, y = simulate_true(step, u, 0.0, 0.0, rng)
        path = tv.frols(u, y, 2, 2)
        # n = 2: índices 0, 1 = y[t], y[t-1]; 2, 3 = u[t], u[t-1]; 4 = constante.
        truth = {(0, 4): 0.6, (1, 4): -0.2, (3, 4): 0.5, (0, 2): 0.3, (1, 1): -0.4}
        self.assertEqual(set(map(tuple, path["terms"][:5])), set(truth))
        self.assertEqual(path["stop"], "esr")
        self.assertEqual(len(path["selected"]), 5)
        model = tv.frols_prefix_model(path, 5)
        recovered = tv.LagPolynomial(2, 2, path["terms"][:5], np.zeros(5)).with_coefficients(
            np.linalg.lstsq(tv.LagPolynomial(2, 2, path["terms"][:5], np.zeros(5)).regression_matrix(
                path["_regressors"]), path["_target"], rcond=None)[0])
        for term, value in zip(map(tuple, path["terms"][:5]), recovered.coefficients):
            self.assertAlmostEqual(value, truth[term], places=9)
        _, inputs = windows(u, y)
        np.testing.assert_allclose(tv.TraditionalAdapter(model, "medido").simulate(*inputs),
                                   tv.TraditionalAdapter(recovered, "medido").simulate(*inputs), atol=1e-10)

    def test_skips_dependent_terms(self):
        u = np.ones((2, 400))  # entrada constante: u[t], u[t-1] e a constante são colineares
        y = np.zeros((2, 401))
        y[:, 0] = [0.3, -0.2]
        for k in range(400):
            y[:, k + 1] = 0.5 * y[:, k] + 0.3 * u[:, k]
        path = tv.frols(u, y, 2, 1)
        self.assertGreater(path["skipped_dependent"], 0)


class SimulationErrorChecks(unittest.TestCase):
    """NARX-SE (5.4): erro de equação com regressores ruidosos é enviesado; o erro de simulação corrige."""

    def setUp(self):
        rng = np.random.default_rng(41)
        self.true = np.array([0.9, 0.2, -0.3])

        def step(y1, y0, u1, u0):
            return 0.9 * y1 + 0.2 * u1 - 0.3 * y1 ** 3

        self.u = np.repeat(rng.uniform(-1.5, 1.5, (6, 60)), 10, axis=1)
        self.clean, self.y = simulate_true(step, self.u, 0.0, 0.05, rng)
        u_test = np.repeat(rng.uniform(-1.5, 1.5, (3, 60)), 10, axis=1)
        self.test_clean, self.test_y = simulate_true(step, u_test, 0.0, 0.05, rng)
        self.u_test = u_test
        structure = tv.LagPolynomial(1, 1, [[0, 2, 2], [1, 2, 2], [0, 0, 0]], np.zeros(3), family="frols",
                                     structure={"dictionary_order": 1, "dictionary_degree": 3})
        regressors, target = tv.lag_regressors(self.u, self.y, 1, 1)
        theta, _ = tv.scaled_lstsq(structure.regression_matrix(regressors), target)
        self.start = structure.with_coefficients(theta, name="EE")

    def test_reduces_bias_and_simulation_error(self):
        refined, record = tv.fit_simulation_error(self.start, self.u, self.y)
        self.assertFalse(record["mantido_ponto_de_partida"])
        self.assertLess(record["custo_final"], record["custo_inicial"])
        self.assertLess(np.linalg.norm(refined.coefficients - self.true),
                        0.5 * np.linalg.norm(self.start.coefficients - self.true))
        origins, inputs = windows(self.u_test, self.test_y)
        clean_targets = rollout_targets(self.test_clean, origins, 50)
        errors = [np.sqrt(np.mean((tv.TraditionalAdapter(m, "medido").simulate(*inputs) - clean_targets) ** 2))
                  for m in (self.start, refined)]
        self.assertLess(errors[1], errors[0])

    def test_nonfinite_training_origins_are_left_out_of_the_cost(self):
        """Emenda 2, item 12: origens não finitas no ponto de partida ficam fora do custo, contadas."""
        corrupted = self.y.copy()
        corrupted[0, 256] = 50.0   # medição absurda na origem t = 256 da primeira trajetória: 0,9y - 0,3y^3 diverge
        refined, record = tv.fit_simulation_error(self.start, self.u, corrupted)
        self.assertEqual(record["rollouts_excluidos_nao_finitos_na_partida"], 1)
        self.assertEqual(record["indices_excluidos"], [0])
        self.assertEqual(record["rollouts_no_custo"], record["rollouts_treino"] - 1)
        self.assertFalse(record["mantido_ponto_de_partida"])
        self.assertLess(record["custo_final"], record["custo_inicial"])
        self.assertLess(np.linalg.norm(refined.coefficients - self.true),
                        np.linalg.norm(self.start.coefficients - self.true))

    def test_start_that_diverges_everywhere_is_kept(self):
        explosive = tv.LagPolynomial(1, 1, [[0, 0], [2, 2]], [1.0, 2.0], family="frols",
                                     structure={"dictionary_order": 1, "dictionary_degree": 2})  # y^2 + 2
        kept, record = tv.fit_simulation_error(explosive, self.u, self.y)
        self.assertTrue(record["mantido_ponto_de_partida"])
        self.assertEqual(record["parada"], "nenhuma_origem_finita_na_partida")
        self.assertEqual(record["rollouts_no_custo"], 0)
        np.testing.assert_array_equal(kept.coefficients, explosive.coefficients)
        self.assertEqual(kept.family, "narx_se")

    def test_iterations_are_accepted_steps(self):
        """Emenda 2, item 13: no máximo `max_iteracoes` passos aceitos e `max_tentativas` tentativas."""
        _, record = tv.fit_simulation_error(self.start, self.u, self.y, {"max_iteracoes": 2})
        self.assertEqual(record["passos_aceitos"], 2)
        self.assertEqual(record["iteracoes"], 2)
        self.assertGreaterEqual(record["tentativas"], 2)
        _, record = tv.fit_simulation_error(self.start, self.u, self.y, {"max_tentativas": 1})
        self.assertEqual(record["tentativas"], 1)
        self.assertEqual(record["parada"], "max_tentativas")
        _, record = tv.fit_simulation_error(self.start, self.u, self.y)
        self.assertLessEqual(record["passos_aceitos"], 100)
        self.assertLessEqual(record["tentativas"], 300)

    def test_never_ends_worse_than_the_start(self):
        kept, record = tv.fit_simulation_error(self.start, self.u, self.y, {"max_iteracoes": 0})
        self.assertTrue(record["mantido_ponto_de_partida"])
        np.testing.assert_array_equal(kept.coefficients, self.start.coefficients)
        for iterations in (1, 3, 100):
            _, record = tv.fit_simulation_error(self.start, self.u, self.y, {"max_iteracoes": iterations})
            self.assertLessEqual(record["custo_final"], record["custo_inicial"])


class GridChecks(unittest.TestCase):
    def test_term_cap_and_candidate_count_of_section_5_2(self):
        grid = tv.narx_grid(20, 2048, [1, 2, 3, 4, 6, 8, 10, 12, 16], [2, 3, 4], 2000)
        entering = [(r["order"], r["degree"]) for r in grid if r["enters"]]
        self.assertEqual(len(entering), 21)
        self.assertEqual(sum(g == 2 for _, g in entering), 9)
        self.assertEqual(max(n for n, g in entering if g == 3), 10)
        self.assertEqual(max(n for n, g in entering if g == 4), 6)
        table = {(r["order"], r["degree"]): (r["terms"], r["rows"]) for r in grid}
        expected = {(16, 2): (561, 40660), (8, 3): (969, 40820), (10, 3): (1771, 40780), (12, 3): (2925, 40740),
                    (4, 4): (495, 40900), (6, 4): (1820, 40860), (8, 4): (4845, 40820), (16, 4): (58905, 40660)}
        for key, value in expected.items():
            self.assertEqual(table[key], value)
        self.assertEqual(tv.full_narx_terms(5, 4), 1001)
        alternative = tv.narx_grid(20, 2048, [1, 2, 3, 4, 6, 8, 10, 12, 16], [2, 3, 4], 1000)
        self.assertEqual(sum(r["enters"] for r in alternative), 19)
        orders = [1, 2, 3, 4, 6, 8, 10, 12, 16]
        self.assertEqual(tv.frols_dictionaries(20, 2048, orders, [2, 3, 4]), [(16, 2), (10, 3), (6, 4)])
        self.assertEqual(tv.frols_dictionaries(20, 2048, orders, [2, 3, 4], 1000), [(16, 2), (8, 3), (4, 4)])
        # Seção 7: com 2 trajetórias o teto é floor(N/20) ~ 204; o maior do grau 2 sob ele é n = 8.
        self.assertEqual(tv.largest_dictionary_under_cap(16, 2, 2, 2048, orders), (8, 2))
        self.assertEqual(tv.term_cap(20, 2048, 1), 2000)
        self.assertEqual(tv.term_cap(2, 2048, 16), 2 * 2033 // 20)

    def test_fitted_narx_matches_the_formula(self):
        _, data = duffing_data()
        model = tv.narx_model(data["treino_u"], data["treino_y"], 2, 3)
        self.assertEqual(model.parameters, tv.full_narx_terms(2, 3))
        self.assertEqual(model.diagnostics["fitting_samples"], 3 * (400 - 2 + 1))
        self.assertIn("condition_number_scaled", model.diagnostics)
        self.assertIn("rank_deficient", model.diagnostics)

    def test_border_extension(self):
        context = {"train_shape": (20, 2048)}
        grid = executor.full_grid()
        rows = [{"chave": [a, b]} for a in grid["arx"]["orders"] for b in grid["arx"]["orders"]]
        tasks, note = executor.extension_tasks("arx", {"estrutura": {"output_order": 16, "input_order": 4}}, rows,
                                               grid, context, 1)
        new = sorted(tuple(s) for t in tasks for s in t["structures"])
        self.assertEqual(new, sorted((a, b) for a in (24, 32) for b in (1, 2, 4, 8, 16)))
        tasks, _ = executor.extension_tasks("arx", {"estrutura": {"output_order": 16, "input_order": 16}}, rows,
                                            grid, context, 1)
        self.assertEqual(sum(len(t["structures"]) for t in tasks), 49 - 25)
        self.assertEqual(executor.extension_tasks("arx", {"estrutura": {"output_order": 8, "input_order": 4}},
                                                  rows, grid, context, 1), ([], None))
        tasks, note = executor.extension_tasks("narx_completo", {"estrutura": {"order": 16, "degree": 2}}, [], grid,
                                               context, 1)
        self.assertEqual([t["structure"] for t in tasks], [[24, 2]])
        self.assertIn([32, 2], note["fora_do_teto"])
        tasks, _ = executor.extension_tasks("frols", {"estrutura": {"dictionary_order": 16, "dictionary_degree": 2}},
                                            [], grid, context, 1)
        self.assertEqual([t["structure"] for t in tasks], [[24, 2]])


class AdapterAndSelectionChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.config, self.data = duffing_data()
        self.settings = evaluation_settings(self.config)
        u, y = self.data["treino_u"], self.data["treino_y"]
        frols_model = tv.frols_prefix_model(tv.frols(u, y, 2, 2), 4)
        self.models = {"arx": tv.arx_model(u, y, 2, 3), "narx_completo": tv.narx_model(u, y, 2, 2),
                       "frols": frols_model,
                       "narx_se": tv.fit_simulation_error(frols_model, u, y, {"max_iteracoes": 3})[0]}

    def tearDown(self):
        self.tmp.cleanup()

    def test_saved_model_reloads_with_the_same_predictions(self):
        _, inputs = windows(self.data["validacao_u"], self.data["validacao_y"])
        context = {"selection_dir": self.root, "development": self.data, "config": self.config}
        for family, model in self.models.items():
            path = f"{family}.json"
            Path(self.root / path).write_text(json.dumps(tv.model_to_dict(model)), encoding="utf-8")
            for variant in tv.VARIANTS:
                entry = executor.freeze_entry(family, {"estrutura": {}, "variante": variant, "modelo": model.name,
                                                       "parameters": model.parameters, "score": 0.1,
                                                       "artefato": path}, tv.WINDOW_SOLVER)
                member = {"semente": None, "artefatos": {"modelo": {"caminho": path}}}  # forma congelada
                loaded = resolve_adapter(entry["adaptador"])(entry, member, context)
                np.testing.assert_array_equal(loaded.simulate(*inputs),
                                              tv.TraditionalAdapter(model, variant).simulate(*inputs))
                self.assertEqual(loaded.parameters, model.parameters)
                wrong = {**entry, "adaptador": tv.adapter_spec("arx" if family != "arx" else "frols", variant)}
                with self.assertRaises(ValueError):
                    resolve_adapter(wrong["adaptador"])(wrong, member, context)

    def test_divergence_in_validation_discards_and_records(self):
        unstable = linear_arx(1, 1, [1.3, 0.1, 0.0])
        stable = self.models["arx"]
        rows = []
        for i, model in enumerate((unstable, stable)):
            for row in executor.evaluate_variants(model, tv.VARIANTS, self.data, self.settings, tv.WINDOW_SOLVER,
                                                  "arx", {}, f"m{i}.json"):
                rows.append({**row, "ordem": [0, i, len(rows)]})
        self.assertTrue(rows[0]["discarded"] and rows[1]["discarded"])
        self.assertIn("divergência", rows[0]["reason"])
        self.assertTrue(rows[0]["validacao"]["divergence"]["diverged"])
        _, chosen, record = executor.select_family(rows, self.settings["tie_tolerance_m"])
        self.assertEqual(chosen["artefato"], "m1.json")
        self.assertEqual([d["index"] for d in record["discarded"]], [0, 1])
        self.assertEqual(record["descartados"], 2)


class ExecutorChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        config = small_config(noise=0.02, seed=57)
        data, states, manifest = generate_dataset(duffing_plant(config), aprbs, config)
        self.data_dir = save_dataset(self.root / "dados", data, states, manifest,
                                     json.dumps(config, ensure_ascii=False).encode("utf-8"))

    def tearDown(self):
        self.tmp.cleanup()

    def check_output(self, out):
        result = read_json(out / "selecao-validacao.json")
        self.assertEqual(set(result["familias"]), set(tv.FAMILIES))
        for family, record in result["familias"].items():
            self.assertEqual(record["selecao"]["candidatos"], len(record["candidatos"]))
            self.assertEqual({c["variante"] for c in record["candidatos"]}, set(tv.VARIANTS))
            self.assertIsNotNone(record["tempo"]["segundos_somados"])
        self.assertIn(result["melhor_tradicional"], result["familias"])
        frozen = self.root / f"congelada-{out.name}.json"
        families, best = executor.families_for_selection(out, frozen.parent)
        freeze_selection(frozen, scenario="teste", data_dir=self.data_dir, families=families, best_traditional=best,
                         code_files=executor.CODE_FILES)
        selection = load_frozen_selection(frozen)
        development, _ = load_development(self.data_dir)
        context = {"selection_dir": frozen.parent, "development": development, "config": None}
        settings = evaluation_settings(read_json(self.data_dir / "config.json"))
        for family, entry in selection["familias"].items():
            members = build_members(entry, context)
            score = validation_score(members, development, settings)["score"]
            self.assertEqual(score, result["familias"][family]["escolhido"]["score"])
        return result

    def test_smoke_end_to_end_in_process(self):
        out = executor.run(self.data_dir, self.root / "saida", smoke=True, processes=0, log=lambda *_: None)
        result = self.check_output(out)
        self.assertEqual(result["modo"], "smoke")
        with self.assertRaises(FileExistsError):
            executor.run(self.data_dir, out, smoke=True, processes=0, log=lambda *_: None)

    def test_a_failing_task_does_not_stop_the_other_families(self):
        original = dict(executor.HANDLERS)

        def broken(task, development, context):
            raise RuntimeError("tarefa quebrada de propósito")

        try:
            executor.HANDLERS["narx"] = broken
            out = executor.run(self.data_dir, self.root / "falha-narx", smoke=True, processes=0, log=lambda *_: None)
            executor.HANDLERS.clear()
            executor.HANDLERS.update(original)
            executor.HANDLERS["frols"] = broken
            out_frols = executor.run(self.data_dir, self.root / "falha-frols", smoke=True, processes=0,
                                     log=lambda *_: None)
        finally:
            executor.HANDLERS.clear()
            executor.HANDLERS.update(original)
        result = read_json(out / "selecao-validacao.json")
        self.assertTrue(result["familias"]["narx_completo"]["falhou"])
        self.assertIn("tarefa quebrada", result["falhas"]["tarefas"]["narx_completo"][0]["erro"])
        self.assertEqual(set(result["familias_para_congelar"]), {"arx", "frols", "narx_se"})
        self.assertIn(result["melhor_tradicional"], {"arx", "frols", "narx_se"})
        self.assertEqual(read_json(out / "execucao.json")["status"], "concluido_com_falhas")
        families, best = executor.families_for_selection(out, self.root)
        freeze_selection(self.root / "congelada-falha.json", scenario="teste", data_dir=self.data_dir,
                         families=families, best_traditional=best, code_files=executor.CODE_FILES)
        result = read_json(out_frols / "selecao-validacao.json")
        self.assertTrue(result["familias"]["frols"]["falhou"] and result["familias"]["narx_se"]["falhou"])
        self.assertIn("depende do FROLS", result["familias"]["narx_se"]["motivo"])
        self.assertEqual(set(result["familias_para_congelar"]), {"arx", "narx_completo"})

    def test_sweep_mode_needs_the_e006_dictionary_and_never_runs_the_full_narx(self):
        with self.assertRaisesRegex(ValueError, "modo de varredura"):
            executor.run(self.data_dir, self.root / "x", smoke=False, processes=0, train_episodes=2,
                         log=lambda *_: None)
        with self.assertRaises(ValueError):
            executor.run(self.data_dir, self.root / "y", processes=0, sweep_dictionary=(5, 2), log=lambda *_: None)
        for argv in (["--trajetorias-treino", "2"], ["--modo", "varredura"], ["--dicionario-e006", "16,2"],
                     ["--smoke", "--trajetorias-treino", "2"], ["--modo", "completo", "--smoke"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                executor.main(["--dados", str(self.data_dir), "--saida", str(self.root / "z")] + argv)
        self.assertFalse((self.root / "x").exists() or (self.root / "y").exists() or (self.root / "z").exists())
        out = executor.run(self.data_dir, self.root / "varredura", processes=0, sweep_dictionary=(16, 2),
                           train_episodes=2, family_suffix="_treino2", log=lambda *_: None)
        result = read_json(out / "selecao-validacao.json")
        self.assertEqual(result["modo"], "varredura")
        self.assertNotIn("narx_completo", result["familias"])
        self.assertIsNone(result["grade"]["narx_completo"])
        self.assertEqual(result["dados"]["trajetorias_treino"], 2)
        # Com 2 trajetórias de 400 entradas o teto é floor(N/20) ~ 39: o maior dicionário de grau 2 sob ele é n = 3.
        self.assertEqual(result["registros_da_grade"]["frols_dicionario_pedido"], {"pedido": [16, 2], "usado": [3, 2]})
        self.assertEqual(set(result["familias_para_congelar"]), {"arx_treino2", "frols_treino2", "narx_se_treino2"})
        self.assertTrue(result["varredura"])
        smoke = executor.run(self.data_dir, self.root / "varredura-smoke", smoke=True, processes=0,
                             sweep_dictionary=(2, 2), train_episodes=2, log=lambda *_: None)
        result = read_json(smoke / "selecao-validacao.json")
        self.assertEqual((result["modo"], result["varredura"]), ("smoke", True))
        self.assertNotIn("narx_completo", result["familias"])

    def test_smoke_with_processes_gives_the_same_choice(self):
        inline = executor.run(self.data_dir, self.root / "a", smoke=True, processes=0, log=lambda *_: None)
        pooled = executor.run(self.data_dir, self.root / "b", smoke=True, processes=2, blas_threads=1,
                              log=lambda *_: None)
        a, b = (read_json(p / "selecao-validacao.json") for p in (inline, pooled))
        for family in tv.FAMILIES:
            self.assertEqual(a["familias"][family]["escolhido"], b["familias"][family]["escolhido"])
        self.assertGreater(b["tempo"]["pico_memoria_bytes"], 0)


if __name__ == "__main__":
    unittest.main()
