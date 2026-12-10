"""
EVALUADOR DEL AGENTE DE NOTICIAS (modo prueba, desde el 11 dic 2026)
--------------------------------------------------------------------
El agente de noticias apunta cada día laborable, antes de la apertura de
Nueva York, qué acciones cree que subirán o bajarán por una noticia
(research/noticias/predicciones.csv). No opera: solo predice.

Este script mide si acierta. Para cada predicción:
  - entrada: precio de APERTURA del día de la predicción (se hace antes de abrir);
  - resultado a 1, 5 y 20 sesiones: cierre de esa sesión frente a la entrada;
  - exceso frente al SPY en el mismo tramo, con el signo de la dirección
    (si predijo «baja» y baja más que el SPY, es acierto);
  - coste supuesto: 0,10 % por operación completa (entrada + salida).

Sin backtest a propósito: un modelo de lenguaje ya «sabe» lo que pasó tras
las noticias antiguas, así que solo vale medirlo hacia delante.

Uso: python scripts/evaluar_noticias.py   (necesita ALPACA_API_KEY y ALPACA_SECRET_KEY)
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import ROOT  # noqa: E402
from src.data.horario import URL_ACCIONES, _cabeceras  # noqa: E402

PREDICCIONES = ROOT / "research" / "noticias" / "predicciones.csv"
EVALUACION = ROOT / "reports" / "noticias_evaluacion.csv"
INFORME = ROOT / "reports" / "noticias.md"
HORIZONTES = (1, 5, 20)
COSTE = 0.001
INICIO_PRUEBA = "2026-12-11"
SEMANAS_PRUEBA = 8


def barras_diarias(simbolos: list[str], desde: str) -> dict[str, pd.DataFrame]:
    """Velas diarias ajustadas de Alpaca (feed IEX, gratis con la cuenta paper)."""
    salida: dict[str, list] = {s: [] for s in simbolos}
    params = {"symbols": ",".join(simbolos), "timeframe": "1Day", "start": desde, "adjustment": "all",
              "feed": "iex", "limit": 10000}
    while True:
        r = requests.get(URL_ACCIONES, headers=_cabeceras(), params=params, timeout=30)
        r.raise_for_status()
        js = r.json()
        for s, barras in (js.get("bars") or {}).items():
            salida.setdefault(s, []).extend(barras)
        if not js.get("next_page_token"):
            break
        params["page_token"] = js["next_page_token"]
    tablas = {}
    for s, barras in salida.items():
        if barras:
            df = pd.DataFrame(barras)
            df.index = pd.to_datetime(df["t"], utc=True).dt.tz_convert("America/New_York").dt.date
            tablas[s] = df.rename(columns={"o": "open", "c": "close"})[["open", "close"]].astype(float)
    return tablas


def evaluar(pred: pd.DataFrame, barras: dict[str, pd.DataFrame]) -> pd.DataFrame:
    filas = []
    spy = barras.get("SPY")
    for p in pred.itertuples(index=False):
        b = barras.get(str(p.ticker).upper())
        fila = p._asdict()
        signo = 1 if str(p.direccion).strip().lower().startswith("sub") else -1
        if b is None or spy is None:
            filas.append({**fila, "estado": "sin datos"})
            continue
        dia = pd.Timestamp(p.fecha).date()
        sesiones = [d for d in b.index if d >= dia]
        if not sesiones or sesiones[0] != dia:
            filas.append({**fila, "estado": "pendiente" if not sesiones else "sin sesión ese día"})
            continue
        entrada, entrada_spy = b.loc[dia, "open"], spy.loc[dia, "open"] if dia in spy.index else np.nan
        for h in HORIZONTES:
            if len(sesiones) >= h:
                d = sesiones[h - 1]
                r = b.loc[d, "close"] / entrada - 1
                r_spy = spy.loc[d, "close"] / entrada_spy - 1 if d in spy.index else np.nan
                fila[f"r{h}"] = round(signo * r - COSTE, 5)
                fila[f"exceso{h}"] = round(signo * (r - r_spy) - COSTE, 5)
        fila["estado"] = "completa" if len(sesiones) >= max(HORIZONTES) else "en curso"
        filas.append(fila)
    return pd.DataFrame(filas)


def informe(ev: pd.DataFrame) -> str:
    hoy = datetime.now(timezone.utc).date()
    fin = (pd.Timestamp(INICIO_PRUEBA) + timedelta(weeks=SEMANAS_PRUEBA)).date()
    L = ["# Agente de noticias · resultados (modo prueba)", "",
         f"_Actualizado: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC · prueba del {INICIO_PRUEBA} "
         f"al {fin} ({SEMANAS_PRUEBA} semanas). No opera: solo se miden sus predicciones._", "",
         "Entrada a la apertura del día de la predicción; resultado con el signo de la dirección y 0,10 % de coste. "
         "«Exceso» = frente al SPY en el mismo tramo.", ""]
    if ev.empty:
        return "\n".join(L + ["Aún no hay predicciones."]) + "\n"
    L += [f"Predicciones: {len(ev)} · con datos: {int(ev['r1'].notna().sum()) if 'r1' in ev else 0}", "",
          "| Horizonte | N | % aciertos (exceso > 0) | Exceso medio | Rentabilidad media |", "|---|---|---|---|---|"]
    for h in HORIZONTES:
        if f"exceso{h}" not in ev:
            continue
        x = ev[f"exceso{h}"].dropna()
        r = ev[f"r{h}"].dropna()
        if len(x):
            L.append(f"| {h} sesión(es) | {len(x)} | {(x > 0).mean():.0%} | {x.mean():+.2%} | {r.mean():+.2%} |")
    if "exceso5" in ev and ev["exceso5"].notna().any():
        L += ["", "**Por confianza (exceso a 5 sesiones):**", "", "| Confianza | N | % aciertos | Exceso medio |", "|---|---|---|---|"]
        for c, g in ev.dropna(subset=["exceso5"]).groupby("confianza"):
            L.append(f"| {c} | {len(g)} | {(g['exceso5'] > 0).mean():.0%} | {g['exceso5'].mean():+.2%} |")
    L += ["", "**Criterio para darle dinero (fijado antes de empezar):** al final de la prueba, con al menos 60 "
          "predicciones completas, exceso medio a 5 sesiones > +0,5 % después de costes y más del 55 % de aciertos. "
          "Si no, se descarta o se replantea.", ""]
    if hoy >= fin:
        L.append("⏰ La prueba ha terminado: toca decidir con estos números.")
    L += ["", "## Últimas predicciones", "", "| Fecha | Acción | Dirección | Confianza | 1 s | 5 s | Motivo |", "|---|---|---|---|---|---|---|"]
    for p in ev.tail(15).iloc[::-1].itertuples(index=False):
        d = p._asdict()
        f = lambda k: f"{d[k]:+.1%}" if k in d and pd.notna(d[k]) else "-"  # noqa: E731
        L.append(f"| {d['fecha']} | {d['ticker']} | {d['direccion']} | {d['confianza']} | {f('exceso1')} | {f('exceso5')} | "
                 f"{str(d.get('razon', ''))[:90]} |")
    return "\n".join(L) + "\n"


def main() -> None:
    pred = pd.read_csv(PREDICCIONES) if PREDICCIONES.exists() else pd.DataFrame()
    if pred.empty:
        INFORME.write_text(informe(pd.DataFrame()), encoding="utf-8")
        print("Agente de noticias: aún no hay predicciones")
        return
    simbolos = sorted({str(t).upper() for t in pred["ticker"]} | {"SPY"})
    desde = (pd.Timestamp(pred["fecha"].min()) - timedelta(days=3)).date().isoformat()
    barras = {}
    for i in range(0, len(simbolos), 100):
        barras.update(barras_diarias(simbolos[i:i + 100], desde))
    ev = evaluar(pred, barras)
    EVALUACION.parent.mkdir(parents=True, exist_ok=True)
    ev.to_csv(EVALUACION, index=False)
    INFORME.write_text(informe(ev), encoding="utf-8")
    print(f"Agente de noticias: {len(ev)} predicciones evaluadas")


if __name__ == "__main__":
    main()
