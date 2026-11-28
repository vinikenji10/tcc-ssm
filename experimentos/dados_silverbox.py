"""Silverbox (E007): download, conversão, conferência estrutural e montagem do cenário no protocolo v2.

Passos (cada um é um subcomando; rode da raiz do repositório):

    baixar      baixa `SilverboxFiles.zip` para `dados-externos/silverbox/original/`, confere tamanho e SHA-256,
                lista os membros do zip e extrai só `SNLS80mV.mat`, recusando nomes inesperados.
    converter   lê o `.mat` com `scipy.io.loadmat` (sem pickle), valida formato, tipo e finitude de `V1` e `V2`
                e grava `dados-externos/silverbox/convertido/snls80mv.npz`. Só depende de numpy e scipy:
                rode com `python -I -X utf8` (o modo isolado não põe a pasta do script no caminho de busca).
    conferir    conferência estrutural do registro usando só a ENTRADA `V1` (trecho de amplitude crescente,
                realizações de multisseno, folgas, índices da divisão oficial). Grava `estrutura.json`.
    montar      monta o cenário (desenvolvimento e teste final em arquivos separados) numa pasta nova.
    sanidade    ARX de ordem baixa ajustado no treino e simulado na validação (Emenda 1, item 1). Só validação.

Regra do teste final (seção 9 do pré-registro): este módulo fatia e grava os trechos de teste, mas nunca calcula
estatística, figura ou ajuste sobre a SAÍDA `V2` deles, nem a imprime. As estatísticas de saída usam só o
treino e a validação. A única operação sobre o registro inteiro de `V2` é a validação de formato e finitude da
conversão, que devolve só "aprovado" ou o motivo da recusa.

Índices em base 0, intervalos semiabertos `[a, b)`. Convenção do E001: um segmento de L amostras tem L saídas
`y[0..L-1]` e L-1 entradas `u[0..L-2]`; `u[t]` gera `y[t+1]`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE_DIR = ROOT / "dados-externos" / "silverbox"
ORIGINAL_DIR = BASE_DIR / "original"
CONVERTED_FILE = BASE_DIR / "convertido" / "snls80mv.npz"
STRUCTURE_FILE = BASE_DIR / "estrutura.json"
SCENARIO_DIR = BASE_DIR / "e007"
CONFIG_FILE = HERE / "config-silverbox-v2.json"

DOWNLOAD_URL = "https://drive.google.com/uc?export=download&id=17iS-6oBUUgrmiAcrZoG9S5sOaljZnDSy"
ZIP_NAME = "SilverboxFiles.zip"
MAX_DOWNLOAD_BYTES = 50_000_000
# Definidos pelo primeiro download (21/11/2026); qualquer download posterior precisa reproduzi-los.
ZIP_SIZE = 5_793_999
ZIP_SHA256 = "2398dda503ac4c30f46c7a1ba09d8a8864d001cc71bbeb59f207a054cc592d8c"
MAT_MEMBER = "SilverboxFiles/SNLS80mV.mat"
# Listagem do zip no primeiro download; qualquer outro nome faz a extração ser recusada.
EXPECTED_MEMBERS = frozenset({"SilverboxFiles/", "SilverboxFiles/SNLS80mV.csv", "SilverboxFiles/SNLS80mV.mat",
                              "SilverboxFiles/Schroeder80mV.mat", "SilverboxFiles/README.txt",
                              "SilverboxFiles/README.m", "SilverboxFiles/Schroeder80mV.csv"})
MAT_SIZE = 2_097_520
MAT_SHA256 = "5c7413a52255af0cb4e2f93fb6903beb92b08965ba1e6ad0a6ffedfed8477ed4"
MAT_VARIABLES = ("V1", "V2")
OVERLOAD_FLAGS = ("Ovld1", "Ovld2")
CONVERTED_CONTENT_SHA256 = "3bb519bc4280469c4ab5c20690db7edd03c2a57713b38c352983ee6f0f060a19"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_path(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


# ---------------------------------------------------------------------------------------------------
# Download e extração (só biblioteca padrão)

def download(url, target, max_bytes=MAX_DOWNLOAD_BYTES, expected_size=ZIP_SIZE, expected_sha256=ZIP_SHA256):
    """Baixa `url` para `target` e confere que é um zip. Recusa HTML (página de login, aviso ou CAPTCHA do Drive).

    Com hash esperado, recusa qualquer arquivo diferente. Sem hash (primeiro download), só informa o hash, que
    deve então ser fixado neste módulo.
    """
    import urllib.request
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".parcial")
    request = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
    with urllib.request.urlopen(request, timeout=120) as response:
        content_type = response.headers.get("Content-Type", "")
        data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"Resposta maior que {max_bytes} bytes; download interrompido.")
    partial.write_bytes(data)
    if not data.startswith(b"PK\x03\x04") or "html" in content_type.lower():
        raise ValueError(f"A resposta não é um zip (Content-Type {content_type!r}, início {data[:60]!r}). "
                         f"Provavelmente o Drive pediu login, confirmação ou CAPTCHA. Nada foi extraído; "
                         f"a resposta ficou em {partial} para inspeção.")
    check_hash(len(data), sha256_bytes(data), expected_size, expected_sha256, "zip")
    partial.replace(target)
    return {"bytes": len(data), "sha256": sha256_bytes(data), "content_type": content_type}


def check_hash(size, digest, expected_size, expected_sha256, label):
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError(f"SHA-256 do {label} diferente do fixado: {digest} (esperado {expected_sha256}).")
    if expected_size is not None and size != expected_size:
        raise ValueError(f"Tamanho do {label} diferente do fixado: {size} (esperado {expected_size}).")


def unsafe_member(name):
    """Nome absoluto, com unidade, com `..` ou com barra invertida: recusado."""
    pure = name.replace("\\", "/")
    return (name != pure or pure.startswith("/") or ":" in pure.split("/")[0]
            or any(part == ".." for part in pure.split("/")))


def list_members(zip_path):
    with zipfile.ZipFile(zip_path) as archive:
        return [{"nome": i.filename, "bytes": i.file_size, "comprimido": i.compress_size, "crc": f"{i.CRC:08x}"}
                for i in archive.infolist()]


def check_members(names, expected=EXPECTED_MEMBERS):
    """Recusa o zip inteiro se algum nome for inseguro ou não estiver na lista esperada."""
    unsafe = [n for n in names if unsafe_member(n)]
    if unsafe:
        raise ValueError(f"O zip tem caminhos inseguros ({unsafe}); nada foi extraído.")
    unexpected = sorted(set(names) - set(expected)) if expected is not None else []
    if unexpected:
        raise ValueError(f"O zip tem membros inesperados ({unexpected}); nada foi extraído.")


def extract_member(zip_path, member, output_dir, expected_size=MAT_SIZE, expected_sha256=MAT_SHA256,
                   expected_members=EXPECTED_MEMBERS):
    """Extrai um único membro, pelo nome exato, para `output_dir/<nome base>`. Não usa `extractall`."""
    if unsafe_member(member):
        raise ValueError(f"Membro com caminho inseguro: {member!r}")
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        check_members(names, expected_members)
        if member not in names:
            raise KeyError(f"O zip não tem o membro esperado {member!r}. Membros: {names}")
        info = archive.getinfo(member)
        if info.file_size > MAX_DOWNLOAD_BYTES * 10:
            raise ValueError(f"{member} declara {info.file_size} bytes; recusado.")
        data = archive.read(member)  # confere o CRC
    check_hash(len(data), sha256_bytes(data), expected_size, expected_sha256, member)
    target = Path(output_dir) / Path(member).name
    target.write_bytes(data)
    return {"membro": member, "arquivo": target.name, "bytes": len(data), "sha256": sha256_bytes(data)}


def command_download(args):
    original = Path(args.original)
    zip_path = original / ZIP_NAME
    if zip_path.exists():
        info = {"bytes": zip_path.stat().st_size, "sha256": sha256_path(zip_path), "reaproveitado": True}
        check_hash(info["bytes"], info["sha256"], ZIP_SIZE, ZIP_SHA256, "zip")
    else:
        if original.exists() and any(original.iterdir()):
            raise FileExistsError(f"{original} não está vazia; o download vai para uma pasta nova e vazia.")
        info = download(args.url, zip_path)
    members = list_members(zip_path)
    extracted = extract_member(zip_path, MAT_MEMBER, original)
    report = {"url": args.url, "zip": info, "membros_do_zip": members, "extraido": extracted,
              "hash_fixado_no_script": ZIP_SHA256 is not None and MAT_SHA256 is not None}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


# ---------------------------------------------------------------------------------------------------
# Conversão do .mat (só numpy e scipy; rode com `python -I -X utf8`)

def validate_signals(raw):
    """Confere `V1` e `V2` e devolve vetores float64 de uma dimensão.

    Exige: as duas variáveis; arrays numéricos reais (não objeto, não complexo); formato (1, N) ou (N, 1) ou
    (N,); o mesmo N; todos os valores finitos. Não devolve nem imprime estatística da saída.
    """
    missing = [k for k in MAT_VARIABLES if k not in raw]
    if missing:
        raise ValueError(f"Variáveis ausentes no .mat: {missing}")
    out = {}
    for key in MAT_VARIABLES:
        value = raw[key]
        if not isinstance(value, np.ndarray):
            raise TypeError(f"{key} não é um array ({type(value).__name__}).")
        if value.dtype.kind not in "fiu":
            raise TypeError(f"{key} tem tipo {value.dtype}; exige-se número real.")
        if value.ndim > 2 or (value.ndim == 2 and min(value.shape) != 1) or value.size < 2:
            raise ValueError(f"{key} tem formato {value.shape}; exige-se um vetor.")
        vector = np.asarray(value, dtype=np.float64).reshape(-1)
        if not np.isfinite(vector).all():
            raise ValueError(f"{key} tem {int((~np.isfinite(vector)).sum())} valores não finitos.")
        out[key] = vector
    if len(out["V1"]) != len(out["V2"]):
        raise ValueError(f"V1 e V2 com comprimentos diferentes: {len(out['V1'])} e {len(out['V2'])}.")
    return out


def convert(mat_path, output, expected_size=MAT_SIZE, expected_sha256=MAT_SHA256):
    """`loadmat` (sem pickle; o formato v5 não executa código) -> validação -> `.npz` sem objetos."""
    from scipy.io import loadmat, whosmat
    mat_path, output = Path(mat_path), Path(output)
    data = mat_path.read_bytes()
    check_hash(len(data), sha256_bytes(data), expected_size, expected_sha256, mat_path.name)
    contents = whosmat(mat_path)
    flags = [name for name, shape, kind in contents if name in OVERLOAD_FLAGS and tuple(shape) == (1, 1)
             and kind == "double"]
    raw = loadmat(mat_path, variable_names=list(MAT_VARIABLES) + flags, squeeze_me=False, mat_dtype=False,
                  struct_as_record=True)
    signals = validate_signals(raw)
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez(output, u=signals["V1"], y=signals["V2"])
    with np.load(output, allow_pickle=False) as f:  # confere a releitura sem pickle
        if set(f.files) != {"u", "y"} or not (np.array_equal(f["u"], signals["V1"])
                                              and np.array_equal(f["y"], signals["V2"])):
            raise ValueError("A releitura do .npz não reproduz os vetores convertidos.")
    return {"mat": mat_path.name, "mat_bytes": len(data), "mat_sha256": sha256_bytes(data),
            "variaveis_no_mat": [[name, list(shape), kind] for name, shape, kind in contents],
            "indicadores_de_sobrecarga": {k: float(np.asarray(raw[k]).reshape(-1)[0]) for k in flags},
            "formato_original": {k: list(raw[k].shape) for k in MAT_VARIABLES},
            "tipo_original": {k: str(raw[k].dtype) for k in MAT_VARIABLES},
            "amostras": int(len(signals["V1"])), "npz": output.name,
            "conteudo_sha256": signals_sha256(signals["V1"], signals["V2"]),
            "validacao": "aprovado: V1 e V2 vetores reais, mesmo comprimento, todos finitos"}


def signals_sha256(u, y):
    """Hash do conteúdo (float64, ordem C) de u e y; o hash do arquivo .npz muda com a data gravada no zip."""
    digest = hashlib.sha256()
    for value in (u, y):
        digest.update(np.ascontiguousarray(value, dtype="<f8").tobytes())
    return digest.hexdigest()


def command_convert(args):
    report = convert(args.mat, args.output)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


def load_converted(path=CONVERTED_FILE, expected_sha256=CONVERTED_CONTENT_SHA256):
    """Lê o .npz da conversão (sem pickle) e confere o hash do conteúdo, quando fixado."""
    with np.load(path, allow_pickle=False) as f:
        u, y = np.asarray(f["u"], dtype=np.float64), np.asarray(f["y"], dtype=np.float64)
    if expected_sha256 is not None and signals_sha256(u, y) != expected_sha256:
        raise ValueError(f"O conteúdo de {path} não corresponde ao hash fixado; refaça `converter`.")
    return u, y


def read_config(path=CONFIG_FILE):
    config_bytes = Path(path).read_bytes()
    return json.loads(config_bytes), config_bytes


# ---------------------------------------------------------------------------------------------------
# Conferência estrutural: só a ENTRADA V1 (conhecida de antemão, não é resultado de modelo)

def rolling_std(x, window):
    """Desvio-padrão em janelas [a, a+window), para a = 0 .. len(x)-window."""
    c1 = np.cumsum(np.r_[0.0, x])
    c2 = np.cumsum(np.r_[0.0, x * x])
    mean = (c1[window:] - c1[:-window]) / window
    return np.sqrt(np.maximum((c2[window:] - c2[:-window]) / window - mean ** 2, 0.0))


def runs(mask):
    """Intervalos [a, b) em que `mask` é verdadeiro."""
    edges = np.diff(np.r_[0, mask.astype(np.int8), 0])
    return list(zip(np.flatnonzero(edges == 1).tolist(), np.flatnonzero(edges == -1).tolist()))


def input_baseline(u, window=32, calm_fraction=0.15):
    """Nível de repouso (offset do gerador) e ruído da entrada, das janelas calmas.

    Janela calma: desvio móvel abaixo de `calm_fraction` vezes a mediana do desvio móvel do registro.
    """
    s = rolling_std(u, window)
    calm_windows = s <= calm_fraction * np.median(s)
    if not calm_windows.any():
        raise ValueError("Nenhum trecho calmo na entrada; não há folgas a localizar.")
    mask = np.zeros(len(u), dtype=bool)
    for a, b in runs(calm_windows):
        mask[a:b + window - 1] = True
    return float(np.median(u[mask])), float(np.std(u[mask] - np.median(u[mask])))


def periodic_region(u, start, stop, period, *, margin=20, min_run=20, factor=20.0):
    """Trecho [a, k) em que u[n] = u[n+P] (a extensão periódica no começo do bloco ativo [start, stop)).

    A repetição deixa de valer em k porque u[k+P] já está na folga: k é o início do último período completo,
    e [k, k+P) termina onde termina a repetição. A diferença |u[n] - u[n+P]| dentro da extensão é ruído de
    medição (cerca de 1e-4 V no Silverbox), muito abaixo do sinal, por isso a borda sai mais nítida que pelo
    limiar de atividade. Devolve (a, k) ou None.
    """
    lo, hi = max(start - margin, 0), min(stop - period + margin, len(u) - period)
    if hi - lo < min_run:
        return None
    diff = np.abs(u[lo:hi] - u[lo + period:hi + period])
    small = diff < factor * np.median(diff)
    long_runs = [(a + lo, b + lo) for a, b in runs(small) if b - a >= min_run]
    if not long_runs:
        return None
    return long_runs[0][0], long_runs[-1][1]


def detect_structure(u, period, *, min_gap=50, threshold_sigmas=5.0, periodic_ratio=0.1):
    """Blocos ativos da entrada, separados por trechos calmos de pelo menos `min_gap` amostras.

    Bloco de multisseno: mais longo que um período e periódico com o período dado (mediana de
    |u[n] - u[n+P]| abaixo de `periodic_ratio` vezes o desvio do bloco). O período estacionário de cada
    realização é o último período completo do bloco, localizado pelo fim da repetição (`periodic_region`);
    o que vem antes é a extensão periódica (transitório). O primeiro bloco longo não periódico é o trecho de
    amplitude crescente (flecha).
    """
    u = np.asarray(u, dtype=np.float64)
    offset, noise = input_baseline(u)
    active = np.abs(u - offset) > threshold_sigmas * noise
    quiet = [(a, b) for a, b in runs(~active) if b - a >= min_gap]
    blocks, cursor = [], 0
    for a, b in quiet + [(len(u), len(u))]:
        if a > cursor:
            idx = np.flatnonzero(active[cursor:a]) + cursor
            if idx.size:
                blocks.append((int(idx[0]), int(idx[-1]) + 1))
        cursor = b
    described = []
    for b, e in blocks:
        length = e - b
        entry = {"inicio": b, "fim": e, "amostras": length, "tipo": "curto"}
        if length > period:
            diff = np.median(np.abs(u[b:e - period] - u[b + period:e]))
            scale = float(np.std(u[b:e]))
            entry["periodicidade"] = float(diff / scale) if scale > 0 else None
            entry["tipo"] = "multisseno" if scale > 0 and diff < periodic_ratio * scale else "nao_periodico"
        elif length == period:
            entry["tipo"] = "um_periodo_sem_extensao"
        described.append(entry)
    multisine = [d for d in described if d["tipo"] == "multisseno"]
    for d in multisine:
        refined = periodic_region(u, d["inicio"], d["fim"], period)
        if refined is None:  # sem trecho repetido nítido: cai para as bordas de atividade
            d["periodo_inicio"], d["refinado"] = d["fim"] - period, False
        else:
            d["repeticao_inicio"], d["periodo_inicio"], d["refinado"] = refined[0], refined[1], True
        d["extensao_periodica"] = d["periodo_inicio"] - d["inicio"]
    first_ms = multisine[0]["inicio"] if multisine else len(u)
    arrow = next((d for d in described if d["tipo"] == "nao_periodico" and d["fim"] <= first_ms), None)
    gaps = [{"entre": [i + 1, i + 2], "calmo_inicio": a["fim"], "calmo_fim": c["inicio"],
             "amostras_calmas": c["inicio"] - a["fim"],
             "folga_entre_periodos": c["periodo_inicio"] - (a["periodo_inicio"] + period)}
            for i, (a, c) in enumerate(zip(multisine, multisine[1:]))]
    return {"amostras": int(len(u)), "offset_entrada_V": offset, "ruido_entrada_V": noise,
            "limiar_atividade_V": threshold_sigmas * noise, "folga_minima": min_gap, "blocos": described,
            "multisseno": multisine, "flecha": arrow, "folgas": gaps}


def arrow_envelope(u, offset, noise, end, block=1000, fit_range=(0.1, 0.9)):
    """Envelope RMS (sem offset e sem o ruído) da flecha em blocos e reta ajustada; o zero da reta estima o início.

    Só usa a entrada. A reta é ajustada nos blocos entre as frações `fit_range` de [0, end).
    """
    starts = np.arange(0, end - block + 1, block)
    centers = starts + block / 2
    power = np.array([np.mean((u[s:s + block] - offset) ** 2) for s in starts])
    rms = np.sqrt(np.maximum(power - noise ** 2, 0.0))
    use = (centers >= fit_range[0] * end) & (centers <= fit_range[1] * end)
    slope, intercept = np.polyfit(centers[use], rms[use], 1)
    fitted = slope * centers[use] + intercept
    r2 = 1 - np.sum((rms[use] - fitted) ** 2) / np.sum((rms[use] - rms[use].mean()) ** 2)
    return {"bloco": block, "inclinacao_V_por_amostra": float(slope), "intercepto_V": float(intercept),
            "inicio_estimado": float(-intercept / slope) if slope > 0 else None, "r2": float(r2),
            "rms_por_bloco": [[int(s), float(r)] for s, r in zip(starts, rms)]}


def excited_bins(u_period, factor=10.0, strong=0.5):
    """Raias do multisseno num período: fortes (acima de `strong` vezes a mediana das raias acima de `factor`
    vezes a mediana de |U|) e fracas (acima do limiar, mas não fortes; no Silverbox, rede elétrica)."""
    spectrum = np.abs(np.fft.rfft(u_period - np.mean(u_period)))
    above = np.flatnonzero(spectrum > factor * np.median(spectrum))
    if above.size == 0:
        return above, above, 0.0
    level = np.median(spectrum[above])
    is_strong = spectrum[above] > strong * level
    weak = above[~is_strong]
    weak_max = float(spectrum[weak].max() / level) if weak.size else 0.0
    return above[is_strong], weak, weak_max


def structure_report(u, config):
    """Conferência estrutural do registro contra a divisão da configuração (seção 3.3). Só usa a entrada."""
    d = config["data"]
    period, tol = d["multisine_period"], d["structure_tolerance_samples"]
    found = detect_structure(u, period)
    ms = found["multisseno"]
    starts = d["realization_starts"]
    fs = config["sample_rate_hz"]
    checks = {}
    ends = [b for interval in [d["train_val"], *d["tests"].values()] for b in interval]
    checks["registro_cobre_todos_os_indices"] = found["amostras"] >= max(ends) and found["amostras"] >= d["record_samples_min"]
    checks["numero_de_realizacoes"] = len(ms) == len(starts)
    per_realization = []
    for r, k in enumerate(starts, start=1):
        block = next((m for m in ms if m["inicio"] <= k < m["fim"]), None)
        entry = {"realizacao": r, "inicio_configurado": k, "bloco": None}
        if block is not None:
            repeat_start = block.get("repeticao_inicio", block["inicio"])
            entry.update(bloco_ativo=[block["inicio"], block["fim"]], repeticao_inicio=repeat_start,
                         periodo_detectado=block["periodo_inicio"], refinado=block["refinado"],
                         diferenca=k - block["periodo_inicio"], extensao_antes_do_periodo=k - block["inicio"],
                         periodo_dentro_do_trecho_periodico=bool(repeat_start <= k <= block["periodo_inicio"]))
            strong, weak, weak_max = excited_bins(u[k:k + period])
            entry.update(raias_fortes=int(strong.size), raias_fortes_todas_impares=bool(np.all(strong % 2 == 1)),
                         raia_forte_maxima=int(strong.max()) if strong.size else None,
                         frequencia_maxima_hz=float(strong.max() * fs / period) if strong.size else None,
                         raias_fracas=int(weak.size), raia_fraca_maior_relativa=weak_max,
                         raias_fracas_hz=sorted({round(float(b * fs / period)) for b in weak}))
            entry["bloco"] = entry["bloco_ativo"]
        entry["bate"] = bool(block is not None and abs(entry["diferenca"]) <= tol
                             and entry["periodo_dentro_do_trecho_periodico"])
        per_realization.append(entry)
    checks["inicio_de_cada_realizacao"] = all(e["bate"] for e in per_realization)
    arrow = found["flecha"]
    first_block = ms[0]["inicio"] if ms else None
    tv, tm = d["train_val"], d["tests"]["multisseno"]
    af, an = d["tests"]["flecha_completa"], d["tests"]["flecha_sem_extrapolacao"]
    if arrow is not None and first_block is not None:
        checks["flecha_completa_cobre_o_fim_da_flecha_sem_entrar_no_multisseno"] = arrow["fim"] - tol <= af[1] <= first_block
        checks["flecha_sem_extrapolacao_dentro_da_flecha"] = af[0] == an[0] and an[1] < arrow["fim"]
        checks["train_val_comeca_depois_da_flecha"] = arrow["fim"] <= tv[0] <= starts[0]
    else:
        checks["flecha_detectada"] = False
    last = len(starts) - 1
    checks["train_val_termina_dentro_de_uma_realizacao"] = any(k < tv[1] < k + period for k in starts)
    checks["teste_multisseno_comeca_onde_termina_train_val"] = tm[0] == tv[1]
    checks["teste_multisseno_termina_no_fim_da_ultima_realizacao"] = (
        bool(ms) and starts[last] < tm[1] <= ms[-1]["fim"] + tol)
    checks["train_val_corte_de_75_por_cento"] = tv[1] - tv[0] == int((tm[1] - tv[0]) * 0.75)
    report = {"formato": "tcc-ssm/silverbox-estrutura/v1", "fonte": "só a entrada V1",
              "amostras": found["amostras"], "frequencia_amostragem_hz": fs,
              "frequencia_amostragem_no_arquivo": False,
              "deteccao": {k: found[k] for k in ("offset_entrada_V", "ruido_entrada_V", "limiar_atividade_V",
                                                 "folga_minima")},
              "blocos": found["blocos"], "realizacoes": per_realization, "folgas": found["folgas"],
              "folgas_configuradas": [b - (a + period) for a, b in zip(starts, starts[1:])],
              "flecha": None, "verificacoes": checks, "tolerancia_amostras": tol,
              "indices_batem": all(bool(v) for v in checks.values())}
    if arrow is not None:
        envelope = arrow_envelope(u, found["offset_entrada_V"], found["ruido_entrada_V"], arrow["fim"])
        first_active = int(np.flatnonzero(np.abs(u - found["offset_entrada_V"]) > found["limiar_atividade_V"])[0])
        report["flecha"] = {"bloco_detectado": [arrow["inicio"], arrow["fim"]], "fim": arrow["fim"],
                            "primeira_amostra_ativa": first_active,
                            "inicio_estimado_pelo_envelope": envelope["inicio_estimado"],
                            "envelope": envelope}
    return report


# ---------------------------------------------------------------------------------------------------
# Segmentação e montagem do cenário

def tile(start, stop, length):
    """Segmentos contíguos [a, a+length) a partir de `start`, inteiros dentro de [start, stop)."""
    return [(a, a + length) for a in range(start, stop - length + 1, length)]


def realization_pieces(interval, starts, period, realizations):
    """Parte de cada realização (período estacionário [k, k+P)) que cai dentro de `interval`."""
    pieces = []
    for r in realizations:
        k = starts[r - 1]
        lo, hi = max(k, interval[0]), min(k + period, interval[1])
        if hi > lo:
            pieces.append((r, lo, hi))
    return pieces


def plan_segments(data):
    """Índices dos segmentos de cada conjunto (seção 3.3), sem olhar os sinais.

    Treino e validação: cada realização é cortada em segmentos a partir do início do seu período
    estacionário; nenhum segmento cruza folga. A parte da realização 8 em `train_val`, a extensão periódica
    e os zeros entre realizações ficam de fora. Teste da camada B: o multisseno por realização (mesma regra),
    a flecha completa de forma contígua a partir do início do teste.
    """
    length, period, starts = data["segment_length"], data["multisine_period"], data["realization_starts"]
    all_r = range(1, len(starts) + 1)
    plan = {}
    for split, key in (("treino", "train_realizations"), ("validacao", "validation_realizations")):
        plan[split] = [{"id": f"{split}-r{r}-s{j}", "inicio": a, "fim": b, "trecho": f"realizacao {r}"}
                       for r, lo, hi in realization_pieces(data["train_val"], starts, period, data[key])
                       for j, (a, b) in enumerate(tile(lo, hi, length))]
    test = []
    for name in data["layer_b_tests"]:
        interval = data["tests"][name]
        if data["test_segmentation"][name] == "por_realizacao":
            pieces = realization_pieces(interval, starts, period, all_r)
        else:
            pieces = [(None, interval[0], interval[1])]
        count = 0
        for r, lo, hi in pieces:
            for a, b in tile(lo, hi, length):
                label = name if r is None else f"{name} realizacao {r}"
                test.append({"id": f"teste-{name}-{count:03d}", "inicio": a, "fim": b, "trecho": label})
                count += 1
    plan["teste_final"] = test
    used = {r for key in ("train_realizations", "validation_realizations") for r in data[key]}
    contiguous = tile(data["train_val"][0], data["train_val"][1], length)
    inside = [s for s in contiguous if any(k <= s[0] and s[1] <= k + period for k in starts)]
    plan["alternativa_contigua_train_val"] = {
        "segmentos": len(contiguous), "sem_cruzar_folga": len(inside),
        "nota": "corte contíguo a partir do início de train_val, só para comparação; não usado"}
    plan["descartado_em_train_val"] = {
        "realizacoes_fora": [r for r, *_ in realization_pieces(data["train_val"], starts, period, all_r)
                             if r not in used]}
    return plan


def check_plan(plan, data):
    """Segmentos disjuntos entre conjuntos, dentro das regiões certas e sem cruzar folgas."""
    period, starts = data["multisine_period"], data["realization_starts"]
    tv, tests = data["train_val"], data["tests"]
    problems = []
    for split in ("treino", "validacao"):
        for s in plan[split]:
            if not (tv[0] <= s["inicio"] and s["fim"] <= tv[1]):
                problems.append(f"{s['id']} fora de train_val")
            if not any(k <= s["inicio"] and s["fim"] <= k + period for k in starts):
                problems.append(f"{s['id']} cruza folga")
            for name, (a, b) in tests.items():
                if s["inicio"] < b and a < s["fim"]:
                    problems.append(f"{s['id']} encosta no teste {name}")
    for s in plan["teste_final"]:
        name = s["id"].split("-")[1]
        a, b = tests[name]
        if not (a <= s["inicio"] and s["fim"] <= b):
            problems.append(f"{s['id']} fora do teste {name}")
        if data["test_segmentation"][name] == "por_realizacao" and \
                not any(k <= s["inicio"] and s["fim"] <= k + period for k in starts):
            problems.append(f"{s['id']} cruza folga")
    dev = [(s["inicio"], s["fim"]) for split in ("treino", "validacao") for s in plan[split]]
    dev.sort()
    if any(b > c for (_, b), (c, _) in zip(dev, dev[1:])):
        problems.append("segmentos de desenvolvimento sobrepostos")
    if any(s["fim"] - s["inicio"] != data["segment_length"] for split in ("treino", "validacao", "teste_final")
           for s in plan[split]):
        problems.append("segmento com comprimento diferente")
    return problems


def segment_arrays(u, y, segments):
    """Convenção do E001: L saídas y[a..a+L-1] e L-1 entradas u[a..a+L-2] por segmento."""
    us = np.stack([u[s["inicio"]:s["fim"] - 1] for s in segments])
    ys = np.stack([y[s["inicio"]:s["fim"]] for s in segments])
    return us, ys, np.array([s["id"] for s in segments])


def build_arrays(u, y, config):
    """Desenvolvimento e teste final em dicionários separados. Nenhuma estatística da saída é calculada aqui."""
    data = config["data"]
    plan = plan_segments(data)
    problems = check_plan(plan, data)
    if problems:
        raise ValueError("Segmentação inválida: " + "; ".join(problems))
    development, test = {}, {}
    for split in ("treino", "validacao"):
        development[f"{split}_u"], development[f"{split}_y"], development[f"{split}_ids"] = \
            segment_arrays(u, y, plan[split])
    test["teste_final_u"], test["teste_final_y"], test["teste_final_ids"] = segment_arrays(u, y, plan["teste_final"])
    for name in data["test_order"]:  # camada A: cada teste oficial inteiro, u e y do mesmo comprimento
        a, b = data["tests"][name]
        test[f"camada_a_{name}_u"], test[f"camada_a_{name}_y"] = u[a:b].copy(), y[a:b].copy()
    return development, test, plan


def output_summary(development):
    """Estatísticas da saída: só treino e validação."""
    return {split: {"segmentos": int(len(development[f"{split}_y"])),
                    "y_media_V": float(development[f"{split}_y"].mean()),
                    "y_desvio_V": float(development[f"{split}_y"].std()),
                    "y_max_abs_V": float(np.abs(development[f"{split}_y"]).max()),
                    "u_desvio_V": float(development[f"{split}_u"].std())}
            for split in ("treino", "validacao")}


def assemble(u, y, config, config_bytes, output, structure, source):
    """Grava o cenário no espírito de `protocolo_v2.save_dataset`; recusa pasta existente.

    `dados-desenvolvimento.npz` (lido por `load_development`) e `teste-final/dados-teste-final.npz` em
    arquivos separados, `config.json` (bytes da configuração), `normalizacao-treino.json`, `estrutura.json`
    e `manifesto.json` com os hashes de todos os arquivos e do conteúdo.
    """
    from experimento_linear import normalization_from_training
    from protocolo_v2 import (DATA_FORMAT, DEVELOPMENT_FILE, MANIFEST_FILE, TEST_DIR, TEST_FILE, arrays_sha256,
                              now_iso, sha256_file, sha256_text, write_json)
    out = Path(output)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    if not structure["indices_batem"]:
        failed = [k for k, v in structure["verificacoes"].items() if not v]
        raise ValueError("A estrutura do arquivo não confere com os índices do pré-registro "
                         f"({failed}). Nada foi montado: a correção exige emenda.")
    development, test, plan = build_arrays(u, y, config)
    (out / TEST_DIR).mkdir(parents=True)
    np.savez_compressed(out / DEVELOPMENT_FILE, **development)
    np.savez_compressed(out / TEST_FILE, **test)
    (out / "config.json").write_bytes(config_bytes)
    write_json(out / "normalizacao-treino.json", normalization_from_training(development))
    write_json(out / "estrutura.json", structure)
    files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    data = config["data"]
    trajectories = [{**s, "split": split} for split in ("treino", "validacao", "teste_final") for s in plan[split]]
    write_json(out / MANIFEST_FILE, {
        "formato": DATA_FORMAT, "criado_em": now_iso(), "cenario": config["scenario"],
        "configuracao_sha256": sha256_text(config_bytes),
        "arquivos_sha256": {name: sha256_file(out / name) for name in files},
        "conteudo_sha256": {"desenvolvimento": arrays_sha256(development), "teste_final": arrays_sha256(test)},
        "ruido": None, "dados_medidos": True, "fonte": source,
        "regra": "O teste final só é lido por protocolo_v2.load_final_test, com seleção congelada.",
        "convencao": "segmento de L amostras: y[a..a+L-1] e u[a..a+L-2]; índices do registro SNLS80mV, base 0",
        "camada_a": {name: {"inicio": data["tests"][name][0], "fim": data["tests"][name][1],
                            "amostras": data["tests"][name][1] - data["tests"][name][0],
                            "chaves": [f"camada_a_{name}_u", f"camada_a_{name}_y"]} for name in data["test_order"]},
        "contagem": {split: len(plan[split]) for split in ("treino", "validacao", "teste_final")},
        "segmentacao": {k: plan[k] for k in ("alternativa_contigua_train_val", "descartado_em_train_val")},
        "trajetorias": trajectories})
    return out, development, plan


def command_structure(args):
    config, _ = read_config(args.config)
    u, _ = load_converted(args.converted)
    report = structure_report(u, config)
    from protocolo_v2 import write_json
    write_json(args.output, report)
    printable = {k: report[k] for k in ("amostras", "indices_batem", "verificacoes", "folgas")}
    printable["realizacoes"] = [" ".join(f"{k}={e.get(k)}" for k in (
        "realizacao", "inicio_configurado", "periodo_detectado", "diferenca", "repeticao_inicio", "bloco_ativo",
        "raias_fortes", "raias_fortes_todas_impares", "raia_forte_maxima", "frequencia_maxima_hz", "raias_fracas",
        "raia_fraca_maior_relativa", "raias_fracas_hz")) for e in report["realizacoes"]]
    printable["folgas"] = [" ".join(f"{k}={v}" for k, v in g.items()) for g in report["folgas"]]
    if report["flecha"]:
        printable["flecha"] = {k: v for k, v in report["flecha"].items() if k != "envelope"}
        printable["flecha"]["envelope_r2"] = report["flecha"]["envelope"]["r2"]
    print(json.dumps(printable, indent=2, ensure_ascii=False))
    return report


def command_assemble(args):
    config, config_bytes = read_config(args.config)
    u, y = load_converted(args.converted)
    structure = structure_report(u, config)
    source = {"zip": ZIP_NAME, "zip_bytes": ZIP_SIZE, "zip_sha256": ZIP_SHA256, "mat": MAT_MEMBER,
              "mat_bytes": MAT_SIZE, "mat_sha256": MAT_SHA256, "conteudo_convertido_sha256": signals_sha256(u, y)}
    out, development, plan = assemble(u, y, config, config_bytes, args.output, structure, source)
    from protocolo_v2 import load_development
    loaded, manifest = load_development(out)
    summary = {"pasta": str(out), "contagem": manifest["contagem"],
               "formatos": {k: list(v.shape) for k, v in loaded.items()},
               "saida_treino_validacao": output_summary(loaded),
               "alternativa_contigua_train_val": plan["alternativa_contigua_train_val"],
               "arquivos_sha256": manifest["arquivos_sha256"], "conteudo_sha256": manifest["conteudo_sha256"]}
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return summary


# ---------------------------------------------------------------------------------------------------
# Sanidade da Emenda 1, item 1: ARX simples, só validação

def free_run_rmse_mv(model, u, y, init):
    """Simulação livre de um trecho contínuo, com as `init` primeiras medições; RMSE de y[init:] em mV."""
    from experimento_linear import rollout
    y_hat = rollout(model, u, y[:init], init - 1, len(y) - init)
    return 1000.0 * float(np.sqrt(np.mean((y[init:] - y_hat) ** 2)))


def arx_sanity(development, u, y, config, orders):
    """ARX ajustado nos segmentos de treino; na validação: simulação livre da realização de validação inteira
    (período estacionário, iniciada com 50 medições, como a camada A) e nota de 50 passos do protocolo."""
    from experimento_linear import fit_arx
    from protocolo_v2 import StepModelAdapter, evaluation_settings, validation_score
    data = config["data"]
    settings = evaluation_settings(config)
    init = config["layer_a"]["official_metric_from_index"]
    rows = []
    for ny, nu in orders:
        model = fit_arx(development["treino_u"], development["treino_y"], ny, nu)
        row = {"modelo": model.name, "ny": ny, "nu": nu, "parametros": model.parameters,
               "numero_de_condicao": model.diagnostics["condition_number"], "livre_mV": {}}
        for r in data["validation_realizations"]:
            k = data["realization_starts"][r - 1]
            row["livre_mV"][f"realizacao {r}"] = free_run_rmse_mv(model, u[k:k + data["multisine_period"]],
                                                                  y[k:k + data["multisine_period"]], init)
        score = validation_score([StepModelAdapter(model)], development, settings)
        row["validacao_50_passos_mV"] = None if score["score"] is None else 1000.0 * score["score"]
        row["descartado"] = score["discarded"]
        rows.append(row)
    return rows


def command_sanity(args):
    config, _ = read_config(args.config)
    from protocolo_v2 import load_development, write_json
    development, _ = load_development(args.data)
    u, y = load_converted(args.converted)
    data = config["data"]
    validation = [(data["realization_starts"][r - 1], data["realization_starts"][r - 1] + data["multisine_period"])
                  for r in data["validation_realizations"]]
    test_intervals = list(data["tests"].values())
    if any(a < tb and ta < b for a, b in validation for ta, tb in test_intervals):
        raise ValueError("A realização de validação encosta num teste; a sanidade não roda.")
    orders = [(ny, nu) for ny in args.orders for nu in args.orders]
    rows = arx_sanity(development, u, y, config, orders)
    write_json(args.output, {"formato": "tcc-ssm/silverbox-sanidade-arx/v1", "so_validacao": True,
                             "referencia_publicada_multisseno_mV": 6.95, "linhas": rows})
    for row in rows:
        free = ", ".join(f"{k}: {v:.3f}" for k, v in row["livre_mV"].items())
        print(f"{row['modelo']:>10}  livre na validação ({free}) mV;  50 passos {row['validacao_50_passos_mV']:.4f} mV")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("baixar", help="baixa o zip, confere o hash e extrai só o .mat esperado")
    p.add_argument("--url", default=DOWNLOAD_URL)
    p.add_argument("--original", type=Path, default=ORIGINAL_DIR)
    p = commands.add_parser("converter", help="lê o .mat e grava o .npz validado (rode com python -I -X utf8)")
    p.add_argument("--mat", type=Path, default=ORIGINAL_DIR / Path(MAT_MEMBER).name)
    p.add_argument("--output", type=Path, default=CONVERTED_FILE)
    p = commands.add_parser("conferir", help="conferência estrutural pela entrada V1")
    p.add_argument("--config", type=Path, default=CONFIG_FILE)
    p.add_argument("--converted", type=Path, default=CONVERTED_FILE)
    p.add_argument("--output", type=Path, default=STRUCTURE_FILE)
    p = commands.add_parser("montar", help="monta o cenário E007 numa pasta nova")
    p.add_argument("--config", type=Path, default=CONFIG_FILE)
    p.add_argument("--converted", type=Path, default=CONVERTED_FILE)
    p.add_argument("--output", type=Path, default=SCENARIO_DIR)
    p = commands.add_parser("sanidade", help="ARX de ordem baixa: treino -> validação (Emenda 1, item 1)")
    p.add_argument("--config", type=Path, default=CONFIG_FILE)
    p.add_argument("--converted", type=Path, default=CONVERTED_FILE)
    p.add_argument("--data", type=Path, default=SCENARIO_DIR)
    p.add_argument("--orders", type=int, nargs="+", default=[1, 2, 3, 4])
    p.add_argument("--output", type=Path, default=BASE_DIR / "sanidade-arx.json")
    args = parser.parse_args()
    {"baixar": command_download, "converter": command_convert, "conferir": command_structure,
     "montar": command_assemble, "sanidade": command_sanity}[args.command](args)
