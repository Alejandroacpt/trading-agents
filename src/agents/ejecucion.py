"""
AGENTE DE EJECUCIÓN (PAPER)
---------------------------
Lleva la cuenta paper de Alpaca a la cartera ejecutable que decide el
agente de riesgo. Cada ejecución:
  1. Cancela las órdenes pendientes de los activos que gestiona el
     sistema (para no duplicar: se recalcula todo desde cero).
  2. Lee las posiciones reales de la cuenta paper.
  3. Calcula la diferencia con la cartera objetivo y envía las órdenes:
     ventas primero (liberan liquidez) y compras después.

Capital de referencia:
  - Si la cuenta paper tiene un saldo parecido al capital del sistema
    (se recomienda reiniciarla a ~1.150 $ ≈ 1.000 €), se usa el valor
    real de la cuenta: así el resultado paper es el resultado de verdad.
  - Si sigue con los 100.000 $ por defecto, se usa como presupuesto el
    valor de la cartera virtual convertido a dólares, y el resto del
    saldo se ignora.

Modos (config/sistema.yaml -> alpaca.modo):
  - simulacion: calcula y registra las órdenes, pero NO las envía.
  - paper:      las envía a la cuenta paper.
"""

import time
from datetime import datetime, timezone

from src.broker.alpaca import es_cripto, normalizar


def ticker_comun(activo: str) -> str:
    """El motor táctico usa símbolos de Alpaca ('BTC/USD'); el estructural, de Yahoo ('BTC-USD')."""
    return activo.replace("/", "-")


def objetivo_combinado(estructural: dict, tactico: dict | None, incluir_tactico: bool,
                       transferencia_pendiente: float = 0.0, nucleo: dict | None = None) -> tuple[dict, float]:
    """Cartera objetivo única de los dos motores.

    Devuelve ({ticker: peso sobre el total}, valor total en €).
    - Estructural: pesos de su cartera ejecutable x valor del motor.
    - Táctico: posiciones abiertas + compras pendientes (se ejecutan en la
      próxima apertura) - ventas pendientes.
    - nucleo: el índice mundial (estado «nucleo» de capital.json), con su valor en €.
    - transferencia_pendiente: euros de la bolsa común que el estructural ya ha
      soltado (o pedido) y el táctico aún no ha aplicado: cuentan como liquidez
      del táctico; las posiciones abiertas no cambian de tamaño.
    """
    importes: dict[str, float] = {}
    v_est = float(estructural["virtual"]["valor"])
    for t, w in estructural.get("cartera", {}).items():
        importes[t] = importes.get(t, 0.0) + w * v_est
    v_tac = 0.0
    if tactico and incluir_tactico:
        v_tac = float(tactico.get("valor_total_eur", 0.0))
        # Las posiciones abiertas no cambian de tamaño con el dinero que entra o sale de la bolsa
        # común: el dinero nuevo queda en liquidez para las siguientes entradas.
        escala = 1.0
        v_tac += transferencia_pendiente
        tac: dict[tuple, float] = {}
        for p in tactico.get("posiciones", {}).values():
            k = (p.get("estrategia", ""), ticker_comun(p["activo"]))
            tac[k] = tac.get(k, 0.0) + float(p["importe_eur"])
        for p in tactico.get("pendientes", {}).values():
            k = (p.get("estrategia", ""), ticker_comun(p["activo"]))
            if p["accion"] == "comprar":
                tac[k] = tac.get(k, 0.0) + float(p.get("importe_eur", 0.0))
            else:
                tac[k] = 0.0
        for (_, t), x in tac.items():
            importes[t] = importes.get(t, 0.0) + x * max(escala, 0.0)
    v_nuc = float((nucleo or {}).get("valor_eur", 0.0) or 0.0)
    if v_nuc > 0:
        t = ticker_comun(nucleo["activo"])
        importes[t] = importes.get(t, 0.0) + v_nuc
    total = v_est + v_tac + v_nuc
    pesos = {t: x / total for t, x in importes.items() if x > 0 and total > 0}
    return pesos, total


def capital_referencia(cuenta: dict, valor_virtual_eur: float, eurusd: float) -> tuple[float, str]:
    """Dólares que gestiona el sistema dentro de la cuenta paper."""
    presupuesto = valor_virtual_eur * eurusd
    equity = float(cuenta.get("equity", 0))
    if 0 < equity <= presupuesto * 2:
        return equity, "cuenta"          # cuenta ajustada al capital del sistema
    return presupuesto, "presupuesto"    # cuenta con saldo por defecto: se usa una parte


def posiciones_gestionadas(posiciones: list[dict], universo: list[str]) -> dict:
    """{ticker: {"valor": $, "cantidad": n, "precio": $}} solo de activos del universo."""
    por_simbolo = {normalizar(t if not es_cripto(t) else t.replace("-", "/")): t for t in universo}
    salida = {}
    for p in posiciones:
        t = por_simbolo.get(normalizar(p["symbol"]))
        if t:
            salida[t] = {"valor": float(p["market_value"]), "cantidad": float(p["qty"]),
                         "precio": float(p["current_price"])}
    return salida


def calcular_ordenes(cartera: dict, capital_usd: float, actuales: dict, minimo_usd: float,
                     banda: float = 0.0) -> list[dict]:
    """Órdenes para pasar de las posiciones actuales a la cartera objetivo.

    cartera  : {ticker: peso objetivo}
    actuales : {ticker: {"valor", "cantidad", "precio"}}
    banda    : una posición abierta solo se reajusta si se desvía más de
               este % de su objetivo (evita operar por la simple deriva de precios).
    """
    ordenes = []
    for t in sorted(set(cartera) | set(actuales)):
        objetivo = cartera.get(t, 0.0) * capital_usd
        actual = actuales.get(t, {}).get("valor", 0.0)
        diferencia = objetivo - actual
        if objetivo <= 0 and actual > 0:
            ordenes.append({"activo": t, "accion": "cerrar", "importe": actual})
        elif abs(diferencia) >= max(minimo_usd, banda * objetivo if actual > 0 else 0.0):
            if diferencia > 0:
                ordenes.append({"activo": t, "accion": "comprar", "importe": diferencia})
            else:
                precio = actuales[t]["precio"]
                cantidad = min(-diferencia / precio, actuales[t]["cantidad"])
                ordenes.append({"activo": t, "accion": "vender", "importe": -diferencia, "cantidad": cantidad})
    # Primero las ventas, para liberar liquidez
    return sorted(ordenes, key=lambda o: 0 if o["accion"] in ("cerrar", "vender") else 1)


PREFIJO_STOP = "ta-stop-"


def es_orden_stop(o: dict) -> bool:
    return str(o.get("client_order_id", "")).startswith(PREFIJO_STOP)


ESTADOS_CERRADA = {"canceled", "cancelled", "filled", "expired", "rejected", "done_for_day", "replaced"}
_dormir = time.sleep


def esperar_cancelaciones(cliente, ids: list[str], espera_max: float = 20, pausa: float = 1) -> None:
    """Espera (como mucho espera_max segundos) a que Alpaca termine de cancelar esas órdenes."""
    if not ids or not hasattr(cliente, "orden"):
        return
    pendientes, esperado = set(ids), 0.0
    while pendientes and esperado < espera_max:
        for oid in list(pendientes):
            try:
                if str(cliente.orden(oid).get("status", "")).lower() in ESTADOS_CERRADA:
                    pendientes.discard(oid)
            except Exception:  # noqa: BLE001 - si no se puede consultar, se da por cerrada
                pendientes.discard(oid)
        if pendientes:
            _dormir(pausa)
            esperado += pausa


def ejecutar(ordenes: list[dict], cliente, modo: str, universo: list[str]) -> list[dict]:
    """Cancela pendientes y envía las órdenes. Devuelve el resultado de cada una."""
    gestionados = {normalizar(t.replace("-", "/")) for t in universo}
    lado = {normalizar(o["activo"]): ("sell" if o["accion"] in ("cerrar", "vender") else "buy") for o in ordenes}
    ya_pendientes = set()
    stops_cancelados = []
    if modo == "paper":
        # Una orden que sigue pendiente (p. ej. con la bolsa cerrada) y va en el mismo sentido se
        # mantiene: no se cancela y se reenvía en cada pasada. El resto de pendientes se cancela.
        for o in cliente.ordenes_abiertas():
            simbolo = normalizar(o["symbol"])
            if simbolo not in gestionados:
                continue
            if es_orden_stop(o):
                # Los stops los gestiona sincronizar_stops. Se quitan antes de vender ese activo y
                # también antes de comprar más: Alpaca rechaza una compra si hay una venta abierta
                # del mismo activo ("potential wash trade"). sincronizar_stops lo vuelve a poner,
                # con la cantidad nueva, cuando la compra se haya ejecutado.
                if lado.get(simbolo) in ("sell", "buy"):
                    cliente.cancelar(o["id"])
                    stops_cancelados.append(o["id"])
                continue
            if o.get("side") and lado.get(simbolo) == o["side"]:
                ya_pendientes.add(simbolo)
            else:
                cliente.cancelar(o["id"])

    # La cancelación en Alpaca no es instantánea (el stop pasa por «pending_cancel»): si se compra
    # antes de que termine, Alpaca sigue viendo la venta abierta y rechaza la compra.
    esperar_cancelaciones(cliente, stops_cancelados)

    marca = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    resultados = []
    for i, o in enumerate(ordenes):
        r = {**o, "estado": "simulada", "order_id": ""}
        if modo == "paper" and normalizar(o["activo"]) in ya_pendientes:
            r["estado"] = "ya_pendiente"
        elif modo == "paper":
            ref = f"ta-{marca}-{i}"
            try:
                if o["accion"] == "cerrar":
                    resp = cliente.cerrar_posicion(o["activo"])
                elif o["accion"] == "vender":
                    resp = cliente.vender_cantidad(o["activo"], o["cantidad"], ref)
                else:
                    try:
                        resp = cliente.comprar_importe(o["activo"], o["importe"], ref)
                    except Exception as e:  # noqa: BLE001
                        if "wash trade" not in str(e):
                            raise
                        _dormir(5)  # la cancelación del stop aún no había terminado: un reintento
                        resp = cliente.comprar_importe(o["activo"], o["importe"], ref + "r")
                r["estado"] = resp.get("status", "enviada")
                r["order_id"] = resp.get("id", "")
            except Exception as e:  # noqa: BLE001 - una orden fallida no debe parar las demás
                r["estado"] = "error"
                r["error"] = str(e)[:200]
        resultados.append(r)
    return resultados


def stops_ejecutados_recientes(cliente, desde_iso: str) -> dict[str, str]:
    """{símbolo normalizado: hora} de los stops tácticos que se han ejecutado desde una fecha."""
    salida = {}
    for o in cliente.ordenes_cerradas(desde_iso):
        if es_orden_stop(o) and o.get("status") == "filled":
            salida[normalizar(o["symbol"])] = o.get("filled_at") or o.get("updated_at") or ""
    return salida


def stops_deseados(tactico: dict, posiciones: list[dict], eurusd: float, hoy_ny: str) -> dict[str, dict]:
    """{símbolo: {"cantidad", "stop", "activo"}} de las posiciones tácticas de acciones/ETFs.

    - Cantidad: la de la cuenta, sin pasar de la parte del motor táctico.
    - No se pone stop el día de la compra (como el simulador: sin cierres el mismo día).
    - Si hay una venta pendiente o el precio ya está por debajo del stop, no hace falta stop
      (la ejecución vende a mercado).
    """
    cuenta = {normalizar(p["symbol"]): p for p in posiciones}
    ventas = {normalizar(p["activo"]) for p in (tactico.get("pendientes") or {}).values() if p["accion"] == "vender"}
    deseados = {}
    for p in (tactico.get("posiciones") or {}).values():
        activo = p["activo"]
        if "/" in activo or activo.endswith("-USD"):
            continue                       # cripto: sin stops nativos de este tipo
        sim = normalizar(activo)
        real = cuenta.get(sim)
        if real is None or sim in ventas or str(p["entrada"])[:10] >= hoy_ny:
            continue
        precio = float(real["current_price"])
        if precio <= p["stop"]:
            continue
        cantidad = min(float(real["qty"]), float(p["importe_eur"]) * eurusd / precio)
        if cantidad > 0:
            deseados[sim] = {"activo": activo, "cantidad": cantidad, "stop": float(p["stop"])}
    return deseados


def sincronizar_stops(cliente, deseados: dict[str, dict], abiertas: list[dict]) -> list[str]:
    """Deja en la cuenta exactamente un stop por posición táctica, con su precio y cantidad.
    Devuelve una línea por cambio (para el registro)."""
    cambios = []
    actuales = {}
    for o in abiertas:
        if es_orden_stop(o):
            actuales.setdefault(normalizar(o["symbol"]), []).append(o)
    vende_ya = {normalizar(o["symbol"]) for o in abiertas if not es_orden_stop(o) and o.get("side") == "sell"}
    # Con una compra pendiente del mismo activo Alpaca rechazaría el stop (venta en sentido
    # contrario): se pone en la siguiente pasada, cuando la compra ya esté ejecutada.
    compra_pendiente = {normalizar(o["symbol"]) for o in abiertas if not es_orden_stop(o) and o.get("side") == "buy"}
    marca = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    for sim, ords in actuales.items():
        d = deseados.get(sim)
        buenos = [o for o in ords if d and abs(float(o.get("stop_price") or 0) / d["stop"] - 1) < 0.001
                  and abs(float(o.get("qty") or 0) / d["cantidad"] - 1) < 0.02]
        for o in ords:
            if not buenos or o is not buenos[0]:
                cliente.cancelar(o["id"])
                cambios.append(f"stop cancelado {sim} ({o.get('stop_price')})")
        if buenos:
            deseados = {k: v for k, v in deseados.items() if k != sim}
    for i, (sim, d) in enumerate(deseados.items()):
        if sim in vende_ya or sim in compra_pendiente:
            continue
        try:
            cliente.stop_venta(d["activo"], d["cantidad"], d["stop"], f"{PREFIJO_STOP}{marca}-{i}")
            cambios.append(f"stop puesto {sim} {d['cantidad']:.4f} a {d['stop']:.2f}")
        except Exception as e:  # noqa: BLE001
            cambios.append(f"ERROR stop {sim}: {str(e)[:120]}")
    return cambios
