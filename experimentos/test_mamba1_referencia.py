"""Verificações do Mamba-1 em PyTorch (mamba1_referencia): parâmetros, inicialização, código dos autores,
aquecimento seguido de passos, simulação livre de treino_neural_v2 e determinismo em CUDA.

Rodam na CPU; os testes de GPU só rodam com `torch.cuda.is_available()`. A comparação com o módulo oficial
(`mamba_ssm`) fica em comparar_mamba1_oficial.py, no WSL2.
"""
import os

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # antes da primeira chamada CUDA

import unittest  # noqa: E402

import torch  # noqa: E402

import treino_neural_v2 as tn  # noqa: E402
from comparar_mamba1_oficial import float_keeps_float64  # noqa: E402
from mamba1_referencia import (Mamba1Block, Mamba1Regressor, mamba_step_ref, selective_scan,  # noqa: E402
                               selective_scan_ref)

TOL64 = 1e-10


def max_abs(a, b):
    return (a - b).abs().max().item()


def random_scan_inputs(block, batch=3, length=37, dtype=torch.float32, seed=0):
    g = torch.Generator().manual_seed(seed)
    d, n = block.d_inner, block.d_state
    shapes = {"u": (batch, d, length), "delta": (batch, d, length), "B": (batch, n, length),
              "C": (batch, n, length), "z": (batch, d, length)}
    return {k: torch.randn(s, generator=g, dtype=dtype) for k, s in shapes.items()}


class ParameterChecks(unittest.TestCase):
    def test_parameter_counts(self):
        self.assertEqual(tn.count_parameters(Mamba1Regressor()), 34_945)
        self.assertEqual(tn.count_parameters(Mamba1Regressor(d_state=16)), 33_025)
        for d_state in range(16, 25):  # tabela do docstring: 26.881 + 384·d_state
            self.assertEqual(tn.count_parameters(Mamba1Regressor(d_state=d_state)), 26_881 + 384 * d_state)

    def test_names_and_shapes_of_the_official_module(self):
        # mamba_ssm/modules/mamba_simple.py (commit e9594ce), d_model 64, d_state 21, d_conv 4, expand 2:
        # d_inner 128, dt_rank 4, x_proj com 4 + 2·21 = 46 saídas.
        expected = {"in_proj.weight": (256, 64), "conv1d.weight": (128, 1, 4), "conv1d.bias": (128,),
                    "x_proj.weight": (46, 128), "dt_proj.weight": (128, 4), "dt_proj.bias": (128,),
                    "A_log": (128, 21), "D": (128,), "out_proj.weight": (64, 128)}
        block = Mamba1Block(64)
        self.assertEqual({k: tuple(v.shape) for k, v in block.state_dict().items()}, expected)

    def test_initialization(self):
        torch.manual_seed(3)
        block = Mamba1Block(64)
        expected_A_log = torch.log(torch.arange(1, 22, dtype=torch.float32)).expand(128, 21)
        torch.testing.assert_close(block.A_log.data, expected_A_log, rtol=0, atol=0)
        torch.testing.assert_close(block.D.data, torch.ones(128), rtol=0, atol=0)
        self.assertLessEqual(block.dt_proj.weight.abs().max().item(), 4 ** -0.5)
        dt = torch.nn.functional.softplus(block.dt_proj.bias.data.double())
        self.assertGreaterEqual(dt.min().item(), 0.001 * (1 - 1e-5))
        self.assertLessEqual(dt.max().item(), 0.1 * (1 + 1e-5))


class AuthorsCodeChecks(unittest.TestCase):
    """O nosso código contra as funções dos autores copiadas sem alteração (float32, onde elas são exatas)."""

    def setUp(self):
        torch.manual_seed(20261202)
        self.block = Mamba1Block(64)

    def test_scan_equals_selective_scan_ref_in_float32(self):
        args = random_scan_inputs(self.block)
        A = -torch.exp(self.block.A_log.detach())
        D, bias = self.block.D.detach(), self.block.dt_proj.bias.detach()
        leaves = {k: v.clone().requires_grad_() for k, v in args.items()}
        ref, ref_last = selective_scan_ref(leaves["u"], leaves["delta"], A, leaves["B"], leaves["C"], D,
                                           z=leaves["z"], delta_bias=bias, delta_softplus=True,
                                           return_last_state=True)
        g = torch.randn(ref.shape, generator=torch.Generator().manual_seed(1))
        ref_grads = torch.autograd.grad((ref * g).sum() + ref_last.sum(), list(leaves.values()))
        ours, last = selective_scan(*(leaves[k] for k in ("u", "delta")), A, leaves["B"], leaves["C"], D,
                                    leaves["z"], bias)
        grads = torch.autograd.grad((ours * g).sum() + last.sum(), list(leaves.values()))
        torch.testing.assert_close(ours, ref, rtol=0, atol=0)
        torch.testing.assert_close(last, ref_last, rtol=0, atol=0)
        for name, a, b in zip(leaves, grads, ref_grads):
            with self.subTest(gradiente=name):
                torch.testing.assert_close(a, b, rtol=1e-6, atol=1e-6)

    def test_step_equals_the_authors_step_in_float32(self):
        with torch.no_grad():
            _, state = self.block(torch.randn(2, 9, 64), return_state=True)
            for _ in range(5):
                h = torch.randn(2, 1, 64)
                ref_out, ref_conv, ref_ssm = mamba_step_ref(self.block, h, state[0].clone(), state[1].clone())
                out, state = self.block.step(h, state)
                torch.testing.assert_close(out, ref_out, rtol=0, atol=0)
                torch.testing.assert_close(state[0], ref_conv, rtol=0, atol=0)
                torch.testing.assert_close(state[1], ref_ssm, rtol=0, atol=0)

    def test_float64_against_the_authors_code_with_float_kept_at_float64(self):
        # O código dos autores chama .float(); com float_keeps_float64 (de comparar_mamba1_oficial) ele calcula
        # em float64, e o nosso deve dar os mesmos números.
        block = self.block.double()
        args = random_scan_inputs(block, dtype=torch.float64)
        A = -torch.exp(block.A_log.detach())
        with torch.no_grad(), float_keeps_float64():
            ref, ref_last = selective_scan_ref(args["u"], args["delta"], A, args["B"], args["C"], block.D,
                                               z=args["z"], delta_bias=block.dt_proj.bias, delta_softplus=True,
                                               return_last_state=True)
        with torch.no_grad():
            ours, last = selective_scan(args["u"], args["delta"], A, args["B"], args["C"], block.D, args["z"],
                                        block.dt_proj.bias)
        self.assertEqual(ref.dtype, torch.float64)
        self.assertLess(max_abs(ours, ref), 1e-12)
        self.assertLess(max_abs(last, ref_last), 1e-12)
        with torch.no_grad():
            _, state = block(torch.randn(2, 9, 64, dtype=torch.float64), return_state=True)
            h = torch.randn(2, 1, 64, dtype=torch.float64)
            with float_keeps_float64():
                ref_out, ref_conv, ref_ssm = mamba_step_ref(block, h, state[0].clone(), state[1].clone())
            out, (conv, ssm) = block.step(h, state)
        self.assertEqual(ref_ssm.dtype, torch.float64)
        self.assertLess(max_abs(out, ref_out), 1e-12)
        self.assertLess(max_abs(ssm, ref_ssm), 1e-12)
        torch.testing.assert_close(conv, ref_conv, rtol=0, atol=0)
        self.assertEqual(torch.ones(1, dtype=torch.float64).float().dtype, torch.float32)  # restaurado

    def test_step_does_not_write_into_the_given_state(self):
        _, state = self.block(torch.randn(2, 6, 64), return_state=True)
        before = [s.detach().clone() for s in state]
        self.block.step(torch.randn(2, 1, 64), state)
        for a, b in zip(state, before):
            torch.testing.assert_close(a.detach(), b, rtol=0, atol=0)


class SequenceAndStepChecks(unittest.TestCase):
    """Sequência inteira contra aquecimento seguido de passos, em float64."""

    def setUp(self):
        torch.manual_seed(7)
        self.x = torch.randn(3, 74, 2, dtype=torch.float64)

    def test_warmup_then_steps_equals_the_whole_sequence(self):
        for n_layers in (1, 2):
            model = Mamba1Regressor(n_layers=n_layers).double()
            with torch.no_grad():
                full, full_states = model(self.x, return_states=True)
                for warm in (1, 3, 4, 5, 64):
                    with self.subTest(camadas=n_layers, aquecimento=warm):
                        y, states = model(self.x[:, :warm], return_states=True)
                        outs = [y]
                        for t in range(warm, self.x.shape[1]):
                            y, states = model.step(self.x[:, t:t + 1], states)
                            self.assertEqual(tuple(y.shape), (3, 1))
                            outs.append(y)
                        self.assertLess(max_abs(torch.cat(outs, dim=1), full), TOL64)
                        for (conv, ssm), (full_conv, full_ssm) in zip(states, full_states):
                            self.assertLess(max_abs(conv, full_conv), TOL64)
                            self.assertLess(max_abs(ssm, full_ssm), TOL64)

    def test_step_with_several_samples_equals_single_steps(self):
        model = Mamba1Regressor().double()
        with torch.no_grad():
            _, states = model(self.x[:, :10], return_states=True)
            y_many, states_many = model.step(self.x[:, 10:15], states)
            outs = []
            for t in range(10, 15):
                y, states = model.step(self.x[:, t:t + 1], states)
                outs.append(y)
        torch.testing.assert_close(y_many, torch.cat(outs, dim=1), rtol=0, atol=0)

    def test_forward_from_a_state_continues_the_sequence(self):
        model = Mamba1Regressor(n_layers=2).double()
        with torch.no_grad():
            full = model(self.x)
            for split in (2, 4, 7):
                with self.subTest(corte=split):
                    y1, states = model(self.x[:, :split], return_states=True)
                    y2 = model(self.x[:, split:], states)
                    self.assertLess(max_abs(torch.cat([y1, y2], dim=1), full), TOL64)

    def test_conv_state_holds_the_last_inputs_with_zeros_on_the_left(self):
        block = Mamba1Block(64).double()
        for length in (1, 3, 4, 5, 64):
            with self.subTest(comprimento=length):
                h = torch.randn(2, length, 64, dtype=torch.float64)
                with torch.no_grad():
                    _, (conv, ssm) = block(h, return_state=True)
                    x = block.in_proj(h)[..., :block.d_inner].transpose(1, 2)  # entrada da convolução (B D L)
                self.assertEqual(tuple(conv.shape), (2, 128, 4))
                self.assertEqual(tuple(ssm.shape), (2, 128, 21))
                kept = min(length, 4)
                self.assertLess(max_abs(conv[..., 4 - kept:], x[..., -kept:]), 1e-12)
                self.assertTrue((conv[..., :4 - kept] == 0).all())

    def test_causality(self):
        model = Mamba1Regressor().double()
        x2 = self.x.clone()
        x2[:, 40:] += 1.0
        with torch.no_grad():
            torch.testing.assert_close(model(x2)[:, :40], model(self.x)[:, :40], rtol=0, atol=0)


class FreeRunChecks(unittest.TestCase):
    """`treino_neural_v2.free_run`, importado sem modificação, com o Mamba1Regressor."""

    def setUp(self):
        torch.manual_seed(11)
        self.model = Mamba1Regressor()
        self.warm = torch.randn(4, 64, 2)
        self.future = torch.randn(4, 9)
        self.target = torch.randn(4, 10)

    def test_free_run_shape_and_values(self):
        with torch.no_grad():
            out = tn.free_run(self.model, self.warm, self.future)
        self.assertEqual(tuple(out.shape), (4, 10))
        self.assertTrue(torch.isfinite(out).all())

    def test_gradient_flows_through_the_feedback(self):
        grads = {}
        for detach in (False, True):
            self.model.zero_grad()
            loss = (tn.free_run(self.model, self.warm, self.future, detach_feedback=detach) - self.target)
            loss.square().mean().backward()
            grads[detach] = torch.cat([p.grad.flatten() for p in self.model.parameters()])
            if not detach:
                for name, p in self.model.named_parameters():
                    with self.subTest(parametro=name):
                        self.assertTrue(torch.isfinite(p.grad).all())
                        self.assertGreater(p.grad.abs().max().item(), 0.0)
        self.assertGreater((grads[False] - grads[True]).abs().max().item(), 1e-6)

    def test_free_run_equals_forward_when_the_prediction_is_fed_back(self):
        # Sequência inteira com a previsão realimentada à mão: o mesmo resultado da simulação livre.
        model = self.model.double()
        warm, future = self.warm.double(), self.future.double()
        with torch.no_grad():
            out = tn.free_run(model, warm, future)
            x = warm
            for j in range(future.shape[1]):
                x = torch.cat([x, torch.stack([future[:, j], out[:, j]], dim=-1)[:, None]], dim=1)
            whole = model(x)[:, warm.shape[1] - 1:]
        self.assertLess(max_abs(out, whole), TOL64)


@unittest.skipUnless(torch.cuda.is_available(), "sem GPU CUDA")
class CudaChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tn.configure_determinism()

    def run_once(self):
        torch.manual_seed(1)
        model = Mamba1Regressor().to("cuda")
        g = torch.Generator().manual_seed(2)
        x = torch.randn(8, 256, 2, generator=g).cuda()
        warm, future, target = (torch.randn(*s, generator=g).cuda() for s in ((8, 128, 2), (8, 19), (8, 20)))
        results = {}
        for name, loss_fn in (("um passo", lambda: model(x)[:, 64:].square().mean()),
                              ("vários passos", lambda: (tn.free_run(model, warm, future) - target).square().mean())):
            model.zero_grad(set_to_none=True)
            loss = loss_fn()
            loss.backward()
            results[name] = [loss.detach().clone()] + [p.grad.detach().clone() for p in model.parameters()]
        return results

    def test_same_seed_same_output_and_gradients(self):
        a, b = self.run_once(), self.run_once()
        for name in a:
            with self.subTest(perda=name):
                for x, y in zip(a[name], b[name]):
                    torch.testing.assert_close(x, y, rtol=0, atol=0)

    def test_same_initialization_on_cpu_and_cuda(self):
        torch.manual_seed(5)
        cpu = Mamba1Regressor()
        torch.manual_seed(5)
        gpu = Mamba1Regressor().to("cuda")
        for (name, p), q in zip(cpu.state_dict().items(), gpu.state_dict().values()):
            with self.subTest(parametro=name):
                torch.testing.assert_close(q.cpu(), p, rtol=0, atol=0)
        x = torch.randn(4, 100, 2)
        with torch.no_grad():
            torch.testing.assert_close(gpu(x.cuda()).cpu(), cpu(x), rtol=1e-4, atol=1e-5)


if __name__ == "__main__":
    unittest.main()
