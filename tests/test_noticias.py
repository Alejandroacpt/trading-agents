import importlib.util
from pathlib import Path

import pandas as pd

spec = importlib.util.spec_from_file_location("evaluar_noticias", Path(__file__).resolve().parent.parent / "scripts" / "evaluar_noticias.py")
ev_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev_mod)


def _barras(precios):
    dias = [pd.Timestamp("2026-12-11").date() + pd.Timedelta(days=i) for i in range(len(precios))]
    return pd.DataFrame({"open": [p[0] for p in precios], "close": [p[1] for p in precios]}, index=dias)


def test_evaluar_acierto_y_signo():
    pred = pd.DataFrame([{"fecha": "2026-12-11", "hora_utc": "13:00", "ticker": "AAA", "direccion": "sube", "confianza": 4,
                          "horizonte_dias": 5, "categoria": "resultados", "titular": "x", "fuente": "y", "razon": "z"},
                         {"fecha": "2026-12-11", "hora_utc": "13:00", "ticker": "BBB", "direccion": "baja", "confianza": 3,
                          "horizonte_dias": 5, "categoria": "resultados", "titular": "x", "fuente": "y", "razon": "z"}])
    barras = {"AAA": _barras([(100, 103)] + [(103, 105)] * 5), "BBB": _barras([(50, 48)] + [(48, 47)] * 5),
              "SPY": _barras([(700, 701)] + [(701, 707)] * 5)}
    ev = ev_mod.evaluar(pred, barras)
    a, b = ev.iloc[0], ev.iloc[1]
    assert abs(a["r1"] - (0.03 - 0.001)) < 1e-9
    assert abs(a["exceso5"] - ((105 / 100 - 1) - (707 / 700 - 1) - 0.001)) < 1e-4
    assert abs(b["r1"] - (0.04 - 0.001)) < 1e-9             # predijo baja y bajó un 4 %
    assert a["estado"] == "en curso"
    assert "N" in ev_mod.informe(ev)
