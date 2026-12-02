"""Verificações da fase pós-teste: registro de famílias (redes_pos_teste) e executor (experimento_pos_teste).

Rodam na CPU com dados temporários: cópia de config-duffing-v2.json com a semente 4242 (fora do pré-registro) e
3/2/2 trajetórias de 600 entradas, gerados por `protocolo_v2.generate_from_config` numa pasta de `tempfile` (fora
do repositório). Os treinos rodam em processos próprios, como no executor, com no máximo 2 épocas (--smoke). O
teste de CUDA só roda com `torch.cuda.is_available()`.

    cd experimentos && CUDA_VISIBLE_DEVICES= PYTHONUTF8=1 python -m unittest test_pos_teste -v
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

import experimento_neural_v2
import experimento_pos_teste as ept
import redes_pos_teste as redes
import treino_neural_v2 as tn
from protocolo_v2 import (build_members, evaluation_settings, freeze_selection, generate_from_config,
                          load_development, load_frozen_selection, sha256_file, validation_score)

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
HAS_MAMBA1 = (HERE / "mamba1_referencia.py").is_file()
LABELS = [f"lr{r}-{loss}" for r in ("1e-3", "3e-3", "1e-2") for loss in ("one_step", "multi_step")]


def make_data(root):
    config = json.loads((HERE / "config-duffing-v2.json").read_text(encoding="utf-8"))
    config["seed"] = 4242
    config["scenario"] = "temporário (testes do executor pós-teste)"
    config["data"].update(train_episodes=3, validation_episodes=2, test_episodes=2, steps=600)
    path = Path(root) / "config-temporaria.json"
    path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return generate_from_config(path, Path(root) / "dados")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def tree_hashes(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(folder).rglob("*")) if p.is_file()}


def state_of(path):
    return torch.load(path, map_location="cpu", weights_only=True)["estado"]


def override_scores(module, scores):
    """Troca a nota da etapa 1 de alguns candidatos: muda só a escolha, nenhum treino."""
    real = module.candidate_entry

    def patched(plan, lr, loss, records, stage, *rest, **kwargs):
        entry = real(plan, lr, loss, records, stage, *rest, **kwargs)
        if stage == 1 and entry["rotulo"] in scores:
            entry["nota"] = scores[entry["rotulo"]]
        return entry
    return mock.patch.object(module, "candidate_entry", patched)


def check_freeze(test, run_dir, selection_dir, data_dir, family):
    """A entrada de família congela, reconstrói pelo adaptador e dá a mesma nota."""
    entry = experimento_neural_v2.family_entry(run_dir, selection_dir)
    test.assertEqual(entry["adaptador"], "redes_pos_teste:load_member")
    families = {family: entry, "persistencia": {"adaptador": "persistencia", "escolha": {},
                                                "nota_validacao": {"rmse_trajetoria_m": 1.0},
                                                "membros": [{"semente": None}]}}
    path = Path(selection_dir) / "selecao-congelada.json"
    freeze_selection(path, scenario="teste", data_dir=data_dir, families=families, best_traditional="persistencia",
                     code_files=redes.code_files(family))
    frozen = load_frozen_selection(path)
    development, _ = load_development(data_dir)
    members = build_members(frozen["familias"][family], {"selection_dir": Path(selection_dir),
                                                         "development": development},
                            code_sha256=frozen["codigo_sha256"])
    label = {"gru": "GRU", "mamba3": "Mamba-3", "mamba1": "Mamba-1"}[family]
    test.assertEqual([m.name for m in members], [f"{label} (semente {s})" for s in entry["escolha"]["sementes"]])
    settings = evaluation_settings(read(Path(data_dir) / "config.json"))
    test.assertEqual(validation_score(members, development, settings)["score"],
                     entry["nota_validacao"]["rmse_trajetoria_m"])
    test.assertEqual(entry["nota_validacao"]["maior_diferenca_relativa_treino_recalculo"], 0.0)
    return entry


class RegistryChecks(unittest.TestCase):
    def count(self, family):
        torch.manual_seed(0)
        return tn.count_parameters(redes.build_network(family, redes.ARCHITECTURES[family]))

    def test_parameter_counts(self):
        self.assertEqual(self.count("mamba3"), 34949)
        self.assertEqual(self.count("gru"), 35087)
        self.assertEqual(redes.EXPECTED_PARAMETERS, {"mamba3": 34949, "gru": 35087, "mamba1": 34945})
        self.assertEqual(redes.ARCHITECTURES["mamba1"],
                         {"d_model": 64, "n_layers": 1, "d_state": 21, "d_conv": 4, "expand": 2})

    @unittest.skipUnless(HAS_MAMBA1, "experimentos/mamba1_referencia.py ainda não existe")
    def test_mamba1_parameter_count(self):
        self.assertEqual(self.count("mamba1"), 34945)

    def test_mamba1_is_imported_only_when_needed(self):
        code = ("import sys, redes_pos_teste as r; r.install(); "
                "r.build_network('gru', r.ARCHITECTURES['gru']); r.build_network('mamba3', r.ARCHITECTURES['mamba3']); "
                "print('mamba1_referencia' in sys.modules)")
        out = subprocess.run([sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True,
                             env=dict(os.environ, PYTHONUTF8="1"), check=True)
        self.assertEqual(out.stdout.strip(), "False")

    def test_install_changes_only_memory(self):
        path = HERE / "treino_neural_v2.py"
        before = (sha256_file(path), hashlib.sha256(path.read_bytes()).hexdigest())
        labels = {k: v for k, v in tn.FAMILY_LABELS.items() if k != "mamba1"}
        families = set(tn.PRE_REGISTERED["families"])
        redes.install()
        redes.install()
        self.assertTrue(redes.installed())
        self.assertIs(tn.build_network, redes.build_network)
        self.assertEqual(tn.FAMILY_LABELS["mamba1"], "Mamba-1")
        self.assertEqual({k: v for k, v in tn.FAMILY_LABELS.items() if k != "mamba1"}, labels)
        self.assertEqual(labels, {"mamba3": "Mamba-3", "gru": "GRU"})
        self.assertEqual(set(tn.PRE_REGISTERED["families"]), families)
        self.assertEqual((sha256_file(path), hashlib.sha256(path.read_bytes()).hexdigest()), before)
        frozen_plan = REPO / "resultados" / "e005-mamba3-v1" / "plano.json"
        if frozen_plan.is_file():  # o hash congelado da execução confirmatória
            self.assertEqual(read(frozen_plan)["codigo_sha256"]["experimentos/treino_neural_v2.py"], before[0])

    def test_registry_builds_the_same_networks_as_the_frozen_code(self):
        self.assertIsNotNone(redes.ORIGINAL_BUILD_NETWORK)
        for family in ("mamba3", "gru"):
            torch.manual_seed(5)
            a = redes.ORIGINAL_BUILD_NETWORK(family, redes.ARCHITECTURES[family]).state_dict()
            torch.manual_seed(5)
            b = redes.build_network(family, redes.ARCHITECTURES[family]).state_dict()
            self.assertEqual(list(a), list(b))
            for key in a:
                torch.testing.assert_close(a[key], b[key], rtol=0, atol=0)
        with self.assertRaises(KeyError):
            redes.build_network("mamba2", {})

    def test_constants_follow_the_pre_registration(self):
        redes.check_constants()
        self.assertEqual(redes.BASE_LEARNING_RATES, tn.PRE_REGISTERED["learning_rates"])
        self.assertEqual(redes.EDGE_EXTENSION, {"abaixo": 3e-4, "acima": 3e-2})
        self.assertEqual(redes.LONG_TRAINING, {"loss": "multi_step", "max_epochs": 600, "max_minutes": 240,
                                               "seeds": [1, 2, 3, 4, 5]})
        self.assertEqual(redes.extension_rate(1e-3), 3e-4)
        self.assertEqual(redes.extension_rate(1e-2), 3e-2)
        self.assertIsNone(redes.extension_rate(3e-3))
        values = ept.network_values({}, smoke=False, mode="longo")
        self.assertEqual(values["losses"]["multi_step"]["max_epochs"], 600)
        self.assertEqual(values["losses"]["multi_step"]["max_minutes"], 240)
        self.assertEqual(values["losses"]["one_step"], tn.PRE_REGISTERED["losses"]["one_step"])
        busca = ept.network_values({}, smoke=False, mode="busca")
        self.assertEqual(busca, tn.PRE_REGISTERED)
        for key in ("batch_size", "optimizer", "weight_decay", "grad_clip", "lr_schedule", "eval_every",
                    "patience_evaluations", "selection_seeds", "final_seeds"):
            self.assertEqual(values[key], tn.PRE_REGISTERED[key], key)
        self.assertEqual((busca["losses"]["one_step"]["max_minutes"], busca["losses"]["multi_step"]["max_minutes"]),
                         (90, 120))


class ExecutorChecks(unittest.TestCase):
    """O executor na CPU com a GRU; a base do modo `extensao` vem do executor congelado em --smoke."""

    @classmethod
    def setUpClass(cls):
        cls.saved = (os.environ.get("TCC_DEVICE"), torch.get_num_threads(),
                     torch.are_deterministic_algorithms_enabled())
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name).resolve()
        cls.data_dir = make_data(cls.root).resolve()
        cls.base = cls.root / "base-original"  # escolha levada à borda de cima (lr1e-2-one_step) pela nota
        with override_scores(experimento_neural_v2, {"lr1e-2-one_step": 1e-6}):
            experimento_neural_v2.main(["--dados", str(cls.data_dir), "--familia", "gru", "--saida", str(cls.base),
                                        "--device", "cpu", "--smoke"])
        cls.busca = cls.root / "busca"
        cls.busca_code = ept.main(cls.arguments("busca", cls.busca))

    @classmethod
    def tearDownClass(cls):
        device, threads, deterministic = cls.saved
        if device is None:
            os.environ.pop("TCC_DEVICE", None)
        else:
            os.environ["TCC_DEVICE"] = device
        torch.set_num_threads(threads)
        torch.use_deterministic_algorithms(deterministic)
        cls.tmp.cleanup()

    @classmethod
    def arguments(cls, mode, out, *extra, family="gru", smoke=True):
        return [mode, "--dados", str(cls.data_dir), "--familia", family, "--saida", str(out), "--device", "cpu",
                *(["--smoke"] if smoke else []), *extra]

    def test_outside_the_repository(self):
        self.assertNotIn(REPO, self.root.parents)

    def test_same_training_as_the_frozen_executor(self):
        for label in LABELS:
            for seed in (1, 2):
                folder = f"treinos/{label}/semente{seed}"
                a, b = read(self.base / folder / "treino.json"), read(self.busca / folder / "treino.json")
                self.assertEqual(a["trabalho"], b["trabalho"], folder)
                self.assertEqual([e["perda_treino"] for e in a["epocas"]], [e["perda_treino"] for e in b["epocas"]])
                self.assertEqual(a["avaliacoes"][-1]["rmse_validacao_m"], b["avaliacoes"][-1]["rmse_validacao_m"])
                self.assertEqual(a["melhor_rmse_validacao_m"], b["melhor_rmse_validacao_m"])
                self.assertNotIn("maquina", a)
                self.assertEqual(set(b["maquina"]) >= {"hostname", "gpu", "python", "torch", "cuda", "cudnn",
                                                       "cpu_count", "plataforma"}, True)
                sa, sb = state_of(self.base / folder / "modelo.pt"), state_of(self.busca / folder / "modelo.pt")
                self.assertEqual(list(sa), list(sb))
                for key in sa:
                    torch.testing.assert_close(sa[key], sb[key], rtol=0, atol=0)

    def test_search_gives_a_family_entry_for_freeze_selection(self):
        self.assertEqual(self.busca_code, 0)
        plan = read(self.busca / "plano.json")
        self.assertEqual(plan["formato"], ept.PLAN_FORMAT)
        self.assertEqual(plan["natureza"], "exploratória pós-teste (adendo de 02/12/2026); não muda H1–H3")
        self.assertEqual(plan["dados"]["diretorio"], str(self.data_dir))
        self.assertTrue({"experimentos/redes_pos_teste.py", "experimentos/experimento_pos_teste.py",
                         "experimentos/treino_neural_v2.py", "experimentos/protocolo_v2.py",
                         "experimentos/avaliar_teste_final.py"} <= set(plan["codigo_sha256"]))
        self.assertNotIn("experimentos/mamba1_referencia.py", plan["codigo_sha256"])
        selection = read(self.busca / "selecao-validacao.json")
        self.assertEqual(selection["formato"], experimento_neural_v2.SELECTION_FORMAT)
        labels = [c["rotulo"] for c in selection["candidatos"]]
        self.assertEqual(labels[:6], LABELS)
        extension = selection["extensao"]
        if extension["feita"]:  # a escolha natural caiu na borda: a extensão vem no fim da grade
            new = "3e-4" if extension["borda"] == "abaixo" else "3e-2"
            self.assertEqual(labels[6:], [f"lr{new}-one_step", f"lr{new}-multi_step"])
        else:
            self.assertEqual(len(labels), 6)
        entry = selection["entrada_familia"]
        self.assertEqual(entry["escolha"]["natureza"], redes.NATURE)
        self.assertIn("taxa_na_borda", entry["escolha"])
        self.assertEqual([m["semente"] for m in entry["membros"]], [1, 2, 3, 4, 5])
        check_freeze(self, self.busca, self.root / "selecao-busca", self.data_dir, "gru")
        execution = read(self.busca / "execucao.json")
        self.assertEqual(execution["status"], "concluido")
        self.assertFalse((self.busca / ept.FAILURES_FILE).exists())

    def test_forced_edge_extension_changes_the_choice(self):
        out = self.root / "busca-borda"
        shutil.copytree(self.busca, out)  # mesma execução: a retomada só treina o que falta
        scores = {"lr1e-3-one_step": 1e-6, "lr3e-4-multi_step": 1e-7}
        with override_scores(ept, scores):
            self.assertEqual(ept.main(self.arguments("busca", out)), 0)
        selection = read(out / "selecao-validacao.json")
        extension = selection["extensao"]
        self.assertTrue(extension["feita"])
        self.assertEqual((extension["borda"], extension["taxa_extra"]), ("abaixo", 3e-4))
        self.assertEqual((extension["escolhida_antes"], extension["escolhida_depois"], extension["mudou"]),
                         ("lr1e-3-one_step", "lr3e-4-multi_step", True))
        self.assertEqual([c["rotulo"] for c in selection["candidatos"]],
                         LABELS + ["lr3e-4-one_step", "lr3e-4-multi_step"])
        self.assertEqual([a["rotulo"] for a in selection["etapa_2"]][-1], "lr3e-4-multi_step")
        self.assertIn("lr1e-3-one_step", [a["rotulo"] for a in selection["etapa_2"]])
        self.assertEqual(selection["escolhida"], "lr3e-4-multi_step")
        entry = selection["entrada_familia"]
        self.assertEqual([m["artefatos"]["modelo"] for m in entry["membros"]],
                         [f"treinos/lr3e-4-multi_step/semente{s}/modelo.pt" for s in range(1, 6)])
        self.assertTrue(entry["escolha"]["taxa_na_borda"])
        self.assertEqual(entry["escolha"]["grade_de_taxas"], [3e-4, 1e-3, 3e-3, 1e-2])
        self.assertTrue(extension["taxa_final_na_borda_da_grade_estendida"])
        self.assertFalse(any((out / "treinos").glob("lr1e-4-*")))  # nunca uma segunda extensão
        ran = read(out / "execucao.json")["invocacoes"][-1]["treinos_rodados"]
        self.assertTrue({f"lr3e-4-{loss}/semente{s}" for loss in ("one_step", "multi_step") for s in (1, 2)}
                        | {f"lr3e-4-multi_step/semente{s}" for s in (3, 4, 5)} <= set(ran))
        self.assertFalse(any(r.startswith(("lr3e-3", "lr1e-2")) for r in ran))
        self.assertEqual(entry["nota_validacao"]["maior_diferenca_relativa_treino_recalculo"], 0.0)

    def test_extension_over_an_existing_search(self):
        base_before = tree_hashes(self.base)
        out = self.root / "extensao"
        arguments = self.arguments("extensao", out, "--base", str(self.base), "--taxa-extra", "0.03")
        # empate exato com a escolha da base: favorece a grade original (as novas ficam no fim)
        with override_scores(ept, {"lr3e-2-one_step": 1e-6, "lr3e-2-multi_step": 1e-6}):
            self.assertEqual(ept.main(arguments), 0)
        selection = read(out / "selecao-validacao.json")
        extension = selection["extensao"]
        self.assertEqual((extension["escolhida_antes"], extension["escolhida_depois"], extension["mudou"]),
                         ("lr1e-2-one_step", "lr1e-2-one_step", False))
        self.assertEqual([c["rotulo"] for c in selection["candidatos"]],
                         LABELS + ["lr3e-2-one_step", "lr3e-2-multi_step"])
        self.assertEqual([c["origem"] for c in selection["candidatos"]], ["base"] * 6 + ["esta execução"] * 2)
        base_selection = read(self.base / "selecao-validacao.json")
        self.assertEqual([c["nota"] for c in selection["candidatos"][:6]],
                         [c["nota"] for c in base_selection["candidatos"]])
        self.assertEqual(selection["etapa_2"], [])
        entry = selection["entrada_familia"]
        self.assertEqual([m["artefatos"]["modelo"] for m in entry["membros"]],
                         [f"../base-original/treinos/lr1e-2-one_step/semente{s}/modelo.pt" for s in range(1, 6)])
        self.assertEqual(set(entry["escolha"]["origem_dos_membros"].values()), {"base"})
        self.assertEqual(sorted(p.name for p in (out / "treinos").iterdir()), ["lr3e-2-multi_step", "lr3e-2-one_step"])
        check_freeze(self, out, self.root / "selecao-extensao", self.data_dir, "gru")
        self.assertEqual(read(out / "plano.json")["extensao"]["base"]["escolhida"], "lr1e-2-one_step")

        changed = self.root / "extensao-muda"  # a mesma execução, com a escolha mudando para a taxa nova
        shutil.copytree(out, changed)
        with override_scores(ept, {"lr3e-2-multi_step": 1e-7}):
            self.assertEqual(ept.main(self.arguments("extensao", changed, "--base", str(self.base),
                                                     "--taxa-extra", "0.03")), 0)
        selection = read(changed / "selecao-validacao.json")
        self.assertEqual((selection["extensao"]["mudou"], selection["escolhida"]), (True, "lr3e-2-multi_step"))
        entry = selection["entrada_familia"]
        self.assertEqual([m["artefatos"]["modelo"] for m in entry["membros"]],
                         [f"treinos/lr3e-2-multi_step/semente{s}/modelo.pt" for s in range(1, 6)])
        self.assertEqual(sorted(read(changed / "execucao.json")["invocacoes"][-1]["treinos_rodados"]),
                         [f"lr3e-2-multi_step/semente{s}" for s in (3, 4, 5)])
        check_freeze(self, changed, self.root / "selecao-extensao-muda", self.data_dir, "gru")

        for wrong, error in ((["--taxa-extra", "0.0003"], ValueError), (["--taxa-extra", "0.1"], ValueError)):
            with self.assertRaises(error):
                ept.main(self.arguments("extensao", self.root / "extensao-errada", "--base", str(self.base), *wrong))
        with self.assertRaises(ValueError):  # outra família
            ept.main(self.arguments("extensao", self.root / "extensao-errada", "--base", str(self.base),
                                    "--taxa-extra", "0.03", family="mamba3"))
        with self.assertRaises(ValueError):  # a saída não pode ficar dentro da base
            ept.main(self.arguments("extensao", self.base / "dentro", "--base", str(self.base), "--taxa-extra", "0.03"))
        self.assertFalse((self.root / "extensao-errada").exists())
        self.assertEqual(tree_hashes(self.base), base_before)  # nada escrito na base

    def test_resume_runs_only_what_is_missing(self):
        out = self.root / "retomada"
        shutil.copytree(self.busca, out)
        removed = out / "treinos" / "lr3e-3-one_step" / "semente2" / "treino.json"
        before = state_of(removed.parent / "modelo.pt")
        removed.unlink()  # o modelo.pt fica: resto de um treino interrompido
        self.assertEqual(ept.main(self.arguments("busca", out)), 0)
        runs = read(out / "execucao.json")["invocacoes"]
        self.assertEqual(runs[-1]["treinos_rodados"], ["lr3e-3-one_step/semente2"])
        after = state_of(removed.parent / "modelo.pt")
        for key in before:
            torch.testing.assert_close(after[key], before[key], rtol=0, atol=0)
        self.assertEqual(ept.main(self.arguments("busca", out)), 0)
        self.assertEqual(read(out / "execucao.json")["invocacoes"][-1]["treinos_rodados"], [])

    def test_a_failing_training_does_not_block_the_queue(self):
        out = self.root / "falha"
        target = "longo-2ep-lr3e-3-multi_step/semente3"
        arguments = self.arguments("longo", out, "--taxa", "0.003", "--paralelo", "2")
        with mock.patch.dict(os.environ, {ept.FAILURE_HOOK: target}):
            self.assertEqual(ept.main(arguments), 1)
        failures = [json.loads(line) for line in (out / ept.FAILURES_FILE).read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(f["pasta"], f["tentativa"], f["codigo_saida"]) for f in failures],
                         [(f"treinos/{target}", 1, 1)])
        self.assertTrue(any("falha proposital" in line for line in failures[0]["log_final"]))
        done = sorted(p.parent.name for p in (out / "treinos").glob("*/semente*/treino.json"))
        self.assertEqual(done, ["semente1", "semente2", "semente4", "semente5"])
        self.assertFalse((out / "selecao-validacao.json").exists())
        execution = read(out / "execucao.json")
        self.assertEqual(execution["status"], "incompleto")
        self.assertEqual(execution["invocacoes"][-1]["treinos_sem_concluir"], [f"treinos/{target}"])

        with mock.patch.dict(os.environ, {ept.FAILURE_HOOK: f"{target}:1"}):  # cai só na primeira tentativa
            self.assertEqual(ept.main(self.arguments("longo", out, "--taxa", "0.003", "--tentativas", "2")), 0)
        failures = (out / ept.FAILURES_FILE).read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(failures), 2)
        execution = read(out / "execucao.json")
        self.assertEqual(execution["status"], "concluido")
        self.assertEqual(execution["invocacoes"][-1]["treinos_rodados"], [target])
        selection = read(out / "selecao-validacao.json")
        entry = selection["entrada_familia"]
        self.assertEqual(entry["escolha"]["max_minutos"], 240)
        self.assertEqual([m["artefatos"]["modelo"] for m in entry["membros"]],
                         [f"treinos/longo-2ep-lr3e-3-multi_step/semente{s}/modelo.pt" for s in range(1, 6)])
        record = read(out / "treinos" / "longo-2ep-lr3e-3-multi_step" / "semente1" / "treino.json")
        self.assertEqual((record["treino"]["max_minutes"], record["treino"]["loss"]), (240, "multi_step"))

    def test_a_different_plan_is_refused(self):
        with self.assertRaises(ValueError):
            ept.main(self.arguments("busca", self.busca, "--sem-estender-borda"))
        with self.assertRaises(ValueError):
            ept.main(self.arguments("longo", self.busca, "--taxa", "0.003"))
        with self.assertRaises(ValueError):
            ept.main(self.arguments("busca", self.busca, smoke=False))
        occupied = self.root / "ocupada"
        occupied.mkdir()
        (occupied / "outra-coisa.txt").write_text("x", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            ept.main(self.arguments("longo", occupied, "--taxa", "0.003"))
        with self.assertRaises(ValueError):  # o treino longo é só nas taxas base
            ept.main(self.arguments("longo", self.root / "longo-fora", "--taxa", "0.03"))
        self.assertFalse((self.root / "longo-fora").exists())

    def test_relative_arguments_become_absolute_paths_outside_the_repository(self):
        work = self.root / "outra-pasta"
        work.mkdir()
        saved = os.getcwd()
        os.chdir(work)
        try:
            code = ept.main(["tempo", "--dados", os.path.relpath(self.data_dir, work), "--familia", "gru",
                             "--saida", "medida", "--device", "cpu", "--epocas", "3", "--perda", "one_step",
                             "--paralelo", "2"])
        finally:
            os.chdir(saved)
        self.assertEqual(code, 0)
        out = work / "medida"
        self.assertNotIn(REPO, out.parents)
        self.assertEqual(read(out / "plano.json")["dados"]["diretorio"], str(self.data_dir))
        for job_file in out.rglob("trabalho.json"):
            self.assertTrue(Path(read(job_file)["dados"]).is_absolute())
        timing = read(out / "tempo.json")
        self.assertEqual([g["processos"] for g in timing["grupos"]], [1, 2])
        self.assertEqual([len(g["por_processo"]) for g in timing["grupos"]], [1, 2])
        for group in timing["grupos"]:
            for process in group["por_processo"]:
                self.assertEqual(process["epocas"], 3)
                self.assertGreater(process["mediana_segundos_por_epoca"], 0)
        self.assertGreater(timing["vazao_relativa"], 0)
        self.assertEqual(timing["nproc"], os.cpu_count())
        self.assertIn("hostname", timing["maquina"])
        record = read(next(out.rglob("treino.json")))
        self.assertEqual(record["avaliacoes"], [])  # sem avaliação de validação
        self.assertFalse(any(out.rglob("modelo.pt")))

    @unittest.skipUnless(HAS_MAMBA1, "experimentos/mamba1_referencia.py ainda não existe")
    def test_mamba1_runs_through_the_frozen_training_loop(self):
        out = self.root / "mamba1-longo"
        self.assertEqual(ept.main(self.arguments("longo", out, "--taxa", "0.003", family="mamba1")), 0)
        plan = read(out / "plano.json")
        self.assertIn("experimentos/mamba1_referencia.py", plan["codigo_sha256"])
        record = read(out / "treinos" / "longo-2ep-lr3e-3-multi_step" / "semente1" / "treino.json")
        self.assertEqual((record["familia"], record["parametros"]), ("mamba1", 34945))
        entry = check_freeze(self, out, self.root / "selecao-mamba1", self.data_dir, "mamba1")
        self.assertEqual(entry["escolha"]["arquitetura"], redes.ARCHITECTURES["mamba1"])


@unittest.skipUnless(torch.cuda.is_available(), "sem GPU CUDA")
class CudaChecks(unittest.TestCase):
    def test_short_cuda_run(self):
        saved = (os.environ.get("TCC_DEVICE"), torch.get_num_threads(), torch.are_deterministic_algorithms_enabled())
        try:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                data_dir = make_data(root)
                families = ["mamba3"] + (["mamba1"] if HAS_MAMBA1 else [])
                for family in families:
                    out = root / f"longo-{family}"
                    code = ept.main(["longo", "--dados", str(data_dir), "--familia", family, "--saida", str(out),
                                     "--device", "cuda", "--smoke", "--taxa", "0.003", "--paralelo", "3"])
                    self.assertEqual(code, 0)
                    record = read(out / "treinos" / "longo-2ep-lr3e-3-multi_step" / "semente1" / "treino.json")
                    self.assertEqual(record["dispositivo"], "cuda")
                    self.assertIsNotNone(record["maquina"]["gpu"])
                    entry = read(out / "selecao-validacao.json")["entrada_familia"]
                    self.assertEqual(entry["nota_validacao"]["maior_diferenca_relativa_treino_recalculo"], 0.0)
        finally:
            device, threads, deterministic = saved
            if device is None:
                os.environ.pop("TCC_DEVICE", None)
            else:
                os.environ["TCC_DEVICE"] = device
            torch.set_num_threads(threads)
            torch.use_deterministic_algorithms(deterministic)


if __name__ == "__main__":
    unittest.main()
