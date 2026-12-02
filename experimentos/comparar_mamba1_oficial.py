"""Mamba-1 em PyTorch (`mamba1_referencia`) contra o módulo oficial `mamba_ssm.modules.mamba_simple.Mamba`, e o
tempo por época do `Mamba1Regressor` no PC.

Dois subcomandos; cada um grava o seu JSON na pasta de saída e reescreve `resumo.md` com o que houver nela.

`comparar` roda no WSL2, no ambiente `~/tcc-e011` (mamba_ssm instalado do clone no commit fixado, RTX 4060).
- O `Mamba` oficial (d_model 64, d_state 21, d_conv 4, expand 2, `use_fast_path=False`) e o nosso `Mamba1Block`
  recebem o mesmo `state_dict` (pesos aleatórios da inicialização oficial, sementes 0, 1 e 2) e a mesma entrada
  (normal padrão, lote 8, comprimentos 256 e 512). Compara-se a saída do `forward` e os gradientes de
  (saída · g).sum() em relação à entrada e a todos os parâmetros, em float32 e em float64.
- A extensão `selective_scan_cuda` não foi compilada, e `selective_scan_fn` falha sem ela. Antes de chamar o
  módulo oficial, o nome `selective_scan_fn` em `mamba_simple` passa a apontar para `selective_scan_ref`, a
  referência em PyTorch do mesmo arquivo dos autores. `causal_conv1d` não está instalado, então o oficial usa
  `nn.Conv1d` no `forward` e o caminho em PyTorch da convolução no `step`.
- float64: o código oficial força float32 em A, D, `delta_bias` e em toda a varredura (`.float()`). Para comparar
  as contas em float64, o módulo oficial roda dentro de `float_keeps_float64()`, que faz `Tensor.float()` devolver
  o próprio tensor quando ele já é float64 (o código dos autores não é alterado). A versão sem essa troca também
  é medida, para mostrar o efeito do float32 forçado.
- `step`: aquecimento de 256 amostras pelo `forward` oficial com `InferenceParams` (que grava `conv_state` e
  `ssm_state`) e 50 passos com `Mamba.step`, com `selective_state_update = None` (caminho em PyTorch) e com o
  kernel Triton; do nosso lado, `forward(return_state=True)` e `step`.
- Confere também que o código copiado em `mamba1_referencia.py` é idêntico ao do pacote instalado e que a mesma
  semente dá os mesmos pesos iniciais nos dois módulos.

`tempo` roda no PC (Windows, CUDA; não importa mamba_ssm): tempo por época do laço de treino real
(`treino_neural_v2.train_run`) com dados aleatórios gerados na memória, 1 processo, 2 threads, determinismo ligado.
Perda de um passo (lote 32, janelas de 512, 9 atualizações por época) e de vários passos (lote 32, aquecimento
256 e 50 passos com `free_run`, 18 atualizações por época); mediana das épocas depois da primeira. Mede também o
Mamba-3 nas mesmas condições, como referência do momento.

Só pesos e dados aleatórios: nenhum dado de cenário é lido.

Uso, da raiz do repositório:
    # WSL2
    source ~/tcc-e011/env.sh
    python experimentos/comparar_mamba1_oficial.py comparar --out resultados/mamba1-referencia-oficial-v1
    # Windows (PowerShell), com PYTHONUTF8=1
    .venv\\Scripts\\python.exe experimentos\\comparar_mamba1_oficial.py tempo --out resultados\\mamba1-referencia-oficial-v1
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import inspect
import json
import os
import platform
import statistics
import subprocess
import sys
import textwrap
from contextlib import contextmanager, nullcontext
from datetime import datetime
from pathlib import Path
from time import perf_counter
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experimentos"))

import torch  # noqa: E402

from mamba1_referencia import Mamba1Block, Mamba1Regressor  # noqa: E402

UPSTREAM_COMMIT = "e9594ce1c732d97440f0332fdc43170a2294dbfa"
BLOCK = {"d_model": 64, "d_state": 21, "d_conv": 4, "expand": 2}
BATCH = 8
LENGTHS = (256, 512)
SEEDS = (0, 1, 2)
WARMUP, STEPS = 256, 50
COMPARISON_FILE = "execucao.json"
TIMING_FILE = "tempo-pc.json"
# Referência do Mamba-3 (planejamento/registro-neural-v2-2026-11-21.md): s/época, 1 processo
MAMBA3_REFERENCE = {"one_step": 1.235, "multi_step": 6.72}
REGRESSOR = {"d_model": 64, "n_layers": 1, **{k: BLOCK[k] for k in ("d_state", "d_conv", "expand")}}


# ----------------------------------------------------------------------------- utilidades
def now_iso():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).isoformat(timespec="seconds")


def sha256(path: Path) -> dict:
    """Hash como está no disco e com fins de linha LF (o checkout no Windows usa CRLF)."""
    data = path.read_bytes()
    return {"disk": hashlib.sha256(data).hexdigest(), "lf": hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()}


def source_hashes():
    return {name: sha256(ROOT / "experimentos" / name)
            for name in ("comparar_mamba1_oficial.py", "mamba1_referencia.py", "test_mamba1_referencia.py")}


def errors(a: torch.Tensor, ref: torch.Tensor) -> dict:
    """Mesmas métricas de comparar_kernels_oficiais.py (sem o quantil 95%)."""
    a, ref = a.detach().double(), ref.detach().double()
    diff = a - ref
    ref_norm, ref_max = ref.norm().item(), ref.abs().max().item()
    return {"max_abs": diff.abs().max().item(), "mean_abs": diff.abs().mean().item(), "ref_max_abs": ref_max,
            "rel_max": diff.abs().max().item() / ref_max if ref_max > 0 else 0.0,
            "rel_l2": diff.norm().item() / ref_norm if ref_norm > 0 else 0.0,
            "finite": bool(torch.isfinite(a).all().item())}


@contextmanager
def float_keeps_float64():
    """Dentro do bloco, `Tensor.float()` devolve o próprio tensor se ele for float64 (os outros tipos continuam
    indo para float32). Faz o código oficial, que chama `.float()` em A, D, delta_bias e na varredura, calcular
    em float64 sem alterar o texto dele."""
    original = torch.Tensor.float

    def float_(self, *args, **kwargs):
        return self if self.dtype == torch.float64 else original(self, *args, **kwargs)

    torch.Tensor.float = float_
    try:
        yield
    finally:
        torch.Tensor.float = original


def gpu_snapshot():
    """Uso da GPU pelo nvidia-smi e, da lista de processos na GPU, só os python (os outros são só contados)."""
    out = {}
    for key, query in (("gpu", ["--query-gpu=name,driver_version,utilization.gpu,memory.used,memory.total",
                                "--format=csv,noheader"]),
                       ("processos", ["--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"])):
        try:
            out[key] = subprocess.run(["nvidia-smi", *query], capture_output=True, text=True, check=True,
                                      timeout=30).stdout.strip()
        except (OSError, subprocess.SubprocessError) as exc:
            out[key] = f"falhou: {exc}"
    if not out["processos"].startswith("falhou"):
        lines = [line for line in out.pop("processos").splitlines() if line.strip()]
        out["processos_python"] = [line for line in lines if "python" in line.lower()]
        out["processos_python_alheios"] = [line for line in out["processos_python"]
                                           if line.split(",")[0].strip() != str(os.getpid())]
        out["outros_processos"] = len(lines) - len(out["processos_python"])
    return out


def cpu_snapshot():
    """Carga da CPU e processos python (Windows: PowerShell; outros: os.getloadavg)."""
    if platform.system() != "Windows":
        return {"loadavg": list(os.getloadavg())}
    command = ("$l = (Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average; "
               "$p = @(Get-Process python* -ErrorAction SilentlyContinue).Count; \"$l;$p\"")
    try:
        text = subprocess.run(["powershell", "-NoProfile", "-Command", command], capture_output=True, text=True,
                              check=True, timeout=60).stdout.strip()
        load, processes = text.split(";")
        return {"carga_cpu_pct": float(load.replace(",", ".")) if load else None, "processos_python": int(processes)}
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"falhou": str(exc)}


# ----------------------------------------------------------------------------- comparação (WSL2)
def load_official():
    """Importa `mamba_simple` e troca `selective_scan_fn` pela referência em PyTorch dos autores."""
    import mamba_ssm.modules.mamba_simple as ms
    from mamba_ssm.ops import selective_scan_interface as ssi
    assert ms.causal_conv1d_fn is None and ms.causal_conv1d_update is None, "causal_conv1d instalado"
    triton_update = ms.selective_state_update
    ms.selective_scan_fn = ssi.selective_scan_ref
    return ms, ssi, triton_update


def copied_code_check(ms, ssi):
    ours = (ROOT / "experimentos" / "mamba1_referencia.py").read_text(encoding="utf-8").replace("\r\n", "\n")
    block = ours.split("(sem alteração) ====================\n", 1)[1].split("# ==================== FIM", 1)[0]
    ref_src = inspect.getsource(ssi.selective_scan_ref)
    step_src = textwrap.dedent(inspect.getsource(ms.Mamba.step))
    return {"selective_scan_ref_identica": ref_src in block,
            "step_identico_com_indentacao_reduzida": step_src in block,
            "bloco_copiado_e_so_isso": block == ref_src + "\n\n" + step_src,
            "arquivos_oficiais_sha256": {Path(m.__file__).name: sha256(Path(m.__file__)) for m in (ssi, ms)}}


def official_block(ms, device=None):
    return ms.Mamba(**BLOCK, use_fast_path=False, layer_idx=0, device=device)


def state_dict_check(official, ours):
    a, b = official.state_dict(), ours.state_dict()
    return {"mesmas_chaves": sorted(a) == sorted(b), "so_oficial": sorted(set(a) - set(b)),
            "so_nosso": sorted(set(b) - set(a)),
            "mesmos_formatos": all(tuple(a[k].shape) == tuple(b[k].shape) for k in a if k in b),
            "parametros": {k: {"forma": list(v.shape), "tipo": str(v.dtype)} for k, v in sorted(a.items())},
            "contagem_bloco": sum(v.numel() for v in a.values())}


def run(module, u, g, promote=False):
    """Saída e gradientes de (saída · g).sum() em relação à entrada e aos parâmetros."""
    module.zero_grad(set_to_none=True)
    u = u.detach().clone().requires_grad_(True)
    with float_keeps_float64() if promote else nullcontext():
        y = module(u)
        (y * g.to(y.dtype)).sum().backward()
    torch.cuda.synchronize()
    return y.detach(), u.grad.detach(), {k: p.grad.detach().clone() for k, p in module.named_parameters()}


def compare_runs(a, b):
    (ya, dua, dpa), (yb, dub, dpb) = a, b
    params = {k: errors(dpa[k], dpb[k]) for k in sorted(dpb)}
    return {"saida": errors(ya, yb), "grad_entrada": errors(dua, dub),
            "grad_parametros": {k: {m: v[m] for m in ("max_abs", "rel_l2", "ref_max_abs")} for k, v in params.items()},
            "grad_parametros_pior_rel_l2": max(v["rel_l2"] for v in params.values()),
            "grad_parametros_pior_max_abs": max(v["max_abs"] for v in params.values())}


def official_warmup(ms, official, u_warm, promote):
    from mamba_ssm.utils.generation import InferenceParams
    params = InferenceParams(max_seqlen=WARMUP + STEPS, max_batch_size=u_warm.shape[0])
    with float_keeps_float64() if promote else nullcontext():
        out = official(u_warm, inference_params=params)
    conv_state, ssm_state = params.key_value_memory_dict[official.layer_idx]
    return out, conv_state, ssm_state


def official_steps(official, u_steps, conv_state, ssm_state, promote):
    outs = []
    with float_keeps_float64() if promote else nullcontext():
        for t in range(u_steps.shape[1]):
            out, conv_state, ssm_state = official.step(u_steps[:, t:t + 1], conv_state, ssm_state)
            outs.append(out)
    return torch.cat(outs, dim=1), conv_state, ssm_state


def ours_steps(ours, u_steps, state):
    outs = []
    for t in range(u_steps.shape[1]):
        out, state = ours.step(u_steps[:, t:t + 1], state)
        outs.append(out)
    return torch.cat(outs, dim=1), state


def compare_steps(ms, triton_update, official, ours, u, promote):
    """Aquecimento de WARMUP amostras e STEPS passos, do oficial e do nosso, com o mesmo `u` (lote, W+S, d)."""
    u_warm, u_steps = u[:, :WARMUP], u[:, WARMUP:]
    with torch.no_grad():
        off_warm, off_conv, off_ssm = official_warmup(ms, official, u_warm, promote)
        our_warm, (our_conv, our_ssm) = ours(u_warm, return_state=True)
        our_out, (our_conv_end, our_ssm_end) = ours_steps(ours, u_steps, (our_conv, our_ssm))
        our_full = ours(u)[:, WARMUP:]
        result = {"aquecimento": {"saida": errors(our_warm, off_warm), "conv_state": errors(our_conv, off_conv),
                                  "ssm_state": errors(our_ssm, off_ssm)},
                  "nosso_passos_x_nosso_forward_inteiro": errors(our_out, our_full)}
        for name, update in (("pytorch", None), ("triton", triton_update)):
            ms.selective_state_update = update
            try:
                off_out, off_conv_end, off_ssm_end = official_steps(official, u_steps, off_conv.clone(),
                                                                    off_ssm.clone(), promote)
                torch.cuda.synchronize()
                result[f"passos_{name}"] = {"saida": errors(our_out, off_out),
                                            "conv_state_final": errors(our_conv_end, off_conv_end),
                                            "ssm_state_final": errors(our_ssm_end, off_ssm_end)}
            except Exception as exc:  # o kernel Triton pode recusar float64
                result[f"passos_{name}"] = {"erro": f"{type(exc).__name__}: {str(exc).splitlines()[0][:300]}"}
            finally:
                ms.selective_state_update = triton_update
    return result


def comparison_versions():
    import einops
    import mamba_ssm
    import triton
    info = {"python": sys.version, "platform": platform.platform(), "torch": torch.__version__,
            "torch_cuda": torch.version.cuda, "triton": triton.__version__, "einops": einops.__version__,
            "mamba_ssm": mamba_ssm.__version__, "mamba_ssm_path": str(Path(mamba_ssm.__file__).parent),
            "gpu": torch.cuda.get_device_name(0), "cuda_matmul_allow_tf32": torch.backends.cuda.matmul.allow_tf32,
            "cudnn_allow_tf32": torch.backends.cudnn.allow_tf32, "CC": os.environ.get("CC"),
            "nvidia_smi": gpu_snapshot()}
    clone = os.environ.get("MAMBA_CLONE")
    if clone:
        info["mamba_clone_head"] = subprocess.run(["git", "-C", clone, "rev-parse", "HEAD"], capture_output=True,
                                                  text=True).stdout.strip()
    return info


def compare(args):
    if not torch.cuda.is_available():
        raise SystemExit("Precisa de GPU NVIDIA com CUDA.")
    device = torch.device("cuda")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    t0 = perf_counter()
    ms, ssi, triton_update = load_official()
    record = {"status": "concluido", "criado_em": now_iso(), "upstream": f"state-spaces/mamba@{UPSTREAM_COMMIT}",
              "escopo": "Mamba1Block (PyTorch) contra mamba_ssm.modules.mamba_simple.Mamba (use_fast_path=False), "
                        "forward, gradientes e step; pesos e entradas aleatórios",
              "bloco": BLOCK, "lote": BATCH, "comprimentos": list(LENGTHS), "sementes": list(SEEDS),
              "aquecimento": WARMUP, "passos": STEPS,
              "substituicoes": {
                  "selective_scan_fn": "mamba_simple.selective_scan_fn := selective_scan_interface.selective_scan_ref "
                                       "(a extensão selective_scan_cuda não foi compilada)",
                  "float64": "o oficial roda dentro de float_keeps_float64(): Tensor.float() devolve o próprio tensor "
                             "float64; sem isso o oficial força float32 em A, D, delta_bias e na varredura",
                  "step": "selective_state_update = None (caminho em PyTorch) e o kernel Triton original",
                  "causal_conv1d": "não instalado: nn.Conv1d no forward e o caminho em PyTorch no step"},
              "metricas": {"max_abs": "max |a - b|", "rel_max": "max |a - b| / max |b|",
                           "rel_l2": "||a - b||_2 / ||b||_2",
                           "gradientes": "de (saída · g).sum(), g normal padrão com semente fixa, igual nos dois lados",
                           "referencia_b": "o módulo oficial (ou o nosso em float64, em nosso_fp32_x_nosso_fp64)"},
              "codigo_copiado": copied_code_check(ms, ssi),
              "versoes": comparison_versions(), "fontes_sha256": source_hashes(),
              "inicializacao": [], "forward": [], "step": []}

    for seed in SEEDS:
        torch.manual_seed(seed)
        official_cpu = official_block(ms)  # inicialização do próprio módulo oficial, na CPU
        torch.manual_seed(seed)
        ours_cpu = Mamba1Block(**BLOCK)
        state = {k: v.detach().clone() for k, v in official_cpu.state_dict().items()}
        check = state_dict_check(official_cpu, ours_cpu)
        check.update(semente=seed, mesma_inicializacao_com_a_mesma_semente=check["mesmas_chaves"] and all(
            torch.equal(state[k], v) for k, v in ours_cpu.state_dict().items()))
        record["inicializacao"].append(check)

        official32 = official_block(ms).to(device)
        official32.load_state_dict(state, strict=True)
        official64 = copy.deepcopy(official32).double()
        ours32 = Mamba1Block(**BLOCK).to(device)
        ours32.load_state_dict(state, strict=True)
        ours64 = copy.deepcopy(ours32).double()

        for length in LENGTHS:
            gen = torch.Generator(device=device).manual_seed(1000 * seed + length)
            u = torch.randn(BATCH, length, BLOCK["d_model"], generator=gen, device=device)
            g = torch.randn(u.shape, generator=gen, device=device)
            t1 = perf_counter()
            off32 = run(official32, u, g)
            off32_again = run(official32, u, g)
            our32 = run(ours32, u, g)
            our64 = run(ours64, u.double(), g.double())
            off64 = run(official64, u.double(), g.double(), promote=True)
            off64_forced = run(official64, u.double(), g.double(), promote=False)
            case = {"semente": seed, "comprimento": length, "entrada": f"normal padrão, ({BATCH}, {length}, 64)",
                    "oficial_fp32_x_nosso_fp32": compare_runs(our32, off32),
                    "oficial_fp64_x_nosso_fp64": compare_runs(our64, off64),
                    "oficial_fp64_sem_promocao_x_nosso_fp64": compare_runs(our64, off64_forced),
                    "nosso_fp32_x_nosso_fp64": compare_runs(our32, our64),
                    "oficial_fp32_repetido_max_abs": (off32[0] - off32_again[0]).abs().max().item(),
                    "tipos": {"oficial_fp32": str(off32[0].dtype), "oficial_fp64": str(off64[0].dtype),
                              "nosso_fp32": str(our32[0].dtype), "nosso_fp64": str(our64[0].dtype)},
                    "segundos": perf_counter() - t1}
            record["forward"].append(case)
            print(f"semente {seed} L={length}: saída máx|Δ| fp32 = "
                  f"{case['oficial_fp32_x_nosso_fp32']['saida']['max_abs']:.2e}, fp64 = "
                  f"{case['oficial_fp64_x_nosso_fp64']['saida']['max_abs']:.2e}; pior rel_l2 dos gradientes "
                  f"fp32 = {case['oficial_fp32_x_nosso_fp32']['grad_parametros_pior_rel_l2']:.2e}, fp64 = "
                  f"{case['oficial_fp64_x_nosso_fp64']['grad_parametros_pior_rel_l2']:.2e}", flush=True)

        gen = torch.Generator(device=device).manual_seed(5000 + seed)
        u = torch.randn(BATCH, WARMUP + STEPS, BLOCK["d_model"], generator=gen, device=device)
        step_case = {"semente": seed,
                     "fp32": compare_steps(ms, triton_update, official32, ours32, u, promote=False),
                     "fp64": compare_steps(ms, triton_update, official64, ours64, u.double(), promote=True)}
        record["step"].append(step_case)
        print(f"semente {seed} step: saída máx|Δ| fp32 pytorch = "
              f"{step_case['fp32']['passos_pytorch']['saida']['max_abs']:.2e}, triton = "
              f"{step_case['fp32']['passos_triton'].get('saida', {}).get('max_abs', float('nan')):.2e}, fp64 = "
              f"{step_case['fp64']['passos_pytorch']['saida']['max_abs']:.2e}", flush=True)

    record["segundos_total"] = perf_counter() - t0
    args.out.mkdir(parents=True, exist_ok=True)
    write_json(args.out / COMPARISON_FILE, record)
    write_summary(args.out)
    print(f"Gravado {args.out / COMPARISON_FILE} em {record['segundos_total']:.1f} s")


# ----------------------------------------------------------------------------- tempo por época (PC)
def random_development(seed=4242, train=20, validation=5, steps=2048):
    """Dados aleatórios na memória, no formato de `load_development`: u normal padrão; y de um filtro de primeira
    ordem com ruído (y tem uma amostra a mais que u). 20 trajetórias de treino, como na medida do Mamba-3."""
    import numpy as np
    rng = np.random.default_rng(seed)
    n = train + validation
    u = rng.standard_normal((n, steps))
    y = np.zeros((n, steps + 1))
    for t in range(steps):
        y[:, t + 1] = 0.9 * y[:, t] + 0.1 * u[:, t]
    y += 0.01 * rng.standard_normal(y.shape)
    return {"treino_u": u[:train], "treino_y": y[:train], "validacao_u": u[train:], "validacao_y": y[train:]}


def measure_time(args):
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    if not torch.cuda.is_available():
        raise SystemExit("Precisa de GPU NVIDIA com CUDA.")
    import treino_neural_v2 as tn
    tn.configure_determinism(threads=args.threads)
    original_build = tn.build_network

    def build_network(family, architecture):  # treino_neural_v2 não conhece o Mamba-1; o arquivo não é editado
        return Mamba1Regressor(**architecture) if family == "mamba1" else original_build(family, architecture)

    def no_evaluation(model, epoch):
        raise AssertionError("a medida não chega à primeira avaliação (época 10)")

    tn.build_network = build_network
    development = random_development()
    families = {"mamba1": REGRESSOR}
    if not args.sem_mamba3:
        families["mamba3"] = tn.PRE_REGISTERED["families"]["mamba3"]
    record = {"status": "concluido", "criado_em": now_iso(),
              "escopo": "tempo por época do laço de treino real (treino_neural_v2.train_run), só treino, sem avaliação",
              "dados": "aleatórios na memória (random_development, semente 4242): 20 trajetórias de treino de 2.048",
              "condicoes": {"processos": 1, "threads": args.threads, "determinismo": True, "dispositivo": "cuda",
                            "taxa": 3e-3, "semente": 1, "epocas": 1 + args.epocas,
                            "estatistica": "mediana das épocas 2 em diante"},
              "referencia_mamba3_s_por_epoca": MAMBA3_REFERENCE,
              "versoes": {"python": sys.version, "platform": platform.platform(), "torch": torch.__version__,
                          "torch_cuda": torch.version.cuda, "gpu": torch.cuda.get_device_name(0)},
              "fontes_sha256": source_hashes(), "medidas": []}
    for family, architecture in families.items():
        for loss in ("one_step", "multi_step"):
            training = tn.training_settings(loss, 3e-3)
            training["max_epochs"] = 1 + args.epocas
            before = {"gpu": gpu_snapshot(), "cpu": cpu_snapshot()}
            torch.cuda.empty_cache()
            result, _ = tn.train_run(family, architecture, training, 1, development, None, "cuda",
                                     evaluator=no_evaluation)
            seconds = [e["segundos_treino"] for e in result["epocas"]]
            entry = {"familia": family, "arquitetura": architecture, "perda": loss, "parametros": result["parametros"],
                     "exemplos": result["exemplos_treino"], "atualizacoes_por_epoca": result["atualizacoes_por_epoca"],
                     "segundos_por_epoca": seconds, "mediana_s_por_epoca": statistics.median(seconds[1:]),
                     "perdas_treino": [e["perda_treino"] for e in result["epocas"]],
                     "memoria_cuda_pico_mib": result["memoria_cuda_pico_bytes"] / 2**20,
                     "memoria_cuda_reservada_pico_mib": result["memoria_cuda_reservada_pico_bytes"] / 2**20,
                     "antes": before, "depois": {"gpu": gpu_snapshot(), "cpu": cpu_snapshot()}}
            record["medidas"].append(entry)
            print(f"{family} {loss}: {entry['mediana_s_por_epoca']:.3f} s/época ({entry['atualizacoes_por_epoca']} "
                  f"atualizações); épocas {', '.join(f'{s:.3f}' for s in seconds)}", flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    write_json(args.out / TIMING_FILE, record)
    write_summary(args.out)
    print(f"Gravado {args.out / TIMING_FILE}")


# ----------------------------------------------------------------------------- registro
def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sci(value):
    return "—" if value is None else f"{value:.1e}".replace(".", ",")


def num(value, digits=3):
    return "—" if value is None else f"{value:.{digits}f}".replace(".", ",")


def worst(cases, comparison, part, metric):
    return max(case[comparison][part][metric] for case in cases)


def summary_comparison(rec):
    cases, steps = rec["forward"], rec["step"]
    copied, init = rec["codigo_copiado"], rec["inicializacao"]
    block_count = f"{init[0]['contagem_bloco']:,}".replace(",", ".")
    lines = [
        "## Comparação com o módulo oficial (WSL2, RTX 4060)", "",
        f"Execução de {rec['criado_em']}; `{rec['upstream']}`; mamba_ssm {rec['versoes']['mamba_ssm']}, "
        f"torch {rec['versoes']['torch']}, Triton {rec['versoes']['triton']}. Bloco: d_model 64, d_state 21, d_conv 4, "
        f"expand 2 ({block_count} parâmetros no bloco). Pesos aleatórios da inicialização oficial "
        f"(sementes {', '.join(map(str, rec['sementes']))}), entrada normal padrão, lote {rec['lote']}, comprimentos "
        f"{' e '.join(map(str, rec['comprimentos']))}.", "",
        "Como o oficial foi chamado:",
        "- `selective_scan_fn` em `mamba_simple` trocado por `selective_scan_ref` (a extensão `selective_scan_cuda` "
        "não foi compilada); `causal_conv1d` não instalado (o oficial usa `nn.Conv1d`); `use_fast_path=False`.",
        "- float64: o código oficial força float32 em A, D, `delta_bias` e em toda a varredura. Para comparar em "
        "float64, ele rodou com `Tensor.float()` devolvendo o próprio tensor float64 (o texto do código não muda). "
        "A linha \"sem promoção\" mostra o oficial como está.", "",
        f"Código copiado idêntico ao do pacote: `selective_scan_ref` {'sim' if copied['selective_scan_ref_identica'] else 'NÃO'}; "
        f"`Mamba.step` {'sim' if copied['step_identico_com_indentacao_reduzida'] else 'NÃO'} (indentação reduzida). "
        f"Mesmos nomes e formatos no `state_dict`: {'sim' if all(c['mesmas_chaves'] and c['mesmos_formatos'] for c in init) else 'NÃO'}. "
        f"Mesma semente, mesmos pesos iniciais: {'sim' if all(c['mesma_inicializacao_com_a_mesma_semente'] for c in init) else 'NÃO'}.",
        "", "### forward e gradientes (pior caso entre sementes e comprimentos)", "",
        "| Comparação | saída máx. abs. | saída rel_l2 | grad. entrada máx. abs. | grad. entrada rel_l2 | "
        "grad. parâmetros, pior rel_l2 |", "|---|---:|---:|---:|---:|---:|"]
    labels = {"oficial_fp32_x_nosso_fp32": "oficial × nosso, float32",
              "oficial_fp64_x_nosso_fp64": "oficial × nosso, float64",
              "oficial_fp64_sem_promocao_x_nosso_fp64": "oficial sem promoção (float32 forçado) × nosso float64",
              "nosso_fp32_x_nosso_fp64": "nosso float32 × nosso float64 (arredondamento do float32)"}
    for key, label in labels.items():
        lines.append(f"| {label} | {sci(worst(cases, key, 'saida', 'max_abs'))} | "
                     f"{sci(worst(cases, key, 'saida', 'rel_l2'))} | {sci(worst(cases, key, 'grad_entrada', 'max_abs'))} | "
                     f"{sci(worst(cases, key, 'grad_entrada', 'rel_l2'))} | "
                     f"{sci(max(c[key]['grad_parametros_pior_rel_l2'] for c in cases))} |")
    lines += ["", f"Oficial em float32 chamado duas vezes: máx. |Δ| = "
                  f"{sci(max(c['oficial_fp32_repetido_max_abs'] for c in cases))}. Diferença zero quer dizer que os "
                  "dois lados fazem as mesmas operações, na mesma ordem, com os mesmos kernels do PyTorch; a linha "
                  "\"sem promoção\" e a coluna do Triton, abaixo, mostram que a comparação enxerga diferenças de "
                  "arredondamento quando elas existem.", "",
              f"### step ({rec['aquecimento']} amostras de aquecimento e {rec['passos']} passos, pior caso entre sementes)",
              "", "| Precisão | aquecimento: saída / conv_state / ssm_state (máx. abs.) | 50 passos, oficial em "
                  "PyTorch: saída / ssm_state final | 50 passos, oficial com Triton: saída / ssm_state final |",
              "|---|---|---|---|"]
    for precision in ("fp32", "fp64"):
        warm = [s[precision]["aquecimento"] for s in steps]
        cells = [" / ".join(sci(max(w[k]["max_abs"] for w in warm)) for k in ("saida", "conv_state", "ssm_state"))]
        for variant in ("passos_pytorch", "passos_triton"):
            items = [s[precision][variant] for s in steps]
            if any("erro" in i for i in items):
                cells.append("falhou: " + next(i["erro"] for i in items if "erro" in i)[:120].replace("|", "/"))
            else:
                cells.append(" / ".join(sci(max(i[k]["max_abs"] for i in items)) for k in ("saida", "ssm_state_final")))
        lines.append(f"| {'float32' if precision == 'fp32' else 'float64'} | " + " | ".join(cells) + " |")
    lines += ["", "Com o Triton, as diferenças em float64 têm o tamanho do arredondamento do float32: o kernel "
                  "`selective_state_update` converte as entradas para float32 (`.to(tl.float32)` em "
                  "mamba_ssm/ops/triton/selective_state_update.py).", "",
              f"Nossos passos contra o nosso `forward` na sequência inteira: máx. |Δ| = "
              f"{sci(max(s['fp32']['nosso_passos_x_nosso_forward_inteiro']['max_abs'] for s in steps))} (float32), "
              f"{sci(max(s['fp64']['nosso_passos_x_nosso_forward_inteiro']['max_abs'] for s in steps))} (float64).",
              ""]
    return lines


def summary_timing(rec):
    by = {(m["familia"], m["perda"]): m for m in rec["medidas"]}
    lines = ["## Tempo por época no PC (RTX 4060, Windows)", "",
             f"Medida de {rec['criado_em']}: `treino_neural_v2.train_run` com dados aleatórios na memória (20 trajetórias "
             f"de 2.048), 1 processo, {rec['condicoes']['threads']} threads, determinismo ligado, taxa 3e-3, só treino; "
             f"mediana de {rec['condicoes']['epocas'] - 1} épocas depois de uma de aquecimento.", "",
             "| Rede, perda | Atualizações por época | s/época (agora) | Mamba-3 agora | Mamba-3, registro de 21/11 | "
             "Razão Mamba-1 / Mamba-3 agora | Pico de memória CUDA (alocada / reservada) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for loss, label in (("one_step", "um passo"), ("multi_step", "vários passos")):
        m1, m3 = by.get(("mamba1", loss)), by.get(("mamba3", loss))
        ratio = m1["mediana_s_por_epoca"] / m3["mediana_s_por_epoca"] if m1 and m3 else None
        lines.append(f"| Mamba-1, {label} | {m1['atualizacoes_por_epoca']} | {num(m1['mediana_s_por_epoca'])} | "
                     f"{num(m3['mediana_s_por_epoca']) if m3 else '—'} | {num(MAMBA3_REFERENCE[loss])} | "
                     f"{num(ratio, 2) if ratio else '—'} | {m1['memoria_cuda_pico_mib']:.0f} / "
                     f"{m1['memoria_cuda_reservada_pico_mib']:.0f} MiB |")
    lines += ["", "Estado da máquina antes e depois de cada medida (nvidia-smi: uso da GPU e memória ocupada; "
                  "processos python de outros programas na GPU; carga da CPU e processos python na máquina, contando "
                  "os 2 desta medida):", ""]
    for m in rec["medidas"]:
        cells = []
        for moment in ("antes", "depois"):
            gpu, cpu = m[moment]["gpu"], m[moment]["cpu"]
            usage = ", ".join(gpu.get("gpu", "").split(", ")[2:4])
            cells.append(f"{moment}: GPU {usage}, {len(gpu.get('processos_python_alheios', []))} python alheio(s) na "
                         f"GPU, CPU {cpu.get('carga_cpu_pct', cpu)} %, {cpu.get('processos_python', '?')} python")
        lines.append(f"- {m['familia']}, {m['perda']}: " + "; ".join(cells) + ".")
    lines.append("")
    return lines


def write_summary(out: Path):
    comparison = out / COMPARISON_FILE
    timing = out / TIMING_FILE
    lines = ["# Mamba-1 em PyTorch contra o código oficial", "",
             "`experimentos/mamba1_referencia.py` (`Mamba1Block`, `Mamba1Regressor`) contra "
             "`mamba_ssm.modules.mamba_simple.Mamba` do commit fixado. Gerado por "
             "`experimentos/comparar_mamba1_oficial.py`; os números completos estão em "
             f"`{COMPARISON_FILE}` e `{TIMING_FILE}`. Só pesos e dados aleatórios.", ""]
    if comparison.exists():
        lines += summary_comparison(json.loads(comparison.read_text(encoding="utf-8")))
    else:
        lines += ["## Comparação com o módulo oficial", "", "Ainda não executada (subcomando `comparar`, no WSL2).", ""]
    if timing.exists():
        lines += summary_timing(json.loads(timing.read_text(encoding="utf-8")))
    else:
        lines += ["## Tempo por época no PC", "", "Ainda não medido (subcomando `tempo`, no Windows).", ""]
    lines += ["## Desvios em relação ao oficial", "",
              "- Precisão: o oficial força float32 em A, D, `delta_bias` e na varredura; o nosso segue a precisão dos "
              "parâmetros. Em float32 (o treino) as contas são as mesmas.",
              "- `step` devolve estados novos em vez de escrever neles (`copy_`), para o gradiente atravessar a "
              "realimentação; `forward` devolve o estado final e aceita um estado inicial.",
              "- A varredura é sequencial em PyTorch (a de `selective_scan_ref`), não o kernel CUDA dos autores.", ""]
    (out / "resumo.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("comparar", help="contra o módulo oficial (WSL2, mamba_ssm)")
    p.add_argument("--out", type=Path, default=ROOT / "resultados" / "mamba1-referencia-oficial-v1")
    p = sub.add_parser("tempo", help="tempo por época no PC")
    p.add_argument("--out", type=Path, default=ROOT / "resultados" / "mamba1-referencia-oficial-v1")
    p.add_argument("--epocas", type=int, default=5, help="épocas medidas depois da de aquecimento")
    p.add_argument("--threads", type=int, default=2)
    p.add_argument("--sem-mamba3", action="store_true", help="não medir o Mamba-3 de referência")
    args = parser.parse_args()
    compare(args) if args.command == "comparar" else measure_time(args)


if __name__ == "__main__":
    main()
