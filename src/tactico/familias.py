"""
FAMILIAS TÁCTICAS (velas de 1 hora)
-----------------------------------
Cada familia devuelve, por activo, una tabla con:
  entrada (bool), salida (bool), stop (distancia en precio),
  dinamico (distancia del stop dinámico o NaN), max_velas (o NaN).

El stop se mide en ATR (rango verdadero medio de las últimas 24 velas):
se adapta a lo que se mueve cada activo, así un 1,5 % de riesgo significa
lo mismo en Bitcoin que en un ETF de bonos.

Las rejillas se fijaron ANTES de ver resultados (23 nov 2026).
"""

import numpy as np
import pandas as pd

from src.strategies.indicadores import rsi
from src.tactico.velas import regimen_bajista, tendencia_diaria


def atr(df: pd.DataFrame, n: int = 24) -> pd.Series:
    cierre_prev = df["close"].shift(1)
    rango = pd.concat([df["high"] - df["low"], (df["high"] - cierre_prev).abs(),
                       (df["low"] - cierre_prev).abs()], axis=1).max(axis=1)
    return rango.rolling(n, min_periods=n).mean()


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False, min_periods=n).mean()


def _tabla(df, entrada, salida, stop, dinamico=np.nan, max_velas=np.nan, corto=False) -> pd.DataFrame:
    """corto=True: todas las entradas de la tabla son ventas en corto (solo investigación;
    el simulador refleja stop, stop dinámico y orden limitada, y cobra la financiación)."""
    return pd.DataFrame({
        "entrada": entrada.fillna(False).astype(bool),
        "salida": salida.fillna(False).astype(bool),
        "stop": stop,
        "dinamico": dinamico if isinstance(dinamico, pd.Series) else pd.Series(dinamico, index=df.index),
        "max_velas": pd.Series(max_velas, index=df.index),
        "corto": pd.Series(bool(corto), index=df.index),
    }, index=df.index)


def ruptura_horaria(ohlc: dict, velas: int = 48) -> dict:
    """Entra al superar el máximo de las últimas N velas; sale al perder el
    mínimo de N/2 velas; stop inicial a 2 ATR."""
    salida_n = max(6, velas // 2)
    out = {}
    for a, df in ohlc.items():
        maximo = df["high"].rolling(velas).max().shift(1)
        minimo = df["low"].rolling(salida_n).min().shift(1)
        out[a] = _tabla(df, df["close"] > maximo, df["close"] < minimo, 2 * atr(df))
    return out


def reversion_horaria(ohlc: dict, umbral: float = 10) -> dict:
    """En tendencia alcista (precio > media exponencial de 200 velas), compra
    caídas bruscas (RSI de 2 velas < umbral); vende al rebotar (precio > media
    de 5 velas) o tras 48 velas; stop a 3 ATR."""
    out = {}
    for a, df in ohlc.items():
        c = df["close"]
        entrada = (c > ema(c, 200)) & (rsi(c, 2) < umbral)
        salida = c > c.rolling(5).mean()
        out[a] = _tabla(df, entrada, salida, 3 * atr(df), max_velas=48)
    return out


def momentum_horario(ohlc: dict, velas: int = 72) -> dict:
    """Entra cuando el rendimiento de las últimas N velas se vuelve positivo y
    el precio supera su media exponencial de N velas; sale si el rendimiento
    se vuelve negativo; stop inicial a 2,5 ATR y stop dinámico a 3 ATR."""
    out = {}
    for a, df in ohlc.items():
        c = df["close"]
        condicion = (c / c.shift(velas) - 1 > 0) & (c > ema(c, velas))
        entrada = condicion & ~condicion.shift(1, fill_value=False)
        salida = c / c.shift(velas) - 1 < 0
        a_t = atr(df)
        out[a] = _tabla(df, entrada, salida, 2.5 * a_t, dinamico=3 * a_t)
    return out


# ----------------------------------------------------------------------
# Familias de BAJA ROTACIÓN (velas de 4 h en cripto / media sesión en
# acciones, solo a favor de la tendencia diaria). Fijadas el 23 nov 2026
# tras ver que, con velas de 1 hora, los costes se comían la ventaja.
# ----------------------------------------------------------------------

def ruptura_tendencia(ohlc: dict, velas: int = 60) -> dict:
    """Ruptura del máximo de N velas solo si la tendencia diaria es alcista;
    sale al perder el mínimo de N/2 velas; stop 3 ATR y stop dinámico 4 ATR."""
    salida_n = max(6, velas // 2)
    out = {}
    for a, df in ohlc.items():
        maximo = df["high"].rolling(velas).max().shift(1)
        minimo = df["low"].rolling(salida_n).min().shift(1)
        a_t = atr(df, 14)
        entrada = (df["close"] > maximo) & tendencia_diaria(df, 50)
        out[a] = _tabla(df, entrada, df["close"] < minimo, 3 * a_t, dinamico=4 * a_t)
    return out


def retroceso_tendencia(ohlc: dict, umbral: float = 25) -> dict:
    """En tendencia diaria alcista, compra un retroceso (RSI de 3 velas < umbral)
    con ORDEN LIMITADA al cierre de la vela de señal (si el precio no vuelve a
    ese nivel, no se compra); vende al rebotar (precio > media de 5 velas) o
    tras 30 velas; stop 2,5 ATR."""
    out = {}
    for a, df in ohlc.items():
        c = df["close"]
        entrada = tendencia_diaria(df, 50) & (c > ema(c, 50)) & (rsi(c, 3) < umbral)
        t = _tabla(df, entrada, c > c.rolling(5).mean(), 2.5 * atr(df, 14), max_velas=30)
        t["limite"] = c.where(entrada)
        out[a] = t
    return out


def momentum_tendencia(ohlc: dict, velas: int = 90) -> dict:
    """Entra cuando el rendimiento de N velas se vuelve positivo y el precio
    supera su media de N velas, solo con tendencia diaria alcista; sale si el
    rendimiento se vuelve negativo; stop 3 ATR y stop dinámico 4 ATR."""
    out = {}
    for a, df in ohlc.items():
        c = df["close"]
        condicion = (c / c.shift(velas) - 1 > 0) & (c > ema(c, velas)) & tendencia_diaria(df, 50)
        entrada = condicion & ~condicion.shift(1, fill_value=False)
        a_t = atr(df, 14)
        out[a] = _tabla(df, entrada, c / c.shift(velas) - 1 < 0, 3 * a_t, dinamico=4 * a_t)
    return out


# ----------------------------------------------------------------------
# CORTOS EN CRIPTO (encargo de Alejandro, 26 nov 2026). Solo investigación:
# Alpaca no opera cortos en cripto (se ejecutarían con ETFs inversos).
# Reglas y rejillas fijadas en research/GUIA_INVESTIGADOR.md ANTES de ver
# resultados. Velas de 4 h, solo mercado cripto.
# ----------------------------------------------------------------------

def corto_rebote(ohlc: dict, velas: int = 50) -> dict:
    """Vender los rebotes en tendencia bajista. Régimen: cierre diario de ayer
    por debajo de su media de 50 días. Entrada en corto: el máximo de la vela
    toca la media exponencial de N velas pero la vela cierra por debajo de ella
    y en negativo. Salida: cierre por encima de la media, o 30 velas (5 días).
    Stop 2 ATR(14) por encima de la entrada, stop dinámico 3 ATR."""
    out = {}
    for a, df in ohlc.items():
        c = df["close"]
        m = ema(c, velas)
        entrada = regimen_bajista(df, 50) & (df["high"] >= m) & (c < m) & (c < df["open"])
        a_t = atr(df, 14)
        out[a] = _tabla(df, entrada, c > m, 2 * a_t, dinamico=3 * a_t, max_velas=30, corto=True)
    return out


def corto_ruptura_bajista(ohlc: dict, velas: int = 60) -> dict:
    """Ruptura a la baja con la tendencia bajista confirmada. Régimen: cierre
    diario de ayer por debajo de su media de 200 días Y esa media por debajo de
    la de hace 20 días. Entrada en corto: cierre por debajo del mínimo de las N
    velas anteriores. Salida: cierre por encima del máximo de N/2 velas o fin del
    régimen. Stop 3 ATR(14), stop dinámico 4 ATR."""
    salida_n = max(6, velas // 2)
    out = {}
    for a, df in ohlc.items():
        c = df["close"]
        regimen = regimen_bajista(df, 200, pendiente=20)
        minimo = df["low"].rolling(velas).min().shift(1)
        maximo = df["high"].rolling(salida_n).max().shift(1)
        a_t = atr(df, 14)
        out[a] = _tabla(df, regimen & (c < minimo), (c > maximo) | ~regimen, 3 * a_t,
                        dinamico=4 * a_t, corto=True)
    return out


def corto_debilidad_relativa(ohlc: dict, velas: int = 90, referencia: str = "BTC/USD",
                             peores: int = 2, salida_fuera_de: int = 3) -> dict:
    """Las monedas más débiles frente a BTC. Régimen: BTC con cierre diario de
    ayer por debajo de su media de 50 días. En cada vela se ordenan las monedas
    (menos BTC) por su rendimiento de N velas MENOS el de BTC; entrada en corto
    en las 2 peores; salida cuando una deja de estar entre las 3 peores o
    termina el régimen. Stop 3 ATR(14). BTC no se opera."""
    if referencia not in ohlc:
        return {a: _tabla(df, pd.Series(False, index=df.index), pd.Series(False, index=df.index),
                          atr(df, 14), corto=True) for a, df in ohlc.items()}
    btc = ohlc[referencia]
    otras = [a for a in ohlc if a != referencia]
    indice = pd.DatetimeIndex(sorted(set().union(*[ohlc[a].index for a in ohlc])))
    rend_btc = (btc["close"] / btc["close"].shift(velas) - 1).reindex(indice)
    regimen = regimen_bajista(btc, 50).reindex(indice).fillna(False).astype(bool)
    relativo = pd.DataFrame({a: (ohlc[a]["close"] / ohlc[a]["close"].shift(velas) - 1).reindex(indice) - rend_btc
                             for a in otras})
    puesto = relativo.rank(axis=1, ascending=True, method="first")   # 1 = la más débil
    out = {}
    for a, df in ohlc.items():
        if a == referencia:
            nada = pd.Series(False, index=df.index)
            out[a] = _tabla(df, nada, nada, atr(df, 14), corto=True)
            continue
        p_a = puesto[a].reindex(df.index)
        reg = regimen.reindex(df.index).fillna(False).astype(bool)
        entrada = reg & (p_a <= peores)
        salida = ~reg | (p_a > salida_fuera_de) | p_a.isna()
        out[a] = _tabla(df, entrada, salida, 3 * atr(df, 14), corto=True)
    return out


# ----------------------------------------------------------------------
# MOMENTUM TRANSVERSAL EN CRIPTO (Liu, Tsyvinski y Wu, 2022, JF). Investigador
# 28 nov 2026: research/fichas/2026-11-28-momentum-transversal-cripto.md
# ----------------------------------------------------------------------

def momentum_transversal(ohlc: dict, velas: int = 126, mejores: int = 2, frecuencia: str = "W",
                         orden: str = "mejores") -> dict:
    """Rotación semanal hacia las monedas más fuertes. En la primera vela de
    cada semana (lunes, UTC) se ordenan TODAS las monedas por su rendimiento de
    las últimas N velas (126 velas de 4 h = 3 semanas); se compran las `mejores`
    y se vende la que deja de estar entre ellas en el siguiente rebalanceo.
    Solo compras (Alpaca no permite cortos en cripto). Stop 3 ATR(14) como el
    resto de familias de 4 h; tras un stop solo se vuelve a entrar en un rebalanceo.
    frecuencia: "W" rebalanceo semanal (por defecto) o "M" mensual (primera vela
    del mes; rotación sectorial de Faber, 2010).
    orden: "mejores" (momentum, por defecto) o "peores" (reversión a corto plazo:
    se compran los `mejores` activos con PEOR rendimiento; Jegadeesh 1990, Lehmann 1990)."""
    indice = pd.DatetimeIndex(sorted(set().union(*[df.index for df in ohlc.values()])))
    semana = indice.to_period(frecuencia)
    rebalanceo = pd.Series(np.r_[False, semana[1:] != semana[:-1]], index=indice)
    rend = pd.DataFrame({a: (df["close"] / df["close"].shift(velas) - 1).reindex(indice)
                         for a, df in ohlc.items()})
    # 1 = la más fuerte (o, con orden="peores", la más débil)
    puesto = rend.rank(axis=1, ascending=(orden == "peores"), method="first")
    out = {}
    for a, df in ohlc.items():
        reb = rebalanceo.reindex(df.index).fillna(False).astype(bool)
        p_a = puesto[a].reindex(df.index)
        entrada = reb & (p_a <= mejores)
        salida = reb & ((p_a > mejores) | p_a.isna())
        out[a] = _tabla(df, entrada, salida, 3 * atr(df, 14))
    return out


# ----------------------------------------------------------------------
# PATRONES DE GRÁFICO (Lo, Mamaysky y Wang, 2000). Ficha propuesta por
# Alejandro el 26 nov 2026: research/fichas/patrones_graficos.md
# ----------------------------------------------------------------------

INVERSOS = {"SPY": "SH", "QQQ": "PSQ"}   # patrones bajistas del índice -> compra del ETF inverso


def _vigente(valor: pd.Series, velas: int) -> pd.Series:
    """Último valor no nulo, durante como mucho `velas` velas."""
    return valor.ffill(limit=velas)


def patrones_graficos(ohlc: dict, ventana: int = 38, tolerancia: float = 0.015, patrones: str = "todos") -> dict:
    """Hombro-cabeza-hombro (normal e invertido) y doble techo/suelo, detectados
    con regresión kernel sobre las últimas `ventana` velas (sin mirar al futuro).
    - Alcistas (IHS, DBOT): compra cuando el cierre supera la línea clavicular
      (como mucho 10 velas después de confirmar el patrón).
    - Bajistas (HS, DTOP): cierran el largo del activo; en SPY y QQQ, compra del
      ETF inverso (SH, PSQ) si está en el universo.
    - Stop bajo la cabeza / el suelo más bajo (como mucho 3 ATR); objetivo =
      movimiento medido (salida al cierre que lo alcanza); salida por tiempo, 20 velas.
    patrones: "todos" o uno de HS, IHS, DTOP, DBOT."""
    from src.tactico import patrones as pt

    elegidos = ("HS", "IHS", "DTOP", "DBOT") if patrones == "todos" else (patrones,)
    det = {a: pt.senales(df["close"].to_numpy(), ventana, tolerancia, elegidos) for a, df in ohlc.items()}
    out = {}
    for a, df in ohlc.items():
        c, a_t, s = df["close"], atr(df, 14), det[a]
        ser = {k: pd.Series(v, index=df.index) for k, v in s.items()}
        indice = next((i for i, inv in INVERSOS.items() if inv == a and i in ohlc), None)
        if indice:
            # ETF inverso: solo opera los patrones bajistas de su índice
            si = {k: pd.Series(v, index=ohlc[indice].index).reindex(df.index) for k, v in det[indice].items()}
            ci = ohlc[indice]["close"].reindex(df.index)
            entrada = si["bajista"].fillna(False).astype(bool)
            riesgo_pct = (si["cabeza_bajista"] - ci) / ci
            stop = np.minimum(c * riesgo_pct.where(riesgo_pct > 0), 3 * a_t).fillna(3 * a_t)
            salida = ci <= _vigente(si["objetivo_bajista"], 20)
        else:
            entrada = ser["alcista"]
            stop = np.minimum((c - ser["cabeza_alcista"]).where(c > ser["cabeza_alcista"]), 3 * a_t).fillna(3 * a_t)
            salida = (c >= _vigente(ser["objetivo_alcista"], 20)) | ser["bajista"]
        out[a] = _tabla(df, entrada, salida, stop.where(entrada, 3 * a_t), max_velas=20)
    return out


# ----------------------------------------------------------------------
# INVESTIGADOR 5 DIC 2026 (fichas research/fichas/2026-12-05-*)
# ----------------------------------------------------------------------

def ruptura_volatilidad(ohlc: dict, k: float = 0.5) -> dict:
    """Ruptura de volatilidad de Larry Williams (velas de 1 hora). Cada día
    (UTC; en acciones, la sesión) el nivel de compra es la apertura del día
    + k × el rango (máximo − mínimo) del día ANTERIOR. Se compra la primera
    vez que una vela cierra por encima del nivel y se vende en la apertura del
    día siguiente (señal de salida en la última vela del día). Stop: volver a
    la apertura del día (la ruptura ha fallado). Una entrada por día como mucho."""
    out = {}
    for a, df in ohlc.items():
        dia = pd.Series(df.index.normalize(), index=df.index)
        g = df.groupby(dia.values)
        apertura = g["open"].transform("first")
        rango_dia = (g["high"].max() - g["low"].min()).shift(1)        # rango del día anterior
        nivel = apertura + k * pd.Series(rango_dia.reindex(dia.values).to_numpy(), index=df.index)
        ultima = dia != dia.shift(-1)                                    # última vela del día
        condicion = (df["close"] > nivel).fillna(False)
        ya = condicion.astype(int).groupby(dia.values).cumsum()          # veces que se ha cumplido hoy
        entrada = condicion & (ya == 1) & ~ultima
        stop = (df["close"] - apertura).where(lambda x: x > 0)
        out[a] = _tabla(df, entrada, ultima, stop)
    return out


def _rma(s: pd.Series, n: int) -> pd.Series:
    """Media de Wilder (la que usa TradingView en su ATR)."""
    return s.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def supertrend(ohlc: dict, periodo: int = 10, multiplicador: float = 3.0) -> dict:
    """Supertrend (indicador por defecto de TradingView, ATR de Wilder 10 y
    multiplicador 3). Bandas: (máximo+mínimo)/2 ± multiplicador × ATR; la banda
    inferior solo sube y la superior solo baja mientras dura la tendencia.
    Compra cuando la tendencia gira al alza (cierre por encima de la banda
    superior) y vende cuando gira a la baja (cierre por debajo de la inferior).
    Solo compras. Stop inicial = distancia a la banda inferior en la entrada."""
    out = {}
    for a, df in ohlc.items():
        h, l, c = df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy()
        cierre_prev = df["close"].shift(1)
        tr = pd.concat([df["high"] - df["low"], (df["high"] - cierre_prev).abs(),
                        (df["low"] - cierre_prev).abs()], axis=1).max(axis=1)
        atr_w = _rma(tr, periodo).to_numpy()
        medio = (h + l) / 2
        sup_b, inf_b = medio + multiplicador * atr_w, medio - multiplicador * atr_w
        sup, inf = np.full(len(c), np.nan), np.full(len(c), np.nan)
        tendencia = np.zeros(len(c))
        for i in range(len(c)):
            if np.isnan(atr_w[i]):
                continue
            if i == 0 or np.isnan(sup[i - 1]):
                sup[i], inf[i], tendencia[i] = sup_b[i], inf_b[i], 1
                continue
            inf[i] = inf_b[i] if (inf_b[i] > inf[i - 1] or c[i - 1] < inf[i - 1]) else inf[i - 1]
            sup[i] = sup_b[i] if (sup_b[i] < sup[i - 1] or c[i - 1] > sup[i - 1]) else sup[i - 1]
            if tendencia[i - 1] == -1 and c[i] > sup[i - 1]:
                tendencia[i] = 1
            elif tendencia[i - 1] == 1 and c[i] < inf[i - 1]:
                tendencia[i] = -1
            else:
                tendencia[i] = tendencia[i - 1]
        t = pd.Series(tendencia, index=df.index)
        entrada = (t == 1) & (t.shift(1) == -1)
        salida = t == -1
        stop = (df["close"] - pd.Series(inf, index=df.index)).where(lambda x: x > 0)
        out[a] = _tabla(df, entrada, salida, stop.fillna(3 * atr(df, 14)))
    return out


# ----------------------------------------------------------------------
# INVESTIGADOR 19 DIC 2026 (fichas research/fichas/2026-12-19-*)
# Usan el objetivo de beneficio del simulador (columna "objetivo").
# ----------------------------------------------------------------------

def macd_tendencia(ohlc: dict, rr: float = 1.5, ema_tendencia: int = 200, rapida: int = 12,
                   lenta: int = 26, senal: int = 9, minimo_velas: int = 10) -> dict:
    """«MACD + media de 200» (estrategia viral de YouTube, «probada 100 veces»).
    Solo compras. Entrada: cierre por encima de la media exponencial de 200
    velas y la línea MACD (12, 26) cruza al alza su línea de señal (9) POR
    DEBAJO de cero. Stop: bajo el mínimo del retroceso (mínimo de las últimas
    10 velas). Objetivo: rr × el riesgo (la fuente: 1,5). Sin otra salida."""
    out = {}
    for a, df in ohlc.items():
        c = df["close"]
        macd = ema(c, rapida) - ema(c, lenta)
        linea_senal = macd.ewm(span=senal, adjust=False, min_periods=senal).mean()
        cruce = (macd > linea_senal) & (macd.shift(1) <= linea_senal.shift(1))
        entrada = (c > ema(c, ema_tendencia)) & cruce & (macd < 0)
        riesgo = (c - df["low"].rolling(minimo_velas).min()).where(lambda x: x > 0)
        t = _tabla(df, entrada & riesgo.notna(), pd.Series(False, index=df.index), riesgo)
        t["objetivo"] = rr * riesgo
        out[a] = t
    return out


def ruptura_asiatica(ohlc: dict, rr: float = 1.0, fin_asia: int = 7, fin_entradas: int = 16,
                     cierre: int = 23) -> dict:
    """Ruptura de Londres del rango asiático (script «London BreakOut Classic» de
    TradingView). Velas de 1 hora en UTC. Rango asiático = máximo y mínimo de
    00:00 a 07:00. Entre 07:00 y 16:00, la primera vela que CIERRA fuera del
    rango da la entrada en la apertura siguiente: compra si cierra por encima,
    venta en corto si cierra por debajo (una operación al día como mucho).
    Stop: la mitad del rango. Objetivo: rr × el riesgo (la fuente: 1:1).
    Salida por tiempo a las 23:00 (señal en la vela de las 22:00)."""
    out = {}
    for a, df in ohlc.items():
        hora = pd.Series(df.index.hour, index=df.index)
        dia = pd.Series(df.index.normalize(), index=df.index)
        asia = hora < fin_asia
        alto = df["high"].where(asia).groupby(dia.values).transform("max")
        bajo = df["low"].where(asia).groupby(dia.values).transform("min")
        n_asia = asia.astype(int).groupby(dia.values).transform("sum")
        medio = (alto + bajo) / 2
        ventana = (hora >= fin_asia) & (hora < fin_entradas) & (n_asia >= fin_asia - 1)
        c = df["close"]
        largo, corto = ventana & (c > alto), ventana & (c < bajo)
        senal = largo | corto
        primera = senal & (senal.astype(int).groupby(dia.values).cumsum() == 1)
        riesgo = (c - medio).abs().where(primera)
        t = _tabla(df, primera, hora == cierre - 1, riesgo)
        t["corto"] = (primera & corto).to_numpy()
        t["objetivo"] = rr * riesgo
        out[a] = t
    return out


# ----------------------------------------------------------------------
# Investigador 2 ene 2027: familias que calculan sobre VELAS DIARIAS
# (cierre del día = cierre de la última vela del día) y dan la señal en la
# última vela de cada día, así la orden se ejecuta en la apertura siguiente.
# ----------------------------------------------------------------------

def _diario(df: pd.DataFrame) -> pd.DataFrame:
    """Velas diarias a partir de las velas del activo (solo días completos que haya)."""
    g = df.groupby(df.index.normalize())
    d = pd.DataFrame({"high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last()})
    d["ultima"] = g.apply(lambda x: x.index[-1])      # hora de la última vela de cada día
    return d


def _en_ultima_vela(df: pd.DataFrame, d: pd.DataFrame, serie: pd.Series, relleno=False) -> pd.Series:
    """Coloca un valor diario en la ÚLTIMA vela de su día (el resto de velas, `relleno`)."""
    out = pd.Series(relleno, index=df.index, dtype=type(relleno) if not isinstance(relleno, float) else float)
    pos = pd.Series(serie.to_numpy(), index=pd.DatetimeIndex(d["ultima"].to_numpy()))
    pos = pos[pos.index.isin(df.index)]
    out.loc[pos.index] = pos.to_numpy()
    return out


def tendencia_industrias(ohlc: dict, entrada: int = 20, salida: int = 40, k: float = 2.0) -> dict:
    """Tendencia por industrias de Zarattini y Antonacci (2024), «A Century of
    Profitable Industry Trends»: solo compras, con velas diarias.
    - Banda superior = la MENOR de: máximo cierre de `entrada` días (Donchian) y
      media exponencial de `entrada` días + k × rango medio diario (Keltner).
      Compra cuando el cierre del día llega a la banda superior de AYER.
    - Stop que solo sube = el MAYOR de: mínimo cierre de `salida` días y media
      exponencial de `salida` días − k × rango medio. Vende cuando el cierre del
      día cae al stop o por debajo.
    - Tamaño: el del sistema (riesgo por operación con la distancia al stop),
      no el objetivo de volatilidad con hasta 2x de la fuente (aquí no se apalanca)."""
    out = {}
    for a, df in ohlc.items():
        d = _diario(df)
        c, rango = d["close"], d["high"] - d["low"]
        sup = np.minimum(c.rolling(entrada).max(), ema(c, entrada) + k * rango.rolling(entrada).mean()).shift(1)
        inf = np.maximum(c.rolling(salida).min(), ema(c, salida) - k * rango.rolling(salida).mean()).shift(1)
        dentro, stop_t = False, np.nan
        e_d, x_d, dist = [], [], []
        for ci, si, ii in zip(c.to_numpy(), sup.to_numpy(), inf.to_numpy()):
            e = x = False
            if dentro:
                stop_t = max(stop_t, ii) if ii == ii else stop_t
                if ci <= stop_t:
                    dentro, x = False, True
                elif si == si and ci >= si:
                    e = True      # sigue por encima: si el simulador no entró (cupo lleno), puede hacerlo ahora
            elif si == si and ii == ii and ci >= si and ci > ii:
                dentro, stop_t, e = True, ii, True
            e_d.append(e); x_d.append(x); dist.append(ci - stop_t if dentro else np.nan)
        e_d = pd.Series(e_d, index=d.index); x_d = pd.Series(x_d, index=d.index)
        dist = pd.Series(dist, index=d.index)
        out[a] = _tabla(df, _en_ultima_vela(df, d, e_d), _en_ultima_vela(df, d, x_d),
                        _en_ultima_vela(df, d, dist, np.nan))
    return out


def _pendiente_r2(log_c: np.ndarray) -> tuple[float, float]:
    """Pendiente (por día) y R² de la regresión lineal del logaritmo del precio."""
    x = np.arange(len(log_c), dtype=float)
    x_m, y_m = x.mean(), log_c.mean()
    sxx = ((x - x_m) ** 2).sum()
    b = ((x - x_m) * (log_c - y_m)).sum() / sxx
    res = log_c - (y_m + b * (x - x_m))
    stt = ((log_c - y_m) ** 2).sum()
    return b, (1 - (res ** 2).sum() / stt) if stt > 0 else 0.0


def acciones_en_movimiento(ohlc: dict, dias: int = 90, fraccion: float = 0.2, media: int = 100,
                           hueco: float = 0.15, indice: str = "SPY", media_indice: int = 200) -> dict:
    """«Stocks on the Move» de Clenow (2015): momentum por regresión exponencial.
    Cada miércoles, al cierre, se ordenan los activos (menos el índice) por la
    pendiente anualizada de la regresión del logaritmo del precio de `dias` días
    multiplicada por su R². Se compra entre el `fraccion` mejor si el activo está
    por encima de su media de `media` días y no ha tenido un movimiento diario de
    más del 15 % en esos días, y solo si el índice está por encima de su media de
    200 días. Se vende en el rebalanceo si sale del `fraccion` mejor, pierde la
    media de `media` días o tiene un hueco. Stop 3 ATR(20) diario (el sistema exige
    stop; el tamaño por riesgo sustituye a la paridad de ATR de la fuente)."""
    diarios = {a: _diario(df) for a, df in ohlc.items()}
    cierres = pd.DataFrame({a: d["close"] for a, d in diarios.items()})
    activos = [a for a in cierres if a != indice]
    log_c = np.log(cierres[activos])
    puntos = pd.DataFrame(np.nan, index=cierres.index, columns=activos)
    miercoles = cierres.index[cierres.index.dayofweek == 2]
    for a in activos:
        s = log_c[a].to_numpy()
        for t in np.where(cierres.index.isin(miercoles))[0]:
            v = s[t - dias + 1:t + 1] if t >= dias - 1 else None
            if v is not None and not np.isnan(v).any():
                b, r2 = _pendiente_r2(v)
                puntos.iloc[t, activos.index(a)] = ((np.exp(b) ** 252) - 1) * r2
    n_mejores = max(1, int(np.ceil(fraccion * len(activos))))
    puesto = puntos.rank(axis=1, ascending=False, method="first")
    sobre_media = cierres[activos] > cierres[activos].rolling(media).mean()
    con_hueco = cierres[activos].pct_change().abs().rolling(dias).max() > hueco
    if indice in cierres:
        mercado_ok = cierres[indice] > cierres[indice].rolling(media_indice).mean()
    else:
        mercado_ok = pd.Series(True, index=cierres.index)
    reb = pd.Series(cierres.index.isin(miercoles), index=cierres.index)
    out = {}
    for a, df in ohlc.items():
        d = diarios[a]
        if a == indice:
            falso = pd.Series(False, index=d.index)
            out[a] = _tabla(df, _en_ultima_vela(df, d, falso), _en_ultima_vela(df, d, falso),
                            pd.Series(np.nan, index=df.index))
            continue
        bueno = (puesto[a] <= n_mejores) & sobre_media[a] & ~con_hueco[a]
        e_d = (reb & bueno & mercado_ok.reindex(d.index).fillna(False)).reindex(d.index).fillna(False)
        x_d = (reb & ~bueno).reindex(d.index).fillna(False)
        cp = d["close"].shift(1)
        tr = pd.concat([d["high"] - d["low"], (d["high"] - cp).abs(), (d["low"] - cp).abs()], axis=1).max(axis=1)
        dist = 3 * tr.rolling(20).mean()
        out[a] = _tabla(df, _en_ultima_vela(df, d, e_d.astype(bool)), _en_ultima_vela(df, d, x_d.astype(bool)),
                        _en_ultima_vela(df, d, dist, np.nan))
    return out


FAMILIAS_TACTICAS = {
    "ruptura_horaria": {
        "nombre": "Ruptura horaria (canal de N velas)",
        "funcion": ruptura_horaria,
        "referencia": "Donchian; Faith (2007); Wilcox y Crittenden (2005) — aplicado a velas de 1 hora",
        "publicacion": "2005-06-01",
        "parametros": {"velas": 48},
        "rejilla": [{"velas": v} for v in (24, 48, 96)],
    },
    "reversion_horaria": {
        "nombre": "Reversión horaria (RSI-2 con tendencia)",
        "funcion": reversion_horaria,
        "referencia": "Connors y Alvarez (2008) — aplicado a velas de 1 hora",
        "publicacion": "2008-01-01",
        "parametros": {"umbral": 10},
        "rejilla": [{"umbral": u} for u in (5, 10, 20)],
    },
    "momentum_horario": {
        "nombre": "Momentum horario con stop dinámico",
        "funcion": momentum_horario,
        "referencia": "Moskowitz, Ooi y Pedersen (2012); Gao, Han, Li y Zhou (2018), Market Intraday Momentum, JFE",
        "publicacion": "2018-01-01",
        "parametros": {"velas": 72},
        "rejilla": [{"velas": v} for v in (24, 72, 168)],
    },
    # --- baja rotación: velas de 4 h (cripto) / media sesión (acciones) ---
    "ruptura_tendencia": {
        "nombre": "Ruptura con tendencia diaria (4 h)",
        "funcion": ruptura_tendencia,
        "velas": "4h",
        "referencia": "Donchian; Faith (2007); filtro de tendencia de Faber (2007)",
        "publicacion": "2007-01-01",
        "parametros": {"velas": 60},
        "rejilla": [{"velas": v} for v in (30, 60, 120)],
    },
    "retroceso_tendencia": {
        "nombre": "Retroceso en tendencia con orden limitada (4 h)",
        "funcion": retroceso_tendencia,
        "velas": "4h",
        "referencia": "Connors y Alvarez (2008); compra de retrocesos en tendencia",
        "publicacion": "2008-01-01",
        "parametros": {"umbral": 25},
        "rejilla": [{"umbral": u} for u in (15, 25, 35)],
    },
    "momentum_tendencia": {
        "nombre": "Momentum con tendencia diaria (4 h)",
        "funcion": momentum_tendencia,
        "velas": "4h",
        "referencia": "Moskowitz, Ooi y Pedersen (2012); Hurst, Ooi y Pedersen (2017)",
        "publicacion": "2012-05-01",
        "parametros": {"velas": 90},
        "rejilla": [{"velas": v} for v in (42, 90, 180)],
    },
    # --- cortos en cripto (solo investigación; velas de 4 h) ---
    "corto_rebote": {
        "nombre": "Corto: vender rebotes en tendencia bajista (4 h)",
        "funcion": corto_rebote,
        "velas": "4h",
        "mercados": ["cripto"],
        "laboratorio": False,   # rechazada en el cribado (26 nov 2026): el laboratorio semanal no la prueba
        "referencia": "Encargo de Alejandro (26 nov 2026); venta de rebotes a la media en tendencia bajista (Elder, Trading for a Living, 1993)",
        "publicacion": "1993-01-01",
        "parametros": {"velas": 50},
        "rejilla": [{"velas": v} for v in (20, 50, 100)],
    },
    "corto_ruptura_bajista": {
        "nombre": "Corto: ruptura bajista con tendencia confirmada (4 h)",
        "funcion": corto_ruptura_bajista,
        "velas": "4h",
        "mercados": ["cripto"],
        "laboratorio": False,   # rechazada en el cribado (26 nov 2026): el laboratorio semanal no la prueba
        "referencia": "Encargo de Alejandro (26 nov 2026); Donchian a la baja (Faith, 2007) con media de 200 días bajando",
        "publicacion": "2007-01-01",
        "parametros": {"velas": 60},
        "rejilla": [{"velas": v} for v in (30, 60, 120)],
    },
    "corto_debilidad_relativa": {
        "nombre": "Corto: monedas más débiles frente a BTC (4 h)",
        "funcion": corto_debilidad_relativa,
        "velas": "4h",
        "mercados": ["cripto"],
        "laboratorio": False,   # rechazada en el cribado (26 nov 2026): el laboratorio semanal no la prueba
        "referencia": "Encargo de Alejandro (26 nov 2026); momentum transversal en cripto (Liu, Tsyvinski y Wu, 2022, JF), lado corto",
        "publicacion": "2022-01-01",
        "parametros": {"velas": 90},
        "rejilla": [{"velas": v} for v in (42, 90, 180)],
    },
    # --- patrones de gráfico (ficha de Alejandro, 26 nov 2026) ---
    "patrones_graficos": {
        "nombre": "Patrones de gráfico: HCH y doble techo/suelo (4 h)",
        "funcion": patrones_graficos,
        "velas": "4h",
        "mercados": ["acciones_inversos", "cripto", "forex"],
        "laboratorio": False,   # rechazada en el cribado (26 nov 2026): el laboratorio semanal no la prueba
        "referencia": "Lo, Mamaysky y Wang (2000), Foundations of Technical Analysis, JF; Osler y Chang (1995)",
        "publicacion": "2000-08-01",
        "parametros": {"ventana": 38, "tolerancia": 0.015, "patrones": "todos"},
        "rejilla": [{"ventana": v, "tolerancia": 0.015, "patrones": "todos"} for v in (25, 38, 60)],
    },
    # --- investigador 28 nov 2026 ---
    "momentum_transversal": {
        "nombre": "Momentum transversal semanal (4 h)",
        "funcion": momentum_transversal,
        "velas": "4h",
        "mercados": ["cripto"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla fijada en la ficha
        "referencia": "Liu, Tsyvinski y Wu (2022), Common Risk Factors in Cryptocurrency, JF 77(2)",
        "publicacion": "2019-05-01",
        "parametros": {"velas": 126, "mejores": 2},
        "rejilla": [{"velas": v, "mejores": 2} for v in (42, 126, 168)],
    },
    # --- investigador 5 dic 2026 (rejillas fijadas en las fichas ANTES de ver resultados) ---
    "ruptura_volatilidad": {
        "nombre": "Ruptura de volatilidad de Larry Williams (1 h)",
        "funcion": ruptura_volatilidad,
        "mercados": ["cripto", "apalancados"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "referencia": "Williams (1999), Long-Term Secrets to Short-Term Trading; versión cripto popular en GitHub/TradingView",
        "publicacion": "1999-01-01",
        "parametros": {"k": 0.5},
        "rejilla": [{"k": k} for k in (0.3, 0.5, 0.7)],
    },
    "supertrend": {
        "nombre": "Supertrend ATR 10 × 3 (4 h)",
        "funcion": supertrend,
        "velas": "4h",
        "mercados": ["cripto", "apalancados"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "referencia": "Seban (Supertrend, ~2009); indicador y estrategia por defecto de TradingView",
        "publicacion": "2009-01-01",
        "parametros": {"periodo": 10, "multiplicador": 3.0},
        "rejilla": [{"periodo": 10, "multiplicador": m} for m in (2.0, 3.0, 4.0)],
    },
    # --- investigador 19 dic 2026 (rejillas fijadas en las fichas ANTES de ver resultados) ---
    "macd_tendencia": {
        "nombre": "MACD + media de 200 con objetivo 1,5R (4 h)",
        "funcion": macd_tendencia,
        "velas": "4h",
        "mercados": ["cripto", "apalancados"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "referencia": "Estrategia viral de YouTube «MACD + 200 EMA, tested 100 times» (Trading Rush); re-test de Trader's Second Brain",
        "publicacion": "2019-01-01",
        "parametros": {"rr": 1.5},
        "rejilla": [{"rr": r} for r in (1.0, 1.5, 2.0)],
    },
    "ruptura_asiatica": {
        "nombre": "Ruptura de Londres del rango asiático (1 h)",
        "funcion": ruptura_asiatica,
        "mercados": ["forex"],
        "laboratorio": False,
        "referencia": "Script de TradingView «London BreakOut Classic» (rango 00-07 UTC, stop en la mitad del rango, 1:1, cierre a las 23:00)",
        "publicacion": "2015-01-01",
        "parametros": {"rr": 1.0},
        "rejilla": [{"rr": r} for r in (0.5, 1.0, 2.0)],
    },
    # --- investigador 2 ene 2027 (rejillas fijadas en las fichas ANTES de ver resultados) ---
    "tendencia_industrias": {
        "nombre": "Tendencia por industrias Donchian/Keltner (diaria)",
        "funcion": tendencia_industrias,
        "velas": "4h",
        "mercados": ["sectores", "acciones", "apalancados"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "referencia": "Zarattini y Antonacci (2024), A Century of Profitable Industry Trends, SSRN 4857230",
        "publicacion": "2024-06-07",
        "parametros": {"entrada": 20, "salida": 40, "k": 2.0},
        "rejilla": [{"entrada": e, "salida": 2 * e, "k": 2.0} for e in (10, 20, 40)],
    },
    "acciones_en_movimiento": {
        "nombre": "Stocks on the Move de Clenow (semanal)",
        "funcion": acciones_en_movimiento,
        "velas": "4h",
        "mercados": ["acciones"],
        "laboratorio": False,
        "referencia": "Clenow (2015), Stocks on the Move: Beating the Market with Hedge Fund Momentum Strategies",
        "publicacion": "2015-03-01",
        "parametros": {"dias": 90},
        "rejilla": [{"dias": d} for d in (60, 90, 125)],
    },
}
