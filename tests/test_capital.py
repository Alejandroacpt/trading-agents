"""Fases de capital, aportaciones y cartera combinada de los dos motores."""

from src.agents import capital, cartera_virtual, ejecucion

CONF = {"inicial_eur": 1000, "aportacion_mensual_eur": 100, "primera_aportacion": "2026-12-01", "dia_aportacion": 1}
FASES = [{"hasta_eur": 5000, "tactico": 0.7, "estructural": 0.3},
         {"hasta_eur": 20000, "tactico": 0.5, "estructural": 0.5},
         {"hasta_eur": None, "tactico": 0.2, "estructural": 0.8}]


def test_aportaciones_vencidas():
    assert capital.aportaciones(CONF, "2026-11-30") == []
    assert capital.aportaciones(CONF, "2026-12-01") == [("2026-12-01", 100.0)]
    assert len(capital.aportaciones(CONF, "2027-03-15")) == 4
    assert capital.capital_aportado(CONF, "2027-03-15") == 1400
    assert capital.pendientes(CONF, ["2026-12-01"], "2027-01-02") == [("2027-01-01", 100.0)]


def test_fase_por_valor():
    assert capital.fase_por_valor(FASES, 1000) == 0
    assert capital.fase_por_valor(FASES, 5000) == 1
    assert capital.fase_por_valor(FASES, 25000) == 2


def test_histeresis_cambia_tras_n_dias():
    estado = {"fase": 0}
    for i in range(19):
        f, cambio = capital.actualizar_fase(estado, FASES, 5200, 20, f"2029-01-{i + 1:02d}")
        assert f == 0 and not cambio
    # Un mismo día repetido no suma
    f, cambio = capital.actualizar_fase(estado, FASES, 5200, 20, "2029-01-19")
    assert not cambio
    f, cambio = capital.actualizar_fase(estado, FASES, 5200, 20, "2029-01-20")
    assert f == 1 and cambio


def test_histeresis_se_reinicia_si_vuelve():
    estado = {"fase": 0}
    for i in range(10):
        capital.actualizar_fase(estado, FASES, 5200, 20, f"2029-01-{i + 1:02d}")
    capital.actualizar_fase(estado, FASES, 4800, 20, "2029-01-11")
    assert estado["candidata"] is None
    for i in range(19):
        f, cambio = capital.actualizar_fase(estado, FASES, 5200, 20, f"2029-02-{i + 1:02d}")
    assert f == 0 and not cambio


def test_total_aportacion_no_es_ganancia():
    e = capital.actualizar_total({}, 1000, 0, "2026-11-30")
    e = capital.actualizar_total(e, 950, 0, "2026-12-01")      # cae un 5 %
    e = capital.actualizar_total(e, 1050, 100, "2026-12-02")   # aporta 100: sigue un 5 % abajo
    assert abs(e["total"]["drawdown"] - (1050 / 1100 - 1)) < 1e-4


def test_aportar_estructural():
    estado = {"capital_eur": 300.0, "cartera": {"BTC-USD": 0.5},
              "virtual": {"valor": 300.0, "maximo": 320.0, "inicio": "2026-11-23", "historial": []}}
    cartera_virtual.aportar(estado, 30.0, "2026-12-01")
    assert estado["virtual"]["valor"] == 330.0
    assert estado["virtual"]["maximo"] == 350.0
    assert estado["capital_eur"] == 330.0
    assert abs(estado["cartera"]["BTC-USD"] * 330 - 150) < 1e-9   # mismo importe en BTC
    assert estado["aportaciones"] == ["2026-12-01"]


def test_objetivo_combinado():
    est = {"cartera": {"BTC-USD": 0.5, "SPY": 0.2}, "virtual": {"valor": 300.0}}
    tac = {"valor_total_eur": 700.0,
           "posiciones": {"e|SPY|t": {"activo": "SPY", "importe_eur": 140.0, "estrategia": "e"},
                          "e|AAPL|t": {"activo": "AAPL", "importe_eur": 100.0, "estrategia": "e"}},
           "pendientes": {"e|NVDA|comprar": {"activo": "NVDA", "accion": "comprar", "importe_eur": 70.0, "estrategia": "e"},
                          "e|AAPL|vender": {"activo": "AAPL", "accion": "vender", "estrategia": "e"}}}
    pesos, total = ejecucion.objetivo_combinado(est, tac, True)
    assert total == 1000.0
    assert abs(pesos["BTC-USD"] - 0.15) < 1e-9
    assert abs(pesos["SPY"] - 0.20) < 1e-9          # 60 € estructural + 140 € táctico
    assert abs(pesos["NVDA"] - 0.07) < 1e-9
    assert "AAPL" not in pesos                       # venta pendiente: se cierra
    solo_est, total2 = ejecucion.objetivo_combinado(est, tac, False)
    assert total2 == 300.0 and set(solo_est) == {"BTC-USD", "SPY"}


def test_banda_evita_operar_por_deriva():
    actuales = {"BTC-USD": {"valor": 160.0, "cantidad": 0.002, "precio": 80000.0}}
    # objetivo 150 $, tiene 160 $: desviación 6,7 % < 15 % -> no se opera
    assert ejecucion.calcular_ordenes({"BTC-USD": 0.15}, 1000, actuales, 10, banda=0.15) == []
    # sin banda sí se reajusta (diferencia 10 $)
    assert len(ejecucion.calcular_ordenes({"BTC-USD": 0.15}, 1000, actuales, 10, banda=0.0)) == 1
    # entradas nuevas siempre
    assert ejecucion.calcular_ordenes({"ETH-USD": 0.05}, 1000, {}, 10, banda=0.15)[0]["accion"] == "comprar"


def test_frente_a_spy():
    import numpy as np
    import pandas as pd
    from src.backtest.validator import frente_a_spy
    idx = pd.bdate_range("2020-01-01", "2024-12-31")
    rng = np.random.default_rng(0)
    spy = pd.Series(100 * np.cumprod(1 + 0.0004 + 0.01 * rng.standard_normal(len(idx))), index=idx)
    precios = pd.DataFrame({"SPY": spy})
    r_spy = spy.pct_change().fillna(0)
    mejor = r_spy + 0.0005          # misma volatilidad, más rentabilidad
    peor = r_spy - 0.0005           # misma volatilidad, menos rentabilidad
    assert frente_a_spy(mejor, "2022-01-01", precios)["margen"] > 0
    assert frente_a_spy(peor, "2022-01-01", precios)["margen"] < 0


# ---------------------------------------------------------------- bolsa común

def test_bolsa_comun_cripto_en_liquidez_pasa_todo_al_tactico():
    from src.agents import capital as c
    # cripto sin invertir: los 300 € del estructural pasan al táctico
    assert c.transferencia_bolsa_comun(300.0, 1000.0, 0.7, 0.0) == 300.0
    # la cripto quiere el 100 % de su 70 %: el táctico devuelve 400 €
    assert c.transferencia_bolsa_comun(300.0, 1000.0, 0.7, 1.0) == -400.0
    # diferencias pequeñas no se mueven
    assert c.transferencia_bolsa_comun(701.0, 1000.0, 0.7, 1.0) == 0.0


def test_transferencias_pendientes_y_registro():
    from src.agents import capital as c
    estado = {}
    t1 = c.registrar_transferencia(estado, 300.0, "2026-11-30T10:00")
    c.registrar_transferencia(estado, -50.0, "2026-12-01T10:00")
    assert c.transferencias_pendientes(estado, []) == 250.0
    assert c.transferencias_pendientes(estado, [t1]) == -50.0


def test_transferir_saca_liquidez_sin_tocar_lo_invertido():
    from src.agents import cartera_virtual as cv
    v = {"valor": 300.0, "maximo": 310.0, "pesos_derivados": {"BTC-USD": 0.5}, "drawdown": 0.0}
    cv.transferir(v, 150.0)                       # salen los 150 € de liquidez
    assert v["valor"] == 150.0 and abs(v["pesos_derivados"]["BTC-USD"] - 1.0) < 1e-12
    assert abs(v["maximo"] - 155.0) < 1e-9          # misma caída desde máximo (−3,2 %)
    cv.transferir(v, 150.0)                       # todo fuera: sin división por cero
    assert v["valor"] == 0.0 and v["pesos_derivados"] == {} and v["drawdown"] == 0.0


def test_objetivo_combinado_la_transferencia_pendiente_no_amplia_posiciones():
    """El dinero que llega de la bolsa común queda en liquidez: la posición sigue con sus 175 €."""
    from src.agents import ejecucion
    est = {"virtual": {"valor": 0.0}, "cartera": {}}
    tac = {"valor_total_eur": 700.0, "posiciones": {"a": {"activo": "XLF", "importe_eur": 175.0, "estrategia": "s"}},
           "pendientes": {}}
    pesos, total = ejecucion.objetivo_combinado(est, tac, True, transferencia_pendiente=300.0)
    assert total == 1000.0
    assert abs(pesos["XLF"] * total - 175.0) < 1e-9


def test_sin_cierres_forzados_la_devolucion_no_reduce_posiciones():
    from src.agents import capital as c
    tac = {"valor_total_eur": 1000.0,
           "posiciones": {"a": {"activo": "XLF", "importe_eur": 600.0, "estrategia": "s"}},
           "pendientes": {"b": {"activo": "XLY", "accion": "comprar", "importe_eur": 100.0}}}
    assert c.liquidez_libre_tactico(tac) == 300.0          # 1000 - 600 en posiciones - 100 comprometidos
    est = {"virtual": {"valor": 0.0}, "cartera": {}}
    pesos, total = ejecucion.objetivo_combinado(est, tac, True, transferencia_pendiente=-300.0)
    assert total == 700.0
    assert abs(pesos["XLF"] * total - 600.0) < 1e-9       # la posición conserva sus 600 €


def test_aportaciones_por_tramos():
    from src.agents import capital as c
    conf = {"inicial_eur": 1000, "primera_aportacion": "2026-12-01", "dia_aportacion": 1,
            "aportaciones_mensuales": [{"desde": "2026-12-01", "importe_eur": 100},
                                       {"desde": "2027-01-01", "importe_eur": 200}]}
    assert c.aportaciones(conf, "2027-02-15") == [("2026-12-01", 100.0), ("2027-01-01", 200.0), ("2027-02-01", 200.0)]
    assert c.capital_aportado(conf, "2027-02-15") == 1500.0
    assert c.capital_aportado(conf, "2026-12-15") == 1100.0          # no cambia lo ya aportado


def test_reparto_con_nucleo():
    from src.agents import capital as c
    fases = [{"hasta_eur": 5000, "tactico": 0.3, "estructural": 0.7}]
    r = c.reparto(fases, 0, 0.3)
    assert abs(r["nucleo"] - 0.3) < 1e-12 and abs(r["tactico"] - 0.21) < 1e-12 and abs(r["estructural"] - 0.49) < 1e-12


def test_peso_nucleo_por_tramo_con_histeresis():
    from src.agents import capital as c
    sistema = {"capital": {"inicial_eur": 1000},
               "nucleo": {"activo": "VT", "tramos": [{"hasta_eur": 10000, "peso": 0.3}, {"hasta_eur": None, "peso": 0.5}]}}
    estado = {}
    assert c.peso_nucleo(sistema, estado) == 0.3
    sub = estado.setdefault("nucleo_tramo", {})
    for d in range(1, 21):
        c.actualizar_fase(sub, c.tramos_nucleo(sistema), 10500, 20, f"2030-01-{d:02d}")
    assert c.peso_nucleo(sistema, estado) == 0.5


def test_movimiento_nucleo():
    from src.agents import capital as c
    # Dentro de la banda: no se mueve nada
    assert c.movimiento_nucleo(300, 1000, 0.3, 0.05, 500) == (0.0, 0.0)
    # Le faltan 300 € y el táctico tiene 120 € libres: se lleva 120 y espera 180
    assert c.movimiento_nucleo(0, 1000, 0.3, 0.05, 120) == (120.0, 180.0)
    # Sin liquidez libre: todo queda en espera (sin cierres forzados)
    assert c.movimiento_nucleo(0, 1000, 0.3, 0.05, 0) == (0.0, 300.0)
    # Le sobra: devuelve el exceso al táctico
    assert c.movimiento_nucleo(500, 1000, 0.3, 0.05, 0) == (-200.0, 0.0)


def test_objetivo_combinado_suma_el_nucleo():
    from src.agents import ejecucion
    est = {"virtual": {"valor": 0.0}, "cartera": {}}
    tac = {"valor_total_eur": 700.0, "posiciones": {"a": {"activo": "XLF", "importe_eur": 250.0, "estrategia": "s"}},
           "pendientes": {}}
    pesos, total = ejecucion.objetivo_combinado(est, tac, True, 0.0, {"activo": "VT", "valor_eur": 300.0})
    assert total == 1000.0
    assert abs(pesos["VT"] - 0.3) < 1e-12 and abs(pesos["XLF"] - 0.25) < 1e-12


def test_reparto_sin_tactico_cede_su_parte_al_nucleo():
    from src.agents import capital as c
    fases = [{"hasta_eur": 5000, "tactico": 0.3, "estructural": 0.7}]
    r = c.reparto(fases, 0, 0.3, tactico_activo=False)
    assert r["tactico"] == 0.0 and abs(r["estructural"] - 0.49) < 1e-12 and abs(r["nucleo"] - 0.51) < 1e-12
