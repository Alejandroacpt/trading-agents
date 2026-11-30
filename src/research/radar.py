"""
RADAR DE ESTRATEGIAS (petición de Alejandro, 30 nov 2026)
--------------------------------------------------------
Una estrategia que hoy no sirve puede volver a funcionar dentro de unos meses,
cuando cambie el momento del mercado (y al revés). El radar repasa cada mes
TODAS las estrategias que ya se han programado y probado, con sus parámetros
por defecto, y mira cómo les ha ido en los últimos 12 meses:

  - CANDIDATA: va bien ahora mismo y tiene una base sólida a largo plazo.
    No se activa sola: pasa a la cola del investigador, que la valida entera
    (validador de siempre, sin tocar parámetros). Solo si aprueba y mejora lo
    que opera se le propone a Alejandro.
  - PIERDE FUELLE: una estrategia que opera y lleva 12 meses perdiendo.
    Se avisa a Alejandro para revisarla (tampoco se retira sola).

El radar no cuenta como prueba nueva para el Sharpe deflactado (solo mira
estrategias ya registradas, con sus parámetros de siempre); la validación
completa de una candidata sí cuenta, como cualquier otra.

Reglas FIJADAS el 30 nov 2026, antes de ver ningún resultado del radar.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.backtest import metrics

REGLAS = {
    "sharpe_12m_min": 1.0,        # va bien ahora: Sharpe de los últimos 12 meses
    "batir_spy_12m": True,        # y gana más que comprar y mantener SPY en esos 12 meses
    "sharpe_total_min": 0.0,      # con base: Sharpe positivo en todo su histórico (no es solo suerte reciente)
    "operaciones_12m_min": 10,    # tácticas: con menos operaciones el dato de 12 meses no dice nada
    "pierde_fuelle_sharpe_12m": 0.0,  # una que opera y lleva 12 meses con Sharpe negativo
}


def tramo(r: pd.Series, meses: int) -> pd.Series:
    r = r.dropna()
    if r.empty:
        return r
    return r[r.index > r.index[-1] - pd.DateOffset(months=meses)]


def resumen_periodos(r: pd.Series, liquidez: pd.Series | None = None, operaciones: pd.DataFrame | None = None) -> dict:
    """Métricas del histórico completo y de los últimos 12 y 6 meses."""
    r = r.dropna()
    total = metrics.resumen(r, liquidez) if len(r) >= 20 else {}
    r12, r6 = tramo(r, 12), tramo(r, 6)
    liq12 = liquidez.reindex(r12.index).fillna(0.0) if liquidez is not None else None
    m12 = metrics.resumen(r12, liq12) if len(r12) >= 20 else {}
    ops12 = None
    if operaciones is not None and len(operaciones) and len(r12):
        col = "salida" if "salida" in operaciones.columns else operaciones.columns[0]
        ops12 = int((pd.to_datetime(operaciones[col]) >= r12.index[0]).sum())
    return {
        "sharpe_total": total.get("sharpe", np.nan), "cagr_total": total.get("cagr", np.nan),
        "dd_total": total.get("max_drawdown", np.nan),
        "sharpe_12m": m12.get("sharpe", np.nan), "rent_12m": float((1 + r12).prod() - 1) if len(r12) else np.nan,
        "dd_12m": m12.get("max_drawdown", np.nan), "rent_6m": float((1 + r6).prod() - 1) if len(r6) else np.nan,
        "operaciones_12m": ops12,
    }


def clasificar(fila: dict, rent_spy_12m: float, operando: bool) -> str:
    """'candidata', 'pierde_fuelle' o '' según las REGLAS."""
    s12, st = fila.get("sharpe_12m"), fila.get("sharpe_total")
    if operando:
        return "pierde_fuelle" if s12 == s12 and s12 < REGLAS["pierde_fuelle_sharpe_12m"] else ""
    if not (s12 == s12 and st == st):
        return ""
    ops = fila.get("operaciones_12m")
    if ops is not None and ops < REGLAS["operaciones_12m_min"]:
        return ""
    if s12 < REGLAS["sharpe_12m_min"] or st <= REGLAS["sharpe_total_min"]:
        return ""
    if REGLAS["batir_spy_12m"] and not fila.get("rent_12m", -1) > rent_spy_12m:
        return ""
    return "candidata"
