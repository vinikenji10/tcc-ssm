"""Fila de execuções longas da A3 (pré-registro, seção 6.3: uma fila só para a GPU).

Lê um arquivo de fila com uma tarefa por linha e roda as tarefas em ordem, uma de cada vez. Cada tarefa é uma
linha `nome | comando`, em que o comando é passado ao Python do `.venv` (sem shell). Linhas vazias e começadas por
`#` são ignoradas. O arquivo é relido ao fim de cada tarefa: dá para acrescentar tarefas sem parar a fila.

Para cada tarefa a fila grava, na pasta da fila, `<nome>.log` (saída do processo) e uma linha em `estado.jsonl`
(início, fim, código de saída, duração). Uma tarefa com linha de fim em `estado.jsonl` não roda de novo. Falha de
uma tarefa não para a fila: as tarefas seguintes são independentes (outro cenário ou outra família). A fila não
decide nada sobre o protocolo: só executa os comandos, que já recusam pastas existentes.

Uso (a partir da raiz do repositório):

    .venv\\Scripts\\python.exe experimentos/fila_execucoes.py --fila <arquivo da fila> --pasta <pasta de registros>
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def read_tasks(path):
    tasks = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, sep, command = line.partition("|")
        if not sep or not name.strip() or not command.strip():
            raise ValueError(f"Linha de fila inválida: {raw!r}")
        tasks.append((name.strip(), shlex.split(command.strip(), posix=True)))
    names = [n for n, _ in tasks]
    if len(names) != len(set(names)):
        raise ValueError("Nomes de tarefa repetidos na fila.")
    return tasks


def finished(state_file):
    done = set()
    if state_file.exists():
        for line in state_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                if record.get("evento") == "fim":
                    done.add(record["tarefa"])
    return done


def append(state_file, record):
    with state_file.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fila", type=Path, required=True)
    parser.add_argument("--pasta", type=Path, required=True)
    args = parser.parse_args(argv)
    args.pasta.mkdir(parents=True, exist_ok=True)
    state_file = args.pasta / "estado.jsonl"
    env = dict(os.environ, PYTHONUTF8="1")
    append(state_file, {"evento": "fila_iniciada", "quando": now(), "pid": os.getpid()})
    while True:
        done = finished(state_file)
        pending = [(n, c) for n, c in read_tasks(args.fila) if n not in done]
        if not pending:
            append(state_file, {"evento": "fila_vazia", "quando": now()})
            return 0
        name, command = pending[0]
        log = args.pasta / f"{name}.log"
        start = time.monotonic()
        append(state_file, {"evento": "inicio", "tarefa": name, "quando": now(), "comando": command})
        with log.open("a", encoding="utf-8") as handle:
            handle.write(f"# {now()} {' '.join(command)}\n")
            handle.flush()
            code = subprocess.call([sys.executable, *command], cwd=ROOT, env=env, stdout=handle,
                                   stderr=subprocess.STDOUT)
        append(state_file, {"evento": "fim", "tarefa": name, "quando": now(), "codigo": code,
                            "duracao_s": round(time.monotonic() - start, 1)})


if __name__ == "__main__":
    sys.exit(main())
