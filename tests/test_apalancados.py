"""Tests de las familias del investigador del 12 dic 2026 y de los ETFs sintéticos."""

import numpy as np
import pandas as pd

from src.backtest.engine import run_backtest
from src.data.sinteticos import anadir_apalancados, serie_apalancada
from src.research.familias import cambio_de_mes, momentum_dual, tendencia_apalancada

SIN_TIPOS = pd.DataFrame()   # tipos vacíos: financiación = solo el diferencial


def test_serie_apalancada_multiplica_y_cobra_costes():
    idx = pd.bdate_range("2020-01-01", periods=3)
    s = pd.Series([100.0, 101.0, 99.99], index=idx)
    x3 = serie_apalancada(s, 3, SIN_TIPOS)
    assert x3.iloc[0] == 100.0
    r = x3.pct_change().iloc[1]
    assert 0.0299 < r < 0.03          # 3 × 1 % menos un coste diario pequeño
    assert x3.iloc[2] < x3.iloc[1]


def test_anadir_apalancados_solo_si_hay_indice():
    idx = pd.bdate_range("2020-01-01", periods=5)
    p = pd.DataFrame({"SPY": np.linspace(100, 104, 5)}, index=idx)
    out = anadir_apalancados(p, SIN_TIPOS)
    assert {"SPYx2", "SPYx3"} <= set(out.columns)
    assert "QQQx3" not in out.columns


def test_tendencia_apalancada_con_banda_no_entra_hasta_superarla():
    idx = pd.bdate_range("2020-01-01", periods=30)
    spy = pd.Series([100.0] * 10 + [102.0] * 10 + [110.0] * 10, index=idx)
    p = pd.DataFrame({"SPY": spy, "SPYx2": spy})
    obj = tendencia_apalancada(p, ["SPY"], activo="SPYx2", dias=5, banda_entrada=0.04, banda_salida=0.03)
    assert obj["SPY"].fillna(0).eq(0).all()
    assert obj["SPYx2"].iloc[12] == 0.0      # +2 % sobre la media: no basta con banda del 4 %
    assert obj["SPYx2"].iloc[21] == 1.0      # +8 % sobre la media: dentro


def test_cambio_de_mes_gana_los_dias_correctos():
    idx = pd.bdate_range("2021-01-01", "2021-03-31")
    p = pd.DataFrame({"SPY": np.linspace(100, 110, len(idx))}, index=idx)
    obj = cambio_de_mes(p, ["SPY"], activo="SPY", dias_antes=4, dias_despues=3)
    # Con el motor (ejecución al cierre siguiente) la posición debe GANAR la
    # rentabilidad de los 4 últimos días de enero y los 3 primeros de febrero.
    res = run_backtest(p, obj, {"SPY": "equity"})
    invertido = res.pesos["SPY"].shift(1).fillna(0) > 0   # posición con la que se gana el día
    ene, feb = idx[idx.month == 1], idx[idx.month == 2]
    assert invertido[ene[-4:]].all() and not invertido[ene[-5]]
    assert invertido[feb[:3]].all() and not invertido[feb[3]]


def test_momentum_dual_elige_bonos_si_eeuu_no_bate_a_las_letras():
    idx = pd.bdate_range("2015-01-01", "2017-01-31")
    n = len(idx)
    p = pd.DataFrame({"SPY": np.linspace(100, 90, n), "VGK": np.linspace(100, 95, n),
                      "IEF": np.linspace(100, 101, n)}, index=idx)
    obj = momentum_dual(p, ["SPY", "VGK", "IEF"], meses=12).dropna(how="all")
    assert (obj["IEF"] == 1.0).all()
    p2 = pd.DataFrame({"SPY": np.linspace(100, 150, n), "VGK": np.linspace(100, 170, n),
                       "IEF": np.linspace(100, 101, n)}, index=idx)
    obj2 = momentum_dual(p2, ["SPY", "VGK", "IEF"], meses=12).dropna(how="all")
    assert (obj2["VGK"] == 1.0).all()


def test_momentum_semanal_decide_el_domingo_con_la_semana_cerrada():
    from src.research.familias import momentum_semanal
    idx = pd.date_range("2024-01-01", periods=210, freq="D")         # empieza en lunes
    s = np.r_[np.linspace(100, 160, 105), np.linspace(160, 90, 105)]   # (los pesos por riesgo necesitan ~60 días)
    p = pd.DataFrame({"BTC-USD": s, "ETH-USD": s}, index=idx)
    obj = momentum_semanal(p, ["BTC-USD", "ETH-USD"])
    cambios = obj.dropna(how="all")
    assert all(d.dayofweek == 6 or d in cambios.index[:1] for d in cambios.index)
    assert obj["BTC-USD"].ffill().iloc[100] > 0 and obj["BTC-USD"].ffill().iloc[-1] == 0


def test_cruce_medias_comprado_solo_con_la_rapida_encima():
    from src.research.familias import cruce_medias
    idx = pd.date_range("2024-01-01", periods=200, freq="D")
    s = np.r_[np.linspace(100, 150, 100), np.linspace(150, 60, 100)]
    p = pd.DataFrame({"BTC-USD": s}, index=idx)
    obj = cruce_medias(p, ["BTC-USD"], rapida=5, lenta=20).ffill()
    assert obj["BTC-USD"].iloc[95] > 0 and obj["BTC-USD"].iloc[-1] == 0
