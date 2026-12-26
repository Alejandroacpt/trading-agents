"""
FAMILIAS DE ESTRATEGIAS
-----------------------
Una "familia" es una idea de trading genérica que se puede aplicar a
cualquier grupo de activos. El laboratorio la prueba en cada mercado
por separado (renta variable, bonos, materias primas, cripto, forex).

Cómo añadir una familia (lo hace el agente investigador):
  1. Escribir su función de señales: recibe (precios, activos, largo_corto,
     **parametros) y devuelve pesos objetivo (ver las de abajo).
  2. Añadirla a FAMILIAS con su referencia, fecha de publicación y una
     rejilla de parámetros FIJADA ANTES de ver ningún resultado.
  3. Escribir su ficha en research/fichas/<id>.md.

Reglas comunes a todas las familias:
  - Reparto entre activos inverso a la volatilidad (recalculado cada
    semana): los activos tranquilos pesan más, para igualar el riesgo.
  - Sin apalancamiento: la suma de pesos nunca pasa del 100 %.
  - En forex se permite ir corto (comprar EUR/USD = vender dólares, así
    que "solo largos" no tiene sentido); en el resto, solo largos.
"""

import numpy as np
import pandas as pd

from src.strategies.indicadores import media_movil, precios_fin_de_mes, rsi, serie_propia, volatilidad_anual


# ----------------------------------------------------------------------
# Utilidades comunes
# ----------------------------------------------------------------------

def _pesos_riesgo(precios: pd.DataFrame, activos: list[str]) -> pd.DataFrame:
    """Peso de cada activo inverso a su volatilidad, recalculado cada semana."""
    vol = volatilidad_anual(precios[activos])
    semanas = vol.index.to_series().groupby(vol.index.to_period("W")).max().values
    es_fin_semana = pd.Series(vol.index.isin(semanas), index=vol.index)
    inversa = (1 / vol).where(es_fin_semana, axis=0).ffill()
    return inversa.div(inversa.sum(axis=1), axis=0)


def _a_objetivos(senal: pd.DataFrame, precios: pd.DataFrame, activos: list[str]) -> pd.DataFrame:
    """Combina la señal (-1, 0, 1 o fracción) con el reparto por riesgo."""
    pesos = _pesos_riesgo(precios, activos)
    obj = (senal.reindex(precios.index).ffill() * pesos).reindex(columns=precios.columns)
    obj = obj.fillna(0.0).where(senal.reindex(precios.index).ffill().notna().any(axis=1), axis=0)
    # Solo se opera cuando algo cambia de verdad (señal) o en el recálculo semanal
    cambia = obj.fillna(0).diff().abs().sum(axis=1) > 1e-9
    return obj.where(cambia | (obj.notna().any(axis=1) & ~obj.shift().notna().any(axis=1)), axis=0)


def _senal_diaria(precios, activos, funcion) -> pd.DataFrame:
    """Aplica una función de señal a la serie propia de cada activo."""
    salida = {}
    for a in activos:
        s = serie_propia(precios, a)
        if len(s) > 30:
            salida[a] = funcion(s)
    return pd.DataFrame(salida).reindex(precios.index).ffill()


# ----------------------------------------------------------------------
# Familias
# ----------------------------------------------------------------------

def tendencia_media(precios, activos, largo_corto=False, dias=100):
    """Comprado si el precio está por encima de su media de N días."""
    def f(s):
        ma = media_movil(s, dias)
        senal = np.sign(s - ma).where(ma.notna())
        return senal if largo_corto else senal.clip(lower=0)
    return _a_objetivos(_senal_diaria(precios, activos, f), precios, activos)


def ruptura_canal(precios, activos, largo_corto=False, dias=50):
    """Canal de Donchian (las 'tortugas'): entra al superar el máximo de N
    días y sale al perder el mínimo de N/2 días (simétrico en corto)."""
    salida_dias = max(5, dias // 2)

    def f(s):
        maximo = s.shift(1).rolling(dias).max()
        minimo = s.shift(1).rolling(dias).min()
        max_sal = s.shift(1).rolling(salida_dias).max()
        min_sal = s.shift(1).rolling(salida_dias).min()
        pos, estado = np.full(len(s), np.nan), 0
        for i in range(len(s)):
            if np.isnan(maximo.iloc[i]):
                continue
            p = s.iloc[i]
            if estado == 0:
                if p > maximo.iloc[i]:
                    estado = 1
                elif largo_corto and p < minimo.iloc[i]:
                    estado = -1
            elif estado == 1 and p < min_sal.iloc[i]:
                estado = 0
            elif estado == -1 and p > max_sal.iloc[i]:
                estado = 0
            pos[i] = estado
        return pd.Series(pos, index=s.index)
    return _a_objetivos(_senal_diaria(precios, activos, f), precios, activos)


def momentum_mensual(precios, activos, largo_corto=False, meses=12):
    """Cada fin de mes: comprado si el rendimiento de N meses es positivo."""
    p_m = precios_fin_de_mes(precios[activos])
    senal = np.sign(p_m / p_m.shift(meses) - 1).where(p_m.shift(meses).notna())
    if not largo_corto:
        senal = senal.clip(lower=0)
    return _a_objetivos(senal, precios, activos)


def multi_horizonte(precios, activos, largo_corto=False, horizontes=(1, 3, 12)):
    """Cada fin de mes: posición proporcional a los horizontes alcistas
    (en largo-corto: votos alcistas menos bajistas)."""
    p_m = precios_fin_de_mes(precios[activos])
    votos = [np.sign(p_m / p_m.shift(h) - 1).where(p_m.shift(h).notna()) for h in horizontes]
    senal = sum(votos) / len(horizontes)
    if not largo_corto:
        senal = sum(v.clip(lower=0) for v in votos) / len(horizontes)
    return _a_objetivos(senal, precios, activos)


def reversion_rsi2(precios, activos, largo_corto=False, umbral=10):
    """Compra caídas fuertes (RSI de 2 días < umbral) dentro de una tendencia
    alcista (precio > media de 200) y vende al rebotar (precio > media de 5)."""
    def f(s):
        ma200, ma5, r = media_movil(s, 200), media_movil(s, 5), rsi(s, 2)
        pos, dentro = np.full(len(s), np.nan), False
        for i in range(len(s)):
            if np.isnan(ma200.iloc[i]) or np.isnan(r.iloc[i]):
                continue
            if not dentro and s.iloc[i] > ma200.iloc[i] and r.iloc[i] < umbral:
                dentro = True
            elif dentro and s.iloc[i] > ma5.iloc[i]:
                dentro = False
            pos[i] = 1.0 if dentro else 0.0
        return pd.Series(pos, index=s.index)
    return _a_objetivos(_senal_diaria(precios, activos, f), precios, activos)


def carry_divisas(precios, activos, largo_corto=True, modo="signo"):
    """Carry en forex: comprar las divisas con tipos de interés altos y vender
    las de tipos bajos (cada fin de mes).
      - modo "signo": largo en cada par si su diferencial es positivo, corto si es negativo.
      - modo "ranking": largo en los 2 pares con más carry, corto en los 2 con menos.
      - modo "con_tendencia": como "signo", pero solo si la tendencia de 3 meses acompaña.
    Requiere data/macro/tipos_3m.csv (se descarga semanalmente de FRED)."""
    from src.data.macro import cargar_tipos, diferencial_diario

    tipos = cargar_tipos()
    if tipos.empty:
        return pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    p_m = precios_fin_de_mes(precios[activos])
    dif = diferencial_diario(tipos, p_m.index).reindex(columns=activos)
    if modo == "ranking":
        rango = dif.rank(axis=1)
        n = dif.notna().sum(axis=1)
        senal = rango.gt(n - 2, axis=0).astype(float) - (rango <= 2).astype(float)
        senal = senal.where(dif.notna())
    else:
        senal = np.sign(dif)
        if modo == "con_tendencia":
            tendencia = np.sign(p_m / p_m.shift(3) - 1)
            senal = senal.where(senal == tendencia, 0.0)
    if not largo_corto:
        senal = senal.clip(lower=0)
    return _a_objetivos(senal, precios, activos)


def asignacion_vigilante(precios, activos, largo_corto=False, ofensivos=None,
                         defensivos=("IEF", "BIL"), top=1, amplitud=1):
    """Asignación vigilante (VAA, Keller y Keuning 2017). Cada fin de mes:
      - Momentum 13612W de cada activo: 12·r1 + 4·r3 + 2·r6 + 1·r12
        (rendimientos de 1, 3, 6 y 12 meses; pesa mucho el último mes).
      - b = nº de activos ofensivos con momentum ≤ 0. Fracción en refugio
        CF = floor(b·top/amplitud)/top (con top=1 y amplitud=1: basta UNO
        en negativo para ir 100 % al refugio: "protección por amplitud").
      - (1 - CF) se reparte a partes iguales entre los `top` ofensivos con
        más momentum; CF va al defensivo con más momentum.
    100 % invertido en 1 o 2 activos (sin reparto por volatilidad: así lo
    define la fuente). `activos` son los ofensivos si no se indican."""
    ofensivos = list(ofensivos or activos)
    defensivos = list(defensivos)
    todos = [a for a in dict.fromkeys(ofensivos + defensivos) if a in precios.columns]
    p_m = precios_fin_de_mes(precios[todos])
    mom = sum(w * (p_m / p_m.shift(m) - 1) for w, m in ((12, 1), (4, 3), (2, 6), (1, 12)))
    filas = {}
    for fecha, fila in mom.iterrows():
        off, dfn = fila.reindex(ofensivos), fila.reindex(defensivos).dropna()
        if off.isna().any() or dfn.empty:
            continue   # aún no hay 12 meses de historia en todos
        b = int((off <= 0).sum())
        cf = min(1.0, np.floor(b * top / amplitud) / top)
        pesos = pd.Series(0.0, index=precios.columns)
        for a in off.sort_values(ascending=False).index[:top]:
            pesos[a] += (1 - cf) / top
        pesos[dfn.idxmax()] += cf
        filas[fecha] = pesos
    obj = pd.DataFrame(filas).T.reindex(columns=precios.columns)
    return obj.reindex(precios.index)   # NaN entre fines de mes = no tocar


# ----------------------------------------------------------------------
# INVESTIGADOR 5 DIC 2026 (fichas research/fichas/2026-12-05-*)
# ----------------------------------------------------------------------

LOOKBACKS_CONJUNTO = (5, 10, 20, 30, 60, 90, 150, 250, 360)


def donchian_conjunto(precios, activos, largo_corto=False, lookbacks=LOOKBACKS_CONJUNTO):
    """Conjunto de canales de Donchian (Zarattini, Pagani y Barbon, 2025).
    Para cada ventana L: compra cuando el cierre supera el MÁXIMO cierre de
    los L días anteriores; stop dinámico diario = el mayor entre el stop de
    ayer y el punto medio (máximo + mínimo)/2 de los cierres de esos L días;
    sale si el cierre cae por debajo del stop. La señal del activo es la media
    de las 9 ventanas (de 0 a 1: el conjunto suaviza la entrada y la salida).
    Solo largos. Reparto entre activos inverso a la volatilidad, como el resto
    de familias (la fuente usa un objetivo de volatilidad del 25 % con
    apalancamiento de hasta 2x, que aquí no se permite)."""
    lookbacks = tuple(lookbacks)

    def f(s):
        v = s.to_numpy(dtype=float)
        total = np.zeros(len(s))
        valido = np.zeros(len(s), dtype=bool)
        for L in lookbacks:
            maximo = s.shift(1).rolling(L).max().to_numpy()
            minimo = s.shift(1).rolling(L).min().to_numpy()
            medio = (maximo + minimo) / 2
            estado, stop = 0, np.nan
            for i in range(len(v)):
                if np.isnan(maximo[i]):
                    continue
                if L == max(lookbacks):
                    valido[i] = True
                if estado == 0:
                    if v[i] > maximo[i]:
                        estado, stop = 1, medio[i]
                else:
                    stop = max(stop, medio[i])
                    if v[i] < stop:
                        estado, stop = 0, np.nan
                total[i] += estado
        senal = pd.Series(total / len(lookbacks), index=s.index)
        return senal.where(valido)   # sin señal hasta tener la ventana más larga
    return _a_objetivos(_senal_diaria(precios, activos, f), precios, activos)


# Activos cuyo futuro va en sentido CONTRARIO a nuestra serie de precios (USD/JPY y
# USD/CHF: un largo en futuros de yen o de franco es un corto en el par frente al dólar).
COT_INVERTIDOS = {"JPY=X", "CHF=X"}


def indice_cot(semanas: int = 26) -> pd.DataFrame:
    """Índice COT de los comerciales (Briese): posición neta de los comerciales
    escalada entre su mínimo (0) y su máximo (1) de las últimas N semanas.
    Se fecha en el SÁBADO siguiente al martes del informe (la CFTC lo publica el
    viernes por la tarde), así nunca se usa antes de ser público."""
    from src.data.institucional import cargar_cot

    cot = cargar_cot()
    if cot.empty:
        return pd.DataFrame()
    neto = cot.pivot_table(index="fecha", columns="activo", values="comerciales_neto")
    minimo = neto.rolling(semanas, min_periods=semanas).min()
    maximo = neto.rolling(semanas, min_periods=semanas).max()
    indice = (neto - minimo) / (maximo - minimo).replace(0, np.nan)
    indice.index = pd.DatetimeIndex(indice.index) + pd.Timedelta(days=4)
    return indice


def cot_comerciales(precios, activos, largo_corto=False, semanas=26, alto=0.75, bajo=0.25):
    """Seguir a los comerciales en sus extremos (índice COT de Briese).
    Comprado cuando el índice COT de los comerciales llega a `alto` (están
    más comprados que casi nunca en N semanas: suelen acertar en los giros);
    fuera (o corto, si el mercado admite cortos) cuando baja a `bajo`; entre
    medias se mantiene la posición. Solo los activos con datos COT."""
    indice = indice_cot(semanas)
    con_cot = [a for a in activos if a in indice.columns and a in precios.columns]
    if not con_cot:
        return pd.DataFrame(np.nan, index=precios.index, columns=precios.columns)
    senales = {}
    for a in con_cot:
        x = indice[a].dropna()
        if a in COT_INVERTIDOS:
            x = 1 - x
        estado, pos = 0, []
        for v in x.to_numpy():
            if v >= alto:
                estado = 1
            elif v <= bajo:
                estado = -1 if largo_corto else 0
            pos.append(estado)
        senales[a] = pd.Series(pos, index=x.index, dtype=float)
    senal = pd.DataFrame(senales)
    senal = senal.reindex(senal.index.union(precios.index)).ffill().reindex(precios.index)
    return _a_objetivos(senal, precios, con_cot)


# ----------------------------------------------------------------------
# INVESTIGADOR 12 DIC 2026 (fichas research/fichas/2026-12-12-*)
# Mercado de investigación "indices_apalancados": SPY, QQQ y sus ETFs x2/x3
# sintéticos (src/data/sinteticos.py). Todo el capital en UN activo o en liquidez.
# ----------------------------------------------------------------------

def _todo_en(precios: pd.DataFrame, activo: str, dentro: pd.Series) -> pd.DataFrame:
    """Pesos: 100 % en `activo` cuando dentro == 1, 0 % (liquidez) cuando 0, NaN = sin opinión."""
    obj = pd.DataFrame(0.0, index=precios.index, columns=precios.columns)
    obj[activo] = dentro.reindex(precios.index)
    return obj.where(dentro.reindex(precios.index).notna(), axis=0)


def tendencia_apalancada(precios, activos, largo_corto=False, senal="SPY", activo="SPYx2",
                         dias=200, banda_entrada=0.0, banda_salida=0.0):
    """Rotación con apalancamiento (Gayed y Bilello 2016). Con el cierre DIARIO
    del índice `senal`: dentro (100 % en `activo`, normalmente un ETF x2/x3)
    cuando cierra por encima de su media de `dias` × (1 + banda_entrada); fuera
    (liquidez, letras del Tesoro) cuando cierra por debajo de la media ×
    (1 − banda_salida). Con bandas 0 es la regla de la fuente; con bandas
    (variante de TradingView +4 % / −3 %) hay menos entradas y salidas falsas."""
    s = serie_propia(precios, senal)
    ma = media_movil(s, dias)
    pos, dentro = np.full(len(s), np.nan), False
    for i in range(len(s)):
        if np.isnan(ma.iloc[i]):
            continue
        if not dentro and s.iloc[i] > ma.iloc[i] * (1 + banda_entrada):
            dentro = True
        elif dentro and s.iloc[i] < ma.iloc[i] * (1 - banda_salida):
            dentro = False
        pos[i] = 1.0 if dentro else 0.0
    return _todo_en(precios, activo, pd.Series(pos, index=s.index))


def cambio_de_mes(precios, activos, largo_corto=False, activo="SPY", senal="SPY", dias_antes=4, dias_despues=3):
    """Efecto cambio de mes (Lakonishok y Smidt 1988; McConnell y Xu 2008;
    reglas de Quantified Strategies). Invertido en `activo` durante los
    `dias_antes` últimos días hábiles de cada mes y los `dias_despues` primeros
    del siguiente; el resto, liquidez. El calendario de días hábiles (de
    `senal`) se conoce de antemano, así que la orden se puede dar el día anterior."""
    dias = serie_propia(precios, senal).index
    s = pd.Series(dias, index=dias)
    mes = dias.to_period("M")
    desde_fin = s.groupby(mes).cumcount(ascending=False)   # 0 = último día del mes
    desde_ini = s.groupby(mes).cumcount()                   # 0 = primer día del mes
    # Para GANAR la rentabilidad de los días elegidos hay que tener la posición al
    # cierre del día anterior a cada uno: el motor ejecuta al cierre siguiente a la
    # señal, así que la señal se da DOS días antes del primer día que se quiere ganar.
    gana = (desde_fin < dias_antes) | (desde_ini < dias_despues)
    tener_al_cierre = gana.shift(-1, fill_value=False)
    senal_hoy = tener_al_cierre.shift(-1, fill_value=False).astype(float)
    return _todo_en(precios, activo, senal_hoy)


def extremos_n_dias(precios, activos, largo_corto=False, senal="SPY", activo="SPY", dias=7, media=200):
    """«Double 7s» (Connors y Alvarez 2009, Short Term Trading Strategies That
    Work, cap. 10). Con el cierre DIARIO del índice `senal`:
      - entrada: cierre por encima de su media de `media` días y cierre igual o
        menor que el mínimo de los últimos `dias` cierres (incluido el de hoy);
      - salida: cierre igual o mayor que el máximo de los últimos `dias` cierres.
    Sin stop. Mientras está dentro, 100 % en `activo` (el índice o su ETF x2/x3);
    fuera, liquidez. La fuente compra al cierre del día de señal; aquí el motor
    ejecuta al cierre siguiente (el sistema decide con los cierres del día)."""
    s = serie_propia(precios, senal)
    ma = media_movil(s, media)
    minimo, maximo = s.rolling(dias).min(), s.rolling(dias).max()
    pos, dentro = np.full(len(s), np.nan), False
    for i in range(len(s)):
        if np.isnan(ma.iloc[i]) or np.isnan(minimo.iloc[i]):
            continue
        if not dentro and s.iloc[i] > ma.iloc[i] and s.iloc[i] <= minimo.iloc[i]:
            dentro = True
        elif dentro and s.iloc[i] >= maximo.iloc[i]:
            dentro = False
        pos[i] = 1.0 if dentro else 0.0
    return _todo_en(precios, activo, pd.Series(pos, index=s.index))


def momentum_dual(precios, activos, largo_corto=False, eeuu="SPY", internacional="VGK", bonos="IEF", meses=12):
    """Momentum dual GEM (Antonacci 2012/2014). Cada fin de mes:
      - si el rendimiento de `meses` meses de EEUU supera al de las letras del
        Tesoro (momentum absoluto), 100 % en el mejor de EEUU e internacional
        (momentum relativo);
      - si no, 100 % en bonos.
    Letras del Tesoro: tipo a 3 meses de EEUU (FRED) acumulado en el periodo."""
    from src.data.sinteticos import tipo_diario_usd

    p_m = precios_fin_de_mes(precios[[eeuu, internacional, bonos]])
    mom = p_m / p_m.shift(meses) - 1
    tipo = tipo_diario_usd(p_m.index)
    letras = tipo.rolling(meses, min_periods=meses).mean() * meses / 12
    filas = {}
    for fecha, fila in mom.iterrows():
        if fila.isna().any() or np.isnan(letras.get(fecha, np.nan)):
            continue
        pesos = pd.Series(0.0, index=precios.columns)
        if fila[eeuu] > letras[fecha]:
            pesos[eeuu if fila[eeuu] >= fila[internacional] else internacional] = 1.0
        else:
            pesos[bonos] = 1.0
        filas[fecha] = pesos
    obj = pd.DataFrame(filas).T.reindex(columns=precios.columns)
    return obj.reindex(precios.index)   # NaN entre fines de mes = no tocar


def momentum_acelerado(precios, activos, largo_corto=False, eeuu="SPY", internacional="VGK", bonos="TLT",
                       horizontes=(1, 3, 6)):
    """Momentum dual acelerado (Engineered Portfolio, 2018). Cada fin de mes:
    puntuación = suma de los rendimientos de 1, 3 y 6 meses. Si alguno de los
    dos índices de acciones tiene puntuación positiva → 100 % en el de mayor
    puntuación; si los dos son negativos → 100 % en bonos largos."""
    p_m = precios_fin_de_mes(precios[[eeuu, internacional, bonos]])
    punt = sum(p_m / p_m.shift(h) - 1 for h in horizontes)
    filas = {}
    for fecha, fila in punt.iterrows():
        if fila[[eeuu, internacional]].isna().any() or np.isnan(p_m.loc[fecha, bonos]):
            continue
        pesos = pd.Series(0.0, index=precios.columns)
        mejor = eeuu if fila[eeuu] >= fila[internacional] else internacional
        pesos[mejor if fila[mejor] > 0 else bonos] = 1.0
        filas[fecha] = pesos
    obj = pd.DataFrame(filas).T.reindex(columns=precios.columns)
    return obj.reindex(precios.index)


def volatilidad_gestionada(precios, activos, largo_corto=False, indice="SPY", apalancado="SPYx2", tope=1.5):
    """Cartera gestionada por volatilidad (Moreira y Muir 2017, JF 72(4)). Cada
    fin de mes: exposición al índice = c / varianza realizada del mes (con las
    rentabilidades diarias), con tope `tope` (la fuente: 1,5 = 50 % de
    apalancamiento). La fuente fija c con toda la muestra; aquí, sin mirar el
    futuro, c = varianza mensual media HASTA ese mes (exposición 1 cuando la
    volatilidad es la normal). Exposición > 1: parte en el índice y parte en
    el ETF x2 (índice (2 − e) + x2 (e − 1)), sin pasar del 100 % del capital."""
    s = serie_propia(precios, indice)
    r = s.pct_change()
    var_mes = (r ** 2).groupby(s.index.to_period("M")).sum()
    var_mes = var_mes.iloc[:-1] if not _mes_completo(s.index) else var_mes   # el mes en curso no cuenta
    c = var_mes.expanding(min_periods=12).mean()
    expo = (c / var_mes).clip(upper=tope)
    fm = s.index.to_series().groupby(s.index.to_period("M")).max()
    filas = {}
    for mes, e in expo.dropna().items():
        pesos = pd.Series(0.0, index=precios.columns)
        if e <= 1 or apalancado not in precios.columns:
            pesos[indice] = min(e, 1.0)
        else:
            pesos[indice], pesos[apalancado] = 2 - e, e - 1
        filas[fm[mes]] = pesos
    obj = pd.DataFrame(filas).T.reindex(columns=precios.columns)
    return obj.reindex(precios.index)


# ----------------------------------------------------------------------
# INVESTIGADOR 19 DIC 2026 (fichas research/fichas/2026-12-19-*)
# Mejoras para la parte cripto (prioridad 2 de la guía).
# ----------------------------------------------------------------------

def _ultimos_de_semana(indice: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Último día con datos de cada semana (lunes a domingo). La semana en curso
    solo cuenta si ya es domingo (así, en vivo, no se decide con media semana)."""
    s = indice.to_series()
    ult = pd.DatetimeIndex(s.groupby(indice.to_period("W-SUN")).max().values)
    if len(ult) and ult[-1].dayofweek != 6:
        ult = ult[:-1]
    return ult


def momentum_semanal(precios, activos, largo_corto=False, dias=7):
    """Momentum temporal semanal (Liu y Tsyvinski 2021, RFS 34(6)). Cada domingo
    (cierre de la semana): comprado durante la semana siguiente si el
    rendimiento de los últimos `dias` días es positivo; si no, liquidez."""
    def f(s):
        ult = _ultimos_de_semana(s.index)
        previo = s.reindex(ult - pd.Timedelta(days=dias), method="ffill").to_numpy()
        senal = pd.Series(np.sign(s.loc[ult].to_numpy() / previo - 1), index=ult)
        senal = senal.where(~np.isnan(previo))
        senal = senal if largo_corto else senal.clip(lower=0)
        return senal.reindex(s.index)          # NaN entre domingos: se mantiene la última
    return _a_objetivos(_senal_diaria(precios, activos, f), precios, activos)


def cruce_medias(precios, activos, largo_corto=False, rapida=50, lenta=200):
    """Cruce de medias (cruce dorado / cruce de la muerte): comprado mientras la
    media de `rapida` días está por encima de la de `lenta` días."""
    def f(s):
        mr, ml = media_movil(s, rapida), media_movil(s, lenta)
        senal = np.sign(mr - ml).where(ml.notna())
        return senal if largo_corto else senal.clip(lower=0)
    return _a_objetivos(_senal_diaria(precios, activos, f), precios, activos)


def _mes_completo(indice: pd.DatetimeIndex) -> bool:
    from src.strategies.indicadores import mes_cerrado
    return mes_cerrado(indice[-1])


# ----------------------------------------------------------------------
# Catálogo (las rejillas se fijan ANTES de ver resultados)
# ----------------------------------------------------------------------

FAMILIAS = {
    "tendencia_media": {
        "nombre": "Tendencia por media móvil",
        "funcion": tendencia_media,
        "referencia": "Faber (2007); Liu y Tsyvinski (2021) en cripto; Brock, Lakonishok y LeBaron (1992)",
        "publicacion": "1992-12-01",
        "parametros": {"dias": 100},
        "rejilla": [{"dias": d} for d in (50, 100, 200)],
        "anadida": "2026-11-23",
    },
    "ruptura_canal": {
        "nombre": "Ruptura de canal (Donchian)",
        "funcion": ruptura_canal,
        "referencia": "Donchian; Faith (2007), Way of the Turtle; Wilcox y Crittenden (2005)",
        "publicacion": "2005-06-01",
        "parametros": {"dias": 50},
        "rejilla": [{"dias": d} for d in (20, 50, 100)],
        "anadida": "2026-11-23",
    },
    "momentum_mensual": {
        "nombre": "Momentum temporal mensual",
        "funcion": momentum_mensual,
        "referencia": "Moskowitz, Ooi y Pedersen (2012), Time Series Momentum, JFE",
        "publicacion": "2012-05-01",
        "parametros": {"meses": 12},
        "rejilla": [{"meses": m} for m in (3, 6, 12)],
        "anadida": "2026-11-23",
    },
    "multi_horizonte": {
        "nombre": "Tendencia multi-horizonte",
        "funcion": multi_horizonte,
        "referencia": "Hurst, Ooi y Pedersen (2017), A Century of Evidence on Trend-Following Investing, JPM",
        "publicacion": "2017-09-01",
        "parametros": {"horizontes": (1, 3, 12)},
        "rejilla": [{"horizontes": h} for h in ((1, 3, 12), (3, 6, 12), (1, 3, 6, 12))],
        "anadida": "2026-11-23",
    },
    "reversion_rsi2": {
        "nombre": "Reversión a la media (RSI-2)",
        "funcion": reversion_rsi2,
        "referencia": "Connors y Alvarez (2008), Short Term Trading Strategies That Work",
        "publicacion": "2008-01-01",
        "parametros": {"umbral": 10},
        "rejilla": [{"umbral": u} for u in (5, 10, 20)],
        "anadida": "2026-11-23",
    },
    "carry_divisas": {
        "nombre": "Carry de divisas",
        "funcion": carry_divisas,
        "referencia": "Koijen, Moskowitz, Pedersen y Vrugt (2018), Carry, JFE; Lustig, Roussanov y Verdelhan (2011), RFS",
        "publicacion": "2011-11-01",
        "parametros": {"modo": "signo"},
        "rejilla": [{"modo": m} for m in ("signo", "ranking", "con_tendencia")],
        "mercados": ["forex"],   # solo tiene sentido en divisas
        "anadida": "2026-11-23",
    },
    "asignacion_vigilante": {
        "nombre": "Asignación vigilante (VAA-G4)",
        "funcion": asignacion_vigilante,
        "referencia": "Keller y Keuning (2017), Breadth Momentum and the Vigilant Asset Allocation (VAA), SSRN 3002624",
        "publicacion": "2017-07-14",
        "parametros": {"top": 1, "amplitud": 1},
        # rejilla fijada en la ficha (28 nov 2026) ANTES de la validación completa
        "rejilla": [{"top": 1, "amplitud": 1}, {"top": 2, "amplitud": 1}, {"top": 1, "amplitud": 2}],
        "mercados": ["multiactivo"],   # solo tiene sentido con ofensivos + refugio juntos
        "anadida": "2026-11-28",
    },
    # --- investigador 5 dic 2026 (rejillas fijadas en las fichas ANTES de ver resultados) ---
    "donchian_conjunto": {
        "nombre": "Conjunto de canales de Donchian",
        "funcion": donchian_conjunto,
        "referencia": "Zarattini, Pagani y Barbon (2025), Catching Crypto Trends, SSRN 5209907",
        "publicacion": "2025-04-01",
        "parametros": {"lookbacks": LOOKBACKS_CONJUNTO},
        "rejilla": [{"lookbacks": LOOKBACKS_CONJUNTO[:7]}, {"lookbacks": LOOKBACKS_CONJUNTO},
                    {"lookbacks": LOOKBACKS_CONJUNTO[2:]}],
        "mercados": ["cripto"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "anadida": "2026-12-05",
    },
    "cot_comerciales": {
        "nombre": "Índice COT de los comerciales",
        "funcion": cot_comerciales,
        "referencia": "Briese (2008), The Commitments of Traders Bible; índice COT de TradingView (26 semanas, 75/25)",
        "publicacion": "2008-01-01",
        "parametros": {"semanas": 26, "alto": 0.75, "bajo": 0.25},
        "rejilla": [{"semanas": n, "alto": 0.75, "bajo": 0.25} for n in (13, 26, 52)],
        "mercados": ["materias_primas", "forex"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "anadida": "2026-12-05",
    },
    # --- investigador 12 dic 2026 (rejillas fijadas en las fichas ANTES de ver resultados) ---
    "tendencia_apalancada": {
        "nombre": "Rotación apalancada con la media de 200 días (x2)",
        "funcion": tendencia_apalancada,
        "referencia": "Gayed y Bilello (2016), Leverage for the Long Run, SSRN 2741701 (premio NAAIM Wagner)",
        "publicacion": "2016-03-01",
        "parametros": {"senal": "SPY", "activo": "SPYx2", "dias": 200},
        "rejilla": [{"senal": "SPY", "activo": "SPYx2", "dias": d} for d in (100, 200, 300)],
        "mercados": ["indices_apalancados"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "anadida": "2026-12-12",
    },
    "tendencia_apalancada_banda": {
        "nombre": "SPY sobre su media de 200 días (+4 % / −3 %) → Nasdaq x3",
        "funcion": tendencia_apalancada,
        "referencia": "Script de TradingView «SPY 200SMA +4% Entry -3% Exit Strategy (QQQ/TQQQ)»; Gayed y Bilello (2016)",
        "publicacion": "2016-03-01",
        "parametros": {"senal": "SPY", "activo": "QQQx3", "dias": 200, "banda_entrada": 0.04, "banda_salida": 0.03},
        "rejilla": [{"senal": "SPY", "activo": "QQQx3", "dias": 200, "banda_entrada": e, "banda_salida": x}
                    for e, x in ((0.02, 0.015), (0.04, 0.03), (0.06, 0.045))],
        "mercados": ["indices_apalancados"],
        "laboratorio": False,
        "anadida": "2026-12-12",
    },
    "cambio_de_mes": {
        "nombre": "Efecto cambio de mes",
        "funcion": cambio_de_mes,
        "referencia": "McConnell y Xu (2008), Equity Returns at the Turn of the Month, FAJ 64(2); Quantified Strategies",
        "publicacion": "2008-03-01",
        "parametros": {"activo": "SPY", "dias_antes": 4, "dias_despues": 3},
        "rejilla": [{"activo": "SPY", "dias_antes": a, "dias_despues": d} for a, d in ((3, 2), (4, 3), (5, 4))],
        "mercados": ["indices_apalancados"],
        "laboratorio": False,
        "anadida": "2026-12-12",
    },
    "momentum_dual": {
        "nombre": "Momentum dual (GEM)",
        "funcion": momentum_dual,
        "referencia": "Antonacci (2014), Dual Momentum Investing; Antonacci (2012), Risk Premia Harvesting Through Dual Momentum, SSRN 2042750",
        "publicacion": "2012-10-01",
        "parametros": {"meses": 12},
        "rejilla": [{"meses": m} for m in (6, 12, 18)],
        "mercados": ["multiactivo"],
        "laboratorio": False,
        "anadida": "2026-12-12",
    },
    "momentum_acelerado": {
        "nombre": "Momentum dual acelerado",
        "funcion": momentum_acelerado,
        "referencia": "Engineered Portfolio (2018), Accelerating Dual Momentum Investing; script de TradingView «Accelerating Dual Momentum Score»",
        "publicacion": "2018-01-01",
        "parametros": {"horizontes": (1, 3, 6)},
        "rejilla": [{"horizontes": h} for h in ((1, 2, 4), (1, 3, 6), (2, 4, 8))],
        "mercados": ["multiactivo_tlt"],
        "laboratorio": False,
        "anadida": "2026-12-12",
    },
    "volatilidad_gestionada": {
        "nombre": "Índice gestionado por volatilidad (hasta x1,5)",
        "funcion": volatilidad_gestionada,
        "referencia": "Moreira y Muir (2017), Volatility-Managed Portfolios, JF 72(4), NBER w22208",
        "publicacion": "2016-04-01",
        "parametros": {"tope": 1.5},
        "rejilla": [{"tope": t} for t in (1.0, 1.5, 2.0)],
        "mercados": ["indices_apalancados"],
        "laboratorio": False,
        "anadida": "2026-12-12",
    },
    # --- investigador 19 dic 2026 (rejillas fijadas en las fichas ANTES de ver resultados) ---
    "momentum_semanal": {
        "nombre": "Momentum temporal semanal",
        "funcion": momentum_semanal,
        "referencia": "Liu y Tsyvinski (2021), Risks and Returns of Cryptocurrency, RFS 34(6), NBER w24877",
        "publicacion": "2018-08-01",
        "parametros": {"dias": 7},
        "rejilla": [{"dias": d} for d in (4, 7, 14)],
        "mercados": ["cripto"],
        "laboratorio": False,   # solo cribado; si pasa, se valida con la rejilla de la ficha
        "anadida": "2026-12-19",
    },
    "cruce_medias": {
        "nombre": "Cruce de medias (50/200)",
        "funcion": cruce_medias,
        "referencia": "Cruce dorado (golden cross) 50/200 de TradingView/YouTube; Brock, Lakonishok y LeBaron (1992)",
        "publicacion": "1992-12-01",
        "parametros": {"rapida": 50, "lenta": 200},
        "rejilla": [{"rapida": r, "lenta": l} for r, l in ((20, 100), (50, 200), (100, 300))],
        "mercados": ["cripto"],
        "laboratorio": False,
        "anadida": "2026-12-19",
    },
    "extremos_n_dias": {
        "nombre": "Double 7s (mínimo de 7 días con tendencia)",
        "funcion": extremos_n_dias,
        "referencia": "Connors y Alvarez (2009), Short Term Trading Strategies That Work, cap. 10 (Double 7s)",
        "publicacion": "2009-01-01",
        "parametros": {"senal": "SPY", "activo": "SPY", "dias": 7, "media": 200},
        "rejilla": [{"senal": "SPY", "activo": "SPY", "dias": d, "media": 200} for d in (5, 7, 10)],
        "mercados": ["indices_apalancados"],
        "laboratorio": False,
        "anadida": "2026-12-26",
    },
}
