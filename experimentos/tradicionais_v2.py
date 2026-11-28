"""Famílias tradicionais dos ensaios da A3 (pré-registro, seções 4 e 5) atrás do contrato do protocolo v2.

Famílias: ARX (5.1), NARX polinomial completo (5.2), NARX esparso por FROLS (5.3) e NARX por erro de
simulação a partir do FROLS escolhido (5.4, "NARX-SE"). Cada modelo é avaliado nas duas variantes de estado
inicial da seção 4:

- `medido`: os atrasos de saída na origem são as próprias medições y[t-ny+1..t];
- `janela`: os atrasos são estimados por mínimos quadrados do erro de simulação na janela de H medições
  (solução exata por `lstsq` para modelos afins nos atrasos, como o ARX; Levenberg-Marquardt para os NARX).

Representação comum
-------------------
Todos os modelos são `LagPolynomial`: y[k+1] = soma_j theta_j * m_j(z_k), com
z_k = (y[k], ..., y[k-ny+1], u[k], ..., u[k-nu+1], 1). Cada termo é uma tupla ordenada de índices de z, com o
índice da constante (ny+nu) completando o grau, a mesma codificação de `experimento_duffing.monomials`. O ARX
de `fit_arx` tem termos de grau 1 (a ordem dos coeficientes é a mesma), o NARX de `fit_narx` tem todos os
monômios até o grau g.

A simulação é vetorizada sobre as origens: em cada passo, os monômios de todas as origens são calculados de uma
vez, cada um como o produto de um monômio de grau menor (o "pai") por uma variável. O conjunto de monômios
avaliados é o fecho dos termos do modelo sob a remoção de um fator; ele contém os pais e também as derivadas
parciais em relação aos atrasos de saída, de modo que o modelo, as derivadas e as sensibilidades (em relação ao
estado inicial ou aos coeficientes) saem de um único produto matricial por passo. O jacobiano do
Levenberg-Marquardt é analítico (sensibilidade direta), conferido por diferenças finitas nos testes.

Adaptadores para a seleção congelada: "tradicionais_v2:load_<família>_<variante>", por exemplo
"tradicionais_v2:load_frols_janela". O artefato "modelo" é o JSON de `model_to_dict`.
"""
from __future__ import annotations

import os
from math import comb
from time import perf_counter

import numpy as np

from experimento_duffing import PolynomialNARX, fit_narx, monomials
from experimento_linear import ARX, evaluation_origins, fit_arx
from protocolo_v2 import artifact_path, read_json, rollout_targets, rollout_windows

MODEL_FORMAT = "tcc-ssm/tradicional-v2/v1"
VARIANTS = ("medido", "janela")
FAMILIES = ("arx", "narx_completo", "frols", "narx_se")
FAMILY_LABELS = {"arx": "ARX", "narx_completo": "NARX completo", "frols": "FROLS", "narx_se": "NARX-SE"}

# Seção 4, item 5 (variante `janela` dos NARX), com a Emenda 2, item 2: passo de tentativa que torne a simulação
# não finita é rejeitado (amortecimento maior). O amortecimento é de Marquardt (lambda vezes a diagonal de J'J);
# pela Emenda 2, item 13, iteração é passo aceito (no máximo 20), com teto de 60 tentativas.
WINDOW_SOLVER = {"metodo": "levenberg-marquardt", "max_iteracoes": 20, "max_tentativas": 60,
                 "tolerancia_relativa": 1e-9,
                 "lambda_inicial": 1e-3, "lambda_maximo": 1e12,
                 "jacobiano": "analítico (sensibilidade direta)",
                 "iteracao": "passo aceito (Emenda 2, item 13)",
                 "passo_nao_finito": "rejeitado, com amortecimento maior (Emenda 2, item 2)"}
# Seção 5.4.
SE_SOLVER = {"metodo": "levenberg-marquardt", "max_iteracoes": 100, "max_tentativas": 300,
             "tolerancia_relativa": 1e-8,
             "horizonte": 50, "passo_origens": 16, "primeira_origem": 256, "historico": 256,
             "lambda_inicial": 1e-3, "lambda_maximo": 1e16,
             "iteracao": "passo aceito (Emenda 2, item 13)",
             "origens_nao_finitas_na_partida": "fora do custo, contadas (Emenda 2, item 12)"}
# Seção 5.3.
FROLS_SETTINGS = {"max_termos": 50, "tolerancia_esr": 1e-12, "tolerancia_dependencia": 1e-10}
FROLS_TERMS_GRID = (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50)
MAX_TERMS = 2000              # decisão 1 do pré-registro
SAMPLES_PER_PARAMETER = 20    # teto P <= floor(N / 20)


# ---------------------------------------------------------------------------------------------------
# Modelo polinomial com atrasos, simulação vetorizada e sensibilidades

class LagPolynomial:
    """y[k+1] = soma_j theta_j * prod(z_k[terms[j]]), z_k = (y[k..k-ny+1], u[k..k-nu+1], 1)."""

    def __init__(self, output_lags, input_lags, terms, coefficients, name=None, family=None, diagnostics=None,
                 structure=None):
        self.ny, self.nu = int(output_lags), int(input_lags)
        if self.ny < 1 or self.nu < 1:
            raise ValueError("O modelo precisa de pelo menos um atraso de saída e um de entrada.")
        self.coefficients = np.asarray(coefficients, dtype=np.float64).reshape(-1)
        terms = np.asarray(terms, dtype=np.int64)
        self.terms = terms.reshape(len(self.coefficients), -1) if terms.size else np.zeros((0, 1), np.int64)
        self.constant = self.ny + self.nu
        if self.terms.size and (self.terms.min() < 0 or self.terms.max() > self.constant):
            raise ValueError("Índice de termo fora das variáveis do modelo.")
        self.family = family
        self.name = name or f"Polinômio({self.ny},{self.nu})"
        self.parameters = len(self.coefficients)
        self.diagnostics = diagnostics or {}
        self.structure = structure or {}
        self._compile()

    # --- estrutura ---------------------------------------------------------------------------------
    def _canon(self, factors):
        width = self.terms.shape[1]
        factors = sorted(int(f) for f in factors if f != self.constant)
        return tuple(factors + [self.constant] * (width - len(factors)))

    def _factors(self, term):
        return [f for f in term if f != self.constant]

    def _compile(self):
        model_terms = [self._canon(t) for t in self.terms]
        closure, stack = set(), list(model_terms) or [self._canon([])]
        while stack:
            term = stack.pop()
            if term in closure:
                continue
            closure.add(term)
            factors = self._factors(term)
            for f in set(factors):
                rest = list(factors)
                rest.remove(f)
                stack.append(self._canon(rest))
        order = sorted(closure, key=lambda t: (len(self._factors(t)), t))
        index = {t: i for i, t in enumerate(order)}
        self._size = len(order)
        self.degree = max((len(self._factors(t)) for t in model_terms), default=0)
        self.is_affine_in_outputs = all(sum(f < self.ny for f in self._factors(t)) <= 1 and
                                        (sum(f < self.ny for f in self._factors(t)) == 0 or
                                         len(self._factors(t)) == 1) for t in model_terms)
        levels = []
        for degree in range(1, max(len(self._factors(t)) for t in order) + 1):
            members = [t for t in order if len(self._factors(t)) == degree]
            start = index[members[0]]
            parents = np.array([index[self._canon(self._factors(t)[:-1])] for t in members], dtype=np.int64)
            variables = np.array([self._factors(t)[-1] for t in members], dtype=np.int64)
            levels.append((start, start + len(members), parents, variables))
        self._levels = levels
        self._term_pos = np.array([index[t] for t in model_terms], dtype=np.int64)
        # Derivadas em relação aos atrasos de saída: d m_j / d z_v = (multiplicidade de v) * m_(j sem um v).
        rows, cols, which, mult = [], [], [], []
        for j, term in enumerate(model_terms):
            factors = self._factors(term)
            for v in set(factors):
                if v < self.ny:
                    rest = list(factors)
                    rest.remove(v)
                    rows.append(index[self._canon(rest)])
                    cols.append(v)
                    which.append(j)
                    mult.append(factors.count(v))
        self._d_rows, self._d_cols = np.array(rows, np.int64), np.array(cols, np.int64)
        self._d_terms, self._d_mult = np.array(which, np.int64), np.array(mult, np.float64)
        self._set_coefficient_matrices()

    def _set_coefficient_matrices(self):
        theta = np.zeros(self._size)
        np.add.at(theta, self._term_pos, self.coefficients)
        derivative = np.zeros((self._size, self.ny))
        np.add.at(derivative, (self._d_rows, self._d_cols), self.coefficients[self._d_terms] * self._d_mult)
        self._theta = theta
        self._weights = np.asfortranarray(np.concatenate([theta[:, None], derivative], axis=1))

    def with_coefficients(self, coefficients, name=None, family=None, diagnostics=None, structure=None):
        """Mesmos termos, outros coeficientes (sem recompilar a estrutura)."""
        clone = object.__new__(LagPolynomial)
        clone.__dict__.update(self.__dict__)
        clone.coefficients = np.asarray(coefficients, dtype=np.float64).reshape(-1).copy()
        if clone.coefficients.shape != self.coefficients.shape:
            raise ValueError("Número de coeficientes diferente do número de termos.")
        clone.name = name or self.name
        clone.family = family or self.family
        clone.diagnostics = diagnostics if diagnostics is not None else dict(self.diagnostics)
        clone.structure = structure if structure is not None else dict(self.structure)
        clone._set_coefficient_matrices()
        return clone

    def compact(self):
        """Modelo equivalente só com os atrasos usados pelos termos (pelo menos um de cada)."""
        used = set(int(f) for t in self.terms for f in t if f != self.constant)
        ny = max([v + 1 for v in used if v < self.ny], default=1)
        nu = max([v - self.ny + 1 for v in used if self.ny <= v < self.constant], default=1)
        if (ny, nu) == (self.ny, self.nu):
            return self
        mapping = {v: v for v in range(ny)}
        mapping.update({self.ny + i: ny + i for i in range(nu)})
        mapping[self.constant] = ny + nu
        terms = np.vectorize(mapping.__getitem__, otypes=[np.int64])(self.terms) if self.terms.size else self.terms
        return LagPolynomial(ny, nu, terms, self.coefficients, self.name, self.family, self.diagnostics,
                             self.structure)

    # --- avaliação ---------------------------------------------------------------------------------
    def monomial_values(self, regressors, out=None):
        """Valores de todos os monômios do fecho: regressors (B, ny+nu) -> (B, tamanho do fecho), ordem F."""
        batch = len(regressors)
        values = out if out is not None else np.empty((batch, self._size), order="F")
        values[:, 0] = 1.0
        for start, end, parents, variables in self._levels:
            np.multiply(values[:, parents], regressors[:, variables], out=values[:, start:end])
        return values

    def regression_matrix(self, regressors):
        """Colunas dos termos do modelo, na ordem de `terms` (para o ajuste por mínimos quadrados)."""
        return self.monomial_values(regressors)[:, self._term_pos]

    def simulate(self, y_init, u_seq, steps, initial_sensitivity=False, coefficient_sensitivity=False):
        """Simulação livre em lote.

        y_init (B, ny): y[k0-ny+1..k0], do mais antigo ao mais recente.
        u_seq (B, nu-1+steps): u[k0-nu+1..k0+steps-1].
        Devolve Y (B, ny+steps) com y_init seguido de y[k0+1..k0+steps] e, se pedido, as sensibilidades
        dY/dy_init (B, ny+steps, ny) e dY/dtheta (B, ny+steps, P).
        """
        y_init = np.asarray(y_init, dtype=np.float64)
        u_seq = np.asarray(u_seq, dtype=np.float64)
        batch, ny, nu = len(y_init), self.ny, self.nu
        if y_init.shape != (batch, ny) or u_seq.shape != (batch, nu - 1 + steps):
            raise ValueError(f"Formatos inválidos: y_init {y_init.shape}, u_seq {u_seq.shape}, passos {steps}.")
        need_derivative = initial_sensitivity or coefficient_sensitivity
        weights = self._weights if need_derivative else self._theta
        y = np.empty((batch, ny + steps))
        y[:, :ny] = y_init
        regressors = np.empty((batch, ny + nu), order="F")
        values = np.empty((batch, self._size), order="F")
        g_init = g_theta = None
        if initial_sensitivity:
            g_init = np.zeros((batch, ny + steps, ny))
            g_init[:, np.arange(ny), np.arange(ny)] = 1.0
        if coefficient_sensitivity:
            g_theta = np.zeros((batch, ny + steps, self.parameters))
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            for k in range(steps):
                regressors[:, :ny] = y[:, k:k + ny][:, ::-1]
                regressors[:, ny:] = u_seq[:, k:k + nu][:, ::-1]
                self.monomial_values(regressors, values)
                result = values @ weights
                if need_derivative:
                    y[:, ny + k] = result[:, 0]
                    slope = result[:, 1:]
                    if initial_sensitivity:
                        g_init[:, ny + k] = np.einsum("bv,bvq->bq", slope, g_init[:, k:k + ny][:, ::-1])
                    if coefficient_sensitivity:
                        g_theta[:, ny + k] = values[:, self._term_pos] + \
                            np.einsum("bv,bvq->bq", slope, g_theta[:, k:k + ny][:, ::-1])
                else:
                    y[:, ny + k] = result
        out = [y]
        if initial_sensitivity:
            out.append(g_init)
        if coefficient_sensitivity:
            out.append(g_theta)
        return out[0] if len(out) == 1 else tuple(out)

    def predict_step(self, u_history, y_history):
        """Interface de um passo do E001 (`StepModelAdapter`)."""
        z = np.r_[np.asarray(y_history)[-self.ny:][::-1], np.asarray(u_history)[-self.nu:][::-1]]
        return float(self.monomial_values(z[None])[0] @ self._theta)


def lag_regressors(u, y, ny, nu):
    """Regressoras e alvo do erro de um passo, como em `fit_arx`/`fit_narx`: linhas t = max(ny,nu)-1 .. T-1."""
    start = max(ny, nu) - 1
    t = np.arange(start, u.shape[1])
    z = np.stack([y[:, t - lag] for lag in range(ny)] + [u[:, t - lag] for lag in range(nu)], axis=-1)
    return np.asfortranarray(z.reshape(-1, ny + nu)), y[:, t + 1].reshape(-1)


def scaled_lstsq(design, target):
    """Mínimos quadrados com colunas escaladas pelo desvio-padrão (E003), corte padrão do `lstsq`."""
    scale = design.std(axis=0)
    scale[scale == 0] = 1.0
    scaled, _, rank, singular = np.linalg.lstsq(design / scale, target, rcond=None)
    condition = float(singular[0] / singular[-1]) if len(singular) and singular[-1] > 0 else None
    return scaled / scale, {"rank": int(rank), "columns": int(design.shape[1]), "condition_number_scaled": condition,
                            "rank_deficient": bool(rank < design.shape[1]), "fitting_samples": int(len(target))}


# ---------------------------------------------------------------------------------------------------
# Estado inicial (seção 4)

def window_layout(ny, nu, history):
    """m, primeiro índice do custo e número de passos simulados na janela (índices de y_past)."""
    m = max(ny, nu - 1)
    first, steps = m - ny, history - m
    if steps < 1 or first < 0:
        raise ValueError(f"Janela de {history} medições curta demais para ny={ny}, nu={nu}.")
    return m, first, steps


def estimate_window_state(model, y_past, u_past, solver=None):
    """Variante `janela`: atrasos de saída ajustados por mínimos quadrados do erro de simulação na janela.

    Incógnitas z = ŷ nos índices m-ny..m-1 da janela (m = max(ny, nu-1)); a simulação usa só u_past; o custo
    soma (y - ŷ)^2 do índice m-ny até o fim da janela (t), incluindo z. Vale para qualquer H = y_past.shape[1]
    (Emenda 2, item 7: H = 50 na camada A do Silverbox). Devolve (atrasos ŷ[t-ny+1..t] para a previsão, máscara
    das origens em que a estimação valeu, estatísticas). Pela Emenda 2, item 2, a origem volta à variante `medido`
    só se a simulação no ponto de partida não for finita ou se nenhum ponto finito for aceito (simulação final a
    partir do ponto aceito não finita); passos de tentativa não finitos são rejeitados e contados.
    """
    solver = {**WINDOW_SOLVER, **(solver or {})}
    y_past, u_past = np.asarray(y_past, np.float64), np.asarray(u_past, np.float64)
    batch, history = y_past.shape
    ny, nu = model.ny, model.nu
    m, first, steps = window_layout(ny, nu, history)
    u_seq = u_past[:, m + 1 - nu:]
    target = y_past[:, first:]
    z0 = y_past[:, first:m].copy()
    # Seção 4: ARX por `lstsq` exato; NARX (completo, FROLS, NARX-SE) por Levenberg-Marquardt, mesmo que o
    # modelo escolhido seja afim nos atrasos de saída.
    exact = model.family == "arx" if model.family else model.is_affine_in_outputs
    if exact and not model.is_affine_in_outputs:
        raise ValueError(f"{model.name}: a solução exata exige modelo afim nos atrasos de saída.")
    with np.errstate(over="ignore", invalid="ignore"):
        if exact:
            z, ok, stats = _window_affine(model, z0, target, u_seq, steps)
        else:
            z, ok, stats = _window_levenberg_marquardt(model, z0, target, u_seq, steps, solver)
        fitted = model.simulate(z, u_seq, steps)
        final_finite = np.isfinite(fitted).all(axis=1)
    stats["medido_sem_ponto_finito"] = int((ok & ~final_finite).sum())
    ok &= final_finite
    stats.update({"origens": int(batch), "origens_medido": int((~ok).sum()), "m": m, "primeiro_indice": first,
                  "passos_janela": steps})
    return fitted[:, -ny:], ok, stats


def _window_affine(model, z0, target, u_seq, steps):
    """Modelo afim nos atrasos de saída (ARX): ŷ = A z + b; mínimo exato por `lstsq`."""
    ny = model.ny
    base = model.simulate(np.zeros_like(z0), u_seq, steps)
    _, sensitivity = model.simulate(np.zeros((1, ny)), u_seq[:1], steps, initial_sensitivity=True)
    a = sensitivity[0]
    ok = np.isfinite(base).all(axis=1) & bool(np.isfinite(a).all())
    z = z0.copy()
    if ok.any():
        solution = np.linalg.lstsq(a, (target[ok] - base[ok]).T, rcond=None)[0].T
        z[ok] = solution
    ok &= np.isfinite(z).all(axis=1)
    initial = ((target - model.simulate(z0, u_seq, steps)) ** 2).sum(axis=1)
    final = ((target - model.simulate(z, u_seq, steps)) ** 2).sum(axis=1)
    return z, ok, {"metodo": "lstsq (exato)", "custo_inicial_medio": _finite_mean(initial[ok]),
                   "custo_final_medio": _finite_mean(final[ok]), "medido_no_inicio": int((~ok).sum()),
                   "passos_nao_finitos_rejeitados": 0, "origens_com_passo_nao_finito": 0}


def _window_levenberg_marquardt(model, z0, target, u_seq, steps, solver):
    batch, q = z0.shape

    def evaluate(z, rows):
        y, g = model.simulate(z, u_seq[rows], steps, initial_sensitivity=True)
        residual = target[rows] - y
        cost = (residual ** 2).sum(axis=1)
        finite = np.isfinite(cost) & np.isfinite(g).all(axis=(1, 2))
        return residual, g, cost, finite

    z = z0.copy()
    everything = np.arange(batch)
    residual, jac, cost, finite = evaluate(z, everything)
    initial_cost = cost.copy()
    failed_start = ~finite
    nonfinite_trials = np.zeros(batch, np.int64)
    active = finite & (cost > 0)
    lam = np.full(batch, solver["lambda_inicial"])
    iterations = np.zeros(batch, np.int64)   # passos aceitos (Emenda 2, item 13)
    trials = np.zeros(batch, np.int64)
    converged = np.zeros(batch, bool)
    eye = np.eye(q)
    max_trials = solver.get("max_tentativas", 3 * solver["max_iteracoes"])
    while True:
        active &= (iterations < solver["max_iteracoes"]) & (trials < max_trials)
        rows = np.flatnonzero(active)
        if not len(rows):
            break
        jr, rr = jac[rows], residual[rows]
        jtj = np.einsum("blq,blp->bqp", jr, jr)
        jtr = np.einsum("blq,bl->bq", jr, rr)
        damped = jtj + lam[rows, None, None] * eye * np.diagonal(jtj, axis1=1, axis2=2)[:, None, :]
        delta = np.linalg.solve(damped, jtr[..., None])[..., 0]
        trial = z[rows] + delta
        r_try, g_try, c_try, f_try = evaluate(trial, rows)
        trials[rows] += 1
        nonfinite_trials[rows[~f_try]] += 1   # rejeitados abaixo, como qualquer passo que não reduz o custo
        accept = f_try & (c_try < cost[rows])
        good = rows[accept]
        reduction = (cost[good] - c_try[accept]) / cost[good]
        z[good], residual[good], jac[good], cost[good] = trial[accept], r_try[accept], g_try[accept], c_try[accept]
        iterations[good] += 1
        lam[good] = np.maximum(lam[good] / 10, 1e-15)
        done = good[(reduction < solver["tolerancia_relativa"]) | (cost[good] == 0)]
        converged[done] = True
        active[done] = False
        rejected = rows[~accept]
        lam[rejected] *= 10
        stalled = rejected[lam[rejected] > solver["lambda_maximo"]]
        converged[stalled] = True
        active[stalled] = False
    ok = ~failed_start
    return z, ok, {"metodo": "levenberg-marquardt", "custo_inicial_medio": _finite_mean(initial_cost[ok]),
                   "custo_final_medio": _finite_mean(cost[ok]), "medido_no_inicio": int(failed_start.sum()),
                   "passos_nao_finitos_rejeitados": int(nonfinite_trials.sum()),
                   "origens_com_passo_nao_finito": int((nonfinite_trials > 0).sum()),
                   "iteracoes_media": float(iterations.mean()) if batch else 0.0,
                   "iteracoes_max": int(iterations.max()) if batch else 0,
                   "tentativas_media": float(trials.mean()) if batch else 0.0,
                   "tentativas_max": int(trials.max()) if batch else 0,
                   "paradas_por_tolerancia": int(converged.sum()),
                   "paradas_por_limite_de_passos": int((ok & ~converged & (iterations >= solver["max_iteracoes"])).sum()),
                   "paradas_por_limite_de_tentativas": int((ok & ~converged & (iterations < solver["max_iteracoes"])
                                                            & (trials >= max_trials)).sum())}


def _finite_mean(values):
    values = np.asarray(values)
    return float(values.mean()) if values.size and np.isfinite(values).all() else None


# ---------------------------------------------------------------------------------------------------
# Contrato v2

class TraditionalAdapter:
    """Contrato do protocolo v2 (`simulate(y_past, u_past, u_future)`), vetorizado sobre as origens."""

    def __init__(self, model, variant, solver=None):
        if variant not in VARIANTS:
            raise ValueError(f"Variante desconhecida: {variant}")
        self.model, self.variant = model, variant
        self.solver = {**WINDOW_SOLVER, **(solver or {})}
        self.name = f"{model.name} [{variant}]"
        self.parameters = model.parameters
        self.last_stats = None
        self.stats_history = []

    def simulate(self, y_past, u_past, u_future):
        y_past, u_past, u_future = (np.asarray(a, dtype=np.float64) for a in (y_past, u_past, u_future))
        history, horizon = y_past.shape[1], u_future.shape[1]
        ny, nu = self.model.ny, self.model.nu
        # `medido` precisa de ny medições e nu-1 entradas passadas; `janela`, de pelo menos um passo simulado
        # depois das incógnitas (H >= max(ny, nu-1) + 1).
        needed = max(ny, nu - 1) + (1 if self.variant == "janela" else 0)
        if history < needed:
            raise ValueError(f"{self.name}: H = {history} medições, mas o modelo (ny = {ny}, nu = {nu}) precisa de "
                             f"pelo menos {needed} na variante `{self.variant}`.")
        y_init = y_past[:, history - ny:].copy()
        if self.variant == "janela":
            start = perf_counter()
            estimate, ok, stats = estimate_window_state(self.model, y_past, u_past, self.solver)
            y_init[ok] = estimate[ok]
            stats["segundos"] = perf_counter() - start
            self.last_stats = stats
            self.stats_history.append(stats)
        u_seq = np.concatenate([u_past, u_future], axis=1)[:, history - nu + 1:]
        return self.model.simulate(y_init, u_seq, horizon)[:, ny:]


# ---------------------------------------------------------------------------------------------------
# Ajuste das famílias

def arx_model(u, y, output_order, input_order):
    """ARX de `fit_arx` (erro de um passo, com intercepto) como `LagPolynomial`."""
    arx = fit_arx(u, y, output_order, input_order)
    terms = np.arange(output_order + input_order + 1)[:, None]
    diagnostics = {**arx.diagnostics, "rank_deficient": bool(arx.diagnostics["rank"] < arx.diagnostics["columns"])}
    return LagPolynomial(output_order, input_order, terms, arx.coefficients, name=arx.name, family="arx",
                         diagnostics=diagnostics, structure={"output_order": output_order, "input_order": input_order})


def lag_polynomial_from_arx(arx: ARX):
    terms = np.arange(arx.output_order + arx.input_order + 1)[:, None]
    return LagPolynomial(arx.output_order, arx.input_order, terms, arx.coefficients, name=arx.name, family="arx")


def lag_polynomial_from_narx(narx: PolynomialNARX):
    return LagPolynomial(narx.order, narx.order, narx.terms, narx.coefficients, name=narx.name,
                         family="narx_completo")


def narx_model(u, y, order, degree):
    """NARX polinomial completo de `fit_narx` (E003) como `LagPolynomial`."""
    narx = fit_narx(u, y, order, degree)
    diagnostics = {**narx.diagnostics,
                   "rank_deficient": bool(narx.diagnostics["rank"] < narx.diagnostics["columns"])}
    return LagPolynomial(order, order, narx.terms, narx.coefficients, name=narx.name, family="narx_completo",
                         diagnostics=diagnostics, structure={"order": order, "degree": degree})


def full_narx_terms(order, degree):
    return comb(2 * order + degree, degree)


def fitting_rows(train_episodes, steps, order):
    """Linhas do ajuste de `fit_narx`: N = trajetórias x (entradas - n + 1)."""
    return train_episodes * (steps - order + 1)


def term_cap(train_episodes, steps, order, max_terms=MAX_TERMS):
    return min(max_terms, fitting_rows(train_episodes, steps, order) // SAMPLES_PER_PARAMETER)


def narx_grid(train_episodes, steps, orders, degrees, max_terms=MAX_TERMS):
    """Candidatos da seção 5.2 na ordem da grade (n, depois g), com P, N e se entram sob o teto."""
    rows = []
    for order in orders:
        for degree in degrees:
            terms = full_narx_terms(order, degree)
            cap = term_cap(train_episodes, steps, order, max_terms)
            rows.append({"order": order, "degree": degree, "terms": terms,
                         "rows": fitting_rows(train_episodes, steps, order), "cap": cap, "enters": terms <= cap})
    return rows


def frols_dictionaries(train_episodes, steps, orders, degrees, max_terms=MAX_TERMS):
    """Seção 5.3: para cada grau, o maior dicionário completo da grade de 5.2 sob o teto."""
    chosen = []
    for degree in degrees:
        fitting = [o for o in orders if full_narx_terms(o, degree) <= term_cap(train_episodes, steps, o, max_terms)]
        if fitting:
            chosen.append((max(fitting), degree))
    return chosen


def largest_dictionary_under_cap(order, degree, train_episodes, steps, orders, max_terms=MAX_TERMS):
    """Seção 7: o dicionário escolhido, ou o maior do mesmo grau sob o teto do ponto."""
    if full_narx_terms(order, degree) <= term_cap(train_episodes, steps, order, max_terms):
        return order, degree
    fitting = [o for o in orders if full_narx_terms(o, degree) <= term_cap(train_episodes, steps, o, max_terms)]
    return (max(fitting), degree) if fitting else None


def frols(u, y, order, degree, max_terms=FROLS_SETTINGS["max_termos"], esr_tolerance=FROLS_SETTINGS["tolerancia_esr"],
          dependence_tolerance=FROLS_SETTINGS["tolerancia_dependencia"]):
    """FROLS de Billings com Gram-Schmidt modificado sobre o dicionário completo (n, g) do treino.

    A cada passo entra o termo de maior ERR; termo com norma ortogonalizada abaixo de `dependence_tolerance` vezes
    a original é pulado (dependente). Para em `max_terms` termos ou quando 1 - soma(ERR) < `esr_tolerance`.
    Devolve o caminho (termos na ordem de entrada, com ERR) e as regressoras para ajustar os prefixos.
    """
    from scipy.linalg.blas import dger

    regressors, target = lag_regressors(u, y, order, order)
    terms = monomials(2 * order, degree)
    dictionary = LagPolynomial(order, order, terms, np.zeros(len(terms)))
    values = dictionary.monomial_values(regressors)
    work = np.empty((len(target), len(terms)), order="F")
    np.take(values, dictionary._term_pos, axis=1, out=work)
    del values
    original_norm = np.sqrt(np.einsum("ij,ij->j", work, work))
    yy = float(target @ target)
    available = original_norm > 0
    selected, errs, skipped = [], [], int((~available).sum())
    stop = "max_termos"
    for _ in range(max_terms):
        squared = np.einsum("ij,ij->j", work, work)
        dependent = available & (np.sqrt(squared) < dependence_tolerance * original_norm)
        skipped += int(dependent.sum())
        available &= ~dependent
        if not available.any():
            stop = "dicionario_esgotado" if len(selected) + skipped == len(terms) else "sem_termos_independentes"
            break
        projection = work.T @ target
        err = np.where(available, projection ** 2 / np.where(available, squared, 1.0) / yy, -np.inf)
        best = int(np.argmax(err))
        selected.append(best)
        errs.append(float(err[best]))
        available[best] = False
        if 1.0 - sum(errs) < esr_tolerance:
            stop = "esr"
            break
        q = work[:, best] / np.sqrt(squared[best])
        coefficients = q @ work
        work = dger(-1.0, q, coefficients, a=work, overwrite_a=1)
    else:
        stop = "max_termos"
    del work
    return {"order": order, "degree": degree, "dictionary_terms": int(len(terms)), "fitting_samples": int(len(target)),
            "selected": selected, "terms": terms[selected].tolist(), "err": errs, "esr": 1.0 - float(np.sum(errs)),
            "stop": stop, "skipped_dependent": skipped, "_regressors": regressors, "_target": target}


def frols_prefix_model(path, n_terms):
    """Modelo com os `n_terms` primeiros termos do caminho, coeficientes de mínimos quadrados nesses termos."""
    order, degree = path["order"], path["degree"]
    terms = np.asarray(path["terms"][:n_terms], dtype=np.int64)
    structure = LagPolynomial(order, order, terms, np.zeros(n_terms))
    design = structure.regression_matrix(path["_regressors"])
    coefficients, diagnostics = scaled_lstsq(design, path["_target"])
    diagnostics["err_sum"] = float(np.sum(path["err"][:n_terms]))
    model = structure.with_coefficients(coefficients, name=f"FROLS {n_terms} termos (dic. {order},{degree})",
                                        family="frols", diagnostics=diagnostics,
                                        structure={"dictionary_order": order, "dictionary_degree": degree,
                                                   "n_terms": n_terms})
    return model.compact()


def simulation_error_training_set(model, u, y, solver=None):
    """Janelas e alvos das simulações de treino da seção 5.4 (atrasos iniciais medidos)."""
    solver = {**SE_SOLVER, **(solver or {})}
    settings = {"warmup": solver["primeira_origem"], "origin_stride": solver["passo_origens"],
                "horizons": [solver["horizonte"]]}
    origins = evaluation_origins(u.shape[1], settings)
    y_past, u_past, u_future = rollout_windows(u, y, origins, solver["historico"], solver["horizonte"])
    targets = rollout_targets(y, origins, solver["horizonte"])
    history = y_past.shape[1]
    y_init = y_past[:, history - model.ny:]
    u_seq = np.concatenate([u_past, u_future], axis=1)[:, history - model.nu + 1:]
    return y_init, u_seq, targets


def fit_simulation_error(start_model, u, y, solver=None):
    """NARX por erro de simulação (5.4): Levenberg-Marquardt nos coeficientes, termos fixos.

    Custo: soma dos erros quadráticos das simulações de `horizonte` passos a partir das origens do treino. Pela
    Emenda 2, item 12, as origens em que o ponto de partida já não é finito ficam fora do custo (conjunto fixado no
    início, contado e registrado); se nenhuma for finita, fica o ponto de partida. Passo que torne alguma simulação
    não finita é rejeitado (amortecimento maior). Pela Emenda 2, item 13, iteração é passo aceito (no máximo
    `max_iteracoes`), com teto de `max_tentativas`. Se o custo final não for menor que o inicial, fica o ponto de
    partida.
    """
    solver = {**SE_SOLVER, **(solver or {})}
    horizon = solver["horizonte"]
    y_init, u_seq, targets = simulation_error_training_set(start_model, u, y, solver)
    ny = start_model.ny

    def evaluate(theta, rows):
        model = start_model.with_coefficients(theta)
        with np.errstate(over="ignore", invalid="ignore"):
            trajectory, sensitivity = model.simulate(y_init[rows], u_seq[rows], horizon,
                                                     coefficient_sensitivity=True)
            residual = targets[rows] - trajectory[:, ny:]
            jacobian = sensitivity[:, ny:]
        per_rollout = np.isfinite(residual).all(axis=1) & np.isfinite(jacobian).all(axis=(1, 2))
        residual, jacobian = residual.reshape(-1), jacobian.reshape(-1, model.parameters)
        with np.errstate(over="ignore", invalid="ignore"):
            cost = float(residual @ residual) if per_rollout.all() else np.inf
        return residual, jacobian, cost, per_rollout

    theta = start_model.coefficients.copy()
    everything = np.arange(len(y_init))
    _, _, _, finite_start = evaluate(theta, everything)
    kept_rows = everything[finite_start]
    excluded = everything[~finite_start]
    base_record = {"rollouts_treino": int(len(y_init)), "rollouts_no_custo": int(len(kept_rows)),
                   "rollouts_excluidos_nao_finitos_na_partida": int(len(excluded)),
                   "indices_excluidos": excluded.tolist()}
    base = start_model.structure
    name = f"NARX-SE {start_model.parameters} termos (dic. {base.get('dictionary_order')},{base.get('dictionary_degree')})"

    def finish(theta, record):
        model = start_model.with_coefficients(theta, name=name, family="narx_se",
                                              diagnostics={"start": start_model.name, **record},
                                              structure={**base, "start_model": start_model.name})
        return model, record

    if not len(kept_rows):
        record = {**base_record, "custo_inicial": None, "custo_final": None, "iteracoes": 0, "tentativas": 0,
                  "passos_aceitos": 0, "passos_nao_finitos": 0, "parada": "nenhuma_origem_finita_na_partida",
                  "mantido_ponto_de_partida": True, "residuos": 0, "historico": []}
        return finish(start_model.coefficients.copy(), record)

    residual, jacobian, cost, _ = evaluate(theta, kept_rows)
    initial_cost = cost
    history = [{"tentativa": 0, "custo": cost, "aceito": True}]
    lam, accepted, trials, rejected_nonfinite, stop = solver["lambda_inicial"], 0, 0, 0, "max_iteracoes"
    max_trials = solver.get("max_tentativas", 3 * solver["max_iteracoes"])
    while accepted < solver["max_iteracoes"]:
        if trials >= max_trials:
            stop = "max_tentativas"
            break
        trials += 1
        jtj = jacobian.T @ jacobian
        jtr = jacobian.T @ residual
        diagonal = np.diag(jtj).copy()
        diagonal[diagonal <= 0] = 1.0
        try:
            delta = np.linalg.solve(jtj + lam * np.diag(diagonal), jtr)
        except np.linalg.LinAlgError:
            delta = np.linalg.lstsq(jtj + lam * np.diag(diagonal), jtr, rcond=None)[0]
        trial = theta + delta
        r_try, j_try, c_try, f_try = evaluate(trial, kept_rows)
        if not f_try.all():
            rejected_nonfinite += 1
            lam *= 10
            history.append({"tentativa": trials, "custo": None, "aceito": False, "nao_finito": True})
        elif c_try < cost:
            reduction = (cost - c_try) / cost
            theta, residual, jacobian, cost = trial, r_try, j_try, c_try
            accepted += 1
            lam = max(lam / 10, 1e-15)
            history.append({"tentativa": trials, "passo": accepted, "custo": cost, "aceito": True,
                            "reducao_relativa": reduction})
            if reduction < solver["tolerancia_relativa"]:
                stop = "tolerancia"
                break
        else:
            lam *= 10
            history.append({"tentativa": trials, "custo": float(c_try), "aceito": False})
        if lam > solver["lambda_maximo"]:
            stop = "lambda_maximo"
            break
    kept_start = not cost < initial_cost
    if kept_start:
        theta, cost = start_model.coefficients.copy(), initial_cost
    record = {**base_record, "custo_inicial": initial_cost, "custo_final": cost, "iteracoes": accepted,
              "tentativas": trials, "passos_aceitos": accepted, "passos_nao_finitos": rejected_nonfinite,
              "parada": stop, "mantido_ponto_de_partida": kept_start, "residuos": int(len(residual)),
              "historico": history}
    return finish(theta, record)


# ---------------------------------------------------------------------------------------------------
# Artefatos e adaptadores da seleção congelada

def model_to_dict(model):
    return {"formato": MODEL_FORMAT, "familia": model.family, "name": model.name, "output_lags": model.ny,
            "input_lags": model.nu, "terms": model.terms.tolist(), "coefficients": model.coefficients.tolist(),
            "parameters": model.parameters,
            "variable_order": "y[t], ..., y[t-ny+1]; u[t], ..., u[t-nu+1]; constante (índice ny+nu)",
            "equation": "y[t+1] = soma_j coefficients[j] * prod_i z[terms[j][i]]",
            "structure": model.structure, "diagnostics": model.diagnostics}


def model_from_dict(spec):
    if spec.get("formato") != MODEL_FORMAT:
        raise ValueError(f"Artefato fora do formato {MODEL_FORMAT}.")
    return LagPolynomial(spec["output_lags"], spec["input_lags"], spec["terms"], spec["coefficients"],
                         name=spec["name"], family=spec["familia"], diagnostics=spec.get("diagnostics"),
                         structure=spec.get("structure"))


def _load(entry, member, context, family, variant):
    spec = read_json(artifact_path(member, "modelo", context))
    model = model_from_dict(spec)
    if model.family != family:
        raise ValueError(f"O artefato é da família {model.family}, e o adaptador é de {family}.")
    choice = entry.get("escolha") or {}
    if choice.get("variante", variant) != variant:
        raise ValueError(f"A escolha registrada é a variante {choice.get('variante')}, e o adaptador é {variant}.")
    return TraditionalAdapter(model, variant, choice.get("estado_inicial"))


def load_arx_medido(entry, member, context):
    return _load(entry, member, context, "arx", "medido")


def load_arx_janela(entry, member, context):
    return _load(entry, member, context, "arx", "janela")


def load_narx_completo_medido(entry, member, context):
    return _load(entry, member, context, "narx_completo", "medido")


def load_narx_completo_janela(entry, member, context):
    return _load(entry, member, context, "narx_completo", "janela")


def load_frols_medido(entry, member, context):
    return _load(entry, member, context, "frols", "medido")


def load_frols_janela(entry, member, context):
    return _load(entry, member, context, "frols", "janela")


def load_narx_se_medido(entry, member, context):
    return _load(entry, member, context, "narx_se", "medido")


def load_narx_se_janela(entry, member, context):
    return _load(entry, member, context, "narx_se", "janela")


def adapter_spec(family, variant):
    """Nome do adaptador na forma "modulo:funcao" aceita por `protocolo_v2.resolve_adapter`."""
    if family not in FAMILIES or variant not in VARIANTS:
        raise ValueError(f"Família ou variante desconhecida: {family}, {variant}")
    return f"{os.path.splitext(os.path.basename(__file__))[0]}:load_{family}_{variant}"
