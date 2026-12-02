"""Congela a seleção pós-teste de um cenário (planejamento/adendo-pos-teste-2026-12-02.md, seção 4.3).

Natureza: exploratória pós-teste; não muda H1–H3. A seleção pós-teste nunca é usada para ler o teste final antigo
(lido uma única vez em 29/11/2026); serve só para os testes novos (`teste_novo_pos_teste.py ler`) e, no E007, que
não tem teste novo (decisão 6 do adendo), só para registrar as notas de validação. Nada aqui lê `teste-final/`.

O arquivo gravado (`resultados/e00N-selecao-pos-teste-v1.json`, pelo mesmo `protocolo_v2.freeze_selection`) tem:
- as famílias da seleção congelada original (as sete: persistência, ARX, NARX completo, FROLS, NARX-SE, Mamba-3 e
  GRU), copiadas sem mudança (adaptador, escolha, nota de validação e membros). Só os caminhos dos artefatos são
  reescritos, relativos à pasta da seleção nova (normalmente a mesma `resultados/`), e os SHA-256 têm de ser os da
  original. A original é lida por `load_frozen_selection(check_code=True)`;
- as famílias extras desta fase, cada uma de uma pasta de `experimento_pos_teste.py` (`entrada_familia` de
  `selecao-validacao.json`, adaptador "redes_pos_teste:load_member"), com os nomes do adendo:
      mamba1        modo `busca`, família mamba1
      mamba3_taxa   modo `extensao`, família mamba3 (extensão única de borda)
      gru_taxa      modo `extensao`, família gru
      mamba3_600ep  modo `longo`, família mamba3
      gru_600ep     modo `longo`, família gru
  Exige: `entrada_familia` não nula; natureza pós-teste (plano no formato `tcc-ssm/execucao-neural-pos-teste/v1`);
  os mesmos dados de desenvolvimento e configuração (SHA-256) da seleção original; treino com todas as trajetórias;
  código de treino igual ao atual (o que só avalia fica anotado); execução sem `--smoke` (a não ser com
  `--permitir-smoke`, só para testes). Numa extensão, a base tem de ser a busca da família original (mesma escolha)
  e, se a escolha NÃO mudou, não há família extra: isso fica nas notas, com os checkpoints conferidos contra os da
  família original (que já está na seleção);
- o melhor tradicional da original, `h3` nulo (o H3 é só o da seleção original), as comparações descritivas que
  `teste_novo_pos_teste.py ler` calcula (cada rede contra o melhor tradicional e os pares de redes) e as notas.

Antes de gravar: todos os membros de todas as famílias são reconstruídos pelos adaptadores, com o `codigo_sha256`
que vai ser gravado (determinismo de `treino_neural_v2.configure_determinism`, como na leitura). Nas famílias
extras, a ESCOLHA da configuração é a da busca (`selecao-validacao.json` da execução, como foi treinada), mas a
nota de validação gravada (por semente e média) é RECALCULADA aqui, na máquina que congela, reavaliando os
checkpoints na validação (`protocolo_v2.validation_score`): a leitura do teste novo reconfere as notas com
tolerância relativa de 1e-6 (`avaliar_teste_final.rehearse`) e GPUs diferentes (o Mamba-1 treina no Colab, o resto
no PC) não dão resultado idêntico. Ao lado ficam a nota da busca, a diferença relativa (com aviso acima de 1e-6) e a
máquina de treino de cada membro (`treino.json`). Divergência na validação recalculada impede o congelamento. O
dispositivo das redes é o de `TCC_DEVICE` (ou `cuda`, se houver): a leitura do teste novo tem de usar o mesmo
dispositivo do congelamento. `codigo_sha256`: as chaves da seleção original, os arquivos desta fase
(`mamba1_referencia.py`, `redes_pos_teste.py`, `experimento_pos_teste.py`, este arquivo e
`teste_novo_pos_teste.py`) e o código declarado pelas execuções extras (nos cenários reais, já contido nos
anteriores). Recusa sobrescrever. `--ensaio` faz tudo, menos gravar.

Uso (a partir da raiz do repositório, com PYTHONUTF8=1 e o TCC_DEVICE das execuções):

    .venv\\Scripts\\python.exe experimentos/congelar_pos_teste.py --selecao-original resultados/e006-selecao-v1.json
        --extra mamba1=resultados/e006-mamba1-v1 [--extra gru_taxa=resultados/e006-gru-taxa-v1 ...]
        --saida resultados/e006-selecao-pos-teste-v1.json [--ensaio]
"""
from __future__ import annotations

# Antes de qualquer import do torch: `teste_novo_pos_teste` importa `avaliar_teste_final`, que define
# CUBLAS_WORKSPACE_CONFIG ao ser importado.
import teste_novo_pos_teste as tnp  # noqa: I001
import avaliar_teste_final as av  # noqa: E402

import argparse  # noqa: E402
import copy  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import experimento_pos_teste as ept  # noqa: E402  (formatos e natureza do executor pós-teste)
import redes_pos_teste as redes  # noqa: E402
from experimento_neural_v2 import family_entry  # noqa: E402
from protocolo_v2 import (DEVELOPMENT_FILE, ROOT, TEST_FILE, build_members, evaluation_settings,  # noqa: E402
                          freeze_selection, load_frozen_selection, now_iso, read_json, relative_path,
                          sha256_file, validation_score)

THIS_FILE = "experimentos/congelar_pos_teste.py"
ADDENDUM = "planejamento/adendo-pos-teste-2026-12-02.md"
NATURE = "exploratória pós-teste; não muda H1–H3"
ORIGINAL_FAMILIES = tnp.ORIGINAL_FAMILIES
# Famílias extras (adendo, seção 4.3): nome → (família da rede, modo de experimento_pos_teste.py). A ordem é a da
# seleção gravada (e a das diferenças entre redes na leitura).
EXTRAS = {"mamba1": ("mamba1", "busca"), "mamba3_taxa": ("mamba3", "extensao"), "gru_taxa": ("gru", "extensao"),
          "mamba3_600ep": ("mamba3", "longo"), "gru_600ep": ("gru", "longo")}
POST_TEST_CODE = ("experimentos/mamba1_referencia.py", "experimentos/redes_pos_teste.py",
                  "experimentos/experimento_pos_teste.py", THIS_FILE, "experimentos/teste_novo_pos_teste.py")
# Código que não participa do ajuste nem da escolha: se mudou depois de uma execução extra, fica anotado (como em
# `congelar_selecao_v2.EVALUATION_ONLY_CODE`).
EVALUATION_ONLY_CODE = ("experimentos/avaliar_teste_final.py", "experimentos/congelar_selecao_v2.py",
                        "experimentos/teste_novo_pos_teste.py", THIS_FILE)
RELATIVE_TOLERANCE = av.REHEARSAL_RELATIVE_TOLERANCE
USAGE_RULE = ("Seleção pós-teste do adendo de 02/12/2026 (planejamento/adendo-pos-teste-2026-12-02.md, seção 4.3). "
              "Exploratória: não muda H1, H2 nem H3. Nunca usada para ler o teste final antigo (teste-final/ do "
              "cenário, lido uma única vez em 29/11/2026). Só para os testes novos (teste_novo_pos_teste.py ler); no "
              "E007, que não tem teste novo (decisão 6 do adendo), só para registrar as notas de validação.")


# ---------------------------------------------------------------------------------------------------
# Argumentos

def parse_extras(values):
    """['nome=pasta', ...] -> {nome: Path}, na ordem de EXTRAS. Recusa nome fora do adendo e nome repetido."""
    extras = {}
    for value in values or []:
        name, separator, path = str(value).partition("=")
        name = name.strip()
        if not separator or not name or not path.strip():
            raise ValueError(f"Extra inválido: {value!r} (use nome=pasta, ex. mamba1=resultados/e006-mamba1-v1).")
        if name in ORIGINAL_FAMILIES:
            raise ValueError(f"{name} é uma das sete famílias originais: não é sobrescrita por uma família extra.")
        if name not in EXTRAS:
            raise ValueError(f"Família extra desconhecida: {name!r}. Aceitas: {', '.join(EXTRAS)}.")
        if name in extras:
            raise ValueError(f"Família extra repetida: {name}.")
        extras[name] = Path(path.strip())
    return {name: extras[name] for name in EXTRAS if name in extras}


# ---------------------------------------------------------------------------------------------------
# Famílias

def frozen_like(entry):
    """Membros no formato de depois de `freeze_selection` ({rótulo: {"caminho": ...}}), para os adaptadores."""
    return {**entry, "membros": [{"semente": m.get("semente"),
                                  "artefatos": {label: {"caminho": path} for label, path in
                                                m.get("artefatos", {}).items()}} for m in entry["membros"]]}


def copy_original_families(original, original_path, selection_dir):
    """As famílias da seleção original, sem mudança, com os caminhos relativos à pasta da seleção nova.

    Devolve (famílias para `freeze_selection`, {(família, índice do membro, rótulo): SHA-256 da original})."""
    original_dir = Path(original_path).parent
    families, expected = {}, {}
    for name, entry in original["familias"].items():
        copied = copy.deepcopy(entry)
        members = []
        for index, member in enumerate(entry["membros"]):
            artifacts = {}
            for label, artifact in member["artefatos"].items():
                source = (original_dir / artifact["caminho"]).resolve()
                if sha256_file(source) != artifact["sha256"]:
                    raise ValueError(f"Artefato alterado depois do congelamento original: {name}/{label} ({source}).")
                artifacts[label] = relative_path(source, selection_dir)
                expected[(name, index, label)] = artifact["sha256"]
            members.append({"semente": member.get("semente"), "artefatos": artifacts})
        copied["membros"] = members
        families[name] = copied
    return families, expected


def check_run_code(recorded, code_root, origin, notes):
    """O código registrado pela execução extra precisa ser o atual (fora o que só avalia, que fica anotado)."""
    changed = sorted(f for f, digest in recorded.items()
                     if not (Path(code_root) / f).is_file() or sha256_file(Path(code_root) / f) != digest)
    blocking = [f for f in changed if f not in EVALUATION_ONLY_CODE]
    if blocking:
        raise ValueError(f"{origin}: código alterado depois da execução: {', '.join(blocking)}. Rode a execução de "
                         "novo (pasta nova) antes de congelar.")
    if changed:
        notes.setdefault("codigo_de_avaliacao_alterado_depois_da_execucao", {})[origin] = changed
    return changed


def extra_run(name, run_dir, original, original_families, selection_dir, train_episodes, allow_smoke, code_root,
              notes):
    """Lê e confere uma execução extra. Devolve (entrada de família ou None, registro da execução, código declarado).

    None: extensão em que a escolha não mudou (a família original já está na seleção)."""
    family, mode = EXTRAS[name]
    run_dir = Path(run_dir).resolve()
    label = f"{name} ({run_dir})"
    for required in ("plano.json", "selecao-validacao.json"):
        if not (run_dir / required).is_file():
            raise FileNotFoundError(f"{label}: falta {required}; a execução não terminou ou não é do executor "
                                    "pós-teste.")
    plan, record = read_json(run_dir / "plano.json"), read_json(run_dir / "selecao-validacao.json")
    if plan.get("formato") != ept.PLAN_FORMAT or record.get("formato") != ept.SELECTION_FORMAT:
        raise ValueError(f"{label}: não é uma execução pós-teste (plano no formato {ept.PLAN_FORMAT!r}, seleção de "
                         f"validação no formato {ept.SELECTION_FORMAT!r}); encontrei {plan.get('formato')!r} e "
                         f"{record.get('formato')!r}.")
    if plan.get("natureza") != ept.NATURE or record.get("natureza") != ept.NATURE:
        raise ValueError(f"{label}: natureza {plan.get('natureza')!r}; esperado {ept.NATURE!r}.")
    if plan.get("familia") != family or record.get("familia") != family:
        raise ValueError(f"{label}: execução da família {record.get('familia')!r} (plano: {plan.get('familia')!r}); "
                         f"{name} exige {family!r}.")
    if plan.get("modo") != mode or record.get("modo") != mode:
        raise ValueError(f"{label}: modo {record.get('modo')!r} (plano: {plan.get('modo')!r}); {name} exige "
                         f"{mode!r}.")
    for key in ("desenvolvimento_sha256", "configuracao_sha256"):
        if (plan.get("dados") or {}).get(key) != original["dados"][key]:
            raise ValueError(f"{label}: a execução foi feita com outros dados ({key}) que os da seleção original.")
    if plan.get("trajetorias_treino") is not None:
        raise ValueError(f"{label}: treinada com {plan['trajetorias_treino']} trajetórias; o adendo usa todas.")
    smoke = bool(plan.get("smoke") or record.get("smoke"))
    if smoke and not allow_smoke:
        raise ValueError(f"{label}: execução --smoke (só verifica o fluxo); não serve para congelar.")
    if smoke:
        notes.setdefault("execucoes_smoke", []).append(name)
    if record.get("entrada_familia") is None:
        raise ValueError(f"{label}: `entrada_familia` nula (nenhuma configuração válida); não há família.")
    changed = check_run_code(plan.get("codigo_sha256") or {}, code_root, name, notes)
    entry = family_entry(run_dir, selection_dir)
    if entry.get("adaptador") != redes.ADAPTER_SPEC:
        raise ValueError(f"{label}: adaptador {entry.get('adaptador')!r}; esperado {redes.ADAPTER_SPEC!r}.")
    choice = entry.get("escolha") or {}
    if choice.get("familia") != family or choice.get("natureza") != ept.NATURE:
        raise ValueError(f"{label}: a entrada de família não é de {family} na natureza pós-teste.")
    if choice.get("trajetorias_treino") != train_episodes:
        raise ValueError(f"{label}: entrada treinada com {choice.get('trajetorias_treino')} trajetórias; o cenário "
                         f"tem {train_episodes}.")
    seeds = [m.get("semente") for m in entry["membros"]]
    if None in seeds or len(set(seeds)) != len(seeds):
        raise ValueError(f"{label}: sementes inválidas ou repetidas {seeds}.")
    info = {"execucao": relative_path(run_dir, selection_dir), "familia": family, "modo": mode, "smoke": smoke,
            "plano_sha256": sha256_file(run_dir / "plano.json"),
            "selecao_validacao_sha256": sha256_file(run_dir / "selecao-validacao.json"),
            "escolhida": record.get("escolhida"), "dispositivo_da_execucao": plan.get("dispositivo"),
            "codigo_de_avaliacao_alterado_depois_da_execucao": changed}
    extension = record.get("extensao")
    if extension is not None:
        info["extensao"] = {k: extension.get(k) for k in ("feita", "borda", "taxa_extra", "escolhida_antes",
                                                          "escolhida_depois", "mudou", "motivo",
                                                          "taxa_final_na_borda_da_grade_estendida") if k in extension}
    if mode == "extensao":
        if family not in original_families:
            raise ValueError(f"{label}: extensão de {family}, mas a seleção original não tem a família {family}.")
        frozen_choice = (original_families[family].get("escolha") or {}).get("rotulo")
        base = (plan.get("extensao") or {}).get("base") or {}
        if base.get("escolhida") != frozen_choice or (extension or {}).get("escolhida_antes") != frozen_choice:
            raise ValueError(f"{label}: a base da extensão escolheu {base.get('escolhida')!r} (extensão: "
                             f"{(extension or {}).get('escolhida_antes')!r}); a família {family} da seleção original "
                             f"escolheu {frozen_choice!r}. A extensão tem de ser sobre a busca da seleção original.")
        if not isinstance((extension or {}).get("mudou"), bool):
            raise ValueError(f"{label}: a extensão não registra se a escolha mudou.")
        info["base_da_extensao"] = {k: base.get(k) for k in ("escolhida", "plano_sha256", "selecao_sha256")}
        if not extension["mudou"]:
            check_same_checkpoints(label, entry, original_families[family], selection_dir)
            info["registro"] = (f"a escolha não mudou com a extensão de borda ({extension.get('escolhida_depois')}); "
                                f"a família original `{family}` já está na seleção; não há família extra {name}")
            return None, info, sorted(plan.get("codigo_sha256") or {})
    entry["exploratoria"] = True
    entry["pos_teste"] = {"nome": name, "natureza": NATURE, "adendo": ADDENDUM, "execucao": info["execucao"],
                          "modo": mode}
    return entry, info, sorted(plan.get("codigo_sha256") or {})


def check_same_checkpoints(label, entry, original_entry, selection_dir):
    """Extensão sem mudança: os membros apontam para os checkpoints da família original (mesmo SHA-256)."""
    frozen = {m.get("semente"): m["artefatos"].get("modelo", {}).get("sha256") for m in original_entry["membros"]}
    for member in entry["membros"]:
        digest = sha256_file(Path(selection_dir) / member["artefatos"]["modelo"])
        if frozen.get(member["semente"]) != digest:
            raise ValueError(f"{label}: extensão sem mudança, mas o checkpoint da semente {member['semente']} não é o "
                             "da família original congelada.")


# ---------------------------------------------------------------------------------------------------
# Conferências antes de gravar

def rebuild_all(families, context, code_sha256, code_root):
    """Todos os membros de todas as famílias, pelos adaptadores, com o código que vai ser gravado."""
    built = {}
    for name, entry in families.items():
        try:
            built[name] = build_members(frozen_like(entry), context, code_sha256=code_sha256, code_root=code_root)
        except Exception as error:
            raise RuntimeError(f"{name}: não foi possível reconstruir os membros pelo adaptador "
                               f"{entry.get('adaptador')!r}: {error}. Nada foi gravado.") from error
        if len(built[name]) != len(entry["membros"]):
            raise RuntimeError(f"{name}: {len(built[name])} membros reconstruídos de {len(entry['membros'])}.")
    return built


def devices_of(members):
    return sorted({str(getattr(m, "device", "desconhecido")) for m in members})


def training_machines(entry, selection_dir):
    """Máquina de treino de cada membro, lida do `treino.json` ao lado do checkpoint (o executor original não grava
    `maquina`: fica None). Confere o SHA-256 do checkpoint registrado no treino, quando houver."""
    machines = {}
    for member in entry["membros"]:
        checkpoint = Path(selection_dir) / member["artefatos"]["modelo"]
        record_path = checkpoint.parent / "treino.json"
        if not record_path.is_file():
            raise FileNotFoundError(f"Falta {record_path}: sem ele não há a máquina de treino do membro "
                                    f"{member['semente']}.")
        record = read_json(record_path)
        if record.get("modelo_sha256") not in (None, sha256_file(checkpoint)):
            raise ValueError(f"{checkpoint}: SHA-256 diferente do registrado em {record_path}.")
        machines[str(member["semente"])] = {"maquina": record.get("maquina"), "dispositivo": record.get("dispositivo"),
                                            "concluido_em": record.get("concluido_em")}
    return machines


def rescore_extra(name, entry, members, development, settings, selection_dir, freezing):
    """Recalcula, na máquina que congela, a nota de validação de uma família extra e a grava na entrada.

    A escolha da configuração continua a da busca (`selecao-validacao.json` da execução, como foi treinada); a nota
    gravada é a recalculada aqui (por semente e média), porque a leitura do teste novo a reconfere com tolerância
    relativa de 1e-6 e GPUs diferentes (Colab e PC, por exemplo) não dão resultado idêntico. A nota da busca, a
    diferença relativa e a máquina de treino de cada membro ficam ao lado. Divergência na validação recalculada
    impede o congelamento. Devolve o registro da conferência (com avisos, se a diferença passar da tolerância)."""
    search = copy.deepcopy(entry.get("nota_validacao") or {})
    if search.get("rmse_trajetoria_m") is None or search.get("descartada"):
        raise ValueError(f"{name}: nota de validação da busca nula ou família descartada; não há o que congelar.")
    result = validation_score(members, development, settings)
    if result["discarded"] or result["score"] is None:
        raise RuntimeError(f"{name}: divergência na validação recalculada no congelamento ({result['reason']}). Nada "
                           "foi gravado.")
    seeds = [str(m["semente"]) for m in entry["membros"]]
    recomputed = {seed: item["rmse_trajectory_m"] for seed, item in zip(seeds, result["members"])}
    search_per_seed = search.get("por_semente") or {}
    differences = {seed: av.relative_difference(recomputed[seed], search_per_seed.get(seed)) for seed in seeds}
    mean_difference = av.relative_difference(result["score"], search["rmse_trajetoria_m"])
    machines = training_machines(entry, selection_dir)
    entry["nota_validacao"] = {
        "rmse_trajetoria_m": result["score"], "horizonte_passos": result["horizon_steps"],
        "criterio": ("média, entre as sementes, do RMSE da trajetória de 50 passos na validação, no melhor ponto; "
                     "recalculada no congelamento da seleção pós-teste, na máquina que congela, reavaliando os "
                     "checkpoints (a escolha da configuração é a da busca)"),
        "por_semente": recomputed, "recalculada_no_congelamento": True,
        "maquina_do_congelamento": freezing["maquina"], "dispositivo_do_congelamento": devices_of(members),
        "nota_da_busca_m": search["rmse_trajetoria_m"], "por_semente_da_busca": search_per_seed,
        "diferenca_relativa_congelamento_busca": mean_difference,
        "diferenca_relativa_congelamento_busca_por_semente": differences,
        "registrado_no_treino": search.get("registrado_no_treino"),
        "nota_etapa_1_sementes_1_2": search.get("nota_etapa_1_sementes_1_2"),
        "maquina_de_treino_por_semente": machines, "descartada": False, "nota_validacao_da_busca": search}
    notices = [f"semente {seed}: diferença relativa {'indefinida' if d is None else f'{d:.2e}'} entre a nota "
               "recalculada (congelada) e a da busca" for seed, d in differences.items()
               if d is None or d > RELATIVE_TOLERANCE]
    return {"nota_da_busca_m": search["rmse_trajetoria_m"], "nota_congelada_m": result["score"],
            "diferenca_relativa": mean_difference, "por_semente": {
                seed: {"congelada_m": recomputed[seed], "busca_m": search_per_seed.get(seed),
                       "diferenca_relativa": differences[seed]} for seed in seeds},
            "dispositivo": devices_of(members), "tolerancia_relativa_de_referencia": RELATIVE_TOLERANCE,
            "avisos": notices}


# ---------------------------------------------------------------------------------------------------
# Montagem

def build_post_test_selection(original_path, extras, output_path, rehearsal_only=False, allow_smoke=False,
                              code_root=ROOT, threads=av.TORCH_THREADS):
    """Monta, confere e grava a seleção pós-teste. Com `rehearsal_only`, faz tudo, menos gravar.

    extras: {nome: pasta de execução de experimento_pos_teste.py}. Devolve a seleção gravada ou, no ensaio, o que
    seria gravado (com `"ensaio": True`)."""
    original_path, output_path = Path(original_path).resolve(), Path(output_path)
    if output_path.exists():
        raise FileExistsError(f"{output_path} já existe. Uma seleção congelada não é sobrescrita; grave outra versão.")
    if output_path.suffix.lower() != ".json":
        raise ValueError(f"A seleção pós-teste é um arquivo .json; recebi {output_path}.")
    selection_dir = output_path.parent.resolve()
    extras = parse_extras([f"{name}={path}" for name, path in (extras or {}).items()])
    original = load_frozen_selection(original_path, code_root=code_root, check_code=True)
    clash = sorted(set(extras) & set(original["familias"]))
    if clash:
        raise ValueError(f"A seleção original já tem as famílias {clash}; uma família não é sobrescrita.")
    data_dir, development, manifest, config = tnp.original_scenario(original, original_path, code_root)
    current = {"desenvolvimento_sha256": manifest["arquivos_sha256"][DEVELOPMENT_FILE],
               "teste_final_sha256": manifest["arquivos_sha256"][TEST_FILE],  # só o valor do manifesto
               "configuracao_sha256": manifest["configuracao_sha256"]}
    changed_data = [key for key, value in current.items() if original["dados"].get(key) != value]
    if changed_data:
        raise ValueError(f"O manifesto dos dados não corresponde à seleção original ({', '.join(changed_data)}).")
    settings = evaluation_settings(config)
    train_episodes = len(development["treino_u"])

    families, expected = copy_original_families(original, original_path, selection_dir)
    notes = {"tipo": "seleção pós-teste (adendo de 02/12/2026, seção 4.3)", "natureza": NATURE,
             "exploratoria": True, "uso": USAGE_RULE, "adendo": ADDENDUM,
             "selecao_original": {"arquivo": relative_path(original_path, selection_dir),
                                  "sha256": sha256_file(original_path), "criada_em": original.get("criada_em"),
                                  "h3": original.get("h3"), "comparacoes": original.get("comparacoes")},
             "familias_originais": {
                 "nomes": list(original["familias"]),
                 "ausentes_entre_as_sete": [n for n in ORIGINAL_FAMILIES if n not in original["familias"]],
                 "regra": "copiadas da seleção original sem mudança (adaptador, escolha, nota de validação e "
                          "membros); só os caminhos dos artefatos foram reescritos, relativos à pasta desta seleção, "
                          "e os SHA-256 conferem com os da original"},
             "familias_extras": {}, "extensoes_sem_mudanca": {},
             "melhor_tradicional": "o da seleção original (adendo, seção 4.3)",
             "h3": "nulo: a especificação do H3 é só a da seleção original; a replicação descritiva da leitura do "
                   "teste novo usa a especificação pré-registrada do cenário",
             "comparacoes": "descritivas, nenhuma pré-registrada: cada rede contra o melhor tradicional congelado e "
                            "os pares de redes, as que teste_novo_pos_teste.py ler calcula"}
    declared_code = set()
    for name, run_dir in extras.items():
        entry, info, code = extra_run(name, run_dir, original, original["familias"], selection_dir, train_episodes,
                                      allow_smoke, code_root, notes)
        declared_code |= set(code)
        if entry is None:
            notes["extensoes_sem_mudanca"][name] = info
        else:
            families[name] = entry
            notes["familias_extras"][name] = info

    code_files = sorted(set(original["codigo_sha256"]) | set(POST_TEST_CODE) | declared_code)
    absent = [f for f in code_files if not (Path(code_root) / f).is_file()]
    if absent:
        raise FileNotFoundError("Arquivos de código ausentes: " + ", ".join(absent))
    code_sha256 = {f: sha256_file(Path(code_root) / f) for f in code_files}
    drifted = [f for f, digest in original["codigo_sha256"].items() if code_sha256[f] != digest]
    if drifted:  # load_frozen_selection(check_code=True) já recusaria; conferido de novo antes de gravar
        raise ValueError("Código da seleção original alterado: " + ", ".join(drifted))

    # Reconstrução de todos os membros (determinismo da leitura) e notas das famílias extras.
    provisional = {"familias": families, "melhor_tradicional": original["melhor_tradicional"]}
    configured = tnp.prepare_determinism(provisional, threads)
    context = {"selection_dir": selection_dir, "development": development, "config": config}
    built = rebuild_all(families, context, code_sha256, code_root)
    networks = tnp.network_families(provisional)
    network_devices = sorted({d for name in networks for d in devices_of(built[name])})
    freezing = {"maquina": ept.machine_info(network_devices[0] if len(network_devices) == 1 else None)
                if networks else None}
    for name in notes["familias_extras"]:
        notes["familias_extras"][name]["nota_validacao"] = rescore_extra(
            name, families[name], built[name], development, settings, selection_dir, freezing)
    notices = [f"{name}: {text}" for name, info in notes["familias_extras"].items()
               for text in info["nota_validacao"]["avisos"]]
    if len(network_devices) > 1:
        notices.append(f"redes reconstruídas em dispositivos diferentes: {network_devices}")
    notes["conferencia_antes_de_gravar"] = {
        "data": now_iso(), "membros_reconstruidos": {name: len(members) for name, members in built.items()},
        "papeis": {name: tnp.family_role(name, entry) for name, entry in families.items()},
        "dispositivo_das_redes": {name: devices_of(built[name]) for name in networks},
        "TCC_DEVICE": os.environ.get("TCC_DEVICE"), "configure_determinism_chamado": bool(configured),
        "threads": threads if configured else None, "maquina_do_congelamento": freezing["maquina"],
        "notas_das_familias_extras": ("recalculadas aqui, na máquina que congela, reavaliando os checkpoints na "
                                      "validação (a escolha é a da busca); a nota da busca, a diferença relativa e a "
                                      "máquina de treino de cada membro ficam em nota_validacao"),
        "notas_das_familias_originais": "copiadas da seleção original; reconferidas na leitura do teste novo",
        "regra_da_leitura": ("teste_novo_pos_teste.py ler reconfere todas as notas com tolerância relativa de "
                             f"{RELATIVE_TOLERANCE:g}: rode a leitura com o mesmo TCC_DEVICE deste congelamento"),
        "avisos": notices}
    notes["notas_da_selecao_original"] = original.get("notas")
    comparisons = tnp.comparison_pairs(provisional)
    if rehearsal_only:
        return {"ensaio": True, "saida": str(output_path), "cenario": original["cenario"],
                "dados": {"diretorio": relative_path(data_dir, selection_dir), **current}, "familias": families,
                "melhor_tradicional": original["melhor_tradicional"], "comparacoes": [list(p) for p in comparisons],
                "h3": None, "codigo_sha256": code_sha256, "notas": notes}

    selection = freeze_selection(output_path, scenario=original["cenario"], data_dir=data_dir, families=families,
                                 best_traditional=original["melhor_tradicional"], comparisons=comparisons, h3=None,
                                 code_files=code_files, code_root=code_root, notes=notes)
    reloaded = load_frozen_selection(output_path, code_root=code_root, check_code=True)
    differences = [f"{name}/{label}" for (name, index, label), digest in expected.items()
                   if reloaded["familias"][name]["membros"][index]["artefatos"][label]["sha256"] != digest]
    if differences or reloaded["dados"] != {**current, "diretorio": reloaded["dados"]["diretorio"]}:
        raise RuntimeError(f"A seleção gravada em {output_path} não confere com a original (artefatos "
                           f"{differences or 'iguais'}; dados {reloaded['dados']}). Não a use.")
    return selection


# ---------------------------------------------------------------------------------------------------
# Comando

def summary_lines(selection, output_path, rehearsal_only):
    notes = selection["notas"]
    lines = [f"{'Ensaio (nada gravado)' if rehearsal_only else 'Seleção pós-teste congelada'}: "
             f"{Path(output_path).resolve()}",
             f"Cenário {selection['cenario']}; melhor tradicional {selection['melhor_tradicional']}; h3 nulo.",
             "Famílias originais copiadas e reconstruídas: " + ", ".join(
                 f"{n} ({len(selection['familias'][n]['membros'])})" for n in notes["familias_originais"]["nomes"])]
    for name, info in notes["familias_extras"].items():
        check = info["nota_validacao"]
        lines.append(f"Extra {name}: {info['escolhida']} de {info['execucao']}; nota congelada (recalculada) "
                     f"{check['nota_congelada_m']:.6e}; nota da busca {check['nota_da_busca_m']:.6e}; diferença "
                     f"relativa {check['diferenca_relativa']:.1e}; {check['dispositivo']}")
    for name, info in notes["extensoes_sem_mudanca"].items():
        lines.append(f"{name}: {info['registro']} (de {info['execucao']}).")
    check = notes["conferencia_antes_de_gravar"]
    lines.append(f"Redes reconstruídas em {check['dispositivo_das_redes']} (TCC_DEVICE = {check['TCC_DEVICE']!r}); a "
                 "leitura do teste novo tem de usar o mesmo dispositivo.")
    lines += [f"Aviso: {text}" for text in check["avisos"]]
    lines.append(f"Código com hash: {len(selection['codigo_sha256'])} arquivos.")
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--selecao-original", type=Path, required=True,
                        help="seleção congelada original do cenário (resultados/e00N-selecao-v1.json)")
    parser.add_argument("--extra", action="append", default=[], metavar="NOME=PASTA",
                        help=f"execução de experimento_pos_teste.py; nomes: {', '.join(EXTRAS)} (repetível)")
    parser.add_argument("--saida", type=Path, required=True,
                        help="arquivo novo da seleção pós-teste (resultados/e00N-selecao-pos-teste-v1.json)")
    parser.add_argument("--ensaio", action="store_true", help="faz todas as conferências e não grava nada")
    parser.add_argument("--permitir-smoke", action="store_true", help="aceita execuções --smoke (só para testes)")
    parser.add_argument("--threads", type=int, default=av.TORCH_THREADS, help="threads do torch na conferência")
    args = parser.parse_args(argv)
    selection = build_post_test_selection(args.selecao_original, parse_extras(args.extra), args.saida,
                                          rehearsal_only=args.ensaio, allow_smoke=args.permitir_smoke,
                                          threads=args.threads)
    print("\n".join(summary_lines(selection, args.saida, args.ensaio)))
    return selection


if __name__ == "__main__":
    main()
    sys.exit(0)
