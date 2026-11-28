"""Verificações de `custo_e010` (E010). Saídas sintéticas pequenas em pastas temporárias; nada depende de resultados
reais. O `medir` roda só na CPU, com dados e modelos minúsculos."""
import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import torch

import custo_e010 as custo
import experimento_tradicionais_v2 as executor
import treino_neural_v2 as tn
from experimento_linear import normalization_from_training
from protocolo_v2 import aprbs, duffing_plant, generate_dataset, read_json, save_dataset, validate_config, write_json

HERE = Path(__file__).resolve().parent
BASE = datetime(2026, 11, 28, 12, 0, 0, tzinfo=timezone(timedelta(hours=-3)))


def stamp(seconds):
    return (BASE + timedelta(seconds=seconds)).isoformat()


def timing(tasks, summed, span, largest):
    return {"tarefas": tasks, "segundos_somados": summed, "segundos_relogio_do_primeiro_inicio_ao_ultimo_fim": span,
            "maior_tarefa_s": largest, "pico_memoria_bytes": 0}


def write_traditional(root, total=100.0, best="narx_se", smoke=False, extra=None):
    """Tradicionais sintéticos: relógio 100 s; famílias com (candidatos, tarefas, somado, relógio da família)."""
    root.mkdir(parents=True)
    families = {"arx": (12, 3, 10.0, 20.0), "narx_completo": (6, 3, 30.0, 40.0), "frols": (20, 2, 60.0, 70.0),
                "narx_se": (2, 1, 5.0, 5.0)}
    records = {}
    for family, (candidates, tasks, summed, span) in families.items():
        records[family] = {"escolhido": {"modelo": f"{family}-modelo", "variante": "medido", "score": 0.1 * tasks,
                                         "parameters": 4, "estrutura": {}, "artefato": f"modelos/{family}.json"},
                           "selecao": {"descartados": 1}, "tempo": timing(tasks, summed, span, summed / tasks),
                           "falhou": False, "candidatos": [{}] * candidates}
    selection = {"formato": "tcc-ssm/selecao-validacao-tradicionais/v1", "cenario": "E999",
                 "modo": "smoke" if smoke else "completo",
                 "dados": {"desenvolvimento_sha256": "abc", "trajetorias_treino": 3},
                 "familias": records, "melhor_tradicional": best, **(extra or {})}
    write_json(root / "selecao-validacao.json", selection)
    write_json(root / "execucao.json", {"status": "concluido", "inicio": stamp(0), "fim": stamp(total),
                                        "processos": 3, "threads_blas_por_processo": 2, "total_relogio_s": total,
                                        "tarefas": 9, "modo": "smoke" if smoke else "completo"})
    return root


def seed(rotulo, number, seconds, finished_at):
    folder = f"treinos/{rotulo}/semente{number}"
    return {"semente": number, "segundos_total": seconds, "modelo": f"{folder}/modelo.pt", "_fim": finished_at,
            "_pasta": folder}


def write_network(root, name="mamba3", segundos=(1000.0,), smoke=False):
    """Rede sintética: etapa 1 com 2 configurações x 2 sementes, etapa 2 com 3 sementes da escolhida.

    A invocação começa em t = 0; as sementes da etapa 1 terminam em t = 300 e as da etapa 2, em t = 900.
    """
    root.mkdir(parents=True)
    stage_one = [("lr-a", [seed("lr-a", 1, 100.0, 250.0), seed("lr-a", 2, 110.0, 260.0)]),
                 ("lr-b", [seed("lr-b", 1, 120.0, 280.0), seed("lr-b", 2, 130.0, 300.0)])]
    stage_two = [("lr-b", [seed("lr-b", 3, 200.0, 800.0), seed("lr-b", 4, 210.0, 850.0),
                           seed("lr-b", 5, 220.0, 900.0)])]
    trainings = []

    def clean(label, seeds, stage):
        for s in seeds:
            folder = root / s["_pasta"]
            folder.mkdir(parents=True, exist_ok=True)
            write_json(folder / "treino.json", {"concluido_em": stamp(s["_fim"]), "segundos_total": s["segundos_total"]})
            trainings.append({"pasta": s["_pasta"], "segundos_total": s["segundos_total"], "concluido_em": stamp(s["_fim"])})
        return {"rotulo": label, "etapa": stage, "descartada": False,
                "sementes": [{k: v for k, v in s.items() if not k.startswith("_")} for s in seeds]}

    candidates = [clean(label, seeds, 1) for label, seeds in stage_one]
    second = [clean(label, seeds, 2) for label, seeds in stage_two]
    write_json(root / "selecao-validacao.json", {"candidatos": candidates, "etapa_2": second, "escolhida": "lr-b",
                                                 "smoke": smoke, "entrada_familia": None})
    end = 0.0
    invocations = []
    for seconds in segundos:
        end += seconds
        invocations.append({"inicio_fim": stamp(end), "segundos": seconds, "treinos_rodados": [], "paralelo": 3,
                            "threads": 2})
    write_json(root / "execucao.json", {
        "status": "concluido", "familia": name, "modo": "busca", "smoke": smoke,
        "ambiente": {"dispositivo": "cuda", "gpu": "GPU de teste"}, "dados": {"desenvolvimento_sha256": "abc"},
        "invocacoes": invocations, "treinos": trainings,
        "segundos_gpu_somados": float(sum(t["segundos_total"] for t in trainings))})
    return root


class RegistrosChecks(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.trad = write_traditional(self.root / "trad")
        self.mamba = write_network(self.root / "mamba3", "mamba3", segundos=(10000.0,))
        self.gru = write_network(self.root / "gru", "gru", segundos=(1200.0,))

    def run_registros(self, name="saida", **kwargs):
        argv = ["registros", "--tradicionais", str(self.trad), "--mamba3", str(self.mamba), "--gru", str(self.gru),
                "--saida", str(self.root / name)]
        for key, value in kwargs.items():
            argv += [f"--{key}", str(value)]
        with contextlib.redirect_stdout(io.StringIO()):
            out = custo.main(argv)
        return Path(out), read_json(Path(out) / "custo-registros.json")

    def test_times_are_read_from_the_right_fields(self):
        out, report = self.run_registros()
        self.assertTrue((out / "custo-registros.md").exists())
        trad = report["tradicionais"]
        self.assertEqual(trad["relogio_s"], 100.0)
        self.assertEqual(trad["somado_s"], 105.0)
        self.assertEqual((trad["processos"], trad["threads_blas_por_processo"]), (3, 2))
        frols = trad["familias"]["frols"]
        self.assertEqual((frols["candidatos"], frols["tarefas"], frols["somado_s"], frols["relogio_familia_s"]),
                         (20, 2, 60.0, 70.0))
        net = report["redes"]["mamba3"]
        self.assertEqual(net["relogio_s"], 10000.0)
        self.assertEqual(net["treinos"], 7)
        self.assertEqual((net["treinos_etapa_1"], net["treinos_etapa_2"]), (4, 3))
        self.assertEqual(net["somado_s"], 100 + 110 + 120 + 130 + 200 + 210 + 220)
        self.assertEqual(net["etapa_1"]["somado_s"], 460.0)
        self.assertEqual(net["etapas_1_2"]["somado_s"], 1090.0)
        self.assertEqual(net["etapa_1"]["relogio_estimado_s"], 300.0 + 0.0)   # início da invocação em t = 0
        self.assertEqual(net["etapas_1_2"]["relogio_estimado_s"], 900.0)
        self.assertEqual(net["treino_escolhida_mediano_s"], 200.0)   # mediana de 120, 130, 200, 210 e 220
        self.assertEqual(net["paralelismo"], {"treinos_ao_mesmo_tempo": [3], "threads_por_treino": [2]})
        self.assertEqual(net["dispositivo"], "cuda")

    def test_the_start_of_the_invocation_is_its_end_minus_its_seconds(self):
        # `inicio_fim` é o instante em que a invocação terminou: aqui t = 10.000 s, com 10.000 s de duração.
        net = write_network(self.root / "outra", segundos=(10000.0,))
        record, _ = custo.read_network(net, "mamba3")
        self.assertEqual(record["relogio_primeiro_inicio_ao_ultimo_fim_s"], 10000.0)

    def test_ratios_and_the_rule_of_100(self):
        _, report = self.run_registros()
        wall = report["razoes"]["mamba3"]["relogio"]
        self.assertAlmostEqual(wall["todas_as_tradicionais"]["completo"]["razao"], 10000.0 / 100.0)
        self.assertTrue(wall["todas_as_tradicionais"]["completo"]["atinge_100"])      # 100,0 exato conta como atinge
        self.assertAlmostEqual(wall["arx"]["completo"]["razao"], 10000.0 / 20.0)
        self.assertAlmostEqual(wall["frols"]["completo"]["razao"], 10000.0 / 70.0)
        self.assertTrue(wall["frols"]["completo"]["atinge_100"])
        self.assertAlmostEqual(wall["frols"]["etapa_1"]["razao"], 300.0 / 70.0)
        self.assertFalse(wall["frols"]["etapa_1"]["atinge_100"])
        summed = report["razoes"]["mamba3"]["somado"]
        self.assertAlmostEqual(summed["todas_as_tradicionais"]["completo"]["razao"], 1090.0 / 105.0)
        self.assertFalse(summed["todas_as_tradicionais"]["completo"]["atinge_100"])
        self.assertAlmostEqual(report["razoes"]["gru"]["relogio"]["narx_se"]["completo"]["razao"], 1200.0 / 5.0)

    def test_best_traditional_comes_from_the_validation_or_the_frozen_selection(self):
        _, report = self.run_registros()
        self.assertEqual(report["melhor_tradicional"], "narx_se")
        self.assertEqual(report["h2_custo"]["melhor_tradicional"], "narx_se")
        self.assertAlmostEqual(report["h2_custo"]["contra_a_familia_do_melhor_tradicional"]["razao"], 10000.0 / 5.0)
        self.assertAlmostEqual(report["h2_custo"]["contra_todas_as_tradicionais"]["razao"], 100.0)
        self.assertTrue(report["h2_custo"]["atinge_100_nas_duas_leituras_do_denominador"])
        frozen = self.root / "selecao.json"
        write_json(frozen, {"melhor_tradicional": "frols_treino2"})   # com sufixo de família
        _, other = self.run_registros("com-selecao", selecao=frozen)
        self.assertEqual(other["melhor_tradicional"], "frols")
        self.assertTrue(any("difere" in w for w in other["avisos"]))
        self.assertAlmostEqual(other["h2_custo"]["contra_a_familia_do_melhor_tradicional"]["razao"], 10000.0 / 70.0)

    def test_the_report_does_not_decide_h2(self):
        out, report = self.run_registros()
        text = (out / "custo-registros.md").read_text(encoding="utf-8")
        self.assertIn("RMSE do teste", text)
        self.assertIn("tempo de relógio", text)
        self.assertNotIn("H2 confirmada", text)
        self.assertEqual(report["definicao_do_custo"]["leitura_do_pre_registro"], "relogio")
        self.assertIn("RMSE do teste", report["h2_custo"]["nota"])

    def test_refuses_an_existing_output_folder(self):
        (self.root / "ja-existe").mkdir()
        with self.assertRaises(FileExistsError):
            self.run_registros("ja-existe")
        self.assertEqual(list((self.root / "ja-existe").iterdir()), [])

    def test_resumed_network_run_sums_the_invocations_and_drops_the_stage_estimate(self):
        net = write_network(self.root / "retomada", segundos=(600.0, 400.0))
        record, warnings = custo.read_network(net, "mamba3")
        self.assertEqual(record["relogio_s"], 1000.0)
        self.assertEqual(record["invocacoes"], 2)
        self.assertIsNone(record["etapa_1"]["relogio_estimado_s"])
        self.assertTrue(any("retomada" in w for w in warnings))

    def test_smoke_runs_and_mixed_data_are_flagged(self):
        smoke = write_traditional(self.root / "trad-smoke", smoke=True)
        net = write_network(self.root / "net-smoke", smoke=True)
        write_json(net / "execucao.json", {**read_json(net / "execucao.json"), "smoke": True,
                                           "dados": {"desenvolvimento_sha256": "outro"}})
        argv = ["registros", "--tradicionais", str(smoke), "--mamba3", str(net), "--saida", str(self.root / "s")]
        with contextlib.redirect_stdout(io.StringIO()):
            custo.main(argv)
        report = read_json(self.root / "s" / "custo-registros.json")
        text = " ".join(report["avisos"])
        self.assertIn("smoke", text)
        self.assertIn("mesmos dados", text)

    def test_never_touches_the_final_test_folder(self):
        for folder in (self.trad, self.mamba, self.gru):
            final = folder / "teste-final"
            final.mkdir()
            (final / "dados-teste-final.npz").write_bytes(b"\x00\xff nao e um npz")
            (final / "ilegivel.json").mkdir()   # abrir como arquivo falharia
        _, report = self.run_registros("com-teste-final")
        self.assertEqual(report["tradicionais"]["relogio_s"], 100.0)
        with self.assertRaises(ValueError):
            custo.read_guarded(self.trad / "teste-final" / "ilegivel.json")
        with self.assertRaises(ValueError):
            custo.guarded(Path("resultados") / "x" / "TESTE-FINAL" / "a.json")


class MedirChecks(unittest.TestCase):
    """Dados e modelos minúsculos, só na CPU."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name)
        config = json.loads((HERE / "config-duffing-ruido-v2.json").read_text(encoding="utf-8"))
        config["seed"] = 77
        config["data"].update(train_episodes=3, validation_episodes=2, test_episodes=1, steps=400,
                              measurement_noise_std=0.02)
        validate_config(config)
        data, states, manifest = generate_dataset(duffing_plant(config), aprbs, config)
        cls.data_dir = save_dataset(cls.root / "dados", data, states, manifest, json.dumps(config).encode())
        # O teste final fica ilegível: o `medir` nunca pode abri-lo.
        for path in (cls.data_dir / "teste-final").glob("*"):
            if path.is_file():
                path.write_bytes(b"corrompido de proposito")
        with contextlib.redirect_stdout(io.StringIO()):
            cls.trad = executor.run(cls.data_dir, cls.root / "trad", smoke=True, processes=0, log=lambda *_: None)
        development = {k: data[k] for k in data if k.startswith(("treino_", "validacao_"))}
        cls.gru = cls.root / "gru"
        folder = cls.gru / "treinos" / "lr-a" / "semente1"
        folder.mkdir(parents=True)
        architecture = {"input_size": 2, "hidden_size": 4}
        torch.manual_seed(1)
        network = tn.build_network("gru", architecture)
        record = {"familia": "gru", "arquitetura": architecture, "semente": 1, "trajetorias_treino": None,
                  "normalizacao": normalization_from_training(tn.training_subset(development, None)),
                  "treino": {}, "melhor_epoca": 1, "melhor_rmse_validacao_m": 0.1}
        tn.save_checkpoint(folder / "modelo.pt", record, network.state_dict())
        write_json(cls.gru / "selecao-validacao.json", {
            "escolhida": "lr-a", "candidatos": [], "etapa_2": [],
            "entrada_familia": {"membros": [{"semente": 1, "artefatos": {"modelo": "treinos/lr-a/semente1/modelo.pt"}}]}})

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def run_medir(self, name, **extra):
        argv = ["medir", "--dados", str(self.data_dir), "--tradicionais", str(self.trad), "--gru", str(self.gru),
                "--repeticoes-ajuste", "2", "--repeticoes-simulacao", "2", "--aquecimentos", "0",
                "--saida", str(self.root / name)]
        for key, value in extra.items():
            argv += [f"--{key}", str(value)]
        with contextlib.redirect_stdout(io.StringIO()):
            out = custo.main(argv)
        return Path(out), read_json(Path(out) / "custo-medicoes.json")

    def test_fit_and_simulation_times_on_cpu_without_the_final_test(self):
        out, report = self.run_medir("medicoes")
        self.assertTrue((out / "custo-medicoes.md").exists())
        self.assertEqual(report["dispositivos"], ["cpu"])
        self.assertEqual(set(report["tradicionais"]), {"arx", "narx_completo", "frols", "narx_se"})
        for family, record in report["tradicionais"].items():
            self.assertGreater(record["ajuste"]["total_mediana_s"], 0.0, family)
            self.assertEqual(record["ajuste"]["total_mediana_s"],
                             sum(v["mediana_s"] for k, v in record["ajuste"].items() if isinstance(v, dict)))
            self.assertEqual(len(record["simulacao"]["segundos"]), 2)
            self.assertGreater(record["simulacao"]["mediana_s"], 0.0)
            self.assertEqual(record["simulacao"]["horizonte_passos"], 50)
            # o reajuste reproduz o modelo gravado
            self.assertLess(record["diferenca_max_coeficientes_contra_o_gravado"], 1e-6, family)
        self.assertEqual(set(report["tradicionais"]["narx_se"]["ajuste"]) - {"total_mediana_s"},
                         {"ponto_de_partida_frols", "refinamento_erro_de_simulacao"})
        gru = report["redes"]["gru"]["simulacao"]
        self.assertEqual(set(gru), {"cpu"})
        self.assertEqual(gru["cpu"]["parametros"], tn.count_parameters(tn.build_network("gru", {"input_size": 2, "hidden_size": 4})))
        self.assertEqual(gru["cpu"]["origens_por_chamada"], report["tradicionais"]["arx"]["simulacao"]["origens_por_chamada"])
        self.assertIn("torch", report["ambiente"])
        self.assertIn("cpu_percentual", report["carga_inicial"])
        self.assertNotIn("gpu", report["carga_inicial"])   # sem cuda pedido, a GPU nem é consultada

    def test_refuses_existing_folder_and_unknown_device(self):
        (self.root / "existe").mkdir()
        with self.assertRaises(FileExistsError):
            self.run_medir("existe")
        with self.assertRaises(ValueError):
            self.run_medir("device-errado", dispositivos="tpu")
        self.assertFalse((self.root / "device-errado").exists())

    def test_a_path_inside_the_final_test_folder_is_refused(self):
        with self.assertRaises(ValueError):
            custo.guarded(self.data_dir / "teste-final" / "dados-teste-final.npz")


if __name__ == "__main__":
    unittest.main()
