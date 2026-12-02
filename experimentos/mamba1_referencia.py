"""Bloco Mamba-1 (o Mamba original, SSM seletivo) em PyTorch puro, para CPU e GPU.

Origem: https://github.com/state-spaces/mamba, commit e9594ce1c732d97440f0332fdc43170a2294dbfa
(22/07/2026), licença Apache-2.0. Copyright (c) 2023, Tri Dao, Albert Gu.

Copiados sem alteração, entre as marcas "INÍCIO/FIM DO CÓDIGO DOS AUTORES":
- `selective_scan_ref`, de mamba_ssm/ops/selective_scan_interface.py (linhas 127 a 193);
- o método `Mamba.step`, de mamba_ssm/modules/mamba_simple.py (linhas 208 a 253), com a indentação reduzida
  em 4 espaços para virar função de módulo: `step(bloco, hidden_states, conv_state, ssm_state)`. Com
  `causal_conv1d_update = None` e `selective_state_update = None` (definidos antes da marca), ele segue o
  caminho em PyTorch. Ele escreve nos estados no lugar (`copy_`), por isso só serve de referência nos testes.

Escrito para o TCC: `selective_scan`, `Mamba1Block` e `Mamba1Regressor`.

`Mamba1Block` reproduz o caminho lento de `mamba_ssm.modules.mamba_simple.Mamba` (sem `causal_conv1d` e sem
a extensão `selective_scan_cuda`): `in_proj`, convolução causal em profundidade (`conv1d`), SiLU, `x_proj`,
`dt_proj`, matriz A diagonal real (`A_log`, inicialização S4D-Real), `D`, `out_proj`, varredura seletiva com
`delta_softplus=True` e `delta_bias = dt_proj.bias`, porta `z` com SiLU. Os nomes, formatos e a inicialização
dos parâmetros são os do módulo oficial (mesma sequência de chamadas ao gerador aleatório), para que o
`state_dict` carregue nele e as saídas possam ser comparadas (`comparar_mamba1_oficial.py`).

Diferenças em relação ao oficial, todas sem efeito em float32 (a precisão do treino):
- precisão: o oficial força float32 em A, D, `delta_bias` e na varredura (`.float()` no módulo e em
  `selective_scan_ref`); aqui tudo segue a precisão dos parâmetros e da entrada, para que os testes possam
  rodar em float64. Em float32 as contas são as mesmas, na mesma ordem;
- `selective_scan` repete as operações de `selective_scan_ref` (só o caso usado pelo módulo: A real, B e C
  dependentes da entrada), lê os passos com `unbind` em vez de índice (mesmos números; a volta do gradiente
  não soma L tensores cheios de zeros) e aceita um estado inicial;
- `step` faz as contas de `Mamba.step` (caminho em PyTorch) sem escrever nos estados: devolve estados novos,
  para que o gradiente atravesse a realimentação na simulação livre (`treino_neural_v2.free_run`);
- `forward` devolve o estado final, `(conv_state, ssm_state)`, nas formas do oficial, `(lote, d_inner, d_conv)` e
  `(lote, d_inner, d_state)`; `conv_state` são as últimas `d_conv` entradas da convolução, com zeros à esquerda
  se a sequência for mais curta (`F.pad(x, (d_conv - L, 0))`, como no oficial). Também aceita um estado inicial
  e continua a sequência (o oficial só faz isso pelo `step`, uma amostra por vez).

Tamanho de `Mamba1Regressor` (d_model 64, expand 2, d_conv 4, dt_rank "auto" = 4, uma camada), conferido com
`sum(p.numel())`: 26.881 + 384·d_state.
- moldura: encoder 2·64 + 64 = 192; RMSNorm do bloco 64; RMSNorm final 64; head 64 + 1 = 65; total 385;
- bloco: in_proj 64·256 = 16.384; conv1d 128·4 + 128 = 640; x_proj 128·(4 + 2·d_state); dt_proj 4·128 + 128 = 640;
  A_log 128·d_state; D 128; out_proj 128·64 = 8.192; total 26.496 + 384·d_state.

    d_state   parâmetros   diferença para o Mamba-3 (34.949)
       16       33.025       -1.924   (padrão oficial)
       17       33.409       -1.540
       18       33.793       -1.156
       19       34.177         -772
       20       34.561         -388
       21       34.945           -4   (padrão aqui)
       22       35.329         +380
       23       35.713         +764
       24       36.097       +1.148

Pela regra usada para a GRU no pré-registro ("o inteiro que deixa a contagem mais próxima da do Mamba-3"),
d_state = 21. A decisão final é do grupo; d_state é parâmetro.

Não é o kernel otimizado dos autores (varredura paralela em CUDA): a varredura aqui é sequencial, um laço em
Python sobre o tempo. Tempos medidos com este módulo não representam aquele desempenho.
"""
from __future__ import annotations

import math

import torch
import torch.nn as nn
import torch.nn.functional as F
from einops import rearrange, repeat

# Caminho em PyTorch do `Mamba.step` copiado abaixo: sem as extensões `causal_conv1d` e Triton.
causal_conv1d_update = None
selective_state_update = None


# ==================== INÍCIO DO CÓDIGO DOS AUTORES (sem alteração) ====================
def selective_scan_ref(u, delta, A, B, C, D=None, z=None, delta_bias=None, delta_softplus=False,
                      return_last_state=False):
    """
    u: r(B D L)
    delta: r(B D L)
    A: c(D N) or r(D N)
    B: c(D N) or r(B N L) or r(B N 2L) or r(B G N L) or (B G N L)
    C: c(D N) or r(B N L) or r(B N 2L) or r(B G N L) or (B G N L)
    D: r(D)
    z: r(B D L)
    delta_bias: r(D), fp32

    out: r(B D L)
    last_state (optional): r(B D dstate) or c(B D dstate)
    """
    dtype_in = u.dtype
    u = u.float()
    delta = delta.float()
    if delta_bias is not None:
        delta = delta + delta_bias[..., None].float()
    if delta_softplus:
        delta = F.softplus(delta)
    batch, dim, dstate = u.shape[0], A.shape[0], A.shape[1]
    is_variable_B = B.dim() >= 3
    is_variable_C = C.dim() >= 3
    if A.is_complex():
        if is_variable_B:
            B = torch.view_as_complex(rearrange(B.float(), "... (L two) -> ... L two", two=2))
        if is_variable_C:
            C = torch.view_as_complex(rearrange(C.float(), "... (L two) -> ... L two", two=2))
    else:
        B = B.float()
        C = C.float()
    x = A.new_zeros((batch, dim, dstate))
    ys = []
    deltaA = torch.exp(torch.einsum('bdl,dn->bdln', delta, A))
    if not is_variable_B:
        deltaB_u = torch.einsum('bdl,dn,bdl->bdln', delta, B, u)
    else:
        if B.dim() == 3:
            deltaB_u = torch.einsum('bdl,bnl,bdl->bdln', delta, B, u)
        else:
            B = repeat(B, "B G N L -> B (G H) N L", H=dim // B.shape[1])
            deltaB_u = torch.einsum('bdl,bdnl,bdl->bdln', delta, B, u)
    if is_variable_C and C.dim() == 4:
        C = repeat(C, "B G N L -> B (G H) N L", H=dim // C.shape[1])
    last_state = None
    for i in range(u.shape[2]):
        x = deltaA[:, :, i] * x + deltaB_u[:, :, i]
        if not is_variable_C:
            y = torch.einsum('bdn,dn->bd', x, C)
        else:
            if C.dim() == 3:
                y = torch.einsum('bdn,bn->bd', x, C[:, :, i])
            else:
                y = torch.einsum('bdn,bdn->bd', x, C[:, :, :, i])
        if i == u.shape[2] - 1:
            last_state = x
        if y.is_complex():
            y = y.real * 2
        ys.append(y)
    y = torch.stack(ys, dim=2) # (batch dim L)
    out = y if D is None else y + u * rearrange(D, "d -> d 1")
    if z is not None:
        out = out * F.silu(z)
    out = out.to(dtype=dtype_in)
    return out if not return_last_state else (out, last_state)


def step(self, hidden_states, conv_state, ssm_state):
    dtype = hidden_states.dtype
    assert hidden_states.shape[1] == 1, "Only support decoding with 1 token at a time for now"
    xz = self.in_proj(hidden_states.squeeze(1))  # (B 2D)
    x, z = xz.chunk(2, dim=-1)  # (B D)

    # Conv step
    if causal_conv1d_update is None:
        conv_state.copy_(torch.roll(conv_state, shifts=-1, dims=-1))  # Update state (B D W)
        conv_state[:, :, -1] = x
        x = torch.sum(conv_state * rearrange(self.conv1d.weight, "d 1 w -> d w"), dim=-1)  # (B D)
        if self.conv1d.bias is not None:
            x = x + self.conv1d.bias
        x = self.act(x).to(dtype=dtype)
    else:
        x = causal_conv1d_update(
            x,
            conv_state,
            rearrange(self.conv1d.weight, "d 1 w -> d w"),
            self.conv1d.bias,
            self.activation,
        )

    x_db = self.x_proj(x)  # (B dt_rank+2*d_state)
    dt, B, C = torch.split(x_db, [self.dt_rank, self.d_state, self.d_state], dim=-1)
    # Don't add dt_bias here
    dt = F.linear(dt, self.dt_proj.weight)  # (B d_inner)
    A = -torch.exp(self.A_log.float())  # (d_inner, d_state)

    # SSM step
    if selective_state_update is None:
        # Discretize A and B
        dt = F.softplus(dt + self.dt_proj.bias.to(dtype=dt.dtype))
        dA = torch.exp(torch.einsum("bd,dn->bdn", dt, A))
        dB = torch.einsum("bd,bn->bdn", dt, B)
        ssm_state.copy_(ssm_state * dA + rearrange(x, "b d -> b d 1") * dB)
        y = torch.einsum("bdn,bn->bd", ssm_state.to(dtype), C)
        y = y + self.D.to(dtype) * x
        y = y * self.act(z)  # (B D)
    else:
        y = selective_state_update(
            ssm_state, x, dt, A, B, C, self.D, z=z, dt_bias=self.dt_proj.bias, dt_softplus=True
        )

    out = self.out_proj(y)
    return out.unsqueeze(1), conv_state, ssm_state
# ==================== FIM DO CÓDIGO DOS AUTORES ====================


# `Mamba.step` dos autores como função: mamba_step_ref(bloco, hidden_states, conv_state, ssm_state).
mamba_step_ref = step


def selective_scan(u, delta, A, B, C, D, z, delta_bias, initial_state=None):
    """As contas de `selective_scan_ref` com A real, B e C de forma (lote, d_state, L) e `delta_softplus=True`.

    u, delta, z: (lote, d_inner, L); A: (d_inner, d_state); B, C: (lote, d_state, L); D, delta_bias: (d_inner,);
    initial_state: (lote, d_inner, d_state) ou None (zeros). Devolve (saída (lote, d_inner, L), último estado).
    Sem as conversões para float32 da função dos autores: a precisão é a das entradas.
    """
    delta = delta + delta_bias[..., None]
    delta = F.softplus(delta)
    batch, dim, dstate = u.shape[0], A.shape[0], A.shape[1]
    x = A.new_zeros((batch, dim, dstate)) if initial_state is None else initial_state
    ys = []
    deltaA = torch.exp(torch.einsum('bdl,dn->bdln', delta, A))
    deltaB_u = torch.einsum('bdl,bnl,bdl->bdln', delta, B, u)
    for deltaA_i, deltaB_u_i, C_i in zip(deltaA.unbind(2), deltaB_u.unbind(2), C.unbind(2)):
        x = deltaA_i * x + deltaB_u_i
        ys.append(torch.einsum('bdn,bn->bd', x, C_i))
    y = torch.stack(ys, dim=2)  # (batch dim L)
    out = y + u * rearrange(D, "d -> d 1")
    out = out * F.silu(z)
    return out, x


class Mamba1Block(nn.Module):
    """Caminho lento de `Mamba` (mamba_ssm, commit e9594ce) em PyTorch, com estados explícitos.

    Estado: a tupla (conv_state, ssm_state), formas (lote, d_inner, d_conv) e (lote, d_inner, d_state).
    `forward` processa a sequência inteira (treino e aquecimento); `step`, uma amostra (simulação livre).
    """

    def __init__(self, d_model, d_state=21, d_conv=4, expand=2, dt_rank="auto", dt_min=0.001, dt_max=0.1,
                 dt_init="random", dt_scale=1.0, dt_init_floor=1e-4, conv_bias=True, bias=False,
                 device=None, dtype=None):
        factory_kwargs = {"device": device, "dtype": dtype}
        super().__init__()
        self.d_model = d_model
        self.d_state = d_state
        self.d_conv = d_conv
        self.expand = expand
        self.d_inner = int(self.expand * self.d_model)
        self.dt_rank = math.ceil(self.d_model / 16) if dt_rank == "auto" else dt_rank

        # Mesma ordem de criação do oficial: a mesma semente dá os mesmos pesos iniciais.
        self.in_proj = nn.Linear(self.d_model, self.d_inner * 2, bias=bias, **factory_kwargs)
        self.conv1d = nn.Conv1d(in_channels=self.d_inner, out_channels=self.d_inner, bias=conv_bias,
                                kernel_size=d_conv, groups=self.d_inner, padding=d_conv - 1, **factory_kwargs)
        self.activation = "silu"
        self.act = nn.SiLU()
        self.x_proj = nn.Linear(self.d_inner, self.dt_rank + self.d_state * 2, bias=False, **factory_kwargs)
        self.dt_proj = nn.Linear(self.dt_rank, self.d_inner, bias=True, **factory_kwargs)

        # dt_proj.weight: preserva a variância na inicialização
        dt_init_std = self.dt_rank**-0.5 * dt_scale
        if dt_init == "constant":
            nn.init.constant_(self.dt_proj.weight, dt_init_std)
        elif dt_init == "random":
            nn.init.uniform_(self.dt_proj.weight, -dt_init_std, dt_init_std)
        else:
            raise NotImplementedError

        # dt_proj.bias: softplus(bias) log-uniforme entre dt_min e dt_max (inverso de softplus)
        dt = torch.exp(
            torch.rand(self.d_inner, **factory_kwargs) * (math.log(dt_max) - math.log(dt_min)) + math.log(dt_min)
        ).clamp(min=dt_init_floor)
        inv_dt = dt + torch.log(-torch.expm1(-dt))
        with torch.no_grad():
            self.dt_proj.bias.copy_(inv_dt)
        self.dt_proj.bias._no_reinit = True

        # S4D-Real: A = -(1, 2, ..., d_state) em cada canal
        A = repeat(torch.arange(1, self.d_state + 1, dtype=torch.float32, device=device), "n -> d n",
                   d=self.d_inner).contiguous()
        self.A_log = nn.Parameter(torch.log(A))
        self.A_log._no_weight_decay = True

        self.D = nn.Parameter(torch.ones(self.d_inner, device=device))
        self.D._no_weight_decay = True

        self.out_proj = nn.Linear(self.d_inner, self.d_model, bias=bias, **factory_kwargs)

    def allocate_inference_cache(self, batch_size, max_seqlen=None, dtype=None):
        """Estados zerados, como no oficial (`max_seqlen` não é usado)."""
        device = self.out_proj.weight.device
        conv_state = torch.zeros(batch_size, self.d_inner, self.d_conv, device=device,
                                 dtype=self.conv1d.weight.dtype if dtype is None else dtype)
        ssm_state = torch.zeros(batch_size, self.d_inner, self.d_state, device=device,
                                dtype=self.dt_proj.weight.dtype if dtype is None else dtype)
        return conv_state, ssm_state

    def forward(self, hidden_states, state=None, return_state=False):
        """hidden_states: (lote, L, d_model). Com `state`, continua a sequência a partir dele."""
        batch, seqlen, dim = hidden_states.shape
        xz = rearrange(
            self.in_proj.weight @ rearrange(hidden_states, "b l d -> d (b l)"),
            "d (b l) -> b d l",
            l=seqlen,
        )
        if self.in_proj.bias is not None:
            xz = xz + rearrange(self.in_proj.bias.to(dtype=xz.dtype), "d -> d 1")

        A = -torch.exp(self.A_log)  # (d_inner, d_state); o oficial usa self.A_log.float()
        x, z = xz.chunk(2, dim=1)
        if state is None:
            ssm_state = None
            conv_state = F.pad(x, (self.d_conv - x.shape[-1], 0))  # últimas d_conv entradas (B D W)
            x = self.act(self.conv1d(x)[..., :seqlen])
        else:
            conv_state, ssm_state = state
            x = torch.cat([conv_state, x], dim=-1)  # (B D W+L): as W entradas anteriores e as novas
            conv_state = x[..., -self.d_conv:]
            x = self.act(F.conv1d(x[..., 1:], self.conv1d.weight, self.conv1d.bias, groups=self.d_inner))

        x_dbl = self.x_proj(rearrange(x, "b d l -> (b l) d"))  # (bl d)
        dt, B, C = torch.split(x_dbl, [self.dt_rank, self.d_state, self.d_state], dim=-1)
        dt = self.dt_proj.weight @ dt.t()
        dt = rearrange(dt, "d (b l) -> b d l", l=seqlen)
        B = rearrange(B, "(b l) dstate -> b dstate l", l=seqlen).contiguous()
        C = rearrange(C, "(b l) dstate -> b dstate l", l=seqlen).contiguous()
        y, last_state = selective_scan(x, dt, A, B, C, self.D, z, self.dt_proj.bias, initial_state=ssm_state)
        y = rearrange(y, "b d l -> b l d")
        out = self.out_proj(y)
        return (out, (conv_state, last_state)) if return_state else out

    def step(self, hidden_states, state):
        """Uma amostra, hidden_states: (lote, 1, d_model). Devolve (saída (lote, 1, d_model), estado novo)."""
        conv_state, ssm_state = state
        dtype = hidden_states.dtype
        assert hidden_states.shape[1] == 1, "um passo por vez"
        xz = self.in_proj(hidden_states.squeeze(1))  # (B 2D)
        x, z = xz.chunk(2, dim=-1)  # (B D)

        # Convolução: o oficial faz roll e escreve x na última coluna, no lugar
        conv_state = torch.cat([conv_state[:, :, 1:], x.unsqueeze(-1).to(conv_state.dtype)], dim=-1)
        x = torch.sum(conv_state * rearrange(self.conv1d.weight, "d 1 w -> d w"), dim=-1)  # (B D)
        if self.conv1d.bias is not None:
            x = x + self.conv1d.bias
        x = self.act(x).to(dtype=dtype)

        x_db = self.x_proj(x)  # (B dt_rank+2*d_state)
        dt, B, C = torch.split(x_db, [self.dt_rank, self.d_state, self.d_state], dim=-1)
        dt = F.linear(dt, self.dt_proj.weight)  # (B d_inner), sem o dt_bias
        A = -torch.exp(self.A_log)  # (d_inner, d_state); o oficial usa self.A_log.float()

        # Discretização de A e B e atualização do estado
        dt = F.softplus(dt + self.dt_proj.bias.to(dtype=dt.dtype))
        dA = torch.exp(torch.einsum("bd,dn->bdn", dt, A))
        dB = torch.einsum("bd,bn->bdn", dt, B)
        ssm_state = ssm_state * dA + rearrange(x, "b d -> b d 1") * dB
        y = torch.einsum("bdn,bn->bd", ssm_state.to(dtype), C)
        y = y + self.D.to(dtype) * x
        y = y * self.act(z)  # (B D)

        out = self.out_proj(y)
        return out.unsqueeze(1), (conv_state, ssm_state)


class Mamba1Regressor(nn.Module):
    """[u, y] normalizados → projeção → blocos Mamba-1 com norma e residual → y do instante seguinte.

    A mesma moldura de `experimento_mamba3.Mamba3Regressor`, com `Mamba1Block` no lugar de `Mamba3SISO`.
    Os estados são a lista, por camada, de (conv_state, ssm_state).
    """

    def __init__(self, d_model=64, n_layers=1, **block):
        super().__init__()
        self.encoder = nn.Linear(2, d_model)
        self.norms = nn.ModuleList(nn.RMSNorm(d_model) for _ in range(n_layers))
        self.blocks = nn.ModuleList(Mamba1Block(d_model, **block) for _ in range(n_layers))
        self.final_norm = nn.RMSNorm(d_model)
        self.head = nn.Linear(d_model, 1)

    def forward(self, x, states=None, return_states=False):
        """x: (lote, L, 2). Sequência inteira a partir dos estados (zero se None); usado no treino e no aquecimento."""
        h = self.encoder(x)
        new_states = []
        for norm, block, state in zip(self.norms, self.blocks, states or [None] * len(self.blocks)):
            out, state = block(norm(h), state=state, return_state=True)
            h = h + out
            new_states.append(state)
        y = self.head(self.final_norm(h)).squeeze(-1)
        return (y, new_states) if return_states else y

    def step(self, x, states):
        """Continua a partir dos estados, uma amostra por vez; x: (lote, L, 2) com L >= 1. Devolve (saída, estados)."""
        if states is None:
            states = [block.allocate_inference_cache(x.shape[0]) for block in self.blocks]
        outputs = []
        for t in range(x.shape[1]):
            h = self.encoder(x[:, t:t + 1])
            new_states = []
            for norm, block, state in zip(self.norms, self.blocks, states):
                out, state = block.step(norm(h), state)
                h = h + out
                new_states.append(state)
            states = new_states
            outputs.append(self.head(self.final_norm(h)).squeeze(-1))
        return torch.cat(outputs, dim=1), states
