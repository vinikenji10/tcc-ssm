"""Testes novos da fase pós-teste (planejamento/adendo-pos-teste-2026-12-02.md, item 1): geração, leitura única e
latência de um passo.

Natureza: exploratória pós-teste; não muda H1–H3. O teste final original de cada cenário foi lido uma única vez em
29/11/2026 e não é reaberto: nada aqui abre `teste-final/` (nem o arquivo, nem o seu hash). Este arquivo não edita
nenhum código congelado; reaproveita, por importação, `protocolo_v2`, `plantas_v2` (registro da planta e do multisseno
do E008), `avaliar_teste_final` (ensaio, simulações, métricas a partir das previsões, H1) e `congelar_selecao_v2`
(especificação de H3).

Subcomandos
-----------
gerar
    Teste novo de um cenário simulado (E005, E006, E008a, E008b). Lê `config.json` da pasta original, troca só a
    semente (e acrescenta o bloco `procedencia`) e chama `protocolo_v2.generate_dataset` com os MESMOS tamanhos
    (20/5/20 trajetórias de 2.048 entradas), para que a estrutura de sementes filhas seja a original: o teste novo é
    exatamente o bloco `teste_final` que o gerador do protocolo daria para a configuração com a semente nova. Grava
    só esse bloco (entradas, saídas medidas, saída sem ruído, estados e ids) em `<saída>/teste-novo/`, com
    `config.json` (semente nova) e `manifesto.json` (SHA-256 de tudo, chaves das sementes filhas, SHA-256 do
    desenvolvimento e da configuração do cenário original, regra de uso). Treino e validação da semente nova são
    descartados sem gravar. O desvio do ruído é o gravado na configuração (no E008, o da regra da seção 3.2, já
    calculado), sem recálculo. Recusa pasta existente, a semente original e as sementes de dados do pré-registro
    (com a semente original, o "teste novo" seria o teste final já lido).

ler
    Leitura única do teste novo com todas as famílias da seleção congelada (as sete originais e as extras que ela
    tiver). Ordem:
    1. seleção congelada conferida (`load_frozen_selection`, com os hashes do código e dos artefatos), configuração
       e desenvolvimento do cenário original, especificação de H3 (se houver) e manifesto do teste novo: o
       SHA-256 do desenvolvimento original gravado nele tem de ser o da seleção (teste do mesmo cenário), e a
       configuração nova só pode diferir da original na semente;
    2. usos anteriores do teste novo (decisão 5 do pré-registro, aplicada ao teste novo);
    3. determinismo das redes (o de `treino_neural_v2.configure_determinism`) e construção de TODOS os membros;
    4. ensaio na validação (`avaliar_teste_final.rehearse`): a nota de validação de cada membro e de cada família é
       recalculada e comparada com a congelada (tolerância relativa de 1e-6); se não conferir, para sem abrir o
       teste. Com `--ensaio`, para aqui: grava `ensaio-validacao.json` e não abre nem registra nada no teste novo;
    5. `load_new_test`: confere o SHA-256 do arquivo contra o manifesto, grava a linha de uso em
       `<teste>/teste-novo/uso-teste-novo.jsonl` ANTES de abrir e só então abre o arquivo;
    6. simulações (só as previsões) e `simulacoes.npz` (previsões em float64, origens, alvos e as séries do teste
       novo, com metadados em JSON; sem pickle), com o SHA-256 em `simulacoes.sha256`;
    7. a partir de `simulacoes.npz` relido do disco: métricas, bootstrap, replicação e resumo.

    Avaliação:
    - protocolo (seção 1 do pré-registro, sem mudança): origens de t = 256 a cada 16 com espaço para 50 passos
      (109 por trajetória com 2.048 entradas), horizontes 1, 10 e 50, contra a medição e, com ruído, contra a saída
      sem ruído; limite de divergência = 10 × o maior |y| do treino do cenário original; no teste, divergência vale
      RMSE infinito (`mark_divergent_as_infinite`);
    - horizonte longo (descritivo): origens de t = 256 a cada 16 com espaço para 200 passos (100 por trajetória),
      horizontes 1, 10, 50, 100 e 200 (trajetória e ponto final). A regra de divergência vale para os 200 passos
      inteiros; a contagem de simulações divergentes até cada horizonte fica ao lado;
    - bootstrap pareado por trajetória, com reamostragem das sementes das redes (`bootstrap_families`, reamostragens
      e semente da configuração: 10.000 e 20261129), intervalos de 95 % em tudo e, nos cenários em que o H3 usa
      outra confiança (E006 e E008a: 98,33 %), também nessa confiança para a métrica do H3. Pares: cada família de
      rede contra o melhor tradicional congelado e todas as combinações de pares de famílias de rede;
    - replicação das sete famílias originais (descritiva): H1 (`avaliar_teste_final.h1_check`), regra do H3 (Mamba-3
      contra o melhor tradicional e contra a GRU, na confiança do H3 do cenário) e, no E005, o sinal da diferença do
      H2 (sem custo). O bootstrap da replicação usa só as famílias originais, como a leitura original, para que o
      resultado não dependa das famílias extras.

    `ler --recalcular <leitura> --saida <nova>` refaz todas as saídas a partir de `simulacoes.npz` (hash conferido),
    sem abrir o teste novo e sem gravar linha de uso; com o mesmo código, as saídas são iguais byte a byte às da
    leitura, fora a primeira linha do resumo.

latencia
    Para cada família, um membro (o da semente 1 nas redes), numa janela da VALIDAÇÃO do cenário (nunca do teste):
    latência marginal de um passo da simulação livre com lote 1, (t(K = 201) − t(K = 1)) / 200, e o tempo inicial
    t(K = 1), que inclui o aquecimento das redes e a estimação do estado inicial da variante `janela`; K é o número
    de passos simulados (o "H" do adendo). Mediana de 30 repetições depois de 3 de aquecimento. Redes em `cuda` (com
    sincronização) e em `cpu` (2 threads), tradicionais em `cpu`; nas redes, também a latência direta de
    `model.step` com lote 1. Nas redes, o adaptador roda com bloco de 1 linha (sem o preenchimento até 128 linhas que
    o adaptador usa para não depender da composição do lote). Grava máquina, versões, threads e o aviso de que a
    medida só vale com a GPU livre.

Uso (a partir da raiz do repositório, com PYTHONUTF8=1; na leitura, também OPENBLAS_NUM_THREADS=2 e
OMP_NUM_THREADS=2, como nas notas de validação):

    .venv\\Scripts\\python.exe experimentos/teste_novo_pos_teste.py gerar --dados-originais <pasta do cenário>
        --semente <semente> --saida <pasta nova>
    .venv\\Scripts\\python.exe experimentos/teste_novo_pos_teste.py ler --selecao <seleção congelada>
        --teste <pasta do teste novo> --saida <pasta nova> [--ensaio]
    .venv\\Scripts\\python.exe experimentos/teste_novo_pos_teste.py ler --recalcular <pasta da leitura> --saida <nova>
    .venv\\Scripts\\python.exe experimentos/teste_novo_pos_teste.py latencia --selecao <seleção congelada>
        --saida <pasta nova>
"""
from __future__ import annotations

# Antes de qualquer import do torch: `avaliar_teste_final` define CUBLAS_WORKSPACE_CONFIG ao ser importado.
import avaliar_teste_final as av  # noqa: I001

import argparse  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import statistics  # noqa: E402
import sys  # noqa: E402
from contextlib import contextmanager  # noqa: E402
from itertools import combinations  # noqa: E402
from pathlib import Path  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402

import plantas_v2  # noqa: E402,F401  (registra a planta e a excitação do E008 em PLANTS e EXCITATIONS)
from congelar_selecao_v2 import check_h3_spec, expected_h3  # noqa: E402
from experimento_linear import evaluation_origins  # noqa: E402
from protocolo_v2 import (DEVELOPMENT_FILE, EXCITATIONS, MANIFEST_FILE, PLANTS, ROOT, arrays_sha256,  # noqa: E402
                          bootstrap_families, build_members, divergence_limit, evaluation_settings, generate_dataset,
                          h3_verdict, json_safe, load_development, load_frozen_selection, now_iso, read_json,
                          relative_path, rollout_targets, selection_data_dir, sha256_file, sha256_text,
                          validate_config, write_json)

THIS_FILE = "experimentos/teste_novo_pos_teste.py"
NATURE = "exploratória pós-teste; não muda H1–H3"
PROVENANCE = "teste novo pós-teste"
ADDENDUM = "planejamento/adendo-pos-teste-2026-12-02.md"

# Teste novo
NEW_TEST_FORMAT = "tcc-ssm/teste-novo-pos-teste/v1"
NEW_TEST_DIR = "teste-novo"
NEW_TEST_FILE = f"{NEW_TEST_DIR}/teste-novo.npz"
NEW_STATES_FILE = f"{NEW_TEST_DIR}/estados-teste-novo.npz"
NEW_USAGE_LOG = f"{NEW_TEST_DIR}/uso-teste-novo.jsonl"
NEW_TEST_KEYS = ("u", "y", "y_limpo", "ids")
# Sementes de dados do pré-registro (seção 2) e do E003/E004: um teste novo com uma delas repetiria dados conhecidos.
RESERVED_SEEDS = {20261026: "E003/E004", 20261121: "E005, E006 e E009", 20261122: "E008a", 20261123: "E008b"}

# Leitura
LONG_HORIZONS = (1, 10, 50, 100, 200)
CALLER = "teste_novo_pos_teste.py:ler"
CALLER_PATTERN = re.compile(rf"{re.escape(CALLER)} saida=(.+)")
SIMULATIONS_FORMAT = "tcc-ssm/simulacoes-teste-novo/v1"
SIMULATIONS_FILE = "simulacoes.npz"
SIMULATIONS_TMP = "simulacoes.tmp.npz"
SIMULATIONS_HASH_FILE = "simulacoes.sha256"
EVALUATION_FILE = "avaliacao-teste-novo.json"
INTERVALS_FILE = "intervalos-bootstrap.json"
REPLICATION_FILE = "replicacao.json"
REHEARSAL_FILE = "ensaio-validacao.json"
SUMMARY_FILE = "resumo.md"
EXECUTION_FILE = "execucao.json"
USAGE_COPY = "uso-teste-novo.jsonl"
RECOMPUTE_LOG = "recalculos.jsonl"
# Arquivos que mostram que uma leitura anterior já passou das simulações: uma nova leitura não é permitida.
PRODUCED_FILES = (SIMULATIONS_FILE, EVALUATION_FILE)
EVALUATIONS = ("protocolo", "longo")
ORIGINAL_FAMILIES = ("persistencia", "arx", "narx_completo", "frols", "narx_se", "mamba3", "gru")
TRADITIONAL_FAMILIES = ("arx", "narx_completo", "frols", "narx_se")
NETWORK_MODULES = ("treino_neural_v2", "redes_pos_teste")
H3_NETWORK, H3_RIVAL_NETWORK, H2_SCENARIO = "mamba3", "gru", "E005"

# Latência
LATENCY_REPEATS, LATENCY_WARMUP = 30, 3
LATENCY_SHORT, LATENCY_LONG = 1, 201
LATENCY_WARNING = ("A latência só vale medida com a GPU livre (sem treinos nem outras filas) e com a máquina sem "
                   "carga; os tempos dependem do PC, das versões e das threads registradas aqui.")


# ---------------------------------------------------------------------------------------------------
# Papéis das famílias

def family_role(name, entry):
    """"persistencia", "rede" (adaptador de rede ou membros com semente) ou "tradicional"."""
    if entry.get("adaptador") == "persistencia" or name == "persistencia":
        return "persistencia"
    module = str(entry.get("adaptador", "")).partition(":")[0]
    if module in NETWORK_MODULES or any(m.get("semente") is not None for m in entry.get("membros", [])):
        return "rede"
    return "tradicional"


def network_families(selection):
    """Famílias de rede na ordem da seleção (a mesma ordem decide o sinal das diferenças entre redes)."""
    return [name for name, entry in selection["familias"].items() if family_role(name, entry) == "rede"]


def comparison_pairs(selection):
    """Cada rede contra o melhor tradicional congelado, depois todas as combinações de pares de redes."""
    networks, best = network_families(selection), selection["melhor_tradicional"]
    return [(name, best) for name in networks] + list(combinations(networks, 2))


def h3_spec_of(selection):
    """Especificação do H3 gravada na seleção ou, sem ela, a pré-registrada para o cenário."""
    spec = selection.get("h3") or expected_h3(selection["cenario"])
    return {"rede": spec["rede"], "competidores": list(spec["competidores"]), "confianca": float(spec["confianca"])}


# ---------------------------------------------------------------------------------------------------
# gerar

def check_seed(seed, original_seed):
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError(f"Semente inválida: {seed!r}.")
    if int(seed) == int(original_seed):
        raise ValueError(f"A semente {seed} é a do cenário original: o 'teste novo' seria o teste final já lido.")
    if int(seed) in RESERVED_SEEDS:
        raise ValueError(f"A semente {seed} é a dos dados de {RESERVED_SEEDS[int(seed)]} (pré-registro, seção 2).")


def new_test_config(original, seed, provenance):
    """A configuração original com a semente nova e o bloco de procedência (nada mais muda)."""
    config = json.loads(json.dumps(original))
    config["seed"] = int(seed)
    config["procedencia"] = provenance
    return config


def config_without_seed(config):
    return {k: v for k, v in config.items() if k not in ("seed", "procedencia")}


def generate_new_test(original_dir, seed, output):
    """Subcomando `gerar`. Devolve a pasta de saída."""
    original_dir, out = Path(original_dir), Path(output)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    original_bytes = (original_dir / "config.json").read_bytes()
    original_manifest = read_json(original_dir / MANIFEST_FILE)
    original_sha = sha256_text(original_bytes)
    if original_sha != original_manifest["configuracao_sha256"]:
        raise ValueError("config.json da pasta original não corresponde ao manifesto dela.")
    development_sha = sha256_file(original_dir / DEVELOPMENT_FILE)  # só o desenvolvimento, nunca o teste final
    if development_sha != original_manifest["arquivos_sha256"][DEVELOPMENT_FILE]:
        raise ValueError("dados-desenvolvimento.npz da pasta original não corresponde ao manifesto dela.")
    original = json.loads(original_bytes)
    if "layer_a" in original or original.get("source") or original_manifest.get("dados_medidos"):
        raise ValueError("Cenário com dados medidos (Silverbox): não há teste novo (adendo, decisão 6).")
    check_seed(seed, original["seed"])
    provenance = {"natureza": PROVENANCE, "adendo": ADDENDUM, "config_original": av.shown_path(original_dir /
                                                                                                "config.json"),
                  "config_original_sha256": original_sha, "semente_original": original["seed"],
                  "semente_nova": int(seed), "data": now_iso(),
                  "regra": "só a semente muda; mesmos tamanhos do original (a mesma estrutura de sementes filhas); "
                           "só as trajetórias de teste são gravadas"}
    config = new_test_config(original, seed, provenance)
    validate_config(config)
    if config_without_seed(config) != config_without_seed(original):
        raise AssertionError("A configuração nova difere da original além da semente.")
    plant = PLANTS[config["plant"]["model"]](config)
    excitation = EXCITATIONS[config["excitation"]["type"]]
    data, states, trajectories = generate_dataset(plant, excitation, config)
    test = {f"teste_novo_{key}": data[f"teste_final_{key}"] for key in NEW_TEST_KEYS}
    test_states = {"teste_novo_x": states["teste_final_x"]}
    kept = [t for t in trajectories if t["split"] == "teste_final"]
    discarded = {split: sum(t["split"] == split for t in trajectories) for split in ("treino", "validacao")}
    del data, states  # treino e validação da semente nova: descartados sem gravar

    config_bytes = (json.dumps(config, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    (out / NEW_TEST_DIR).mkdir(parents=True)
    np.savez_compressed(out / NEW_TEST_FILE, **test)
    np.savez_compressed(out / NEW_STATES_FILE, **test_states)
    (out / "config.json").write_bytes(config_bytes)
    files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    noisy = not np.array_equal(test["teste_novo_y"], test["teste_novo_y_limpo"])
    write_json(out / MANIFEST_FILE, {
        "formato": NEW_TEST_FORMAT, "natureza": NATURE, "criado_em": now_iso(), "cenario": original.get("scenario"),
        "semente": int(seed), "configuracao_sha256": sha256_text(config_bytes),
        "cenario_original": {"pasta": av.shown_path(original_dir), "semente": original["seed"],
                             "configuracao_sha256": original_sha, "desenvolvimento_sha256": development_sha},
        "arquivos_sha256": {name: sha256_file(out / name) for name in files},
        "conteudo_sha256": {"teste_novo": arrays_sha256(test), "estados": arrays_sha256(test_states)},
        "ruido": noisy, "desvio_ruido_m": config["data"]["measurement_noise_std"],
        "tamanhos_gerados": {"treino": config["data"]["train_episodes"],
                             "validacao": config["data"]["validation_episodes"],
                             "teste": config["data"]["test_episodes"], "passos": config["data"]["steps"]},
        "trajetorias_descartadas_sem_gravar": discarded,
        "regra": ("O teste novo só é lido por teste_novo_pos_teste.py ler (load_new_test), com a seleção congelada do "
                  "mesmo cenário: uma leitura, registrada em teste-novo/uso-teste-novo.jsonl antes de abrir; segunda "
                  "leitura só por falha técnica antes de existirem métricas, com justificativa (decisão 5 do "
                  "pré-registro). Nenhum ajuste nem escolha usa estes dados."),
        "trajetorias": [{"id": t["id"], "spawn_key": t["spawn_key"], "seed_words": t["seed_words"]} for t in kept]})
    return out


# ---------------------------------------------------------------------------------------------------
# Acesso ao teste novo

def original_scenario(selection, selection_path, code_root=ROOT):
    """Desenvolvimento, manifesto e configuração do cenário original da seleção (nada em `teste-final/`)."""
    data_dir = selection_data_dir(selection, selection_path)
    development, manifest = load_development(data_dir)
    config_bytes = (data_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != selection["dados"]["configuracao_sha256"]:
        raise ValueError("A configuração dos dados não corresponde à seleção congelada.")
    return data_dir, development, manifest, json.loads(config_bytes)


def check_new_test_manifest(test_dir, selection, config):
    """O teste novo é do cenário da seleção: desenvolvimento e configuração originais iguais aos da seleção, e a
    configuração nova difere da original só na semente. Lê só `manifesto.json` e `config.json` do teste novo."""
    test_dir = Path(test_dir)
    manifest = read_json(test_dir / MANIFEST_FILE)
    if manifest.get("formato") != NEW_TEST_FORMAT:
        raise ValueError(f"{test_dir} não é um teste novo no formato {NEW_TEST_FORMAT}.")
    original = manifest["cenario_original"]
    if original["desenvolvimento_sha256"] != selection["dados"]["desenvolvimento_sha256"] or \
            original["configuracao_sha256"] != selection["dados"]["configuracao_sha256"]:
        raise ValueError(f"O teste novo em {test_dir} é de outro cenário: o desenvolvimento ou a configuração "
                         "originais gravados no manifesto não são os da seleção congelada. O teste novo NÃO foi "
                         "aberto.")
    config_bytes = (test_dir / "config.json").read_bytes()
    if sha256_text(config_bytes) != manifest["configuracao_sha256"]:
        raise ValueError("config.json do teste novo não corresponde ao manifesto.")
    new_config = json.loads(config_bytes)
    if config_without_seed(new_config) != config_without_seed(config):
        raise ValueError("A configuração do teste novo difere da original além da semente.")
    check_seed(new_config["seed"], config["seed"])
    if new_config["seed"] != manifest["semente"]:
        raise ValueError("A semente do manifesto do teste novo não é a da configuração dele.")
    return manifest, new_config


def read_usage_log(test_dir):
    log = Path(test_dir) / NEW_USAGE_LOG
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()] \
        if log.exists() else []


def caller_for(out, test_dir):
    return f"{CALLER} saida={relative_path(out, test_dir)}"


def check_previous_uses(test_dir, justification):
    """Decisão 5, aplicada ao teste novo, antes de construir os modelos: havendo usos anteriores, exige
    justificativa e recusa se a pasta de saída de algum deles não puder ser conferida ou já tiver simulações ou
    métricas (nesse caso, as saídas se refazem com --recalcular). Devolve os usos anteriores."""
    previous = read_usage_log(test_dir)
    if not previous:
        return []
    if not justification:
        raise PermissionError(f"O teste novo já foi lido {len(previous)} vez(es), a primeira em "
                              f"{previous[0]['data']}. Nova leitura só com justificativa, que fica registrada.")
    for entry in previous:
        match = CALLER_PATTERN.fullmatch(str(entry.get("chamador") or ""))
        folder = (Path(test_dir) / match.group(1)).resolve() if match else None
        if folder is None or not folder.is_dir():
            raise PermissionError(f"Não dá para conferir a pasta de saída do uso {entry.get('uso')} do teste novo "
                                  f"(chamador {entry.get('chamador')!r}): nova leitura recusada (decisão 5).")
        produced = [name for name in PRODUCED_FILES if (folder / name).exists()]
        if produced:
            raise PermissionError(f"O uso {entry.get('uso')} do teste novo já produziu {', '.join(produced)} em "
                                  f"{folder}: nova leitura recusada (decisão 5). Para refazer as saídas sem ler o "
                                  f"teste, use --recalcular {folder} --saida <pasta nova>.")
    return previous


def load_new_test(test_dir, selection_path, caller=None, justification=None, code_root=ROOT):
    """Única porta de leitura do teste novo (como `protocolo_v2.load_final_test`).

    Confere a seleção congelada (código e artefatos), o cenário (manifesto do teste novo contra a seleção) e o
    SHA-256 do arquivo contra o manifesto; grava a linha de uso (data, chamador, seleção e hashes) ANTES de abrir;
    uma segunda leitura só acontece com justificativa, que fica no registro.
    """
    test_dir, selection_path = Path(test_dir), Path(selection_path)
    selection = load_frozen_selection(selection_path, code_root=code_root)
    _, _, _, config = original_scenario(selection, selection_path, code_root)
    manifest, _ = check_new_test_manifest(test_dir, selection, config)
    test_sha = sha256_file(test_dir / NEW_TEST_FILE)
    if test_sha != manifest["arquivos_sha256"][NEW_TEST_FILE]:
        raise ValueError("O arquivo do teste novo não corresponde ao manifesto. O teste novo NÃO foi aberto.")
    previous = read_usage_log(test_dir)
    if previous and not justification:
        raise PermissionError(f"O teste novo já foi lido {len(previous)} vez(es), a primeira em "
                              f"{previous[0]['data']}. Nova leitura só com justificativa, que fica registrada.")
    entry = {"data": now_iso(), "chamador": caller or CALLER, "selecao": selection_path.name,
             "selecao_sha256": sha256_file(selection_path), "teste_novo_sha256": test_sha,
             "cenario": selection["cenario"], "semente": manifest["semente"], "uso": len(previous) + 1,
             "justificativa": justification, "codigo_leitura_sha256": sha256_file(Path(__file__)),
             "natureza": NATURE}
    with (test_dir / NEW_USAGE_LOG).open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    with np.load(test_dir / NEW_TEST_FILE, allow_pickle=False) as f:
        test = {k: f[k] for k in f.files}
    if arrays_sha256(test) != manifest["conteudo_sha256"]["teste_novo"]:
        raise ValueError("O conteúdo do teste novo não corresponde ao manifesto.")
    return test, entry


# ---------------------------------------------------------------------------------------------------
# Determinismo e ambiente

def prepare_determinism(selection, threads):
    """Havendo família de rede (de qualquer módulo), configura o torch como no treino e nas notas de validação."""
    if not network_families(selection):
        return False
    import treino_neural_v2 as tn
    tn.configure_determinism(threads)
    return True


def runtime_state(selection, families, configured):
    """`avaliar_teste_final.runtime_state` com as redes deste módulo (inclui adaptadores de `redes_pos_teste`)."""
    networks = network_families(selection)
    info = {"redes_na_selecao": networks, "configure_determinism_chamado": bool(configured),
            "CUBLAS_WORKSPACE_CONFIG": os.environ.get("CUBLAS_WORKSPACE_CONFIG")}
    torch = sys.modules.get("torch")
    if torch is None or not networks:
        return {**info, "torch": None if torch is None else torch.__version__}
    devices = {name: sorted({str(getattr(m, "device", "desconhecido")) for m in families.get(name, [])})
               for name in networks}
    info.update({
        "torch": torch.__version__, "cuda": torch.version.cuda, "cuda_disponivel": bool(torch.cuda.is_available()),
        "cudnn.allow_tf32": bool(torch.backends.cudnn.allow_tf32),
        "cuda.matmul.allow_tf32": bool(torch.backends.cuda.matmul.allow_tf32),
        "float32_matmul_precision": torch.get_float32_matmul_precision(),
        "are_deterministic_algorithms_enabled": bool(torch.are_deterministic_algorithms_enabled()),
        "cudnn.deterministic": bool(torch.backends.cudnn.deterministic),
        "cudnn.benchmark": bool(torch.backends.cudnn.benchmark),
        "threads": torch.get_num_threads(), "dispositivos": devices,
        "gpu": {d: torch.cuda.get_device_name(d) for d in sorted({d for ds in devices.values() for d in ds})
                if d.startswith("cuda") and torch.cuda.is_available()}})
    return info


def check_runtime(info):
    try:
        av.check_runtime(info)
    except RuntimeError as error:
        raise RuntimeError(str(error).replace("O teste final NÃO foi aberto", "O teste novo NÃO foi aberto")) \
            from error


def rehearse(families, selection, development, settings, config, batch_size):
    """`avaliar_teste_final.rehearse`: falha ou nota que não confere param a leitura sem abrir o teste novo."""
    try:
        return av.rehearse(families, selection["familias"], development, settings, config, batch_size)
    except RuntimeError as error:
        message = str(error).replace("O teste final NÃO foi aberto", "O teste novo NÃO foi aberto")
        raise RuntimeError(f"Ensaio na validação antes do teste novo: {message}") from error


# ---------------------------------------------------------------------------------------------------
# ler

def long_settings_of(settings):
    """Horizonte longo: as mesmas origens (aquecimento e passo) com espaço para 200 passos."""
    return {**settings, "horizons": list(LONG_HORIZONS)}


def check_origins(steps, settings, long_settings):
    counts = {name: len(evaluation_origins(steps, s)) for name, s in (("protocolo", settings),
                                                                       ("longo", long_settings))}
    empty = [name for name, count in counts.items() if count == 0]
    if empty:
        raise ValueError(f"Trajetórias de {steps} entradas não têm origens para: {', '.join(empty)}.")
    return counts


def read_new_test(selection_path, test_dir, output_path, rehearsal_only=False, justification=None, batch_size=None,
                  code_root=ROOT, threads=av.TORCH_THREADS):
    """Subcomando `ler`. Devolve a pasta de saída."""
    selection_path, test_dir, out = Path(selection_path), Path(test_dir), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    numeric = av.numeric_environment(batch_size, threads)
    av.warn_numeric_environment(numeric)
    selection = load_frozen_selection(selection_path, code_root=code_root, check_code=True)
    data_dir, development, original_manifest, config = original_scenario(selection, selection_path, code_root)
    if "layer_a" in config or original_manifest.get("dados_medidos"):
        raise ValueError("Cenário com dados medidos (Silverbox): não há teste novo (adendo, decisão 6).")
    settings = evaluation_settings(config)
    long_settings = long_settings_of(settings)
    if selection["melhor_tradicional"] not in selection["familias"]:
        raise ValueError("O melhor tradicional congelado não está entre as famílias da seleção.")
    if selection.get("h3") is not None:
        check_h3_spec(selection["cenario"], selection["familias"], selection["melhor_tradicional"],
                      selection.get("comparacoes", []), selection["h3"], settings["tie_tolerance_m"])
    manifest, new_config = check_new_test_manifest(test_dir, selection, config)
    origins = check_origins(new_config["data"]["steps"], settings, long_settings)
    previous = read_usage_log(test_dir) if rehearsal_only else check_previous_uses(test_dir, justification)

    # (a) Todos os membros de todas as famílias, antes de abrir o teste novo.
    configured = prepare_determinism(selection, threads)
    context = {"selection_dir": selection_path.parent, "development": development, "config": config}
    families = {name: build_members(entry, context, code_sha256=selection["codigo_sha256"], code_root=code_root)
                for name, entry in selection["familias"].items()}
    # (b) Ensaio na validação.
    rehearsal = rehearse(families, selection, development, settings, config, batch_size)
    runtime = runtime_state(selection, families, configured)
    check_runtime(runtime)

    out.mkdir(parents=True)
    write_json(out / REHEARSAL_FILE, {"natureza": NATURE, "cenario": selection["cenario"], **rehearsal})
    base = {"natureza": NATURE, "cenario": selection["cenario"], "selecao": av.shown_path(selection_path),
            "selecao_sha256": sha256_file(selection_path), "teste_novo": av.shown_path(test_dir),
            "semente_teste_novo": manifest["semente"], "familias": list(selection["familias"]),
            "determinismo": runtime, "ambiente_numerico": numeric, "codigo_leitura_sha256": sha256_file(Path(__file__)),
            "usos_anteriores_do_teste_novo": len(previous)}
    if rehearsal_only:
        write_json(out / EXECUTION_FILE, {**base, "status": "ensaio concluído", "created_at": now_iso(),
                                          "tipo": "ensaio na validação; o teste novo NÃO foi aberto",
                                          "linha_de_uso_gravada": False})
        return out

    # (c) e (d): cenário e hash conferidos, linha de uso gravada antes de abrir.
    test, usage = load_new_test(test_dir, selection_path, caller=caller_for(out, test_dir),
                                justification=justification, code_root=code_root)
    log_text = (test_dir / NEW_USAGE_LOG).read_text(encoding="utf-8")
    (out / USAGE_COPY).write_text(log_text, encoding="utf-8")
    u, y, y_clean = test["teste_novo_u"], test["teste_novo_y"], test["teste_novo_y_limpo"]
    noisy = not np.array_equal(y, y_clean)
    simulations = {"protocolo": av.simulate_test(families, u, y, settings, batch_size),
                   "longo": av.simulate_test(families, u, y, long_settings, batch_size)}
    limit = divergence_limit(development, settings["divergence_factor"])
    meta = {
        "formato": SIMULATIONS_FORMAT, "natureza": NATURE, "criado_em": now_iso(), "pasta_da_leitura":
        str(out.resolve()), "cenario": selection["cenario"], "selecao": selection, "selecao_nome": selection_path.name,
        "selecao_sha256": sha256_file(selection_path), "uso": usage, "usos_anteriores": previous,
        "registro_de_uso": log_text, "teste_novo": {"pasta": av.shown_path(test_dir), "semente": manifest["semente"],
                                                    "sha256": usage["teste_novo_sha256"],
                                                    "conteudo_sha256": manifest["conteudo_sha256"]["teste_novo"]},
        "config": config, "settings": {"protocolo": settings, "longo": long_settings},
        "origens_por_trajetoria": origins, "trajetorias": int(len(u)), "ruido": bool(noisy),
        "h1_referencia": av.h1_reference({"teste_final_y_limpo": y_clean if noisy else None}, original_manifest),
        "limite_divergencia": limit, "treino_y_max_abs": float(np.abs(development["treino_y"]).max()),
        "papeis": {name: family_role(name, entry) for name, entry in selection["familias"].items()},
        "ensaio": rehearsal, "ambiente": runtime, "ambiente_numerico": numeric,
        "codigo_leitura_sha256": sha256_file(Path(__file__))}
    meta["simulacoes"], arrays = simulation_arrays(simulations, y, y_clean, noisy, meta["settings"])
    digest = save_simulations(out, meta, arrays)
    try:
        write_json(out / EXECUTION_FILE, {**base, "status": "simulações gravadas; saídas em cálculo",
                                          "created_at": now_iso(), "uso_do_teste_novo": usage["uso"],
                                          "simulacoes": SIMULATIONS_FILE, "simulacoes_sha256": digest})
        meta, arrays, digest = load_simulations(out)  # as saídas saem do arquivo relido, como no recálculo
        compute_outputs(meta, arrays, out, simulations_sha256=digest)
    except Exception as error:
        raise RuntimeError(f"Falha depois das simulações do teste novo ({error}). As simulações estão em "
                           f"{out / SIMULATIONS_FILE}; corrija o código e refaça as saídas com ler --recalcular "
                           f"{out} --saida <pasta nova>, sem nova leitura do teste novo.") from error
    return out


def simulation_arrays(simulations, y, y_clean, noisy, settings_by_evaluation):
    """Conteúdo de `simulacoes.npz`: as séries do teste novo, e por avaliação as origens, os alvos e as previsões de
    cada membro em float64 (`previsoes__<avaliação>__<família>__m<k>`, k a partir de 1 na ordem dos membros).
    Devolve também os dados de cada membro (nome, parâmetros, segundos), que vão para os metadados."""
    arrays = {"teste_y": np.asarray(y, dtype=np.float64), "teste_y_limpo": np.asarray(y_clean, dtype=np.float64)}
    members = {}
    for evaluation in EVALUATIONS:
        first = next(iter(simulations[evaluation].values()))
        horizon = max(settings_by_evaluation[evaluation]["horizons"])
        arrays[f"origens__{evaluation}"] = np.asarray(first["origins"], dtype=np.int64)
        arrays[f"alvos__{evaluation}"] = rollout_targets(y, first["origins"], horizon)
        if noisy:
            arrays[f"alvos_sem_ruido__{evaluation}"] = rollout_targets(y_clean, first["origins"], horizon)
        members[evaluation] = {}
        for name, simulation in simulations[evaluation].items():
            if not np.array_equal(simulation["origins"], first["origins"]):
                raise ValueError(f"{name}: origens diferentes das outras famílias.")
            members[evaluation][name] = [{k: m[k] for k in ("name", "parameters", "simulation_seconds")}
                                         for m in simulation["members"]]
            for k, member in enumerate(simulation["members"], start=1):
                arrays[f"previsoes__{evaluation}__{name}__m{k}"] = np.asarray(member["prediction"], dtype=np.float64)
    return members, arrays


def save_simulations(out, meta, arrays):
    """`simulacoes.npz` gravado por inteiro ou não gravado (arquivo temporário e troca), e o hash ao lado."""
    out = Path(out)
    text = json.dumps(json_safe(meta), ensure_ascii=False, allow_nan=False)
    np.savez_compressed(out / SIMULATIONS_TMP, metadados=np.array(text), **arrays)
    os.replace(out / SIMULATIONS_TMP, out / SIMULATIONS_FILE)
    digest = sha256_file(out / SIMULATIONS_FILE)
    (out / SIMULATIONS_HASH_FILE).write_text(f"{digest}  {SIMULATIONS_FILE}\n", encoding="utf-8")
    return digest


def load_simulations(folder):
    """Simulações de uma leitura, só depois de conferir o hash com `simulacoes.sha256` e com o `execucao.json`."""
    folder = Path(folder)
    path, hash_path = folder / SIMULATIONS_FILE, folder / SIMULATIONS_HASH_FILE
    if not path.is_file():
        raise FileNotFoundError(f"{path} não existe: só se recalcula uma leitura que gravou as simulações.")
    if not hash_path.is_file():
        raise ValueError(f"{hash_path} não existe: sem o hash gravado na leitura, as simulações não são usadas.")
    recorded = (hash_path.read_text(encoding="utf-8").split() or [None])[0]
    digest = sha256_file(path)
    if digest != recorded:
        raise ValueError(f"O hash de {path} ({digest}) não confere com o gravado em {hash_path} ({recorded}). "
                         "Recálculo recusado.")
    execution = folder / EXECUTION_FILE
    if execution.is_file():
        noted = read_json(execution).get("simulacoes_sha256")
        if noted != digest:
            raise ValueError(f"O hash de {path} ({digest}) não confere com o do {execution} ({noted}). "
                             "Recálculo recusado.")
    with np.load(path, allow_pickle=False) as f:
        arrays = {k: f[k] for k in f.files}
    meta = json.loads(str(arrays.pop("metadados")))
    if meta.get("formato") != SIMULATIONS_FORMAT:
        raise ValueError(f"{path} não está no formato {SIMULATIONS_FORMAT}.")
    return meta, arrays, digest


def recompute(previous_output, output_path, code_root=ROOT):
    """`ler --recalcular`: refaz as saídas a partir de `simulacoes.npz`, sem abrir o teste novo nem gravar uso."""
    previous, out = Path(previous_output), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    meta, arrays, digest = load_simulations(previous)
    current, changed = av.code_changes(meta["selecao"]["codigo_sha256"], code_root)
    reader = sha256_file(Path(__file__))
    out.mkdir(parents=True)
    (out / USAGE_COPY).write_text(meta["registro_de_uso"], encoding="utf-8")
    compute_outputs(meta, arrays, out, simulations_sha256=digest, recalculation={
        "de": str(previous.resolve()), "leitura": meta["uso"]["uso"], "pasta_da_leitura": av.shown_path(previous),
        "simulacoes_sha256": digest, "simulacoes_sha256_conferido": True, "nova_leitura_do_teste_novo": False,
        "linha_de_uso_gravada": False, "codigo_leitura_sha256_na_leitura": meta.get("codigo_leitura_sha256"),
        "codigo_leitura_sha256_no_recalculo": reader, "codigo_sha256_no_congelamento": meta["selecao"]["codigo_sha256"],
        "codigo_sha256_atual": current, "codigo_alterado_desde_o_congelamento": changed})
    with (previous / RECOMPUTE_LOG).open("a", encoding="utf-8") as f:
        f.write(json.dumps({"data": now_iso(), "pasta": av.shown_path(out), "simulacoes_sha256": digest,
                            "codigo_leitura_sha256": reader, "codigo_alterado_desde_o_congelamento": changed},
                           ensure_ascii=False) + "\n")
    return out


# ---------------------------------------------------------------------------------------------------
# Saídas (as mesmas na leitura e no recálculo)

def simulations_from_arrays(meta, arrays, evaluation):
    """Simulações no formato de `avaliar_teste_final.simulate_test`, a partir de `simulacoes.npz`."""
    origins = arrays[f"origens__{evaluation}"]
    return {name: {"origins": origins, "origins_per_episode": len(origins), "trajectories": meta["trajetorias"],
                   "members": [{**member, "prediction": arrays[f"previsoes__{evaluation}__{name}__m{k}"]}
                               for k, member in enumerate(members, start=1)]}
            for name, members in meta["simulacoes"][evaluation].items()}


def evaluate_from_arrays(meta, arrays):
    """Métricas de todos os membros, nas duas avaliações (`avaliar_teste_final.evaluations_from_predictions`, com a
    regra de divergência do teste)."""
    test = {"teste_final_y": arrays["teste_y"], "teste_final_y_limpo": arrays["teste_y_limpo"] if meta["ruido"]
            else None}
    return {evaluation: av.evaluations_from_predictions(simulations_from_arrays(meta, arrays, evaluation), test,
                                                        meta["settings"][evaluation], meta["limite_divergencia"])
            for evaluation in EVALUATIONS}


def divergence_by_horizon(prediction, limit, horizons):
    """Simulações com algum passo divergente (não finito ou |ŷ| acima do limite) até cada horizonte."""
    with np.errstate(invalid="ignore"):
        bad = ~np.isfinite(prediction) | (np.abs(prediction) > limit)
    first = np.where(bad.any(axis=1), bad.argmax(axis=1) + 1, 0)
    return {"simulacoes_divergentes_ate_o_horizonte": {str(h): int(bad[:, :h].any(axis=1).sum()) for h in horizons},
            "primeiro_passo_divergente": int(first[first > 0].min()) if (first > 0).any() else None}


def errors_of(evaluation, key, names=None):
    return {name: np.stack([m[key] for m in ev["members"]]) for name, ev in evaluation.items()
            if names is None or name in names}


def bootstrap_set(evaluations, meta, confidence, pairs, targets, horizons_by_evaluation, kinds=("trajectory",
                                                                                                "endpoint")):
    boot = meta["config"]["bootstrap"]
    result = {}
    for evaluation, horizons in horizons_by_evaluation.items():
        ev = evaluations[evaluation]
        origins = next(iter(ev.values()))["origins_per_episode"]
        for target, key in targets.items():
            errors = errors_of(ev, key)
            for kind in kinds:
                for horizon in horizons:
                    item = bootstrap_families(errors, origins, horizon, kind, boot["resamples"], boot["seed"],
                                              confidence, pairs=pairs)
                    result[f"{evaluation}/{target}/{kind}/{horizon}"] = av.strip_replicates(item)
    return result


def label_comparisons(intervals, selection):
    """Marca o tipo de cada comparação e as do H3 (Mamba-3 contra o melhor tradicional e contra a GRU)."""
    best = selection["melhor_tradicional"]
    h3 = {(H3_NETWORK, best), (H3_NETWORK, H3_RIVAL_NETWORK)}
    for item in intervals.values():
        for c in item["comparisons"]:
            c["tipo"] = "rede contra o melhor tradicional" if c["b"] == best else "entre redes"
            c["comparacao_do_h3"] = (c["a"], c["b"]) in h3


def replication(evaluations, meta):
    """Replicação descritiva das famílias originais: H1, regra do H3 e, no E005, sinal da diferença do H2."""
    selection, scenario = meta["selecao"], meta["cenario"]
    settings = meta["settings"]["protocolo"]
    protocol = evaluations["protocolo"]
    best = selection["melhor_tradicional"]
    present = [name for name in ORIGINAL_FAMILIES if name in protocol]
    boot = meta["config"]["bootstrap"]
    origins = next(iter(protocol.values()))["origins_per_episode"]
    errors = errors_of(protocol, "squared_errors", present)
    horizon = settings["selection_horizon"]
    record = {"natureza": NATURE, "descritiva": True, "cenario": scenario, "familias_originais": present,
              "familias_originais_ausentes": [n for n in ORIGINAL_FAMILIES if n not in protocol],
              "melhor_tradicional_congelado": best,
              "bootstrap": {"familias": present, "reamostragens": boot["resamples"], "semente": boot["seed"],
                            "observacao": "só as famílias originais entram neste bootstrap, como na leitura original "
                                          "do teste final, para que o resultado não dependa das famílias extras"},
              "h1": None, "h3": None, "h2": None}
    h1 = av.h1_check({n: protocol[n] for n in present}, scenario, horizon, meta["h1_referencia"])
    if h1 is not None:
        record["h1"] = {**h1, "conta": "avaliar_teste_final.h1_check (NRMSE da trajetória de 50 passos, média entre "
                                       "as sementes, sem valor não finito nem divergência)"}
    spec = h3_spec_of(selection)
    competitors = [best if c == "melhor_tradicional" else c for c in spec["competidores"]]
    if spec["rede"] in present and all(c in present for c in competitors):
        result = bootstrap_families(errors, origins, horizon, "trajectory", boot["resamples"], boot["seed"],
                                    spec["confianca"], pairs=[(spec["rede"], c) for c in competitors])
        verdict = h3_verdict(result["comparisons"], spec["rede"], competitors)
        record["h3"] = {**verdict, "regra_do_h3_satisfeita": verdict["sustained"], "confidence": spec["confianca"],
                        "comparisons": result["comparisons"], "families": result["families"],
                        "metric": "RMSE da trajetória no horizonte de escolha, contra a medição"}
    if scenario == H2_SCENARIO and H3_NETWORK in present and best in present:
        result = bootstrap_families(errors, origins, horizon, "trajectory", boot["resamples"], boot["seed"],
                                    boot["confidence"], pairs=[(H3_NETWORK, best)])
        c = result["comparisons"][0]
        difference = c["difference"]
        sign = None if np.isnan(difference) else "positivo (tradicional melhor)" if difference > 0 else \
            "negativo (Mamba-3 melhor)" if difference < 0 else "zero"
        record["h2"] = {"rede": H3_NETWORK, "melhor_tradicional": best, "diferenca": c["difference"],
                        "sinal": sign, "intervalo": c["interval"], "confidence": boot["confidence"],
                        "verdict": c["verdict"], "parte_do_rmse_do_h2_satisfeita": c["verdict"] == "b_menor",
                        "custo": "não avaliado (só o sinal da diferença do RMSE, sem o custo)"}
    return record


def member_rows(evaluation, entry, horizons=None, limit=None):
    seeds = [m.get("semente") for m in entry["membros"]]
    rows = []
    for seed, m in zip(seeds, evaluation["members"]):
        row = {"name": m["name"], "semente": seed, "parameters": m["parameters"],
               "simulation_seconds": m["simulation_seconds"], "divergence": m["divergence"],
               "rows": m["measured"]["rows"], "rows_clean": m.get("clean", {}).get("rows"),
               "rows_before_divergence_rule": m["measured"].get("rows_before_divergence_rule"),
               "rows_clean_before_divergence_rule": m.get("clean", {}).get("rows_before_divergence_rule"),
               "rmse_curve": m["measured"]["rmse_curve"]}
        if horizons is not None:
            row["divergencia_por_horizonte"] = divergence_by_horizon(m["measured"]["prediction"], limit, horizons)
        rows.append(row)
    return rows


def compute_outputs(meta, arrays, out, simulations_sha256=None, recalculation=None):
    """Todas as saídas a partir das simulações gravadas."""
    out = Path(out)
    selection, scenario = meta["selecao"], meta["cenario"]
    settings, long_settings = meta["settings"]["protocolo"], meta["settings"]["longo"]
    limit = meta["limite_divergencia"]
    evaluations = evaluate_from_arrays(meta, arrays)
    targets = {"medida": "squared_errors"}
    if meta["ruido"]:
        targets["sem_ruido"] = "squared_errors_clean"
    pairs = comparison_pairs(selection)
    boot = meta["config"]["bootstrap"]
    intervals = bootstrap_set(evaluations, meta, boot["confidence"], pairs, targets,
                              {"protocolo": settings["horizons"], "longo": long_settings["horizons"]})
    label_comparisons(intervals, selection)
    spec = h3_spec_of(selection)
    h3_intervals = None
    if abs(spec["confianca"] - boot["confidence"]) > 1e-12:
        h3_intervals = bootstrap_set(evaluations, meta, spec["confianca"], pairs, {"medida": "squared_errors"},
                                     {"protocolo": [settings["selection_horizon"]]}, kinds=("trajectory",))
        label_comparisons(h3_intervals, selection)
    replicated = replication(evaluations, meta)

    evaluation_record = {
        "natureza": NATURE, "cenario": scenario, "unidade": "m", "limite_divergencia": limit,
        "regra_de_divergencia": "seção 1: previsão não finita ou |ŷ| acima do limite vale RMSE infinito (null no "
                                "JSON); no horizonte longo, a regra vale para os 200 passos inteiros",
        "papeis": meta["papeis"], "melhor_tradicional_congelado": selection["melhor_tradicional"],
        "trajetorias": meta["trajetorias"], "ruido": meta["ruido"],
        "protocolo": {"horizontes": settings["horizons"], "origens_por_trajetoria":
                      evaluations["protocolo"][next(iter(evaluations["protocolo"]))]["origins_per_episode"],
                      "familias": {name: member_rows(ev, selection["familias"][name])
                                   for name, ev in evaluations["protocolo"].items()}},
        "horizonte_longo": {"horizontes": long_settings["horizons"], "origens_por_trajetoria":
                            evaluations["longo"][next(iter(evaluations["longo"]))]["origins_per_episode"],
                            "familias": {name: member_rows(ev, selection["familias"][name],
                                                           long_settings["horizons"], limit)
                                         for name, ev in evaluations["longo"].items()}}}
    write_json(out / EVALUATION_FILE, evaluation_record)
    write_json(out / INTERVALS_FILE, {
        "natureza": NATURE, "cenario": scenario, "unidade": "m", "pares": [list(p) for p in pairs],
        "confianca": boot["confidence"], "reamostragens": boot["resamples"], "semente": boot["seed"],
        "intervals": intervals, "confianca_h3": spec["confianca"], "intervalos_na_confianca_do_h3": h3_intervals})
    write_json(out / REPLICATION_FILE, replicated)
    write_json(out / REHEARSAL_FILE, {"natureza": NATURE, "cenario": scenario, **meta["ensaio"]})
    write_json(out / EXECUTION_FILE, {
        "status": "concluido", "natureza": NATURE,
        "tipo": "recálculo das saídas, sem nova leitura" if recalculation else "leitura",
        "recalculo": recalculation, "created_at": now_iso(), "cenario": scenario, "python": sys.version,
        "platform": platform.platform(), "numpy": np.__version__, "selecao_sha256": meta["selecao_sha256"],
        "teste_novo": meta["teste_novo"], "uso_do_teste_novo": meta["uso"]["uso"],
        "usos_anteriores": meta["usos_anteriores"], "codigo_sha256": selection["codigo_sha256"],
        "codigo_leitura_sha256": meta.get("codigo_leitura_sha256"), "determinismo": meta["ambiente"],
        "ambiente_numerico": meta["ambiente_numerico"], "simulacoes": SIMULATIONS_FILE,
        "simulacoes_sha256": simulations_sha256, "leitura_original": meta["pasta_da_leitura"]})
    write_summary(out, meta, evaluations, intervals, h3_intervals, replicated, recalculation)
    return out


def format_value(x):
    if x is not None and np.isinf(x):
        return "infinito (divergência)" if x > 0 else "−infinito"
    return "indefinido" if x is None or not np.isfinite(x) else f"{x:.3e}"


def format_interval(interval):
    return "indefinido" if interval is None else f"{format_value(interval[0])} a {format_value(interval[1])}"


def comparison_table(item, title):
    lines = ["", title, "", "| a | b | a − b [m] | Intervalo [m] | Veredito |", "|---|---|---:|---|---|"]
    for c in item["comparisons"]:
        mark = " (H3)" if c.get("comparacao_do_h3") else ""
        lines.append(f"| {c['a']} | {c['b']} | {format_value(c['difference'])} | {format_interval(c['interval'])} | "
                     f"{c['verdict']}{mark} |")
    return lines


def write_summary(out, meta, evaluations, intervals, h3_intervals, replicated, recalculation=None):
    selection, usage = meta["selecao"], meta["uso"]
    settings = meta["settings"]["protocolo"]
    horizon = settings["selection_horizon"]
    boot = meta["config"]["bootstrap"]
    main = intervals[f"protocolo/medida/trajectory/{horizon}"]
    clean = intervals.get(f"protocolo/sem_ruido/trajectory/{horizon}")
    protocol, long = evaluations["protocolo"], evaluations["longo"]
    origins_p = next(iter(protocol.values()))["origins_per_episode"]
    origins_l = next(iter(long.values()))["origins_per_episode"]
    text = [f"# Teste novo pós-teste: {meta['cenario']}", "", f"Natureza: {NATURE}.", "",
            f"Leitura {usage['uso']} do teste novo (semente {meta['teste_novo']['semente']}), em {usage['data']}. "
            f"Seleção congelada: `{meta['selecao_nome']}`. Melhor tradicional congelado: "
            f"`{selection['melhor_tradicional']}`.",
            *(["", "**Usos anteriores do teste novo:**"] +
              [f"- uso {p['uso']}, {p['data']}, {p['chamador']}, justificativa: {p.get('justificativa')}"
               for p in meta["usos_anteriores"]] if meta["usos_anteriores"] else
              ["Nenhum uso anterior do teste novo."]), "",
            f"## Protocolo: {meta['trajetorias']} trajetórias, {origins_p} origens por trajetória, horizontes "
            f"{', '.join(map(str, settings['horizons']))}", "",
            f"RMSE da trajetória de {horizon} passos, em m; intervalo de {boot['confidence']:.0%} por bootstrap "
            f"({boot['resamples']} reamostragens de trajetórias e sementes).", "",
            "| Família | Papel | Membros | RMSE (medição) | Intervalo | RMSE (sem ruído) | Divergência |",
            "|---|---|---:|---:|---|---:|---|"]
    for name in protocol:  # na ordem da seleção
        family = main["families"][name]
        diverged = sum(m["divergence"]["diverged"] for m in protocol[name]["members"])
        clean_value = format_value(clean["families"][name]["point"]) if clean else "—"
        text.append(f"| {name} | {meta['papeis'][name]} | {len(family['members'])} | {format_value(family['point'])} "
                    f"| {format_interval(family['interval'])} | {clean_value} | {diverged} membro(s) |")
    text += comparison_table(main, f"Comparações ({boot['confidence']:.0%}, contra a medição):")
    if h3_intervals:
        item = h3_intervals[f"protocolo/medida/trajectory/{horizon}"]
        text += comparison_table(item, f"Comparações na confiança do H3 ({item['settings']['confidence']:.4f}, "
                                       "contra a medição):")
    long_horizons = meta["settings"]["longo"]["horizons"]
    text += ["", f"## Horizonte longo (descritivo): {origins_l} origens por trajetória", "",
             "RMSE da trajetória contra a medição até cada horizonte (em passos), em m (média entre as sementes; "
             "divergência nos 200 passos vale infinito em todos os horizontes).", "",
             "| Família | " + " | ".join(map(str, long_horizons)) + f" | Ponto final em {long_horizons[-1]} |",
             "|---|" + "---:|" * (len(long_horizons) + 1)]
    for name in long:
        cells = [format_value(intervals[f"longo/medida/trajectory/{h}"]["families"][name]["point"])
                 for h in long_horizons]
        end = format_value(intervals[f"longo/medida/endpoint/{long_horizons[-1]}"]["families"][name]["point"])
        text.append(f"| {name} | " + " | ".join(cells) + f" | {end} |")
    text += ["", "## Replicação das famílias originais (descritiva; não muda H1–H3)"]
    h1, h3, h2 = replicated["h1"], replicated["h3"], replicated["h2"]
    if h1:
        mean = f"{100 * h1['nrmse_medio']:.2f} %" if np.isfinite(h1["nrmse_medio"]) else "infinito (divergência)"
        scope = "" if h1["aplicavel"] else " (no original, H1 só relatado neste cenário)"
        text += ["", f"- H1 ({h1['rede']}, referência: {h1['referencia']}): NRMSE médio de {mean} contra o limiar de "
                 f"{100 * h1['limiar']:.0f} %; {'satisfeito' if h1['sustentada'] else 'não satisfeito'}{scope}."]
    if h3:
        text += [f"- Regra do H3 (confiança {h3['confidence']:.4f}): "
                 f"{'satisfeita' if h3['regra_do_h3_satisfeita'] else 'não satisfeita'}; vereditos {h3['verdicts']}."]
    if h2:
        text += [f"- H2 (sem custo): {h2['rede']} − {h2['melhor_tradicional']} = {format_value(h2['diferenca'])} m, "
                 f"intervalo de {h2['confidence']:.0%}: {format_interval(h2['intervalo'])}; sinal {h2['sinal']}; "
                 f"veredito {h2['verdict']}."]
    if recalculation:
        changed = recalculation["codigo_alterado_desde_o_congelamento"]
        listed = ", ".join(f"`{name}`" for name in changed) if changed else "nenhum"
        text = [f"Recálculo das saídas da leitura {recalculation['leitura']}, a partir de "
                f"`{recalculation['pasta_da_leitura']}`; código alterado desde o congelamento: {listed}.", ""] + text
    (Path(out) / SUMMARY_FILE).write_text("\n".join(text) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------------------------------
# latencia

@contextmanager
def device_environment(device):
    """`TCC_DEVICE` durante a construção (os adaptadores de rede leem o dispositivo dessa variável)."""
    previous = os.environ.get("TCC_DEVICE")
    os.environ["TCC_DEVICE"] = device
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("TCC_DEVICE", None)
        else:
            os.environ["TCC_DEVICE"] = previous


def latency_member(name, entry):
    """Um membro por família: o da semente 1 nas redes (ou o primeiro, se não houver semente 1)."""
    members = entry["membros"]
    if family_role(name, entry) == "rede":
        return next((m for m in members if m.get("semente") == 1), members[0])
    return members[0]


def timed(function, repeats, warmup, synchronize=None):
    """Tempos de parede de `repeats` chamadas depois de `warmup` de aquecimento (com sincronização, se houver)."""
    times = []
    for i in range(warmup + repeats):
        if synchronize:
            synchronize()
        start = perf_counter()
        function()
        if synchronize:
            synchronize()
        if i >= warmup:
            times.append(perf_counter() - start)
    return times


def step_latency(model, window, repeats, warmup, synchronize):
    """Latência direta de `model.step` com lote 1, a partir do estado depois do aquecimento de 256 medições."""
    network = getattr(model, "model", None)
    if network is None or not hasattr(network, "step") or not hasattr(model, "norm"):
        return None
    import torch
    import treino_neural_v2 as tn
    y_past, u_past, u_future = window
    warm, future = tn.contract_inputs(model.norm, y_past, u_past, u_future[:, :2])
    device = model.device
    with torch.no_grad():
        out, states = network(torch.tensor(warm, dtype=torch.float32, device=device), return_states=True)
        x = torch.stack([torch.tensor(future[:, 0], dtype=torch.float32, device=device), out[:, -1]],
                        dim=-1).unsqueeze(1)
        times = timed(lambda: network.step(x, states), repeats, warmup, synchronize)
    return times


def measure_latency(selection_path, output_path, devices=("cuda", "cpu"), repeats=LATENCY_REPEATS,
                    warmup=LATENCY_WARMUP, threads=av.TORCH_THREADS, code_root=ROOT):
    """Subcomando `latencia`. Só a validação do cenário; nada do teste é lido. Devolve a pasta de saída."""
    selection_path, out = Path(selection_path), Path(output_path)
    if out.exists():
        raise FileExistsError(f"A pasta {out} já existe. Escolha outra saída para preservar a execução.")
    selection = load_frozen_selection(selection_path, code_root=code_root, check_code=True)
    data_dir, development, _, config = original_scenario(selection, selection_path, code_root)
    settings = evaluation_settings(config)
    history, origin = settings["history"], settings["warmup"]
    u, y = development["validacao_u"], development["validacao_y"]
    if origin + LATENCY_LONG > u.shape[1]:
        raise ValueError(f"A validação não tem {LATENCY_LONG} entradas depois da origem {origin}.")
    window = (y[:1, origin - history + 1:origin + 1], u[:1, origin - history:origin],
              u[:1, origin:origin + LATENCY_LONG])
    configured = prepare_determinism(selection, threads)  # importa o torch se houver rede
    torch = sys.modules.get("torch") if configured else None
    cuda_available = bool(torch is not None and torch.cuda.is_available())
    context = {"selection_dir": selection_path.parent, "development": development, "config": config}
    records = []
    for name, entry in selection["familias"].items():
        role = family_role(name, entry)
        member = latency_member(name, entry)
        family_devices = list(devices) if role == "rede" else ["cpu"]
        for device in family_devices:
            record = {"familia": name, "papel": role, "semente": member.get("semente"), "dispositivo": device}
            if device.startswith("cuda") and not cuda_available:
                records.append({**record, "medido": False, "motivo": "cuda indisponível"})
                continue
            with device_environment(device):
                model = build_members({**entry, "membros": [member]}, context, code_sha256=selection["codigo_sha256"],
                                      code_root=code_root)[0]
            if hasattr(model, "chunk"):
                model.chunk = 1  # lote 1 de verdade, sem completar o bloco com zeros
            synchronize = (lambda d=device: torch.cuda.synchronize(d)) if device.startswith("cuda") else None
            y_past, u_past, u_future = window
            short = timed(lambda: model.simulate(y_past, u_past, u_future[:, :LATENCY_SHORT]), repeats, warmup,
                          synchronize)
            long = timed(lambda: model.simulate(y_past, u_past, u_future[:, :LATENCY_LONG]), repeats, warmup,
                         synchronize)
            steps = step_latency(model, window, repeats, warmup, synchronize) if role == "rede" else None
            median_short, median_long = statistics.median(short), statistics.median(long)
            records.append({
                **record, "medido": True, "modelo": model.name, "parametros": model.parameters,
                "bloco_de_linhas": getattr(model, "chunk", None),
                "tempo_inicial_s": median_short,
                "latencia_marginal_s": (median_long - median_short) / (LATENCY_LONG - LATENCY_SHORT),
                "tempo_k201_s": median_long, "latencia_step_s": statistics.median(steps) if steps else None,
                "tempos_k1_s": short, "tempos_k201_s": long, "tempos_step_s": steps})
            del model
            if device.startswith("cuda"):
                torch.cuda.empty_cache()
    machine = {"hostname": platform.node(), "plataforma": platform.platform(), "processador": platform.processor(),
               "cpus": os.cpu_count()}
    versions = {"python": sys.version, "numpy": np.__version__}
    gpu = None
    if torch is not None:
        versions.update(torch=torch.__version__, cuda=torch.version.cuda,
                        cudnn=torch.backends.cudnn.version() if cuda_available else None)
        if cuda_available:
            free, total = torch.cuda.mem_get_info()
            gpu = {"nome": torch.cuda.get_device_name(0), "memoria_livre_bytes_ao_fim": int(free),
                   "memoria_total_bytes": int(total)}
    result = {
        "natureza": NATURE, "cenario": selection["cenario"], "selecao": av.shown_path(selection_path),
        "selecao_sha256": sha256_file(selection_path), "criado_em": now_iso(), "aviso": LATENCY_WARNING,
        "janela": {"conjunto": "validacao", "trajetoria": 0, "origem": int(origin), "historico": int(history),
                   "passos_simulados": [LATENCY_SHORT, LATENCY_LONG]},
        "definicao": {"latencia_marginal_s": f"(mediana de t(K={LATENCY_LONG}) − mediana de t(K={LATENCY_SHORT})) / "
                                             f"{LATENCY_LONG - LATENCY_SHORT}",
                      "tempo_inicial_s": f"mediana de t(K={LATENCY_SHORT}): aquecimento das redes e estimação do "
                                         "estado inicial da variante janela",
                      "latencia_step_s": "mediana de uma chamada de model.step com lote 1 (só redes)",
                      "lote": 1},
        "repeticoes": repeats, "aquecimento": warmup, "dispositivos_pedidos": list(devices),
        "maquina": machine, "versoes": versions, "gpu": gpu,
        "threads": {"torch": torch.get_num_threads() if torch is not None else None,
                    "torch_pedido": threads if configured else None,
                    **{name: os.environ.get(name) for name in av.RECORDED_THREAD_VARIABLES}},
        "codigo_sha256": sha256_file(Path(__file__)), "familias": records}
    out.mkdir(parents=True)
    write_json(out / "latencia.json", result)
    lines = [f"# Latência de um passo: {selection['cenario']}", "", f"Natureza: {NATURE}. {LATENCY_WARNING}", "",
             f"Janela da validação (trajetória 0, origem {origin}); lote 1; mediana de {repeats} repetições depois de "
             f"{warmup} de aquecimento.", "",
             "| Família | Dispositivo | Tempo inicial t(K=1) [ms] | Latência marginal [ms/passo] | step [ms] |",
             "|---|---|---:|---:|---:|"]
    for r in records:
        if not r["medido"]:
            lines.append(f"| {r['familia']} | {r['dispositivo']} | {r['motivo']} | — | — |")
            continue
        step = f"{1e3 * r['latencia_step_s']:.4f}" if r["latencia_step_s"] is not None else "—"
        lines.append(f"| {r['familia']} | {r['dispositivo']} | {1e3 * r['tempo_inicial_s']:.4f} | "
                     f"{1e3 * r['latencia_marginal_s']:.4f} | {step} |")
    (out / "latencia.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# ---------------------------------------------------------------------------------------------------
# Comando

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser("gerar", help="gera o teste novo de um cenário simulado (pasta nova)")
    generate.add_argument("--dados-originais", type=Path, required=True, help="pasta de dados do cenário original")
    generate.add_argument("--semente", type=int, required=True)
    generate.add_argument("--saida", type=Path, required=True)
    read = commands.add_parser("ler", help="leitura única do teste novo (ou --recalcular uma leitura)")
    read.add_argument("--selecao", type=Path, default=None)
    read.add_argument("--teste", type=Path, default=None, help="pasta do teste novo")
    read.add_argument("--saida", type=Path, required=True)
    read.add_argument("--ensaio", action="store_true", help="só o ensaio na validação; não abre o teste novo")
    read.add_argument("--justificativa", default=None, help="obrigatória a partir da segunda leitura")
    read.add_argument("--lote", type=int, default=None)
    read.add_argument("--threads", type=int, default=av.TORCH_THREADS)
    read.add_argument("--recalcular", type=Path, default=None, metavar="PASTA",
                      help="refaz as saídas de uma leitura a partir de simulacoes.npz, sem abrir o teste novo")
    latency = commands.add_parser("latencia", help="latência de um passo na validação")
    latency.add_argument("--selecao", type=Path, required=True)
    latency.add_argument("--saida", type=Path, required=True)
    latency.add_argument("--dispositivos", default="cuda,cpu", help="dispositivos das redes (os tradicionais: cpu)")
    latency.add_argument("--repeticoes", type=int, default=LATENCY_REPEATS)
    latency.add_argument("--aquecimento", type=int, default=LATENCY_WARMUP)
    latency.add_argument("--threads", type=int, default=av.TORCH_THREADS)
    args = parser.parse_args(argv)
    if args.command == "gerar":
        out = generate_new_test(args.dados_originais, args.semente, args.saida)
    elif args.command == "ler":
        if args.recalcular is not None:
            if args.selecao is not None or args.teste is not None or args.justificativa is not None or args.ensaio:
                parser.error("--recalcular não lê o teste novo: não combine com --selecao, --teste, --justificativa "
                             "nem --ensaio.")
            out = recompute(args.recalcular, args.saida)
        elif args.selecao is None or args.teste is None:
            parser.error("informe --selecao e --teste (leitura ou ensaio) ou --recalcular.")
        else:
            out = read_new_test(args.selecao, args.teste, args.saida, rehearsal_only=args.ensaio,
                                justification=args.justificativa, batch_size=args.lote, threads=args.threads)
    else:
        out = measure_latency(args.selecao, args.saida, devices=tuple(d.strip() for d in args.dispositivos.split(",")
                                                                      if d.strip()),
                              repeats=args.repeticoes, warmup=args.aquecimento, threads=args.threads)
    print(f"Resultados em {Path(out).resolve()}")
    return out


if __name__ == "__main__":
    main()
