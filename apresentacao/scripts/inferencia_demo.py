"""Trajetória de demonstração e previsão deslizante dos modelos congelados, para a animação da apresentação.

DEMONSTRAÇÃO, FORA DAS MÉTRICAS: nada aqui entra em H1–H3 nem nas tabelas do relatório. O script

1. carrega a seleção congelada pós-teste do cenário (`load_frozen_selection`, com conferência do código) e
   reconstrói todos os membros (`build_members`), como a leitura dos testes novos faz;
2. repete o ensaio na validação (`rehearse`): cada membro tem de reproduzir a nota de validação congelada, senão
   o script para (garante que os modelos carregados são os congelados);
3. gera uma trajetória NOVA com a configuração original do cenário e uma semente própria (diferente da original
   e da do teste novo) e fica só com a primeira trajetória gerada (regra fixa, sem olhar resultado);
4. roda só inferência: em cada instante (origem a cada passo, e não a cada 16), cada modelo recebe as 256
   medições anteriores e a força futura e projeta os 50 passos seguintes, pelo mesmo `simulate_test` da leitura;
5. grava as previsões cruas em `<saida>/inferencia-demo-<cenario>.npz` e os dados da página em
   `<saida>/dados-<cenario>-demo.js`.

Não abre `teste-final/` nem `*-teste-novo-dados-v1/`, não treina e não escolhe nada. A semente de cada rede
exibida e o RMSE oficial vêm de `dados-<cenario>.js` (gerado por `dados_animacao.py` a partir do `simulacoes.npz`).

Uso (a partir da pasta `tcc-ssm`, com o mesmo dispositivo do congelamento):

    PYTHONUTF8=1 TCC_DEVICE=cuda OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 .venv/Scripts/python.exe \
        apresentacao/scripts/inferencia_demo.py resultados/e008a-selecao-pos-teste-v1.json apresentacao/animacao 20261206
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "experimentos"))

import avaliar_teste_final as av  # noqa: E402
import teste_novo_pos_teste as tp  # noqa: E402

KNOWN_TEST_SEEDS = (20261203,)  # semente dos testes novos (resumo.md das leituras)
FAMILIES = ("mamba3", "gru", "narx_se", "frols", "narx_completo", "arx", "mamba1")
SCALE = 1e-4  # resolução das previsões na página: 0,1 mm, em inteiros de 16 bits


def encode(array):
    q = np.round(np.asarray(array, dtype=np.float64) / SCALE)
    if np.abs(q).max() > 32767:
        raise SystemExit("Previsão fora da faixa de 16 bits; aumente SCALE.")
    return base64.b64encode(q.astype("<i2").tobytes()).decode("ascii")


def pooled_rmse(prediction, target):
    return float(np.sqrt(np.mean((prediction - target) ** 2)))


def main(argv):
    if len(argv) != 4:
        raise SystemExit(__doc__)
    selection_path, out, seed = Path(argv[1]).resolve(), Path(argv[2]).resolve(), int(argv[3])
    for part in ("teste-final", "teste-novo-dados", "dados-externos"):
        if part in str(out).replace("\\", "/"):
            raise SystemExit(f"Saída recusada ({part}).")
    if seed in KNOWN_TEST_SEEDS:
        raise SystemExit("A semente da demonstração não pode ser a de um teste novo.")

    selection = tp.load_frozen_selection(selection_path, code_root=tp.ROOT, check_code=True)
    scenario = selection["cenario"]
    _, development, _, config = tp.original_scenario(selection, selection_path, tp.ROOT)
    tp.check_seed(seed, config["seed"])
    settings = tp.evaluation_settings(config)
    official_path = out / f"dados-{scenario.lower()}.js"
    official = json.loads(official_path.read_text(encoding="utf-8").split("] = ", 1)[1].rstrip().rstrip(";"))
    official = official["modos"]["protocolo"]["familias"]

    configured = tp.prepare_determinism(selection, av.TORCH_THREADS)
    context = {"selection_dir": selection_path.parent, "development": development, "config": config}
    families = {name: tp.build_members(selection["familias"][name], context, code_sha256=selection["codigo_sha256"],
                                       code_root=tp.ROOT) for name in FAMILIES}
    rehearsal = tp.rehearse(families, {"familias": {n: selection["familias"][n] for n in FAMILIES}}, development,
                            settings, config, None)
    runtime = tp.runtime_state(selection, families, configured)
    print(f"{scenario}: {sum(len(m) for m in families.values())} membros reconstruídos; ensaio na validação conferiu.")

    demo_config = tp.new_test_config(config, seed, {"natureza": "demonstração para a animação; fora das métricas"})
    plant = tp.PLANTS[demo_config["plant"]["model"]](demo_config)
    excitation = tp.EXCITATIONS[demo_config["excitation"]["type"]]
    data, states, _ = tp.generate_dataset(plant, excitation, demo_config)
    u, y, clean = (data[f"teste_final_{k}"][:1] for k in ("u", "y", "y_limpo"))
    x = states["teste_final_x"][:1]
    del data, states  # as demais trajetórias da semente nova são descartadas sem gravar

    demo_settings = {**settings, "origin_stride": 1}
    simulations = av.simulate_test(families, u, y, demo_settings, None)
    origins = simulations[FAMILIES[0]]["origins"]
    horizon = max(settings["horizons"])
    target = tp.rollout_targets(y, origins, horizon)
    target_clean = tp.rollout_targets(clean, origins, horizon)

    arrays = {"u": u[0], "y": y[0], "y_limpo": clean[0], "x": x[0], "origens": np.asarray(origins, dtype=np.int64)}
    page, report = {}, []
    for name in FAMILIES:
        members = simulations[name]["members"]
        stack = np.stack([np.asarray(m["prediction"], dtype=np.float64) for m in members])
        if not np.isfinite(stack).all():
            raise SystemExit(f"{name}: previsão não finita na demonstração.")
        for k, member in enumerate(stack, start=1):
            arrays[f"previsoes__{name}__m{k}"] = member
        if len(members) != official[name]["membros"]:
            raise SystemExit(f"{name}: número de membros diferente do da leitura dos testes novos.")
        chosen = official[name]["membro"] - 1  # a mesma semente exibida com os dados do teste novo
        entry = {"membro": chosen + 1, "membros": len(members), "previsao": encode(stack[chosen]),
                 "rmse": {"teste_medicao": official[name]["rmse"]["teste_medicao"],
                          "demo_medicao": float(np.mean([pooled_rmse(m, target) for m in stack])),
                          "demo_sem_ruido": float(np.mean([pooled_rmse(m, target_clean) for m in stack]))}}
        if len(members) > 1:
            entry["min"], entry["max"] = encode(stack.min(axis=0)), encode(stack.max(axis=0))
        page[name] = entry
        report.append(f"  {name:14s} membro {chosen + 1}  RMSE na demonstração {entry['rmse']['demo_medicao']:.4e} "
                      f"(teste novo inteiro: {entry['rmse']['teste_medicao']:.4e})")

    out.mkdir(parents=True, exist_ok=True)
    meta = {"formato": "tcc-ssm/demonstracao-animacao/v1", "natureza": "demonstração para a animação; fora das métricas",
            "criado_em": tp.now_iso(), "cenario": scenario, "semente": seed, "semente_original": config["seed"],
            "selecao": selection_path.name, "selecao_sha256": tp.sha256_file(selection_path),
            "trajetoria": "primeira trajetória do bloco teste_final gerado com a semente da demonstração",
            "settings": demo_settings, "ensaio_na_validacao": tp.json_safe(rehearsal),
            "ambiente": tp.json_safe(runtime), "membros": {n: page[n]["membros"] for n in FAMILIES}}
    npz = out / f"inferencia-demo-{scenario.lower()}.npz"
    np.savez_compressed(npz, metadados=np.array(json.dumps(meta, ensure_ascii=False)), **arrays)

    scene = {"cenario": scenario, "natureza": meta["natureza"], "semente": seed, "criado_em": meta["criado_em"],
             "gerado_por": "apresentacao/scripts/inferencia_demo.py", "inferencia_sha256": tp.sha256_file(npz),
             "ts": config["plant"]["sample_time"], "planta": config["plant"],
             "ruido_medicao": config["data"]["measurement_noise_std"], "historico": settings["history"],
             "horizonte": int(horizon), "origens": [int(origins[0]), int(origins[-1])], "escala": SCALE,
             "u": np.round(u[0], 5).tolist(), "y": np.round(y[0], 5).tolist(), "y_limpo": np.round(clean[0], 5).tolist(),
             "familias": page}
    js = out / f"dados-{scenario.lower()}-demo.js"
    js.write_text("window.CENAS = window.CENAS || {};\n"
                  f"window.CENAS[{json.dumps(scenario + '-demo')}] = "
                  f"{json.dumps(scene, ensure_ascii=False, separators=(',', ':'))};\n", encoding="utf-8")
    print(f"{len(origins)} origens ({origins[0]} a {origins[-1]}), horizonte {horizon}; {npz.name} "
          f"({npz.stat().st_size / 1e6:.1f} MB), {js.name} ({js.stat().st_size / 1e6:.1f} MB)")
    print("\n".join(report))


if __name__ == "__main__":
    main(sys.argv)
