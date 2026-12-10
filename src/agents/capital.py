"""
GESTIÓN DEL CAPITAL ENTRE MOTORES (plan v2)
-------------------------------------------
- Capital inicial + aportación mensual por tramos (config/sistema.yaml -> capital).
- NÚCLEO (Alejandro, 3 dic 2026): un porcentaje fijo de la cartera total en un índice
  mundial (config nucleo): 30 % hasta 10.000 € y 50 % desde ahí. Recibe su parte de cada
  aportación y se reajusta con la liquidez libre del táctico cuando se aparta de su peso.
- Reparto entre motores según la FASE, que depende del capital total:
      < 5.000 €      -> 70 % táctico / 30 % estructural (agresivo)
      5.000-20.000 € -> 50 / 50
      > 20.000 €     -> 20 / 80 (largo plazo, menos volatilidad)
  Para cambiar de fase el capital tiene que estar al otro lado del umbral
  durante N días seguidos (histéresis), y así no se cambia de fase a cada
  rato cuando el capital ronda un umbral.
- Kill-switch sobre la cartera TOTAL (los dos motores juntos), medido
  desde su máximo. Las aportaciones suben el valor y el máximo a la vez,
  así que no cuentan como ganancia ni tapan una caída.

Cada aportación se reparte entre los motores con la fase vigente: el
estructural la recibe como liquidez y el táctico como "unidades" (como
un fondo: unidades = importe / valor liquidativo).

BOLSA COMÚN (decisión de Alejandro, 30 nov 2026; config capital.bolsa_comun):
el reparto de la fase es el peso OBJETIVO del motor estructural (cripto),
que tiene prioridad. Lo que la cripto no usa (tendencia bajista = liquidez)
pasa cada día al motor táctico, que lo invierte en sus operaciones; cuando
la cripto vuelve a pedir dinero, el táctico lo devuelve (sus posiciones se
reducen en proporción). Así la cartera nunca tiene un motor parado mientras
el otro tiene operaciones. Las transferencias quedan en capital.json
("transferencias") y el táctico las aplica a sus unidades.
SIN CIERRES FORZADOS (Alejandro, 30 nov 2026): cuando la cripto pide dinero,
el táctico solo le pasa su liquidez libre; lo que falte queda como
"reclamo_cripto_eur" y se cubre con lo que liberen las posiciones al
cerrarse por sus propios stops y salidas (el táctico no abre posiciones
nuevas con ese dinero).

Estado compartido: state/capital.json (lo escribe el pipeline diario).
"""

import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import ROOT

RUTA = ROOT / "state" / "capital.json"


# ----------------------------------------------------------------------
# Aportaciones
# ----------------------------------------------------------------------

def importe_aportacion(conf: dict, fecha: str) -> float:
    """Aportación mensual vigente en una fecha. Con «aportaciones_mensuales» (tramos con
    «desde» e «importe_eur») cada mes usa el último tramo que ya ha empezado; si no, la
    cantidad fija «aportacion_mensual_eur»."""
    tramos = conf.get("aportaciones_mensuales")
    if not tramos:
        return float(conf.get("aportacion_mensual_eur", 0) or 0)
    vigentes = [t for t in sorted(tramos, key=lambda t: str(t["desde"])) if str(t["desde"]) <= fecha]
    return float(vigentes[-1]["importe_eur"]) if vigentes else 0.0


def aportaciones(conf: dict, hasta: date | str | None = None) -> list[tuple[str, float]]:
    """Lista de (fecha ISO, importe €) de las aportaciones mensuales ya vencidas
    (sin el capital inicial)."""
    hasta = pd.Timestamp(hasta or datetime.now(timezone.utc).date())
    if not conf.get("primera_aportacion"):
        return []
    fechas = pd.date_range(pd.Timestamp(conf["primera_aportacion"]), hasta, freq="MS")
    dia = int(conf.get("dia_aportacion", 1))
    salida = []
    for f in fechas:
        d = f + pd.Timedelta(days=dia - 1)
        if d <= hasta:
            importe = importe_aportacion(conf, d.date().isoformat())
            if importe > 0:
                salida.append((d.date().isoformat(), importe))
    return salida


def pendientes(conf: dict, aplicadas: list[str], hasta=None) -> list[tuple[str, float]]:
    hechas = set(aplicadas or [])
    return [(f, x) for f, x in aportaciones(conf, hasta) if f not in hechas]


def capital_aportado(conf: dict, hasta=None) -> float:
    return float(conf["inicial_eur"]) + sum(x for _, x in aportaciones(conf, hasta))


# ----------------------------------------------------------------------
# Fases
# ----------------------------------------------------------------------

def fase_por_valor(fases: list[dict], valor: float) -> int:
    for i, f in enumerate(fases):
        if f.get("hasta_eur") is None or valor < f["hasta_eur"]:
            return i
    return len(fases) - 1


def actualizar_fase(estado: dict, fases: list[dict], valor_total: float, histeresis_dias: int,
                    hoy: str | None = None) -> tuple[int, bool]:
    """Devuelve (fase vigente, ha cambiado). Guarda en estado el contador."""
    hoy = hoy or datetime.now(timezone.utc).date().isoformat()
    actual = estado.get("fase", fase_por_valor(fases, valor_total))
    candidata = fase_por_valor(fases, valor_total)
    if candidata == actual:
        estado["candidata"] = None
        estado.update(fase=actual)
        return actual, False
    c = estado.get("candidata") or {}
    if c.get("fase") != candidata:
        c = {"fase": candidata, "desde": hoy, "dias": 0}
    if c.get("ultimo_dia") != hoy:
        c["dias"] = c.get("dias", 0) + 1
        c["ultimo_dia"] = hoy
    estado["candidata"] = c
    if c["dias"] >= histeresis_dias:
        estado["fase"] = candidata
        estado["candidata"] = None
        return candidata, True
    estado["fase"] = actual
    return actual, False


def reparto(fases: list[dict], fase: int, peso_nucleo: float = 0.0, tactico_activo: bool = True) -> dict:
    """Parte de la cartera total de cada motor. El núcleo (índice mundial) se lleva su peso
    y los motores de estrategias se reparten el resto según la fase. Si el táctico no abre
    posiciones nuevas, su parte también va al núcleo."""
    f = fases[fase]
    resto = 1.0 - peso_nucleo
    tac = float(f["tactico"]) * resto
    if not tactico_activo:
        return {"tactico": 0.0, "estructural": float(f["estructural"]) * resto, "nucleo": float(peso_nucleo) + tac}
    return {"tactico": tac, "estructural": float(f["estructural"]) * resto, "nucleo": float(peso_nucleo)}


def tactico_activo() -> bool:
    """¿El motor táctico abre posiciones nuevas? (config/tactico.yaml -> entradas_nuevas)."""
    try:
        from src.data.horario import cargar_config
        return bool(cargar_config().get("entradas_nuevas", True))
    except Exception:  # noqa: BLE001
        return True


# ----------------------------------------------------------------------
# Núcleo: un porcentaje fijo de la cartera en un índice mundial (Alejandro, 3 dic 2026)
# ----------------------------------------------------------------------

def tramos_nucleo(sistema: dict) -> list[dict]:
    return list((sistema.get("nucleo") or {}).get("tramos") or [])


def peso_nucleo(sistema: dict, estado: dict) -> float:
    """Peso vigente del núcleo (el tramo cambia con la misma histéresis que las fases)."""
    tramos = tramos_nucleo(sistema)
    if not tramos or not (sistema.get("nucleo") or {}).get("activo"):
        return 0.0
    i = (estado.get("nucleo_tramo") or {}).get("fase")
    if i is None:
        i = fase_por_valor(tramos, float(sistema["capital"]["inicial_eur"]))
    return float(tramos[min(i, len(tramos) - 1)]["peso"])


def movimiento_nucleo(valor_nucleo: float, total: float, peso: float, banda: float,
                      libre_tactico: float, minimo_eur: float = 5.0) -> tuple[float, float]:
    """(euros que pasan del táctico al núcleo, euros que el núcleo sigue esperando).

    Solo se reajusta si el núcleo se aparta de su peso más de «banda» (en peso de la
    cartera total). Si le falta, se lleva la liquidez libre del táctico, sin cierres
    forzados: lo que no haya libre queda como reclamo (el táctico no abre posiciones
    nuevas con ese dinero) y llega cuando sus posiciones se cierren solas. Si le sobra,
    devuelve el exceso al táctico (resultado negativo)."""
    if total <= 0 or peso <= 0:
        return (-round(valor_nucleo, 2) if valor_nucleo >= minimo_eur else 0.0), 0.0
    hueco = peso * total - valor_nucleo
    if abs(hueco) <= banda * total:
        return 0.0, 0.0
    if hueco < 0:
        return round(hueco, 2), 0.0
    traspaso = min(hueco, max(libre_tactico, 0.0))
    if traspaso < minimo_eur:
        traspaso = 0.0
    return round(traspaso, 2), round(hueco - traspaso, 2)


# ----------------------------------------------------------------------
# Estado compartido
# ----------------------------------------------------------------------

def cargar(ruta: Path = RUTA) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def guardar(estado: dict, ruta: Path = RUTA) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(estado, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def fase_vigente(sistema: dict, estado: dict | None = None) -> tuple[int, dict]:
    """Fase guardada (o la que corresponde al capital inicial si aún no hay estado)."""
    estado = cargar() if estado is None else estado
    fases = sistema["fases"]["tramos"]
    f = estado.get("fase", fase_por_valor(fases, sistema["capital"]["inicial_eur"]))
    return f, reparto(fases, f, peso_nucleo(sistema, estado), tactico_activo())


def actualizar_total(estado: dict, valor_total: float, aportado_hoy: float, hoy: str | None = None) -> dict:
    """Valor y máximo de la cartera total. Las aportaciones suben ambos."""
    hoy = hoy or datetime.now(timezone.utc).date().isoformat()
    t = estado.get("total") or {"valor": valor_total, "maximo": valor_total, "historial": []}
    maximo = t.get("maximo", valor_total) + aportado_hoy
    maximo = max(maximo, valor_total)
    historial = [h for h in t.get("historial", []) if h[0] != hoy] + [[hoy, round(valor_total, 2)]]
    estado["total"] = {"valor": round(valor_total, 2), "maximo": round(maximo, 2),
                       "drawdown": round(valor_total / maximo - 1, 4) if maximo else 0.0,
                       "historial": historial[-800:]}
    return estado


# ----------------------------------------------------------------------
# Bolsa común entre motores
# ----------------------------------------------------------------------

def transferencia_bolsa_comun(valor_estructural: float, valor_total: float, parte_estructural: float,
                              exposicion: float, minimo_eur: float = 5.0) -> float:
    """Euros que el estructural pasa al táctico hoy (negativo = el táctico se los devuelve).

    El estructural necesita parte_estructural x total x exposición (lo que la
    cripto quiere invertido); el resto de lo que tiene sobra y pasa al táctico.
    Diferencias menores que minimo_eur no se mueven (evita apuntes diminutos)."""
    necesita = max(valor_total, 0.0) * parte_estructural * min(max(exposicion, 0.0), 1.0)
    t = valor_estructural - necesita
    return round(t, 2) if abs(t) >= minimo_eur else 0.0


def transferencias_pendientes(estado: dict, aplicadas: list[str] | None) -> float:
    """Suma de las transferencias que el táctico aún no ha aplicado."""
    hechas = set(aplicadas or [])
    return float(sum(t["valor_eur"] for t in estado.get("transferencias", []) if t["id"] not in hechas))


def registrar_transferencia(estado: dict, importe: float, hoy: str | None = None) -> str:
    """Apunta una transferencia al táctico (se guardan las 200 últimas)."""
    hoy = hoy or datetime.now(timezone.utc).isoformat(timespec="minutes")
    lista = estado.setdefault("transferencias", [])
    tid = f"bc-{hoy}-{len(lista)}"
    lista.append({"id": tid, "valor_eur": round(float(importe), 2)})
    estado["transferencias"] = lista[-200:]
    return tid


def liquidez_libre_tactico(tactico: dict) -> float:
    """Euros del táctico que no están en posiciones abiertas ni comprometidos en compras pendientes."""
    valor = float(tactico.get("valor_total_eur", 0.0) or 0.0)
    posiciones = sum(float(p.get("importe_eur", 0.0)) for p in (tactico.get("posiciones") or {}).values())
    compras = sum(float(p.get("importe_eur", 0.0)) for p in (tactico.get("pendientes") or {}).values()
                  if p.get("accion") == "comprar")
    return max(valor - posiciones - compras, 0.0)
