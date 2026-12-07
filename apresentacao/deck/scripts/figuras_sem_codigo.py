"""Gera as figuras do relatório com os nomes dos cenários no lugar dos códigos (só para o deck).
Mesmo script, mesmos arquivos de resultados; muda só o dicionário de títulos."""
import sys
from pathlib import Path
raiz = Path(sys.argv[1]); saida = Path(sys.argv[2])
sys.path.insert(0, str(raiz / "experimentos"))
import figuras_relatorio_3 as f
f.SCENARIO_TITLES = {"E005": "Duffing sem ruído", "E006": "Duffing com ruído", "E007": "Silverbox (camada B)",
                     "E008a": "Saturação e atrito, patamares", "E008b": "Saturação e atrito, multisseno"}
f.main(["--mapa", str(raiz / "relatorio-3" / "mapa-resultados.json"), "--figuras", str(saida / "figuras"),
        "--tabelas", str(saida / "tabelas")])
