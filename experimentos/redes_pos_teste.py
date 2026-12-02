"""Redes da fase pós-teste (adendo de 02/12/2026): registro de famílias (Mamba-3, GRU e Mamba-1), constantes
do adendo e o adaptador "redes_pos_teste:load_member" da seleção pós-teste.

Natureza: exploratória pós-teste; não muda H1–H3.

Registro de famílias
--------------------
- `mamba3` → `experimento_mamba3.Mamba3Regressor`, arquitetura do pré-registro: 34.949 parâmetros.
- `gru` → `treino_neural_v2.GRURegressor`, arquitetura do pré-registro: 35.087 parâmetros.
- `mamba1` → `mamba1_referencia.Mamba1Regressor` (d_model 64, uma camada, d_state 21, d_conv 4, expand 2):
  34.945 parâmetros. Importado só quando a família é `mamba1`.

Substituição em memória (`install`)
-----------------------------------
O laço de treino, a simulação livre, o checkpoint e o adaptador são os congelados de `treino_neural_v2`, usados por
importação, sem cópia e sem edição do arquivo (o hash dele está nas seleções congeladas). Esse módulo constrói a rede
por `build_network(family, architecture)`, que só conhece `mamba3` e `gru`, e dá nome aos membros por
`FAMILY_LABELS`. `install()` faz duas mudanças, só no processo que a chama e só na memória:

1. `treino_neural_v2.build_network` passa a ser `build_network` deste módulo (o registro acima). Para `mamba3` e
   `gru` a construção é a mesma do original (mesma classe, mesmos argumentos, mesma ordem de sorteio dos pesos);
   `train_run` e `load_checkpoint` procuram o nome no módulo a cada chamada e passam a enxergar o `mamba1`.
2. `treino_neural_v2.FAMILY_LABELS` ganha a chave `mamba1` ("Mamba-1"); as chaves originais não mudam.

`PRE_REGISTERED` não é tocado. `install()` é idempotente. O executor pós-teste chama `install()` em cada processo de
treino e no processo principal; o adaptador `load_member` também a chama antes de reconstruir um membro.
"""
from __future__ import annotations

import copy
import importlib

import treino_neural_v2 as tn

ADAPTER_SPEC = "redes_pos_teste:load_member"
NATURE = "exploratória pós-teste (adendo de 02/12/2026); não muda H1–H3"

# Família → (módulo, classe). O módulo só é importado quando a família é construída.
FAMILIES = {
    "mamba3": ("experimento_mamba3", "Mamba3Regressor"),
    "gru": ("treino_neural_v2", "GRURegressor"),
    "mamba1": ("mamba1_referencia", "Mamba1Regressor"),
}
ARCHITECTURES = {
    "mamba3": copy.deepcopy(tn.PRE_REGISTERED["families"]["mamba3"]),
    "gru": copy.deepcopy(tn.PRE_REGISTERED["families"]["gru"]),
    "mamba1": {"d_model": 64, "n_layers": 1, "d_state": 21, "d_conv": 4, "expand": 2},
}
EXPECTED_PARAMETERS = {"mamba3": 34949, "gru": 35087, "mamba1": 34945}
NEW_LABELS = {"mamba1": "Mamba-1"}

# Código desta fase cujo hash entra no plano, na seleção de validação e na seleção pós-teste congelada (além de
# `protocolo_v2.DEFAULT_CODE_FILES` e `treino_neural_v2.NETWORK_CODE_FILES`).
CODE_FILES = ("experimentos/redes_pos_teste.py", "experimentos/experimento_pos_teste.py")
FAMILY_CODE_FILES = {"mamba1": ("experimentos/mamba1_referencia.py",)}

# Constantes do adendo pós-teste. Os demais valores (perdas, lote 32, AdamW, cosseno, recorte 1,0, avaliação a cada
# 10 épocas, paciência 10, sementes 1 e 2 na etapa 1 e 3, 4 e 5 na etapa 2, tetos de 90 e 120 min) vêm de
# `treino_neural_v2.PRE_REGISTERED`; `check_constants` recusa divergência.
BASE_LEARNING_RATES = [1e-3, 3e-3, 1e-2]
EDGE_EXTENSION = {"abaixo": 3e-4, "acima": 3e-2}
LONG_TRAINING = {"loss": "multi_step", "max_epochs": 600, "max_minutes": 240, "seeds": [1, 2, 3, 4, 5]}

_MARK = "_registro_pos_teste"


def network_class(family):
    """Classe da família; importa o módulo dela só agora (o `mamba1` não é importado para `mamba3` e `gru`)."""
    if family not in FAMILIES:
        raise KeyError(f"Família de rede desconhecida: {family}")
    module_name, class_name = FAMILIES[family]
    return getattr(importlib.import_module(module_name), class_name)


def build_network(family, architecture):
    """Inicialização na CPU (depois `.to(device)`), como `treino_neural_v2.build_network`, com o registro acima."""
    return network_class(family)(**architecture)


setattr(build_network, _MARK, True)
ORIGINAL_BUILD_NETWORK = tn.build_network if not getattr(tn.build_network, _MARK, False) else None


def install():
    """Aplica as substituições em memória descritas no cabeçalho. Idempotente; devolve o módulo `treino_neural_v2`."""
    if not getattr(tn.build_network, _MARK, False):
        if ORIGINAL_BUILD_NETWORK is not None and tn.build_network is not ORIGINAL_BUILD_NETWORK:
            raise RuntimeError("treino_neural_v2.build_network já foi substituído por outro código; não sobreponho.")
        tn.build_network = build_network
    for family, label in NEW_LABELS.items():
        if tn.FAMILY_LABELS.get(family, label) != label:
            raise RuntimeError(f"treino_neural_v2.FAMILY_LABELS[{family!r}] já tem outro rótulo.")
        tn.FAMILY_LABELS[family] = label
    return tn


def installed():
    return bool(getattr(tn.build_network, _MARK, False)) and all(tn.FAMILY_LABELS.get(f) == label
                                                                 for f, label in NEW_LABELS.items())


def check_parameters(family, architecture, count):
    """Na arquitetura do registro, a contagem precisa ser a esperada."""
    if architecture == ARCHITECTURES[family] and count != EXPECTED_PARAMETERS[family]:
        raise RuntimeError(f"{family}: {count} parâmetros; o esperado é {EXPECTED_PARAMETERS[family]}.")


def check_constants():
    """As constantes do adendo não podem divergir do pré-registro onde os dois falam da mesma coisa."""
    pr = tn.PRE_REGISTERED
    problems = []
    if [float(x) for x in BASE_LEARNING_RATES] != [float(x) for x in pr["learning_rates"]]:
        problems.append(f"taxas base {BASE_LEARNING_RATES} ≠ pré-registro {pr['learning_rates']}")
    if not EDGE_EXTENSION["abaixo"] < min(BASE_LEARNING_RATES) or not EDGE_EXTENSION["acima"] > max(BASE_LEARNING_RATES):
        problems.append(f"extensão de borda {EDGE_EXTENSION} não fica fora da grade")
    sensitivity = pr["sensitivity"]
    if (LONG_TRAINING["loss"], LONG_TRAINING["max_epochs"]) != (sensitivity["loss"], sensitivity["max_epochs"]):
        problems.append(f"treino longo {LONG_TRAINING} ≠ Emenda 2, item 5 {sensitivity}")
    if LONG_TRAINING["seeds"] != pr["final_seeds"] or LONG_TRAINING["seeds"] != sensitivity["seeds"]:
        problems.append("sementes do treino longo ≠ sementes finais do pré-registro")
    for family in ("mamba3", "gru"):
        if ARCHITECTURES[family] != pr["families"][family]:
            problems.append(f"arquitetura de {family} ≠ pré-registro")
        if EXPECTED_PARAMETERS[family] != pr["expected_parameters"][family]:
            problems.append(f"parâmetros de {family} ≠ pré-registro")
    if problems:
        raise ValueError("Constantes do adendo pós-teste divergem do pré-registro: " + "; ".join(problems))


def extension_rate(chosen_rate, rates=BASE_LEARNING_RATES):
    """Taxa da extensão única: 3e-4 se a escolhida for a menor da grade, 3e-2 se for a maior; senão None."""
    if chosen_rate == min(rates):
        return EDGE_EXTENSION["abaixo"]
    if chosen_rate == max(rates):
        return EDGE_EXTENSION["acima"]
    return None


def code_files(family):
    """Arquivos de código de uma execução desta fase (os do protocolo, os das redes e os novos)."""
    from protocolo_v2 import DEFAULT_CODE_FILES
    return sorted(set(DEFAULT_CODE_FILES) | set(tn.NETWORK_CODE_FILES) | set(CODE_FILES)
                  | set(FAMILY_CODE_FILES.get(family, ())))


def load_member(entry, member, context):
    """Adaptador "redes_pos_teste:load_member": `loader(entry, member, context)` de `protocolo_v2`.

    Chama `install()` e reconstrói o membro por `treino_neural_v2.load_member` / `load_checkpoint` (mesmo formato
    de checkpoint, "tcc-ssm/rede-neural/v1"). Dispositivo: variável TCC_DEVICE, ou `cuda` se houver, ou `cpu`.
    """
    install()
    return tn.load_member(entry, member, context)
