import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.research import radar  # noqa: E402


def test_clasificar_candidata_y_pierde_fuelle():
    buena = {"sharpe_12m": 1.5, "sharpe_total": 0.4, "rent_12m": 0.20, "operaciones_12m": None}
    assert radar.clasificar(buena, 0.08, operando=False) == "candidata"
    assert radar.clasificar({**buena, "rent_12m": 0.05}, 0.08, operando=False) == ""        # no bate al SPY
    assert radar.clasificar({**buena, "sharpe_total": -0.1}, 0.08, operando=False) == ""    # sin base a largo plazo
    assert radar.clasificar({**buena, "operaciones_12m": 3}, 0.08, operando=False) == ""    # pocas operaciones
    assert radar.clasificar({**buena, "sharpe_12m": -0.5}, 0.08, operando=True) == "pierde_fuelle"
    assert radar.clasificar(buena, 0.08, operando=True) == ""


def test_resumen_periodos_usa_los_ultimos_12_meses():
    idx = pd.bdate_range("2020-01-01", "2024-12-31")
    r = pd.Series(0.0, index=idx)
    r[r.index > "2024-01-01"] = 0.001                      # solo gana el último año
    m = radar.resumen_periodos(r)
    assert m["rent_12m"] > 0.2 and abs(m["rent_6m"] - ((1.001) ** len(radar.tramo(r, 6)) - 1)) < 1e-9
