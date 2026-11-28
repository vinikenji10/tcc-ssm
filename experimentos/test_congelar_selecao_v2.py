"""Ponta a ponta com dados sintéticos pequenos: executores (tradicionais em --smoke; redes mínimas no formato de
saída de `experimento_neural_v2.py`), `congelar_selecao_v2.py` e `avaliar_teste_final.py`, num cenário simulado
(E006, com as famílias extras do E009) e num cenário no formato do Silverbox (E007, camadas A e B).

As redes mínimas são um ARX por semente, atrás de um adaptador deste módulo; servem para não depender do torch nem
dos executores neurais em edição. `LongNeuralChecks` roda os executores neurais de verdade em --smoke, na CPU; é
longo (cerca de 3 min) e só roda com TCC_TESTES_LONGOS=1.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import avaliar_teste_final
import congelar_selecao_v2 as cs
import experimento_tradicionais_v2 as et
from experimento_linear import ARX, fit_arx, normalization_from_training
from protocolo_v2 import (DATA_FORMAT, DEFAULT_CODE_FILES, DEVELOPMENT_FILE, MANIFEST_FILE, ROOT, TEST_DIR,
                          TEST_FILE, USAGE_LOG, StepModelAdapter, aprbs, arrays_sha256, artifact_path,
                          build_members, duffing_plant, generate_dataset, load_development, load_frozen_selection,
                          now_iso, read_json, save_dataset, sha256_file, sha256_text, validation_score,
                          evaluation_settings, write_json)

HERE = Path(__file__).resolve().parent
THIS_MODULE = "experimentos/test_congelar_selecao_v2.py"
FAKE_CODE = sorted(set(DEFAULT_CODE_FILES) | {THIS_MODULE})
SEEDS = [1, 2, 3, 4, 5]


def quiet(*args):
    pass


# ---------------------------------------------------------------------------------------------------
# Rede mínima: adaptador e execução falsa no formato de experimento_neural_v2.py

def load_minimal_network(entry, member, context):
    """Adaptador "test_congelar_selecao_v2:load_minimal_network": um ARX gravado por semente."""
    spec = read_json(artifact_path(member, "modelo", context))
    model = StepModelAdapter(ARX(spec["output_order"], spec["input_order"], spec["coefficients"]))
    model.name = f"{entry['escolha']['familia']} mínima (semente {member['semente']})"
    return model


class ShortOnly:
    """Rede que só simula horizontes curtos: o ensaio da camada A (K longo) precisa pegá-la antes do teste."""

    def __init__(self, model):
        self.model, self.name, self.parameters = model, model.name, model.parameters

    def simulate(self, y_past, u_past, u_future):
        if u_future.shape[1] > 60:
            raise RuntimeError("horizonte longo não suportado")
        return self.model.simulate(y_past, u_past, u_future)


def load_short_only_network(entry, member, context):
    """Adaptador "test_congelar_selecao_v2:load_short_only_network"."""
    return ShortOnly(load_minimal_network(entry, member, context))


def refreeze(source_path, target_path, **changes):
    """Recongela, por `freeze_selection` direto (sem o congelador), uma seleção com campos trocados."""
    from protocolo_v2 import freeze_selection
    selection = read_json(source_path)
    families = json.loads(json.dumps(selection["familias"]))
    for entry in families.values():
        for member in entry["membros"]:
            member["artefatos"] = {k: v["caminho"] for k, v in member["artefatos"].items()}
    data_dir = (Path(source_path).parent / selection["dados"]["diretorio"]).resolve()
    args = {"scenario": selection["cenario"], "data_dir": data_dir, "families": families,
            "best_traditional": selection["melhor_tradicional"],
            "comparisons": [tuple(p) for p in selection["comparacoes"]], "h3": selection["h3"],
            "code_files": sorted(selection["codigo_sha256"]), **changes}
    return freeze_selection(target_path, **args)


def fake_network_run(run_dir, family, data_dir, seeds=SEEDS, train_episodes=None, mode="busca", smoke=False,
                     adapter="test_congelar_selecao_v2:load_minimal_network"):
    """Pasta com selecao-validacao.json, plano.json e artefatos, como a de `experimento_neural_v2.py`."""
    run_dir = Path(run_dir)
    development, manifest = load_development(data_dir)
    n = train_episodes or len(development["treino_u"])
    base = fit_arx(development["treino_u"][:n], development["treino_y"][:n], 2, 2)
    settings = evaluation_settings(json.loads((Path(data_dir) / "config.json").read_bytes()))
    members, scores = [], []
    for seed in seeds:
        path = f"treinos/semente{seed}/modelo.json"
        (run_dir / path).parent.mkdir(parents=True)
        model = ARX(2, 2, base.coefficients * (1 + 1e-4 * seed))
        write_json(run_dir / path, model.to_dict())
        scores.append(validation_score([StepModelAdapter(model)], development, settings)["score"])
        members.append({"semente": seed, "artefatos": {"modelo": path}})
    entry = {"adaptador": adapter,
             "escolha": {"familia": family, "rotulo": "minima", "trajetorias_treino": n, "sementes": list(seeds)},
             "nota_validacao": {"rmse_trajetoria_m": float(np.mean(scores)), "horizonte_passos": 50,
                                "por_semente": dict(zip(map(str, seeds), scores))},
             "membros": members}
    data = {"desenvolvimento_sha256": manifest["arquivos_sha256"][DEVELOPMENT_FILE],
            "configuracao_sha256": manifest["configuracao_sha256"]}
    write_json(run_dir / "selecao-validacao.json", {
        "formato": cs.NETWORK_FORMAT, "familia": family, "modo": mode, "smoke": smoke, "entrada_familia": entry,
        "codigo_para_congelar": FAKE_CODE})
    write_json(run_dir / "plano.json", {
        "formato": cs.NETWORK_PLAN_FORMAT, "familia": family, "modo": mode, "smoke": smoke,
        "trajetorias_treino": train_episodes, "dados": data,
        "codigo_sha256": {f: sha256_file(ROOT / f) for f in FAKE_CODE}})
    return run_dir


# ---------------------------------------------------------------------------------------------------
# Cenários sintéticos

def simulated_config(scenario="E006", noise=0.02, seed=31):
    config = json.loads((HERE / "config-duffing-ruido-v2.json").read_text(encoding="utf-8"))
    config.update(scenario=scenario, seed=seed)
    config["data"].update(train_episodes=3, validation_episodes=2, test_episodes=3, steps=600,
                          measurement_noise_std=noise)
    config["bootstrap"]["resamples"] = 2000
    return config


def make_simulated(root, scenario="E006", noise=0.02, seed=31):
    config = simulated_config(scenario, noise, seed)
    data, states, manifest = generate_dataset(duffing_plant(config), aprbs, config)
    return save_dataset(Path(root) / "dados", data, states, manifest, json.dumps(config).encode())


def make_silverbox_like(root):
    """Imita a pasta de `dados_silverbox.assemble`: segmentos de 2.048 amostras (2.047 entradas) e camada A.

    Sinais de um oscilador de Duffing com ruído pequeno, em "volts" só no rótulo. Os segmentos de teste da camada B
    incluem dois de amplitude maior, para que o grupo "fora" da faixa do treino não fique vazio.
    """
    config = json.loads((HERE / "config-silverbox-v2.json").read_text(encoding="utf-8"))
    config["bootstrap"]["resamples"] = 2000
    base = simulated_config("E007", noise=0.005, seed=41)
    base["data"].update(train_episodes=4, validation_episodes=2, test_episodes=2, steps=2047)
    small, _, _ = generate_dataset(duffing_plant(base), aprbs, base)
    wide = {**base, "seed": 42, "excitation": {**base["excitation"], "amplitude": 3.0},
            "data": {**base["data"], "train_episodes": 1, "validation_episodes": 1, "test_episodes": 2}}
    large, _, _ = generate_dataset(duffing_plant(wide), aprbs, wide)
    long = {**base, "seed": 43, "data": {**base["data"], "train_episodes": 1, "validation_episodes": 1,
                                         "test_episodes": 2, "steps": 4000}}
    record, _, _ = generate_dataset(duffing_plant(long), aprbs, long)
    development = {f"{s}_{k}": small[f"{s}_{k}"] for s in ("treino", "validacao") for k in ("u", "y", "ids")}
    test = {"teste_final_u": np.concatenate([small["teste_final_u"], large["teste_final_u"]]),
            "teste_final_y": np.concatenate([small["teste_final_y"], large["teste_final_y"]]),
            "teste_final_ids": np.array([f"segmento-{i:03d}" for i in range(4)])}
    full_u, full_y = record["teste_final_u"][0, :4000], record["teste_final_y"][0, :4000]
    pieces = {"multisseno": (record["teste_final_u"][1, :3000], record["teste_final_y"][1, :3000]),
              "flecha_completa": (full_u, full_y), "flecha_sem_extrapolacao": (full_u[:3000], full_y[:3000])}
    for name, (u, y) in pieces.items():
        test[f"camada_a_{name}_u"], test[f"camada_a_{name}_y"] = u.copy(), y.copy()
    out = Path(root) / "e007"
    (out / TEST_DIR).mkdir(parents=True)
    np.savez_compressed(out / DEVELOPMENT_FILE, **development)
    np.savez_compressed(out / TEST_FILE, **test)
    config_bytes = json.dumps(config, ensure_ascii=False).encode()
    (out / "config.json").write_bytes(config_bytes)
    write_json(out / "normalizacao-treino.json", normalization_from_training(development))
    files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    layout = {"multisseno": (0, 3000), "flecha_completa": (10000, 14000), "flecha_sem_extrapolacao": (10000, 13000)}
    write_json(out / MANIFEST_FILE, {
        "formato": DATA_FORMAT, "criado_em": now_iso(), "cenario": "E007",
        "configuracao_sha256": sha256_text(config_bytes),
        "arquivos_sha256": {name: sha256_file(out / name) for name in files},
        "conteudo_sha256": {"desenvolvimento": arrays_sha256(development), "teste_final": arrays_sha256(test)},
        "ruido": None, "dados_medidos": True,
        "camada_a": {name: {"inicio": a, "fim": b, "amostras": b - a,
                            "chaves": [f"camada_a_{name}_u", f"camada_a_{name}_y"]} for name, (a, b) in layout.items()}})
    return out


def run_traditional(data_dir, out, smoke=True, **kwargs):
    return et.run(data_dir, out, smoke=smoke, processes=0, log=quiet, **kwargs)


# ---------------------------------------------------------------------------------------------------

class SimulatedScenarioChecks(unittest.TestCase):
    """E006 sintético: tradicionais em --smoke, redes mínimas, extras do E009, congelamento e teste final."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.data = make_simulated(cls.root)
        cls.trad = run_traditional(cls.data, cls.root / "trad")
        # Varredura de dados (seção 7): grade reduzida, dicionário do FROLS dado, 2 trajetórias de treino.
        cls.trad2 = run_traditional(cls.data, cls.root / "trad2", smoke=False, sweep_dictionary=(2, 2),
                                    train_episodes=2, family_suffix="_treino2")
        cls.nets = {f: fake_network_run(cls.root / f, f, cls.data, smoke=True) for f in cs.NETWORKS}
        cls.mamba2 = fake_network_run(cls.root / "mamba3-n2", "mamba3", cls.data, seeds=[1, 2, 3],
                                      train_episodes=2, mode="varredura", smoke=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def freeze(self, name, **kwargs):
        args = {"extra_traditional": {2: self.trad2}, "extra_networks": {("mamba3", 2): self.mamba2},
                "allow_smoke": True, **kwargs}
        return cs.build_selection(self.data, self.trad, self.nets, self.root / "selecoes" / name, **args)

    def test_end_to_end(self):
        selection = self.freeze("e006.json")
        families = selection["familias"]
        expected = {"persistencia", "arx", "narx_completo", "frols", "narx_se", "mamba3", "gru",
                    "arx_treino2", "frols_treino2", "narx_se_treino2", "mamba3_treino2"}
        self.assertTrue(expected <= set(families), sorted(families))
        record = read_json(self.trad / "selecao-validacao.json")
        self.assertEqual(selection["melhor_tradicional"], record["melhor_tradicional"])
        self.assertEqual(selection["comparacoes"], [["mamba3", "melhor_tradicional"], ["mamba3", "gru"]])
        self.assertAlmostEqual(selection["h3"]["confianca"], 1 - 0.05 / 3)
        self.assertTrue(selection["h3"]["confirmatorio"])
        for f in ("experimentos/congelar_selecao_v2.py", THIS_MODULE, *DEFAULT_CODE_FILES, *cs.MODEL_CODE):
            self.assertIn(f, selection["codigo_sha256"])
        self.assertNotIn("experimentos/plantas_v2.py", selection["codigo_sha256"])
        self.assertEqual(len(families["mamba3"]["membros"]), 5)
        self.assertIn("execucoes_smoke", selection["notas"])
        self.assertIn("mamba3_treino2", selection["notas"]["varredura_de_dados_E009"])

        path = self.root / "selecoes" / "e006.json"
        loaded = load_frozen_selection(path)
        context = {"selection_dir": path.parent, "development": load_development(self.data)[0], "config": {}}
        self.assertEqual(len(build_members(loaded["familias"]["arx"], context)), 1)

        out = avaliar_teste_final.run(path, self.root / "avaliacao-e006")
        self.assertEqual(len((self.data / USAGE_LOG).read_text(encoding="utf-8").splitlines()), 1)
        h1 = read_json(out / "h1.json")
        self.assertEqual(h1["referencia"], "sem_ruido")
        self.assertTrue(h1["aplicavel"])
        stored = read_json(out / "avaliacao-teste-final.json")
        clean = [next(r for r in m["rows_clean"] if r["horizon_steps"] == 50)["nrmse_trajectory"]
                 for m in stored["mamba3"]]
        self.assertAlmostEqual(h1["nrmse_medio"], float(np.mean(clean)), places=12)
        self.assertEqual(h1["sustentada"], h1["nrmse_medio"] <= 0.10)
        intervals = read_json(out / "intervalos-bootstrap.json")
        self.assertIn("mamba3_treino2", intervals["intervals"]["medida/trajectory/50"]["families"])
        self.assertAlmostEqual(intervals["h3"]["confidence"], 1 - 0.05 / 3)
        self.assertFalse((out / "camada-a.json").exists())
        self.assertIn("H1 (mamba3, referência: sem_ruido)", (out / "resumo.md").read_text(encoding="utf-8"))
        rehearsal = read_json(out / "ensaio-antes-do-teste.json")
        self.assertEqual(len(rehearsal["membros"]), sum(len(e["membros"]) for e in families.values()))
        self.assertIsNone(rehearsal["camada_a"])
        with self.assertRaises(PermissionError):  # uso único
            avaliar_teste_final.run(path, self.root / "avaliacao-e006-2")

    def test_refuses_overwrite_and_smoke(self):
        self.freeze("existe.json")
        with self.assertRaises(FileExistsError):
            self.freeze("existe.json")
        with self.assertRaises(ValueError):
            self.freeze("sem-smoke.json", allow_smoke=False)
        self.assertFalse((self.root / "selecoes" / "sem-smoke.json").exists())

    def test_refuses_wrong_family_and_other_data(self):
        swapped = {"mamba3": self.nets["gru"], "gru": self.nets["mamba3"]}
        with self.assertRaises(ValueError):
            cs.build_selection(self.data, self.trad, swapped, self.root / "selecoes" / "trocada.json",
                               allow_smoke=True)
        other = make_simulated(self.root / "outro", seed=99)
        foreign = fake_network_run(self.root / "gru-outro", "gru", other, smoke=True)
        with self.assertRaises(ValueError):
            cs.build_selection(self.data, self.trad, {**self.nets, "gru": foreign},
                               self.root / "selecoes" / "outros-dados.json", allow_smoke=True)

    def test_refuses_missing_artifact(self):
        broken = fake_network_run(self.root / "gru-quebrada", "gru", self.data, smoke=True)
        (broken / "treinos" / "semente3" / "modelo.json").unlink()
        with self.assertRaises(FileNotFoundError):
            cs.build_selection(self.data, self.trad, {**self.nets, "gru": broken},
                               self.root / "selecoes" / "sem-artefato.json", allow_smoke=True)
        self.assertFalse((self.root / "selecoes" / "sem-artefato.json").exists())

    def test_changed_code_blocks_except_evaluation_code(self):
        run = fake_network_run(self.root / "gru-codigo", "gru", self.data, smoke=True)
        plan = read_json(run / "plano.json")
        plan["codigo_sha256"]["experimentos/avaliar_teste_final.py"] = "0" * 64
        write_json(run / "plano.json", plan)
        selection = cs.build_selection(self.data, self.trad, {**self.nets, "gru": run},
                                       self.root / "selecoes" / "avaliacao-mudou.json", allow_smoke=True)
        self.assertIn("gru", selection["notas"]["codigo_de_avaliacao_alterado_depois_da_execucao"])
        plan["codigo_sha256"]["experimentos/protocolo_v2.py"] = "0" * 64
        write_json(run / "plano.json", plan)
        with self.assertRaises(ValueError):
            cs.build_selection(self.data, self.trad, {**self.nets, "gru": run},
                               self.root / "selecoes" / "protocolo-mudou.json", allow_smoke=True)

    def test_extras_only_in_e006_and_confidence_by_scenario(self):
        data = make_simulated(self.root / "e008b", scenario="E008b")
        trad = run_traditional(data, self.root / "e008b-trad")
        nets = {f: fake_network_run(self.root / f"e008b-{f}", f, data, smoke=True) for f in cs.NETWORKS}
        with self.assertRaises(ValueError):
            cs.build_selection(data, trad, nets, self.root / "selecoes" / "e008b-extra.json",
                               extra_traditional={2: self.trad2}, allow_smoke=True)
        selection = cs.build_selection(data, trad, nets, self.root / "selecoes" / "e008b.json", allow_smoke=True)
        self.assertEqual(selection["h3"]["confianca"], 0.95)
        self.assertFalse(selection["h3"]["confirmatorio"])
        self.assertEqual(cs.h3_confidence("E008a"), 1 - 0.05 / 3)
        self.assertEqual(cs.scenario_code_files({"plant": {"model": "saturation_friction"}}),
                         ["experimentos/plantas_v2.py"])
        self.assertEqual(cs.scenario_code_files({"layer_a": {}}), ["experimentos/dados_silverbox.py"])

    def test_h3_specification_is_enforced(self):
        """Emenda 2, item 14: cenário confirmatório só com a especificação de H3 pré-registrada."""
        source = self.root / "selecoes" / "h3-base.json"
        selection = self.freeze("h3-base.json")
        tolerance, families = 1e-12, selection["familias"]
        best, comparisons, h3 = selection["melhor_tradicional"], selection["comparacoes"], selection["h3"]
        cs.check_h3_spec("E006", families, best, comparisons, h3, tolerance)
        wrong = [("sem especificação", dict(h3=None)), ("confiança de 95 %", dict(h3={**h3, "confianca": 0.95})),
                 ("outro competidor", dict(h3={**h3, "competidores": ["melhor_tradicional", "persistencia"]})),
                 ("outra rede", dict(h3={**h3, "rede": "gru"})),
                 ("sem comparação com a GRU", dict(comparisons=[("mamba3", "melhor_tradicional")])),
                 ("outro melhor tradicional", dict(best_traditional="arx" if best != "arx" else "frols"))]
        for label, change in wrong:
            with self.subTest(label):
                args = {"h3": h3, "comparisons": comparisons, "best_traditional": best, **change}
                with self.assertRaises(ValueError):
                    cs.check_h3_spec("E006", families, args["best_traditional"], args["comparisons"], args["h3"],
                                     tolerance)
        # A extra do E009 não conta como tradicional do cenário.
        self.assertNotIn("narx_se_treino2", cs.main_traditional_families(families))
        cs.check_h3_spec("E005", families, best, comparisons, None, tolerance)  # descritivo sem H3: aceito
        # O avaliador repete a conferência antes de abrir o teste: uma seleção sem H3 não lê nada.
        log = self.data / USAGE_LOG
        before = log.read_text(encoding="utf-8") if log.exists() else ""
        refreeze(source, self.root / "selecoes" / "h3-ausente.json", h3=None)
        with self.assertRaisesRegex(ValueError, "confirmatório"):
            avaliar_teste_final.run(self.root / "selecoes" / "h3-ausente.json", self.root / "avaliacao-h3")
        self.assertEqual(log.read_text(encoding="utf-8") if log.exists() else "", before)
        self.assertFalse((self.root / "avaliacao-h3").exists())

    def test_main_families_need_the_main_mode(self):
        """I3: as famílias principais vêm da busca (redes) e da grade completa (tradicionais); sensibilidade e
        varredura não entram como principais; as extras do E009 continuam exigindo a varredura."""
        for mode in ("sensibilidade", "varredura"):
            with self.subTest(rede=mode):
                run = fake_network_run(self.root / f"mamba3-{mode}", "mamba3", self.data, mode=mode, smoke=True)
                with self.assertRaisesRegex(ValueError, "modo"):
                    cs.build_selection(self.data, self.trad, {**self.nets, "mamba3": run},
                                       self.root / "selecoes" / f"principal-{mode}.json", allow_smoke=True)
                self.assertFalse((self.root / "selecoes" / f"principal-{mode}.json").exists())
        # Plano e registro com modos diferentes também não passam.
        mixed = fake_network_run(self.root / "gru-misto", "gru", self.data, smoke=True)
        plan = read_json(mixed / "plano.json")
        write_json(mixed / "plano.json", {**plan, "modo": "sensibilidade"})
        with self.assertRaisesRegex(ValueError, "modo"):
            cs.build_selection(self.data, self.trad, {**self.nets, "gru": mixed},
                               self.root / "selecoes" / "principal-misto.json", allow_smoke=True)
        # Tradicionais: uma varredura (mesmo com todas as trajetórias), ou o "smoke" dela, não é principal.
        for label, changes in (("varredura", {"modo": "varredura", "varredura": True}),
                               ("smoke da varredura", {"modo": "smoke", "varredura": True}),
                               ("modo desconhecido", {"modo": "outro"})):
            with self.subTest(tradicionais=label):
                copy_dir = self.root / f"trad-{label.replace(' ', '-')}"
                shutil.copytree(self.trad, copy_dir)
                record = read_json(copy_dir / "selecao-validacao.json")
                write_json(copy_dir / "selecao-validacao.json", {**record, **changes})
                with self.assertRaisesRegex(ValueError, "modo"):
                    cs.build_selection(self.data, copy_dir, self.nets,
                                       self.root / "selecoes" / f"trad-{label.replace(' ', '-')}.json",
                                       allow_smoke=True)
        # Extras do E009: só a varredura (aqui, a principal em smoke e uma rede de busca são recusadas).
        trad_main = self.root / "trad-como-extra"
        shutil.copytree(self.trad, trad_main)
        record = read_json(trad_main / "selecao-validacao.json")
        write_json(trad_main / "selecao-validacao.json",
                   {**record, "dados": {**record["dados"], "trajetorias_treino": 2}})
        with self.assertRaisesRegex(ValueError, "modo"):
            self.freeze("extra-principal.json", extra_traditional={2: trad_main})
        search = fake_network_run(self.root / "mamba3-n2-busca", "mamba3", self.data, seeds=[1, 2, 3],
                                  train_episodes=2, mode="busca", smoke=True)
        with self.assertRaisesRegex(ValueError, "modo"):
            self.freeze("extra-busca.json", extra_networks={("mamba3", 2): search})

    def test_command_line(self):
        cs.main(["--dados", str(self.data), "--tradicionais", str(self.trad), "--mamba3", str(self.nets["mamba3"]),
                 "--gru", str(self.nets["gru"]), "--selecao", str(self.root / "selecoes" / "cli.json"),
                 "--extra-tradicionais", f"2={self.trad2}", "--extra-rede", f"mamba3:2={self.mamba2}",
                 "--permitir-smoke"])
        self.assertIn("arx_treino2", read_json(self.root / "selecoes" / "cli.json")["familias"])


class SilverboxFormatChecks(unittest.TestCase):
    """E007 no formato do Silverbox: camada B com bootstrap por segmento, camada A, grupos e unidades."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.data = make_silverbox_like(cls.root)
        cls.trad = run_traditional(cls.data, cls.root / "trad")
        cls.nets = {f: fake_network_run(cls.root / f, f, cls.data, smoke=True) for f in cs.NETWORKS}
        cls.selection_path = cls.root / "selecoes" / "e007.json"
        cls.selection = cs.build_selection(cls.data, cls.trad, cls.nets, cls.selection_path, allow_smoke=True)
        cls.out = avaliar_teste_final.run(cls.selection_path, cls.root / "avaliacao-e007")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_selection(self):
        self.assertIn("experimentos/dados_silverbox.py", self.selection["codigo_sha256"])
        self.assertAlmostEqual(self.selection["h3"]["confianca"], 1 - 0.05 / 3)

    def test_single_read(self):
        lines = (self.data / USAGE_LOG).read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)

    def test_layer_a_matches_an_independent_simulation(self):
        layer_a = read_json(self.out / "camada-a.json")
        self.assertEqual(layer_a["testes"], ["multisseno", "flecha_completa", "flecha_sem_extrapolacao"])
        self.assertEqual((layer_a["unidade"], layer_a["historico"], layer_a["a_partir_da_amostra"]), ("mV", 50, 51))
        with np.load(self.data / TEST_FILE) as f:  # conferência independente, só neste teste
            test = {k: f[k] for k in f.files}
        context = {"selection_dir": self.selection_path.parent, "development": load_development(self.data)[0],
                   "config": {}}
        for family in ("arx", "narx_se", "mamba3"):
            members = build_members(self.selection["familias"][family], context)
            for i, model in enumerate(members):
                rows = layer_a["familias"][family]["membros"][i]["rmse"]
                for name, length in (("multisseno", 3000), ("flecha_completa", 4000)):
                    u, y = test[f"camada_a_{name}_u"], test[f"camada_a_{name}_y"]
                    y_hat = model.simulate(y[None, 1:51], u[None, 0:50], u[None, 50:length - 1])[0]
                    self.assertEqual(len(y_hat), length - 51)
                    expected = 1000 * np.sqrt(np.mean((y[51:] - y_hat) ** 2))
                    self.assertAlmostEqual(rows[name], expected, places=9)
                    if name == "flecha_completa":  # sem extrapolação: trecho inicial da mesma simulação
                        short = 1000 * np.sqrt(np.mean((y[51:3000] - y_hat[:3000 - 51]) ** 2))
                        self.assertAlmostEqual(rows["flecha_sem_extrapolacao"], short, places=9)
        text = (self.out / "resumo.md").read_text(encoding="utf-8")
        self.assertIn("## Camada A", text)
        self.assertIn("RMSE [mV]", text)

    def test_amplitude_groups_and_units(self):
        groups = read_json(self.out / "grupos-amplitude.json")
        self.assertEqual(groups["janelas_dentro"] + groups["janelas_fora"], 4 * 109)
        self.assertGreater(groups["janelas_fora"], 0)
        self.assertGreater(groups["janelas_dentro"], 0)
        self.assertEqual(groups["unidade"], "V")
        stored = read_json(self.out / "avaliacao-teste-final.json")
        self.assertEqual(stored["arx"][0]["unit"], "V")
        self.assertEqual(read_json(self.out / "intervalos-bootstrap.json")["unit"], "V")

    def test_h1_uses_the_measurement(self):
        h1 = read_json(self.out / "h1.json")
        self.assertEqual(h1["referencia"], "medida")
        self.assertTrue(h1["aplicavel"])

    def test_rehearsal_covers_layer_a(self):
        rehearsal = read_json(self.out / "ensaio-antes-do-teste.json")
        self.assertEqual(rehearsal["camada_a"], {"historico": 50, "horizonte": 1000})
        self.assertTrue(rehearsal["confere"])
        self.assertTrue(all(m["confere"] for m in rehearsal["membros"]))
        self.assertEqual(len(rehearsal["membros"]), sum(len(e["membros"]) for e in self.selection["familias"].values()))

    def test_recompute_reproduces_the_outputs_without_reading(self):
        """I2: as saídas do E007 (camadas A e B, grupos) são refeitas do estado, sem abrir o teste."""
        log = self.data / USAGE_LOG
        before = log.read_text(encoding="utf-8")
        with mock.patch.object(avaliar_teste_final, "load_final_test", side_effect=AssertionError("leu o teste")):
            again = avaliar_teste_final.recompute(self.out, self.root / "recalculo-e007")
        self.assertEqual(log.read_text(encoding="utf-8"), before)
        for name in ("camada-a.json", "grupos-amplitude.json", "intervalos-bootstrap.json", "h1.json",
                     "avaliacao-teste-final.json", "uso-teste-final.json", "uso-teste-final.jsonl",
                     "ensaio-antes-do-teste.json", "metricas-teste-final.csv"):
            self.assertEqual((again / name).read_bytes(), (self.out / name).read_bytes(), name)
        # O resumo do recálculo só ganha a primeira linha (e a linha em branco depois dela).
        note, blank, *rest = (again / "resumo.md").read_bytes().splitlines(keepends=True)
        self.assertTrue(note.startswith("Recálculo das saídas da leitura 1".encode()), note)
        self.assertEqual((blank.strip(), b"".join(rest)), (b"", (self.out / "resumo.md").read_bytes()))
        # Dados medidos (manifesto com dados_medidos, configuração com source): estado e previsões fora do Git.
        for folder in (self.out, again):
            ignored = (folder / avaliar_teste_final.GITIGNORE_FILE).read_text(encoding="utf-8").splitlines()
            self.assertLessEqual({avaliar_teste_final.STATE_FILE, avaliar_teste_final.PREDICTIONS_FILE}, set(ignored))
        with np.load(self.out / avaliar_teste_final.PREDICTIONS_FILE) as a, \
                np.load(again / avaliar_teste_final.PREDICTIONS_FILE) as b:
            self.assertEqual(sorted(a.files), sorted(b.files))
            for key in a.files:
                np.testing.assert_array_equal(a[key], b[key])
            self.assertEqual(a["alvos"].shape, (4 * 109, 50))
            self.assertNotIn("alvos_sem_ruido", a.files)  # dados medidos
        execution = read_json(again / "execucao.json")
        self.assertEqual(execution["recalculo"]["de"], str(self.out.resolve()))
        self.assertFalse(execution["recalculo"]["nova_leitura_do_teste"])

    def test_rehearsal_catches_a_model_that_fails_on_long_horizons(self):
        """Uma rede que só falha com H = 50 e K longo é pega na validação, sem abrir o teste."""
        root = self.root / "fragil"
        data = make_silverbox_like(root)
        trad = run_traditional(data, root / "trad")
        nets = {"mamba3": fake_network_run(root / "mamba3", "mamba3", data, smoke=True),
                "gru": fake_network_run(root / "gru", "gru", data, smoke=True,
                                        adapter="test_congelar_selecao_v2:load_short_only_network")}
        selection = root / "selecao.json"
        cs.build_selection(data, trad, nets, selection, allow_smoke=True)
        with self.assertRaisesRegex(RuntimeError, "Ensaio antes do teste"):
            avaliar_teste_final.run(selection, root / "avaliacao")
        self.assertFalse((data / USAGE_LOG).exists())
        self.assertFalse((root / "avaliacao").exists())


@unittest.skipUnless(os.environ.get("TCC_TESTES_LONGOS") == "1", "longo: defina TCC_TESTES_LONGOS=1")
class LongNeuralChecks(unittest.TestCase):
    """Executores neurais de verdade (--smoke, CPU), congelamento e teste final, num cenário simulado."""

    def test_real_network_executors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = make_simulated(root, scenario="E005", noise=0.0)
            nets = {}
            for family in cs.NETWORKS:
                nets[family] = root / family
                subprocess.run([sys.executable, str(HERE / "experimento_neural_v2.py"), "--dados", str(data),
                                "--familia", family, "--saida", str(nets[family]), "--smoke", "--device", "cpu",
                                "--paralelo", "1"], check=True, env={**os.environ, "PYTHONUTF8": "1"},
                               capture_output=True)
            # Por último: com outras sessões editando o código, a janela até o congelamento fica curta.
            trad = run_traditional(data, root / "trad")
            selection = root / "selecao.json"
            cs.build_selection(data, trad, nets, selection, allow_smoke=True)
            os.environ["TCC_DEVICE"] = "cpu"
            out = avaliar_teste_final.run(selection, root / "avaliacao")
            stored = read_json(out / "avaliacao-teste-final.json")
            self.assertEqual(len(stored["mamba3"]), 5)
            self.assertEqual(read_json(out / "h1.json")["referencia"],
                             "medida (igual à saída sem ruído: cenário sem ruído)")


if __name__ == "__main__":
    unittest.main()
