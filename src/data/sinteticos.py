"""
ETFs APALANCADOS SINTÉTICOS (solo investigación)
------------------------------------------------
Los ETFs x2 / x3 (SSO, UPRO, QLD, TQQQ) existen desde 2006-2010, y sus velas
en Alpaca solo desde 2020. Para probar estrategias con ellos en un histórico
largo (SPY desde 1993, QQQ desde 1999) se reconstruyen a partir del índice,
como hacen Gayed y Bilello (2016):

    rentabilidad del día = L × rentabilidad del índice − coste del día

    coste anual = (L − 1) × (tipo a 3 meses de EEUU + 0,75 %)  ← financiación
                + 0,9 %                                       ← gastos del ETF

El reajuste es DIARIO (igual que los ETFs reales): en mercados laterales y
volátiles pierden valor aunque el índice termine donde empezó.

Las columnas sintéticas se llaman "SPYx2", "SPYx3", "QQQx2", "QQQx3". Solo
las usan los mercados de investigación (src/research/laboratorio.py).
"""

import numpy as np
import pandas as pd

APALANCADOS = {
    "SPYx2": ("SPY", 2),   # ~ SSO
    "SPYx3": ("SPY", 3),   # ~ UPRO
    "QQQx2": ("QQQ", 2),   # ~ QLD
    "QQQx3": ("QQQ", 3),   # ~ TQQQ
}
GASTOS_ANUALES = 0.009          # UPRO 0,91 %, TQQQ 0,84 %, SSO 0,89 %
DIFERENCIAL_FINANCIACION = 0.0075  # swaps por encima de las letras; calibrado con UPRO/TQQQ/SSO/QLD reales 2020-26


def tipo_diario_usd(indice: pd.DatetimeIndex, tipos: pd.DataFrame | None = None) -> pd.Series:
    """Tipo a 3 meses de EEUU (tanto por uno anual) alineado a días."""
    if tipos is None:
        from src.data.macro import cargar_tipos
        tipos = cargar_tipos()
    if tipos is None or tipos.empty or "USD" not in tipos:
        return pd.Series(0.0, index=indice)
    usd = tipos["USD"].dropna() / 100
    return usd.reindex(usd.index.union(indice)).ffill().reindex(indice).fillna(0.0)


def serie_apalancada(precio: pd.Series, apalancamiento: float, tipos: pd.DataFrame | None = None) -> pd.Series:
    """Precio de un ETF sintético con reajuste diario (empieza en el precio del índice)."""
    s = precio.dropna()
    if len(s) < 2:
        return s
    r = s.pct_change().fillna(0.0)
    dias = s.index.to_series().diff().dt.days.fillna(0).to_numpy()
    tipo = tipo_diario_usd(s.index, tipos).to_numpy()
    coste_anual = (apalancamiento - 1) * (tipo + DIFERENCIAL_FINANCIACION) + GASTOS_ANUALES
    r_l = apalancamiento * r.to_numpy() - coste_anual * dias / 365
    r_l = np.maximum(r_l, -0.99)   # un ETF real no baja de cero (cierre de emergencia)
    r_l[0] = 0.0
    return pd.Series(s.iloc[0] * np.cumprod(1 + r_l), index=s.index)


def anadir_apalancados(precios: pd.DataFrame, tipos: pd.DataFrame | None = None) -> pd.DataFrame:
    """Copia de 'precios' con las columnas sintéticas añadidas (si está su índice)."""
    out = precios.copy()
    if tipos is None:
        from src.data.macro import cargar_tipos
        tipos = cargar_tipos()
    for nombre, (base, lev) in APALANCADOS.items():
        if base in out and nombre not in out:
            out[nombre] = serie_apalancada(out[base], lev, tipos).reindex(out.index)
    return out
