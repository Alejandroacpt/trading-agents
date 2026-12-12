"""
Radar mensual de estrategias (ver src/research/radar.py).

Repasa todas las familias ya programadas (diarias y tácticas, en sus mercados)
con sus parámetros por defecto y marca:
  - candidatas: van bien en los últimos 12 meses y tienen base a largo plazo
    -> el investigador las valida entera el sábado siguiente;
  - pierden fuelle: estrategias que operan con 12 meses de Sharpe negativo
    -> aviso a Alejandro para revisarlas.

Uso:
    python scripts/radar.py [--sin-telegram]
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import REPORTS_DIR  # noqa: E402
from src.research import radar  # noqa: E402

RUTA_JSON = REPORTS_DIR / "radar.json"


def filas_diarias(precios, clases, liq_fn):
    from src.backtest.engine import run_backtest
    from src.research import laboratorio
    from src.research.familias import FAMILIAS

    todos = {**laboratorio.MERCADOS, **laboratorio.MERCADOS_INVESTIGACION}
    for f, fam in FAMILIAS.items():
        for m in fam.get("mercados", laboratorio.MERCADOS):
            if m not in todos:
                continue
            e = laboratorio.experimento(f, m)
            p = precios[[c for c in e["universo"] if c in precios.columns]].dropna(how="all")
            obj = e["senales"](p, **e["parametros"])
            res = run_backtest(p, obj, clases, liq_fn(p.index))
            r = res.rentabilidad.dropna()
            if obj.notna().any().any():
                r = r[r.index >= obj.dropna(how="all").index.min()]
            yield {"id": e["id"], "nombre": e["nombre"], "tipo": "diaria", "operando": False,
                   **radar.resumen_periodos(r, res.liquidez.reindex(r.index).fillna(0.0))}


def filas_tacticas(operando: set[str]):
    from src.tactico import laboratorio as lab
    from src.tactico.familias import FAMILIAS_TACTICAS
    from src.tactico.simulador import simular

    for f, fam in FAMILIAS_TACTICAS.items():
        for m in fam.get("mercados", ("cripto", "acciones")):
            t0 = time.time()
            try:
                ohlc = lab.velas_de(fam, m)
                if not ohlc:
                    continue
                cal = 120 if fam.get("velas") == "4h" else lab.CALENTAMIENTO
                res = simular(ohlc, fam["funcion"](ohlc, **fam["parametros"]), lab.parametros_simulacion(m),
                              calentamiento=cal)
            except Exception as ex:  # noqa: BLE001 - una familia rota no para el radar
                print(f"  {f} en {m}: error {type(ex).__name__}: {ex}")
                continue
            from src.research.cribado import diaria
            eid = f"tac_{f}__{m}"
            print(f"  {eid}: {time.time() - t0:.0f} s")
            yield {"id": eid, "nombre": lab.experimento(f, m)["nombre"], "tipo": "táctica", "operando": eid in operando,
                   **radar.resumen_periodos(diaria(res.rentabilidad), None, res.operaciones)}


def fila_estructural_en_vivo(precios, clases, liq_fn):
    from src.agents.escaner import POR_ID, cargar_sistema
    from src.backtest.engine import run_backtest

    for c in cargar_sistema()["estrategias"]:
        e = POR_ID[c["id"]]
        p = precios[[x for x in e["universo"] if x in precios.columns]].dropna(how="all")
        obj = e["senales"](p, **e["parametros"])
        res = run_backtest(p, obj, clases, liq_fn(p.index))
        r = res.rentabilidad.dropna()
        if obj.notna().any().any():
            r = r[r.index >= obj.dropna(how="all").index.min()]
        yield {"id": e["id"], "nombre": e["nombre"], "tipo": "estructural", "operando": True,
               **radar.resumen_periodos(r, res.liquidez.reindex(r.index).fillna(0.0))}


def _pct(x):
    return "—" if x is None or x != x else f"{x:+.1%}".replace(".", ",")


def _n(x):
    return "—" if x is None or x != x else f"{x:.2f}".replace(".", ",")


def main() -> int:
    from src.backtest.validator import rent_liquidez
    from src.config import load_universe
    from src.data import horario
    from src.data.macro import forex_con_carry
    from src.data.store import close_matrix

    universo = load_universe()
    clases = {a["ticker"]: a["clase"] for a in universo}
    from src.data.sinteticos import anadir_apalancados
    precios = anadir_apalancados(forex_con_carry(close_matrix(universo)))  # ETFs x2/x3 sintéticos (investigación)
    liq_fn = lambda idx: rent_liquidez(precios, idx)  # noqa: E731
    spy = precios["SPY"].dropna()
    rent_spy_12m = float(radar.tramo(spy.pct_change(), 12).add(1).prod() - 1)
    operando_tac = {(i["id"] if isinstance(i, dict) else i) for i in (horario.cargar_config().get("estrategias") or [])}

    filas = list(filas_diarias(precios, clases, liq_fn)) + list(filas_tacticas(operando_tac)) \
        + list(fila_estructural_en_vivo(precios, clases, liq_fn))
    for f in filas:
        f["estado"] = radar.clasificar(f, rent_spy_12m, f["operando"])

    previo = json.loads(RUTA_JSON.read_text(encoding="utf-8")) if RUTA_JSON.exists() else {}
    antes = set(previo.get("candidatas", []))
    candidatas = [f for f in filas if f["estado"] == "candidata"]
    fuelle = [f for f in filas if f["estado"] == "pierde_fuelle"]
    nuevas = [f for f in candidatas if f["id"] not in antes]
    hoy = datetime.now(timezone.utc).date().isoformat()

    L = [f"# Radar de estrategias · {hoy}", "",
         f"{len(filas)} estrategias repasadas con sus parámetros de siempre. SPY en los últimos 12 meses: {_pct(rent_spy_12m)}.", "",
         "**Candidata** = Sharpe ≥ 1 en los últimos 12 meses, más rentabilidad que el SPY en ese tiempo, Sharpe positivo en "
         "todo su histórico y (tácticas) al menos 10 operaciones en 12 meses. No se activa sola: el investigador la valida "
         "entera el sábado y, si aprueba y mejora lo que opera, se propone a Alejandro.", "",
         "**Pierde fuelle** = una estrategia que opera con Sharpe negativo en los últimos 12 meses: Alejandro decide si se revisa.", ""]
    L += ["## Candidatas", ""]
    L += [f"- **{f['nombre']}** (`{f['id']}`): 12 meses {_pct(f['rent_12m'])} (Sharpe {_n(f['sharpe_12m'])}); "
          f"histórico {_pct(f['cagr_total'])} anual (Sharpe {_n(f['sharpe_total'])}, caída {_pct(f['dd_total'])})"
          + (" · NUEVA" if f in nuevas else "") for f in candidatas] or ["Ninguna este mes."]
    L += ["", "## Estrategias que operan", ""]
    L += [f"- {'⚠️ PIERDE FUELLE · ' if f['estado'] == 'pierde_fuelle' else ''}{f['nombre']}: 12 meses {_pct(f['rent_12m'])} "
          f"(Sharpe {_n(f['sharpe_12m'])}); histórico {_pct(f['cagr_total'])} anual" for f in filas if f["operando"]]
    L += ["", "## Todas", "", "| Estrategia | Tipo | 12 meses | Sharpe 12 m | 6 meses | Histórico anual | Sharpe histórico | Estado |",
          "|---|---|---|---|---|---|---|---|"]
    for f in sorted(filas, key=lambda x: -(x["sharpe_12m"] if x["sharpe_12m"] == x["sharpe_12m"] else -99)):
        L.append(f"| {f['nombre']} | {f['tipo']} | {_pct(f['rent_12m'])} | {_n(f['sharpe_12m'])} | {_pct(f['rent_6m'])} | "
                 f"{_pct(f['cagr_total'])} | {_n(f['sharpe_total'])} | {f['estado'] or '—'} |")
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "radar.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    RUTA_JSON.write_text(json.dumps({"fecha": hoy, "rent_spy_12m": rent_spy_12m, "candidatas": [f["id"] for f in candidatas],
                                     "pierden_fuelle": [f["id"] for f in fuelle], "filas": filas},
                                    indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print("\n".join(L[:20 + len(candidatas)]))

    if (nuevas or fuelle) and "--sin-telegram" not in sys.argv:
        from src.alerts import telegram
        msg = [f"📡 Radar mensual de estrategias · {hoy}"]
        if nuevas:
            msg += ["", "Entran en el radar (van bien ahora y tienen base a largo plazo; el investigador las valida el sábado, "
                    "todavía no cambia nada):"] + [f"• {f['nombre']}: 12 meses {_pct(f['rent_12m'])}" for f in nuevas]
        if fuelle:
            msg += ["", "🟠 DECISIÓN: estas estrategias que operan llevan 12 meses perdiendo. ¿Las revisamos?"] + \
                   [f"• {f['nombre']}: 12 meses {_pct(f['rent_12m'])}" for f in fuelle]
        telegram.send_message("\n".join(msg), silencioso=not fuelle)
    return 0


if __name__ == "__main__":
    sys.exit(main())
