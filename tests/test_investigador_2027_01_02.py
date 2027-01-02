"""Tests de las familias del investigador del 2 ene 2027."""

import numpy as np
import pandas as pd

from src.tactico.familias import acciones_en_movimiento, tendencia_industrias


def _velas(cierres_diarios):
    """Dos velas por día hábil (mañana y tarde, en UTC); la de la tarde cierra el día."""
    dias = pd.bdate_range("2024-01-01", periods=len(cierres_diarios))
    filas = []
    for d, c in zip(dias, cierres_diarios):
        for hora in (14, 18):
            filas.append((d + pd.Timedelta(hours=hora), c))
    idx = pd.DatetimeIndex([f[0] for f in filas])
    c = pd.Series([f[1] for f in filas], index=idx, dtype=float)
    return pd.DataFrame({"open": c, "high": c * 1.005, "low": c * 0.995, "close": c, "volume": 1.0})


def test_industrias_compra_en_ruptura_y_vende_al_perder_el_stop():
    # Lateral, ruptura al alza, subida y caída fuerte.
    s = [100.0] * 30 + list(np.linspace(101, 120, 15)) + list(np.linspace(118, 90, 15))
    df = _velas(s)
    t = tendencia_industrias({"A": df}, entrada=10, salida=20, k=1.0)["A"]
    entradas = t.index[t["entrada"]]
    salidas = t.index[t["salida"]]
    assert len(entradas) > 0 and len(salidas) == 1
    assert entradas[0] > df.index[59]                       # no antes de la ruptura
    assert all(i.hour == 18 for i in entradas)              # solo en la última vela del día
    assert salidas[0] > entradas[0]
    assert (t.loc[entradas, "stop"] > 0).all()               # distancia al stop positiva al entrar


def test_industrias_no_compra_en_lateral():
    df = _velas([100.0] * 60)
    t = tendencia_industrias({"A": df})["A"]
    assert not t["entrada"].any()


def test_clenow_compra_el_mas_fuerte_con_indice_alcista():
    n = 260
    fuerte = list(100 * np.exp(np.linspace(0, 0.6, n)))
    flojo = list(100 * np.exp(np.linspace(0, 0.05, n)))
    indice = list(np.linspace(100, 150, n))
    ohlc = {"SPY": _velas(indice), "A": _velas(fuerte), "B": _velas(flojo), "C": _velas(flojo[::-1])}
    sen = acciones_en_movimiento(ohlc, dias=90, fraccion=0.2)
    assert sen["A"]["entrada"].any()                         # el 20 % mejor de 3 = 1 activo: A
    assert not sen["B"]["entrada"].any() and not sen["C"]["entrada"].any()
    assert not sen["SPY"]["entrada"].any()                   # el índice solo filtra
    assert all(i.dayofweek == 2 for i in sen["A"].index[sen["A"]["entrada"]])   # miércoles


def test_clenow_no_compra_con_indice_bajista():
    n = 260
    fuerte = list(100 * np.exp(np.linspace(0, 0.6, n)))
    ohlc = {"SPY": _velas(list(np.linspace(150, 100, n))), "A": _velas(fuerte)}
    sen = acciones_en_movimiento(ohlc)
    assert not sen["A"]["entrada"].any()
