"""Tests de las familias del investigador del 26 dic 2026."""

import numpy as np
import pandas as pd

from src.research.familias import extremos_n_dias
from src.tactico.familias import momentum_transversal


def test_double_7s_entra_en_minimo_con_tendencia_y_sale_en_maximo():
    idx = pd.bdate_range("2020-01-01", periods=40)
    # Subida larga (por encima de la media de 10), retroceso a mínimo de 3 días y rebote.
    s = list(np.linspace(100, 130, 30)) + [128, 126, 125, 127, 131, 132, 133, 134, 135, 136]
    p = pd.DataFrame({"SPY": s, "SPYx3": s}, index=idx)
    obj = extremos_n_dias(p, ["SPY"], senal="SPY", activo="SPYx3", dias=3, media=10)
    assert obj["SPY"].fillna(0).eq(0).all()          # se invierte en el activo pedido, no en la señal
    assert obj["SPYx3"].iloc[29] == 0.0              # máximo: fuera
    assert obj["SPYx3"].iloc[30] == 1.0              # cierre = mínimo de 3 días, sobre la media: dentro
    assert obj["SPYx3"].iloc[32] == 1.0              # sigue bajando: sigue dentro
    assert obj["SPYx3"].iloc[33] == 0.0              # 127 = máximo de los 3 últimos cierres: sale


def test_double_7s_no_compra_bajo_la_media():
    idx = pd.bdate_range("2020-01-01", periods=30)
    p = pd.DataFrame({"SPY": np.linspace(130, 100, 30)}, index=idx)
    obj = extremos_n_dias(p, ["SPY"], dias=3, media=10)
    assert obj["SPY"].fillna(0).eq(0).all()


def _velas(precios):
    idx = pd.date_range("2024-01-01", periods=len(precios), freq="12h")   # empieza en lunes
    c = pd.Series(precios, index=idx, dtype=float)
    return pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1.0})


def test_transversal_con_orden_peores_compra_los_mas_debiles():
    n = 40
    ohlc = {"A": _velas(np.linspace(100, 140, n)), "B": _velas(np.linspace(100, 120, n)),
            "C": _velas(np.linspace(100, 80, n))}
    mom = momentum_transversal(ohlc, velas=4, mejores=1)
    rev = momentum_transversal(ohlc, velas=4, mejores=1, orden="peores")
    assert mom["A"]["entrada"].any() and not mom["C"]["entrada"].any()
    assert rev["C"]["entrada"].any() and not rev["A"]["entrada"].any()


def test_horario_quita_velas_de_yahoo_a_las_y_media():
    from src.data import horario
    idx = pd.DatetimeIndex(["2024-12-20 14:00", "2024-12-20 14:30", "2024-12-20 15:00", "2024-12-20 15:30"])
    df = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": [570.0, 581.0, 571.0, 586.0], "volume": 1.0},
                      index=idx)
    limpio = horario.solo_velas_en_punto(df)
    assert list(limpio["close"]) == [570.0, 571.0]


def test_horario_no_mezcla_yahoo_si_alpaca_falla(monkeypatch, tmp_path):
    from src.data import horario
    idx = pd.date_range("2026-12-01 14:00", periods=3, freq="h")
    previo = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0}, index=idx)
    guardados, yahoo = [], []
    monkeypatch.setattr(horario, "cargar_config",
                        lambda: {"mercados": {"acciones": {"activos": ["SPY"], "desde": "2020-01-01"}}})
    monkeypatch.setattr(horario, "activos_investigacion", lambda m: [])
    monkeypatch.setattr(horario, "cargar", lambda m, s: previo)
    monkeypatch.setattr(horario, "descargar_alpaca", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("caído")))
    monkeypatch.setattr(horario, "descargar_yahoo", lambda s: yahoo.append(s) or previo)
    monkeypatch.setattr(horario, "guardar", lambda df, m, s: guardados.append(s))
    horario.actualizar("acciones")
    assert yahoo == [] and guardados == []
