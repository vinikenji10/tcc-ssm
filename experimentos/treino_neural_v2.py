"""Redes do pré-registro da A3 (seção 6): Mamba-3 e GRU atrás da mesma interface, as duas perdas de treino,
o laço de treino com parada pela validação e o adaptador do contrato v2.

Arquiteturas (seção 6.2):
- Mamba-3: `experimento_mamba3.Mamba3Regressor` (Linear 2→64, um bloco Mamba-3 SISO com d_state 64, expand 2,
  headdim 64, RMSNorm e residual, Linear 64→1): 34.949 parâmetros.
- GRU: `GRURegressor` (uma camada, entrada 2, estado 106, Linear 106→1): 35.087 parâmetros.
As duas recebem (u[t], y[t]) normalizados pelo treino e preveem y[t+1], com `forward(x, states, return_states)`
para sequências e `step(x, states)` para continuar a partir do estado.

Perdas (seção 6.3), idênticas para as duas redes:
- `one_step`: erro quadrático de um passo em janelas de 512 amostras, passo de 128, estado zerado em cada janela,
  as primeiras 128 posições fora da perda (a do E002).
- `multi_step`: origens de treino de t = 256 a cada 64 amostras; aquecimento com as 256 medições (pares de
  `time_aligned_pairs`) e simulação livre de 50 passos com gradiente através da realimentação; erro quadrático
  médio nos 50 passos, em unidades normalizadas.
A simulação livre (`free_run`) é a mesma no treino, na validação e no adaptador do teste.

Comuns: AdamW (decaimento 0), recorte do gradiente em 1,0, taxa com cosseno até o máximo de épocas, lotes de 32
(o último com o resto), avaliação na validação a cada 10 épocas pelo critério do protocolo (`validation_score`),
parada depois de 10 avaliações seguidas sem melhora e teto de tempo de parede por treino (90 min no um passo e
120 min nos vários passos, Emenda 2, item 4, que substitui os 60 e 90 min da seção 6.3).

Adaptador: `NetworkModel` cumpre o contrato de `protocolo_v2` (float64 e unidades físicas, normalização interna
gravada no checkpoint). A simulação roda em blocos de tamanho fixo (`SIMULATION_CHUNK`), completados com zeros,
para que cada linha veja sempre as mesmas formas de tensor e o resultado não dependa da composição do lote.
`load_member` reconstrói um membro a partir do checkpoint e é referido na seleção congelada como
"treino_neural_v2:load_member".
"""
from __future__ import annotations

import math
import os
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
import torch.nn as nn

from experimento_linear import evaluation_origins, normalization_from_training
from experimento_mamba3 import Mamba3Regressor, Normalizer, training_windows
from protocolo_v2 import (artifact_path, rollout_targets, rollout_windows, time_aligned_pairs, validation_score)

CHECKPOINT_FORMAT = "tcc-ssm/rede-neural/v1"
ADAPTER_SPEC = "treino_neural_v2:load_member"
SIMULATION_CHUNK = 128

# Arquivos de código cujos hashes devem entrar na seleção congelada (`freeze_selection(code_files=...)`),
# além dos padrões do protocolo.
NETWORK_CODE_FILES = ("experimentos/treino_neural_v2.py", "experimentos/experimento_neural_v2.py",
                      "experimentos/experimento_mamba3.py", "experimentos/mamba3_referencia.py",
                      "experimentos/experimento_linear.py", "experimentos/experimento_duffing.py",
                      "experimentos/protocolo_v2.py")

# Valores da seção 6 do pré-registro. Os arquivos config-*-v2.json espelham parte deles em grids.networks;
# `network_settings` confere o espelho contra estes valores e recusa diferenças.
PRE_REGISTERED = {
    "families": {
        "mamba3": {"d_model": 64, "n_layers": 1, "d_state": 64, "expand": 2, "headdim": 64},
        "gru": {"input_size": 2, "hidden_size": 106},
    },
    "expected_parameters": {"mamba3": 34949, "gru": 35087},
    "learning_rates": [0.001, 0.003, 0.01],
    "losses": {
        "one_step": {"window": 512, "window_stride": 128, "loss_skip": 128, "max_epochs": 1000,
                     "max_minutes": 90},  # Emenda 2, item 4
        "multi_step": {"warmup": 256, "horizon": 50, "origin_stride": 64, "max_epochs": 300,
                       "max_minutes": 120},  # Emenda 2, item 4
    },
    "batch_size": 32, "optimizer": "AdamW", "weight_decay": 0.0, "grad_clip": 1.0, "lr_schedule": "cosine",
    "eval_every": 10, "patience_evaluations": 10,
    "selection_seeds": [1, 2], "final_seeds": [1, 2, 3, 4, 5], "sweep_seeds": [1, 2, 3],
    # Emenda 2, item 5: análise de sensibilidade descritiva (vários passos, 600 épocas, uma taxa, 5 sementes).
    "sensitivity": {"loss": "multi_step", "max_epochs": 600, "seeds": [1, 2, 3, 4, 5]},
}
LOSS_LABELS = {"one_step": "um passo", "multi_step": "vários passos"}
FAMILY_LABELS = {"mamba3": "Mamba-3", "gru": "GRU"}


# ---------------------------------------------------------------------------------------------------
# Redes

class GRURegressor(nn.Module):
    """GRU de uma camada sobre (u, y) normalizados, seguida de Linear(estado → 1).

    Mesma interface de `Mamba3Regressor`: o estado é o tensor (1, lote, estado) da `nn.GRU`.
    """

    def __init__(self, input_size=2, hidden_size=106):
        super().__init__()
        self.gru = nn.GRU(input_size, hidden_size, num_layers=1, batch_first=True)
        self.head = nn.Linear(hidden_size, 1)

    def forward(self, x, states=None, return_states=False):
        """x: (lote, L, 2). Sequência inteira a partir do estado (zero se None)."""
        out, states = self.gru(x, states)
        y = self.head(out).squeeze(-1)
        return (y, states) if return_states else y

    def step(self, x, states):
        """Continua a partir do estado; x: (lote, L, 2) com L >= 1. Devolve (saída, estado)."""
        return self.forward(x, states, return_states=True)


def build_network(family, architecture):
    """Inicialização na CPU (depois `.to(device)`): os mesmos pesos iniciais em qualquer dispositivo."""
    if family == "mamba3":
        return Mamba3Regressor(**architecture)
    if family == "gru":
        return GRURegressor(**architecture)
    raise KeyError(f"Família de rede desconhecida: {family}")


def count_parameters(model):
    return sum(p.numel() for p in model.parameters())


# ---------------------------------------------------------------------------------------------------
# Simulação livre (treino, validação e teste)

def free_run(model, warm, future_u, detach_feedback=False):
    """Aquecimento e simulação livre em unidades normalizadas.

    warm: (B, H, 2) pares (u[s], y[s]), s = t-H+1..t; future_u: (B, K-1) entradas u[t+1..t+K-1].
    Devolve (B, K) com ŷ[t+1..t+K]. Com `detach_feedback=False` (o treino), o gradiente atravessa a
    realimentação das previsões; `True` só existe para o teste que compara os dois gradientes.
    """
    out, states = model(warm, return_states=True)
    y_hat = out[:, -1]
    predictions = [y_hat]
    for j in range(future_u.shape[1]):
        fed_back = y_hat.detach() if detach_feedback else y_hat
        out, states = model.step(torch.stack([future_u[:, j], fed_back], dim=-1).unsqueeze(1), states)
        y_hat = out[:, -1]
        predictions.append(y_hat)
    return torch.stack(predictions, dim=1)


def contract_inputs(norm, y_past, u_past, u_future):
    """Entradas do contrato (float64, unidades físicas) → aquecimento e entradas futuras normalizados (float64)."""
    pairs = time_aligned_pairs(y_past, u_past, u_future)
    return norm.pairs(pairs[..., 0], pairs[..., 1]), norm.u(u_future[:, 1:])


class NetworkModel:
    """Contrato de modelo v2 para uma rede treinada: `simulate(y_past, u_past, u_future) -> y_hat`."""

    def __init__(self, model, normalization, device, name, chunk=SIMULATION_CHUNK):
        self.model, self.device, self.name, self.chunk = model, torch.device(device), name, chunk
        self.normalization = normalization
        self.norm = Normalizer(normalization)
        self.parameters = count_parameters(model)

    def simulate(self, y_past, u_past, u_future):
        y_past, u_past, u_future = (np.asarray(a, dtype=np.float64) for a in (y_past, u_past, u_future))
        warm, future = contract_inputs(self.norm, y_past, u_past, u_future)
        batch, horizon = len(y_past), u_future.shape[1]
        out = np.empty((batch, horizon), dtype=np.float64)
        was_training = self.model.training
        self.model.eval()
        try:
            with torch.no_grad():
                for start in range(0, batch, self.chunk):
                    rows = min(self.chunk, batch - start)
                    w = np.zeros((self.chunk,) + warm.shape[1:])
                    f = np.zeros((self.chunk, future.shape[1]))
                    w[:rows], f[:rows] = warm[start:start + rows], future[start:start + rows]
                    prediction = free_run(self.model, torch.tensor(w, dtype=torch.float32, device=self.device),
                                          torch.tensor(f, dtype=torch.float32, device=self.device))
                    out[start:start + rows] = prediction[:rows].cpu().double().numpy()
        finally:
            self.model.train(was_training)
        with np.errstate(over="ignore", invalid="ignore"):
            return self.norm.y_physical(out)


# ---------------------------------------------------------------------------------------------------
# Dados de treino

def training_subset(development, n_train=None):
    """As primeiras `n_train` trajetórias de treino (varredura de dados do E009); a validação inteira."""
    if n_train is None:
        return development
    if not 1 <= n_train <= len(development["treino_u"]):
        raise ValueError(f"n_train = {n_train} fora de 1..{len(development['treino_u'])}.")
    subset = dict(development)
    for key in ("treino_u", "treino_y", "treino_ids"):
        if key in subset:
            subset[key] = development[key][:n_train]
    return subset


def multi_step_origins(steps, loss):
    """Origens de treino da perda de vários passos: de t = aquecimento, a cada `origin_stride`, com espaço para
    o horizonte. Com 2.048 entradas, aquecimento 256, passo 64 e horizonte 50: 28 origens (256 ... 1.984)."""
    return evaluation_origins(steps, {"warmup": loss["warmup"], "origin_stride": loss["origin_stride"],
                                      "horizons": [loss["horizon"]]})


def prepare_training_data(loss_name, loss, u, y, norm, device):
    """Tensores float32 no dispositivo. Devolve (número de exemplos, função perda(índices))."""
    if loss_name == "one_step":
        x, target = training_windows(u, y, norm, loss["window"], loss["window_stride"])
        x = torch.tensor(x, dtype=torch.float32, device=device)
        target = torch.tensor(target, dtype=torch.float32, device=device)
        skip = loss["loss_skip"]

        def loss_fn(model, index):
            return (model(x[index])[:, skip:] - target[index][:, skip:]).square().mean()
        return len(x), loss_fn
    if loss_name == "multi_step":
        origins = multi_step_origins(u.shape[1], loss)
        y_past, u_past, u_future = rollout_windows(u, y, origins, loss["warmup"], loss["horizon"])
        warm, future = contract_inputs(norm, y_past, u_past, u_future)
        target = norm.y(rollout_targets(y, origins, loss["horizon"]))
        warm = torch.tensor(warm, dtype=torch.float32, device=device)
        future = torch.tensor(future, dtype=torch.float32, device=device)
        target = torch.tensor(target, dtype=torch.float32, device=device)

        def loss_fn(model, index):
            return (free_run(model, warm[index], future[index]) - target[index]).square().mean()
        return len(warm), loss_fn
    raise KeyError(f"Perda desconhecida: {loss_name}")


def batches_for_epoch(rng, count, batch_size):
    """Permutação da época em lotes de `batch_size`, o último com o resto."""
    order = rng.permutation(count)
    return [order[i:i + batch_size] for i in range(0, count, batch_size)]


# ---------------------------------------------------------------------------------------------------
# Treino

def training_settings(loss_name, learning_rate, base=PRE_REGISTERED):
    loss = base["losses"][loss_name]
    return {"loss": loss_name, "learning_rate": float(learning_rate), "loss_settings": dict(loss),
            "max_epochs": loss["max_epochs"], "max_minutes": loss["max_minutes"],
            "batch_size": base["batch_size"], "weight_decay": base["weight_decay"], "grad_clip": base["grad_clip"],
            "eval_every": base["eval_every"], "patience_evaluations": base["patience_evaluations"]}


def validation_evaluator(development, settings, normalization, device, name="validação"):
    """Avaliação pelo critério do protocolo: RMSE de 50 passos nas origens da validação, com divergência."""
    def evaluate(model, epoch):
        result = validation_score([NetworkModel(model, normalization, device, name)], development, settings)
        member = result["members"][0]
        rmse = member["rmse_trajectory_m"]
        return {"score": result["score"], "rmse_m": rmse if rmse is not None and np.isfinite(rmse) else None,
                "diverged": member["divergence"]["diverged"],
                "divergent_rollouts": member["divergence"]["divergent_rollouts"]}
    return evaluate


def synchronize(device):
    if torch.device(device).type == "cuda":
        torch.cuda.synchronize(device)


def train_run(family, architecture, training, seed, development, settings, device, n_train=None,
              evaluator=None, clock=perf_counter, log=None):
    """Um treino (uma configuração, uma semente). Devolve (registro, melhor estado ou None).

    Semente: `torch.manual_seed(seed)` antes de criar a rede (inicialização) e `default_rng(seed)` para a ordem
    dos lotes, como no E002. O melhor ponto é o de menor nota de validação válida (sem divergência); a parada
    ocorre depois de `patience_evaluations` avaliações seguidas sem melhora, no teto de tempo ou com perda não
    finita (o treino fica com o melhor ponto até ali).
    """
    device = torch.device(device)
    development = training_subset(development, n_train)
    normalization = normalization_from_training(development)
    norm = Normalizer(normalization)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = build_network(family, architecture).to(device)
    count, loss_fn = prepare_training_data(training["loss"], training["loss_settings"], development["treino_u"],
                                           development["treino_y"], norm, device)
    if evaluator is None:
        evaluator = validation_evaluator(development, settings, normalization, device)
    batch_size = training["batch_size"]
    updates_per_epoch = math.ceil(count / batch_size)
    total_updates = training["max_epochs"] * updates_per_epoch
    optimizer = torch.optim.AdamW(model.parameters(), lr=training["learning_rate"],
                                  weight_decay=training["weight_decay"])
    scheduler = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda k: 0.5 * (1 + math.cos(math.pi * min(k, total_updates) / total_updates)))
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)

    epochs, evaluations = [], []
    best = {"score": math.inf, "epoch": None, "state": None}
    since_best, status = 0, "máximo de épocas"
    start = clock()
    for epoch in range(1, training["max_epochs"] + 1):
        epoch_start = perf_counter()
        model.train()
        losses = []
        for index in batches_for_epoch(rng, count, batch_size):
            loss = loss_fn(model, torch.as_tensor(index, device=device))
            if not torch.isfinite(loss):
                status = "perda não finita"
                break
            optimizer.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), training["grad_clip"])
            optimizer.step()
            scheduler.step()
            losses.append(loss.item())
        synchronize(device)
        train_seconds = perf_counter() - epoch_start
        if status == "perda não finita":
            epochs.append({"epoca": epoch, "perda_treino": None, "segundos_treino": train_seconds})
            break
        epochs.append({"epoca": epoch, "perda_treino": float(np.mean(losses)), "segundos_treino": train_seconds})
        if epoch % training["eval_every"] == 0:
            eval_start = perf_counter()
            result = evaluator(model, epoch)
            synchronize(device)
            improved = result["score"] is not None and np.isfinite(result["score"]) and result["score"] < best["score"]
            if improved:
                best = {"score": float(result["score"]), "epoch": epoch,
                        "state": {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}}
                since_best = 0
            else:
                since_best += 1
            evaluations.append({"epoca": epoch, "rmse_validacao_m": result.get("rmse_m"),
                                "nota": result["score"], "divergiu": bool(result.get("diverged", False)),
                                "melhorou": improved, "segundos_avaliacao": perf_counter() - eval_start})
            if log:
                log(f"época {epoch}: perda {epochs[-1]['perda_treino']:.4e}; validação {result.get('rmse_m')} m"
                    f"{' (melhor)' if improved else ''}")
            if since_best >= training["patience_evaluations"]:
                status = "parada pela validação"
                break
        if (clock() - start) / 60 >= training["max_minutes"]:
            status = "limite de tempo"
            break
    elapsed = clock() - start
    record = {
        "familia": family, "arquitetura": architecture, "treino": training, "semente": seed,
        "trajetorias_treino": len(development["treino_u"]), "normalizacao": normalization,
        "status": status, "ponto_valido": best["state"] is not None,
        "melhor_epoca": best["epoch"], "melhor_rmse_validacao_m": best["score"] if best["state"] else None,
        "epocas_executadas": len(epochs), "exemplos_treino": count, "atualizacoes_por_epoca": updates_per_epoch,
        "parametros": count_parameters(model), "segundos_total": elapsed,
        "segundos_treino": float(sum(e["segundos_treino"] for e in epochs)),
        "segundos_avaliacao": float(sum(e["segundos_avaliacao"] for e in evaluations)),
        "dispositivo": str(device),
        "memoria_cuda_pico_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
        "memoria_cuda_reservada_pico_bytes": torch.cuda.max_memory_reserved(device) if device.type == "cuda" else None,
        "epocas": epochs, "avaliacoes": evaluations}
    return record, best["state"]


# ---------------------------------------------------------------------------------------------------
# Checkpoint e adaptador da seleção congelada

def save_checkpoint(path, record, state):
    torch.save({"formato": CHECKPOINT_FORMAT, "familia": record["familia"], "arquitetura": record["arquitetura"],
                "normalizacao": record["normalizacao"], "semente": record["semente"],
                "trajetorias_treino": record["trajetorias_treino"],
                "treino": {k: v for k, v in record["treino"].items()},
                "melhor_epoca": record["melhor_epoca"], "melhor_rmse_validacao_m": record["melhor_rmse_validacao_m"],
                "estado": state}, path)


def default_device():
    return os.environ.get("TCC_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu")


def member_name(family, seed):
    return f"{FAMILY_LABELS[family]} (semente {seed})"


def load_checkpoint(path, device=None, development=None):
    """Reconstrói o modelo do contrato. Com `development`, confere a normalização gravada contra o treino."""
    device = device or default_device()
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    if checkpoint.get("formato") != CHECKPOINT_FORMAT:
        raise ValueError(f"{path} não é um checkpoint no formato {CHECKPOINT_FORMAT}.")
    model = build_network(checkpoint["familia"], checkpoint["arquitetura"])
    model.load_state_dict(checkpoint["estado"])
    model.to(device).eval()
    normalization = checkpoint["normalizacao"]
    if development is not None:
        expected = normalization_from_training(training_subset(development, checkpoint["trajetorias_treino"]))
        if expected != normalization:
            raise ValueError(f"{path}: a normalização gravada não corresponde ao treino destes dados.")
    return NetworkModel(model, normalization, device, member_name(checkpoint["familia"], checkpoint["semente"]))


def load_member(entry, member, context):
    """Adaptador "treino_neural_v2:load_member": `loader(entry, member, context)` de `protocolo_v2`.

    Usa o artefato "modelo" do membro. Dispositivo: variável TCC_DEVICE, ou `cuda` se houver, ou `cpu`.
    """
    model = load_checkpoint(artifact_path(member, "modelo", context), development=context.get("development"))
    if member.get("semente") is not None and model.name != member_name(entry["escolha"]["familia"], member["semente"]):
        raise ValueError(f"Checkpoint {model.name} não corresponde ao membro da semente {member['semente']}.")
    return model


def configure_determinism(threads=None):
    """Mesma semente, mesmo resultado: algoritmos determinísticos, sem TF32, threads fixas.

    `CUBLAS_WORKSPACE_CONFIG` precisa estar no ambiente antes da primeira chamada CUDA (o executor o define).
    """
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    if threads:
        torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
