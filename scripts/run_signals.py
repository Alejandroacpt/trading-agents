"""
Pipeline diario, paso 2: señales, riesgo y alertas.

Qué hace:
  1. Escáneres: señal vigente de cada estrategia activa (config/sistema.yaml).
  2. Agente de riesgo: reparto entre estrategias, topes y kill-switch.
  3. Cartera ejecutable para poco capital.
  4. Alertas: compara con la última ejecución y avisa por Telegram de
     cada compra, venta o ajuste (con sonido). Por la noche, además, un
     resumen de la cartera (sin sonido).
  5. Guarda el estado (state/estado.json) y el informe (reports/senales.md).

Uso:
    python scripts/run_signals.py                 -> normal
    python scripts/run_signals.py --sin-telegram  -> no envía nada
    python scripts/run_signals.py --resumen       -> fuerza el resumen diario
    python scripts/run_signals.py --seco          -> no guarda el estado (pruebas)
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json  # noqa: E402

from src.agents import alertas, capital as gestor_capital, cartera_virtual, diario, riesgo  # noqa: E402
from src.agents.escaner import POR_ID, calcular_senales, cargar_sistema, explicar, vista_por_clase  # noqa: E402
from src.alerts import telegram  # noqa: E402
from src.config import REPORTS_DIR, load_universe  # noqa: E402
from src.data.store import close_matrix  # noqa: E402


def precio_nucleo(activo: str | None) -> float | None:
    """Último cierre horario del índice del núcleo (se descarga con los datos del táctico)."""
    if not activo:
        return None
    try:
        from src.data import horario
        df = horario.cargar("acciones", activo)
        return float(df["close"].iloc[-1]) if len(df) else None
    except Exception:  # noqa: BLE001
        return None


def main() -> int:
    enviar = "--sin-telegram" not in sys.argv
    seco = "--seco" in sys.argv
    forzar_resumen = "--resumen" in sys.argv

    universo = load_universe()
    clases = {a["ticker"]: a["clase"] for a in universo}
    precios = close_matrix(universo)
    sistema = cargar_sistema()
    conf_capital = sistema["capital"]
    estado_capital = gestor_capital.cargar()
    fase, parte = gestor_capital.fase_vigente(sistema, estado_capital)
    hoy = datetime.now(timezone.utc).date().isoformat()

    # 1) Escáneres
    senales = calcular_senales(precios, sistema)
    vista = vista_por_clase(precios, universo, senales)

    # 2) Riesgo
    reparto = riesgo.reparto_estrategias(senales, precios, sistema)
    previo = cartera_virtual.cargar()
    if previo is not None and previo.get("motor") != "estructural":
        # Paso al plan por fases: la cartera virtual pasa a ser solo la parte del motor estructural
        previo = cartera_virtual.ajustar_capital(previo, conf_capital["inicial_eur"] * parte["estructural"])
        previo["motor"], previo["aportaciones"] = "estructural", []
    if previo is None:
        capital = gestor_capital.capital_aportado(conf_capital) * parte["estructural"]
    else:
        for fecha, importe in gestor_capital.pendientes(conf_capital, previo.get("aportaciones")):
            cartera_virtual.aportar(previo, importe * parte["estructural"], fecha)
            print(f"Aportación del {fecha}: {importe * parte['estructural']:.2f} € al motor estructural")
        capital = previo["capital_eur"]
    cierres = cartera_virtual.ultimos_cierres(precios)
    virtual = cartera_virtual.actualizar_valor(previo, cierres, capital)

    # Cartera total (estructural + táctico): fase y kill-switch
    ruta_tac = cartera_virtual.RUTA_ESTADO.parent / "tactico.json"
    tac = json.loads(ruta_tac.read_text(encoding="utf-8")) if ruta_tac.exists() else {}
    valor_tactico = tac.get("valor_total_eur", conf_capital["inicial_eur"] * parte["tactico"])
    valor_tactico += sum(x * parte["tactico"] for _, x in gestor_capital.pendientes(conf_capital, tac.get("aportaciones")))
    # Bolsa común: transferencias que el táctico aún no ha aplicado (ya salieron del estructural)
    valor_tactico += gestor_capital.transferencias_pendientes(estado_capital, tac.get("ajustes"))
    bolsa_comun = bool(conf_capital.get("bolsa_comun"))
    # Núcleo (índice mundial): se revaloriza con su precio y recibe su parte de cada aportación
    conf_n = sistema.get("nucleo") or {}
    p_nucleo = precio_nucleo(conf_n.get("activo"))
    nucleo = dict(estado_capital.get("nucleo") or {})
    mensaje_nucleo = None
    if conf_n.get("activo") and p_nucleo:
        if nucleo.get("activo") != conf_n["activo"]:
            nucleo = {"activo": conf_n["activo"], "valor_eur": 0.0, "precio": p_nucleo, "aportado_eur": 0.0,
                      "aportaciones": [f for f, _ in gestor_capital.aportaciones(conf_capital)]}
            mensaje_nucleo = (f"🧭 Núcleo activado: el {parte.get('nucleo', 0):.0%} de la cartera irá a un índice mundial "
                              f"({conf_n['activo']}) que se mantiene y reinvierte; el {(1 - parte.get('nucleo', 0)):.0%} sigue "
                              "con las estrategias. Se llena con su parte de cada aportación y con la liquidez libre del "
                              "táctico (sin cerrar posiciones: lo que falte llega cuando se cierren solas).")
        else:
            nucleo["valor_eur"] = float(nucleo["valor_eur"]) * p_nucleo / float(nucleo["precio"])
            nucleo["precio"] = p_nucleo
        for fecha, importe in gestor_capital.pendientes(conf_capital, nucleo.get("aportaciones")):
            x = importe * parte.get("nucleo", 0.0)
            nucleo["valor_eur"] += x
            nucleo["aportado_eur"] = float(nucleo.get("aportado_eur", 0.0)) + x
            nucleo.setdefault("aportaciones", []).append(fecha)
            print(f"Aportación del {fecha}: {x:.2f} € al núcleo ({conf_n['activo']})")
    valor_nucleo = float(nucleo.get("valor_eur", 0.0) or 0.0)
    nuevas = gestor_capital.pendientes(conf_capital, estado_capital.get("aportaciones"))
    estado_capital.setdefault("aportaciones", []).extend(f for f, _ in nuevas)
    gestor_capital.actualizar_total(estado_capital, virtual["valor"] + valor_tactico + valor_nucleo,
                                    sum(x for _, x in nuevas), hoy)
    total = estado_capital["total"]
    fases = sistema["fases"]["tramos"]
    fase, cambio_fase = gestor_capital.actualizar_fase(estado_capital, fases, total["valor"],
                                                      sistema["fases"]["histeresis_dias"], hoy)
    if conf_n.get("activo"):
        peso_antes = parte.get("nucleo", 0.0)
        _, cambio_tramo = gestor_capital.actualizar_fase(estado_capital.setdefault("nucleo_tramo", {}),
                                                         gestor_capital.tramos_nucleo(sistema), total["valor"],
                                                         int(conf_n.get("histeresis_dias", 20)), hoy)
        if cambio_tramo:
            mensaje_nucleo = (f"🧭 Núcleo: la cartera total ({total['valor']:,.0f} €) ha cruzado un umbral. "
                              f"El índice mundial pasa del {peso_antes:.0%} al "
                              f"{gestor_capital.peso_nucleo(sistema, estado_capital):.0%} de la cartera.").replace(",", ".")
    tac_activo = gestor_capital.tactico_activo()
    parte = gestor_capital.reparto(fases, fase, gestor_capital.peso_nucleo(sistema, estado_capital), tac_activo)
    # Sin táctico activo, lo que la cripto no usa va al núcleo (índice) en vez de al táctico
    al_nucleo = (not tac_activo) and bool(conf_n.get("activo")) and bool(p_nucleo)
    mensaje_fase = None
    if cambio_fase:
        objetivo_est = total["valor"] * parte["estructural"]
        if bolsa_comun:
            pass   # con bolsa común el reparto se ajusta solo con las transferencias diarias (abajo)
        elif previo is not None:
            cartera_virtual.aportar(previo, objetivo_est - virtual["valor"], f"cambio-fase-{hoy}")
            virtual = cartera_virtual.actualizar_valor(previo, cierres, previo["capital_eur"])
            capital = previo["capital_eur"]
        if not bolsa_comun:
            estado_capital["ajuste_tactico"] = {"id": f"cambio-fase-{hoy}", "valor_eur": round(total["valor"] * parte["tactico"], 2)}
        mensaje_fase = (f"🔀 Cambio de fase: cartera total {total['valor']:,.0f} €. Nuevo reparto: "
                        f"{parte['tactico']:.0%} táctico / {parte['estructural']:.0%} estructural.").replace(",", ".")
    estado_capital["reparto"] = parte
    factor, kill = riesgo.factor_kill_switch(total["drawdown"], sistema)
    # Con bolsa común el estructural se dimensiona sobre su parte NOMINAL de la cartera total
    # (p. ej. 70 %), aunque ahora tenga menos dinero porque lo ha pasado al táctico.
    nominal = total["valor"] * parte["estructural"] if bolsa_comun else virtual["valor"]
    sistema["capital_eur"] = nominal                    # importes mínimos de la cartera ejecutable
    modelo = riesgo.cartera_modelo(senales, reparto, sistema, factor)

    # 3) Cartera ejecutable
    ejecutable_nominal = riesgo.cartera_ejecutable(modelo, sistema)
    mensaje_bolsa = None
    if bolsa_comun:
        # Lo que la cripto no quiere invertido pasa al táctico; si quiere más, el táctico lo devuelve.
        exposicion = float(ejecutable_nominal.clip(lower=0).sum())
        t = gestor_capital.transferencia_bolsa_comun(virtual["valor"], total["valor"], parte["estructural"], exposicion)
        reclamo = 0.0
        if al_nucleo and t:
            # La reserva es el núcleo: recibe lo que la cripto no usa y le devuelve lo que pida
            if t < 0:
                t = -round(min(-t, nucleo["valor_eur"]), 2)
            if abs(t) >= 5:
                cartera_virtual.transferir(virtual, t)
                capital -= t
                nucleo["valor_eur"] += t
                sentido = "de la cripto al núcleo" if t > 0 else "del núcleo a la cripto"
                print(f"Bolsa común: {abs(t):.2f} € pasan {sentido} (la cripto quiere invertido el {exposicion:.0%} de su parte)")
                mensaje_bolsa = (f"🔄 Bolsa común: {abs(t):,.0f} € pasan {sentido}. La cripto quiere invertido el "
                                 f"{exposicion:.0%} de su {parte['estructural']:.0%} de la cartera.").replace(",", ".")
            t = 0.0
        elif t < 0:
            # Sin cierres forzados: solo la liquidez libre del táctico (descontando lo ya traspasado
            # y aún no aplicado); el resto llegará cuando sus posiciones se cierren solas.
            libre = (gestor_capital.liquidez_libre_tactico(tac)
                     + gestor_capital.transferencias_pendientes(estado_capital, tac.get("ajustes")))
            pedido = -t
            t = -round(min(pedido, max(libre, 0.0)), 2)
            reclamo = round(pedido + t, 2)
            if t > -5:
                t = 0.0
                reclamo = round(pedido, 2)
            if reclamo > 0:
                print(f"Bolsa común: la cripto espera {reclamo:.2f} € que están en posiciones del táctico "
                      "(llegarán cuando se cierren por sus stops o salidas)")
        if not seco:
            estado_capital["reclamo_cripto_eur"] = reclamo
        if t:
            cartera_virtual.transferir(virtual, t)
            capital -= t
            valor_tactico += t
            if not seco:
                gestor_capital.registrar_transferencia(estado_capital, t)
            sentido = "del estructural (cripto) al táctico" if t > 0 else "del táctico al estructural (cripto)"
            print(f"Bolsa común: {abs(t):.2f} € pasan {sentido} (la cripto quiere invertido el {exposicion:.0%} de su parte)")
            mensaje_bolsa = (f"🔄 Bolsa común: {abs(t):,.0f} € pasan {sentido}. La cripto quiere invertido el "
                             f"{exposicion:.0%} de su {parte['estructural']:.0%} de la cartera.").replace(",", ".")
    if conf_n.get("activo") and p_nucleo:
        # Núcleo: si se aparta de su peso más que la banda, se reajusta con la liquidez libre del
        # táctico (la cripto tiene prioridad); sin cierres forzados, lo que falte queda en espera.
        libre_n = (gestor_capital.liquidez_libre_tactico(tac)
                   + gestor_capital.transferencias_pendientes(estado_capital, tac.get("ajustes"))
                   - float(estado_capital.get("reclamo_cripto_eur", 0.0) or 0.0))
        if al_nucleo:
            # El táctico no abre posiciones: toda su liquidez libre pasa al núcleo, sin banda
            tr_n = round(libre_n, 2) if libre_n >= 5 else 0.0
            reclamo_n = 0.0
        else:
            tr_n, reclamo_n = gestor_capital.movimiento_nucleo(nucleo["valor_eur"], total["valor"], parte["nucleo"],
                                                              float(conf_n.get("banda", 0.05)), libre_n)
        if tr_n:
            nucleo["valor_eur"] += tr_n
            valor_tactico -= tr_n
            if not seco:
                gestor_capital.registrar_transferencia(estado_capital, -tr_n)
            sentido = "del táctico al núcleo" if tr_n > 0 else "del núcleo al táctico"
            print(f"Núcleo: {abs(tr_n):.2f} € pasan {sentido} (objetivo {parte['nucleo']:.0%} de la cartera)")
            if abs(tr_n) >= 0.05 * total["valor"] and not mensaje_nucleo:
                mensaje_nucleo = (f"🧭 Núcleo: {abs(tr_n):,.0f} € ".replace(",", ".")
                                  + f"pasan {sentido} ({conf_n['activo']}, objetivo {parte['nucleo']:.0%} de la cartera).")
        if reclamo_n:
            print(f"Núcleo: espera {reclamo_n:.2f} € que están en posiciones del táctico")
        if not seco:
            estado_capital["nucleo"] = nucleo
            estado_capital["reclamo_nucleo_eur"] = reclamo_n
    if bolsa_comun:
        # Pesos sobre lo que el estructural tiene de verdad (solo la cripto que quiere)
        if virtual["valor"] > 0 and nominal > 0:
            reales = ejecutable_nominal * nominal / virtual["valor"]
            if reales.sum() > 1:
                reales = reales / reales.sum()
            ejecutable = reales.to_dict()
        else:
            ejecutable = {}
    else:
        ejecutable = ejecutable_nominal.to_dict()

    # Explicaciones de cada posición
    detalle = {}
    for sid, d in senales.items():
        for activo in d["pesos"].index:
            motivo, salida = explicar(sid, precios, activo, dentro=True)
            info = detalle.setdefault(activo, {"cierre": cierres.get(activo), "estrategias": {}})
            info["estrategias"][sid] = {"estado": d["config"]["estado"], "motivo": motivo, "salida": salida}
    for activo in set(virtual["pesos_derivados"]) - set(ejecutable):
        info = detalle.setdefault(activo, {"cierre": cierres.get(activo), "estrategias": {}})
        if activo in modelo.index:
            info["motivo_venta"] = ("Sale de la cartera ejecutable por tamaño: ya no está entre las "
                                    f"{sistema['cartera_ejecutable']['max_posiciones']} posiciones mayores "
                                    f"o queda por debajo de {sistema['cartera_ejecutable']['minimo_posicion_eur']} €.")
        elif kill == "PAUSA":
            info["motivo_venta"] = "Kill-switch en pausa: todo a liquidez."
        else:
            antes = (previo or {}).get("detalle", {}).get(activo, {}).get("estrategias", {})
            apartadas = [sid for sid in antes if sid not in senales]
            if apartadas and len(apartadas) == len(antes):
                textos = ["Las estrategias que lo tenían (" + ", ".join(POR_ID[s]["nombre"] for s in apartadas)
                          + ") ya no operan: en la fase agresiva el motor estructural solo usa tendencia en cripto."]
            else:
                textos = ([explicar(sid, precios, activo, dentro=False)[0] for sid in antes if sid in senales]
                          or ["La estrategia ya no lo quiere."])
            info["motivo_venta"] = " ".join(textos)

    # 4) Alertas
    mensajes_sonoros = []
    if mensaje_fase:
        mensajes_sonoros.append(mensaje_fase)
    if mensaje_nucleo:
        mensajes_sonoros.append(mensaje_nucleo)
    if mensaje_bolsa and abs(t) >= 0.05 * total["valor"]:
        mensajes_sonoros.append(mensaje_bolsa)      # solo se avisa de los traspasos grandes
    if previo is None:
        mensajes_sonoros.append(alertas.mensaje_cartera_inicial(ejecutable, virtual["valor"], detalle))
        cambios = alertas.detectar_cambios({}, ejecutable, 0.0)
    else:
        aviso_kill = alertas.mensaje_kill_switch(previo.get("kill_switch", "NORMAL"), kill, virtual["drawdown"])
        if aviso_kill:
            mensajes_sonoros.append(aviso_kill)
        cambios = alertas.detectar_cambios(virtual["pesos_derivados"], ejecutable, sistema["alertas"]["umbral_ajuste"])
        for c in cambios:
            mensajes_sonoros.append(alertas.mensaje_cambio(c, virtual["valor"], detalle, clases))

    fecha_datos = precios.index[-1].date().isoformat()
    estado = cartera_virtual.nuevo_estado(virtual, ejecutable, cierres, clases, kill, detalle, fecha_datos, capital)
    estado["motor"] = "estructural"
    estado["aportaciones"] = (previo or {}).get("aportaciones") or [f for f, _ in gestor_capital.aportaciones(conf_capital)]

    es_noche = datetime.now(timezone.utc).hour >= 18
    resumen = alertas.mensaje_resumen(estado, modelo.to_dict(), reparto.to_dict(), capital, vista, kill,
                                      total=total, parte=parte, valor_tactico=valor_tactico,
                                      aportado=gestor_capital.capital_aportado(conf_capital))

    for m in mensajes_sonoros:
        print(m + "\n")
    print(resumen)

    if enviar:
        for m in mensajes_sonoros:
            telegram.send_message(m, silencioso=False)
        if es_noche or forzar_resumen:
            telegram.send_message(resumen, silencioso=True)

    # 5) Guardar
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "senales.md").write_text(
        alertas.informe_markdown(estado, modelo.to_dict(), reparto.to_dict(), vista, senales, capital, kill),
        encoding="utf-8")
    if not seco:
        cartera_virtual.guardar(estado)
        gestor_capital.guardar(estado_capital)
        if cambios:
            d = diario.anadir(diario.cargar(), diario.filas_alertas(cambios, virtual["valor"], cierres, detalle))
            diario.guardar(d)
    print(f"\n{len(mensajes_sonoros)} alerta(s). Estado {'NO ' if seco else ''}guardado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
