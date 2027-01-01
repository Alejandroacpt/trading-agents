# Validación de estrategias

*Datos hasta 2026-12-31. Costes incluidos. Ejecución al cierre del día siguiente a la señal. 284 variantes probadas en total.*

> Esto es investigación de un sistema, no asesoramiento financiero.

## Resumen

| Estrategia | Papel | Veredicto | Sharpe completo | Sharpe test 2018+ | CAGR | Peor caída | Referencia: peor caída |
|---|---|---|---|---|---|---|---|
| Tendencia multi-activo (TSMOM) | núcleo | ❌ RECHAZADA | 0,38 | 0,31 | 3,0 % | -9 % | -33 % |
| Dual momentum (rotación de bolsas) | núcleo | ❌ RECHAZADA | 0,24 | 0,16 | 4,2 % | -34 % | -45 % |
| Filtro de tendencia de 10 meses (Faber) | control de caídas | 🟡 OBSERVACIÓN | 0,43 | 0,49 | 4,8 % | -18 % | -38 % |
| Reversión a la media (RSI-2) | satélite | ❌ RECHAZADA | 0,14 | -0,04 | 2,0 % | -12 % | -57 % |
| Tendencia en cripto | núcleo cripto | 🟡 OBSERVACIÓN | 1,33 | 1,04 | 85,7 % | -71 % | -95 % |
| Filtro de 10 meses + control de volatilidad | control de caídas | ❌ RECHAZADA | 0,38 | 0,40 | 3,8 % | -16 % | -38 % |
| Tendencia en cripto + control de volatilidad | núcleo cripto | ✅ APROBADA | 1,27 | 0,93 | 43,2 % | -40 % | -95 % |
| Tendencia multi-horizonte (1-3-12 meses) | núcleo | 🟡 OBSERVACIÓN | 0,56 | 0,52 | 4,7 % | -10 % | -40 % |
| Efecto cambio de mes | satélite | ❌ RECHAZADA | 0,08 | 0,09 | 1,6 % | -24 % | -58 % |
| Efecto Halloween (noviembre-abril) | satélite | ❌ RECHAZADA | 0,41 | 0,29 | 6,4 % | -31 % | -58 % |
| Cartera: Faber + cripto (con control de volatilidad) | cartera combinada | 🟡 OBSERVACIÓN | 1,07 | 0,84 | 10,9 % | -13 % | -92 % |

![Resumen](resumen.png)

## Criterios de aprobación

- Sharpe neto en test (2018 en adelante) > 0.4
- Sharpe neto desde la publicación del paper > 0.3 (si hay 3+ años)
- Robustez: al menos 67% de las variantes de parámetros con Sharpe > 0.3
- Walk-forward (elegir cada año el mejor parámetro con datos pasados): Sharpe > 0.3
- Con el doble de costes: Sharpe > 0.3
- Sharpe deflactado (probabilidad de que no sea suerte tras 284 pruebas) > 0.9
- Peor caída dentro del límite de su papel

Sin fallos → APROBADA. Uno o dos fallos no críticos → OBSERVACIÓN. Sharpe de test negativo, o fallo de robustez/test junto con otros → RECHAZADA.

## ❌ Tendencia multi-activo (TSMOM): RECHAZADA

**Referencia:** Moskowitz, Ooi y Pedersen (2012), Time Series Momentum, JFE. **Parámetros:** meses = 12, largo_corto = False. **Universo:** SPY, QQQ, VGK, EWJ, EEM, IEF, TLT, GLD, SLV, USO, DBC, EURUSD=X, GBPUSD=X, JPY=X, AUDUSD=X, CHF=X.

![Tendencia multi-activo (TSMOM)](tsmom.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2006-03-31 | 20,8 | 3,0 % | 4,4 % | 0,38 | -9 % | 11,3 | 38 % | 59 % |
| Desarrollo (< 2018) | 2006-03-31 | 11,7 | 2,3 % | 4,6 % | 0,43 | -9 % | 11,2 | 36 % | 60 % |
| Test (2018+) | 2018-01-01 | 9,0 | 3,8 % | 4,0 % | 0,31 | -6 % | 11,3 | 40 % | 58 % |
| Desde la publicación | 2012-05-01 | 14,7 | 3,1 % | 3,7 % | 0,41 | -6 % | 12,1 | 38 % | 57 % |
| *Referencia (comprar y mantener)* | | | 6,0 % | 11,8 % | 0,44 | -33 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,31 | ≥ 0,40 | ❌ |
| Sharpe post-publicación | 0,41 | ≥ 0,30 | ✅ |
| Robustez de parámetros | 50 % | ≥ 67 % | ❌ |
| Sharpe walk-forward | 0,24 | ≥ 0,30 | ❌ |
| Sharpe con costes x2 | 0,35 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 13 % | ≥ 90 % | ❌ |
| Drawdown máximo | -9 % | mejor que -30 % | ✅ |
| Bate al SPY (test) | 0,12 | ≥ 0,00 | ✅ |

**Variantes de parámetros (Sharpe completo / test):** meses=3, largo_corto=False: 0,46 / 0,30; meses=3, largo_corto=True: 0,27 / 0,18; meses=6, largo_corto=False: 0,42 / 0,22; meses=6, largo_corto=True: 0,25 / 0,08; meses=9, largo_corto=False: 0,44 / 0,43; meses=9, largo_corto=True: 0,27 / 0,45; meses=12, largo_corto=False: 0,38 / 0,31; meses=12, largo_corto=True: 0,20 / 0,24

## ❌ Dual momentum (rotación de bolsas): RECHAZADA

**Referencia:** Antonacci (2014), Dual Momentum Investing. **Parámetros:** meses = 12. **Universo:** SPY, VGK, EWJ, EEM, IEF.

![Dual momentum (rotación de bolsas)](dual_momentum.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2006-03-31 | 20,8 | 4,2 % | 19,8 % | 0,24 | -34 % | 3,0 | 57 % | 100 % |
| Desarrollo (< 2018) | 2006-03-31 | 11,7 | 4,5 % | 20,1 % | 0,30 | -28 % | 3,3 | 54 % | 100 % |
| Test (2018+) | 2018-01-02 | 9,0 | 3,8 % | 19,4 % | 0,16 | -34 % | 2,7 | 62 % | 100 % |
| Desde la publicación | 2014-11-03 | 12,2 | 3,4 % | 18,3 % | 0,17 | -34 % | 3,0 | 59 % | 100 % |
| *Referencia (comprar y mantener)* | | | 6,3 % | 15,6 % | 0,38 | -45 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,16 | ≥ 0,40 | ❌ |
| Sharpe post-publicación | 0,17 | ≥ 0,30 | ❌ |
| Robustez de parámetros | 75 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 0,12 | ≥ 0,30 | ❌ |
| Sharpe con costes x2 | 0,21 | ≥ 0,30 | ❌ |
| Sharpe deflactado (DSR) | 4 % | ≥ 90 % | ❌ |
| Drawdown máximo | -34 % | mejor que -30 % | ❌ |
| Bate al SPY (test) | -0,10 | ≥ 0,00 | ❌ |

**Variantes de parámetros (Sharpe completo / test):** meses=3: 0,31 / 0,15; meses=6: 0,31 / 0,04; meses=9: 0,32 / 0,22; meses=12: 0,24 / 0,16

## 🟡 Filtro de tendencia de 10 meses (Faber): OBSERVACIÓN

**Referencia:** Faber (2007), A Quantitative Approach to Tactical Asset Allocation, JWM. **Parámetros:** meses = 10. **Universo:** SPY, VGK, EWJ, EEM, IEF, GLD, DBC.

![Filtro de tendencia de 10 meses (Faber)](faber.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2007-01-31 | 19,9 | 4,8 % | 8,3 % | 0,43 | -18 % | 6,8 | 44 % | 66 % |
| Desarrollo (< 2018) | 2007-01-31 | 10,9 | 3,5 % | 8,5 % | 0,39 | -18 % | 6,3 | 42 % | 65 % |
| Test (2018+) | 2018-01-02 | 9,0 | 6,4 % | 8,1 % | 0,49 | -9 % | 7,4 | 46 % | 67 % |
| Desde la publicación | 2007-01-31 | 19,9 | 4,8 % | 8,3 % | 0,43 | -18 % | 6,8 | 44 % | 66 % |
| *Referencia (comprar y mantener)* | | | 6,0 % | 13,0 % | 0,41 | -38 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,49 | ≥ 0,40 | ✅ |
| Sharpe post-publicación | 0,43 | ≥ 0,30 | ✅ |
| Robustez de parámetros | 100 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 0,46 | ≥ 0,30 | ✅ |
| Sharpe con costes x2 | 0,41 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 18 % | ≥ 90 % | ❌ |
| Drawdown máximo | -18 % | mejor que -25 % | ✅ |
| Bate al SPY (test) | -0,02 | ≥ 0,00 | ❌ |

**Variantes de parámetros (Sharpe completo / test):** meses=6: 0,52 / 0,60; meses=8: 0,54 / 0,62; meses=10: 0,43 / 0,49; meses=12: 0,47 / 0,51

## ❌ Reversión a la media (RSI-2): RECHAZADA

**Referencia:** Connors y Alvarez (2008), Short Term Trading Strategies That Work. **Parámetros:** umbral = 10, tendencia = 200. **Universo:** SPY, QQQ, VGK, EWJ, EEM.

![Reversión a la media (RSI-2)](rsi2.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2006-03-07 | 20,8 | 2,0 % | 5,1 % | 0,14 | -12 % | 36,0 | 66 % | 10 % |
| Desarrollo (< 2018) | 2006-03-07 | 11,8 | 1,7 % | 5,0 % | 0,28 | -12 % | 34,4 | 66 % | 10 % |
| Test (2018+) | 2018-01-02 | 9,0 | 2,3 % | 5,2 % | -0,04 | -8 % | 38,1 | 66 % | 11 % |
| Desde la publicación | 2008-01-02 | 19,0 | 2,0 % | 5,0 % | 0,16 | -12 % | 35,6 | 66 % | 10 % |
| *Referencia (comprar y mantener)* | | | 9,7 % | 21,4 % | 0,48 | -57 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | -0,04 | ≥ 0,40 | ❌ |
| Sharpe post-publicación | 0,16 | ≥ 0,30 | ❌ |
| Robustez de parámetros | 0 % | ≥ 67 % | ❌ |
| Sharpe walk-forward | 0,27 | ≥ 0,30 | ❌ |
| Sharpe con costes x2 | -0,14 | ≥ 0,30 | ❌ |
| Sharpe deflactado (DSR) | 1 % | ≥ 90 % | ❌ |
| Drawdown máximo | -12 % | mejor que -25 % | ✅ |
| Bate al SPY (test) | -0,11 | ≥ 0,00 | ❌ |

**Variantes de parámetros (Sharpe completo / test):** umbral=5, tendencia=150: 0,22 / -0,09; umbral=5, tendencia=200: 0,15 / -0,09; umbral=5, tendencia=250: 0,17 / -0,04; umbral=10, tendencia=150: 0,11 / -0,05; umbral=10, tendencia=200: 0,14 / -0,04; umbral=10, tendencia=250: 0,14 / -0,02; umbral=15, tendencia=150: 0,16 / 0,04; umbral=15, tendencia=200: 0,15 / -0,01; umbral=15, tendencia=250: 0,13 / -0,05

**Nota:** Su ventaja depende mucho de cuándo se ejecuta. Comprando al cierre del mismo día de la señal (como en el libro) el Sharpe completo sube de 0,14 a 0,33 y el de test, de -0,05 a 0,24: ni así llega al umbral. Se podría replantear calculando la señal minutos antes del cierre y enviando órdenes 'market-on-close' a Alpaca.

## 🟡 Tendencia en cripto: OBSERVACIÓN

**Referencia:** Liu y Tsyvinski (2021), Risks and Returns of Cryptocurrency, RFS. **Parámetros:** dias = 100. **Universo:** BTC-USD, ETH-USD, SOL-USD.

![Tendencia en cripto](crypto_trend.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2015-04-04 | 11,7 | 85,7 % | 57,2 % | 1,33 | -71 % | 16,4 | 39 % | 57 % |
| Desarrollo (< 2018) | 2015-04-04 | 2,7 | 234,4 % | 68,6 % | 2,10 | -36 % | 5,5 | 53 % | 78 % |
| Test (2018+) | 2018-01-01 | 9,0 | 55,2 % | 53,2 % | 1,04 | -67 % | 19,8 | 38 % | 50 % |
| Desde la publicación | 2021-01-01 | 6,0 | 64,0 % | 52,1 % | 1,15 | -63 % | 24,2 | 39 % | 52 % |
| *Referencia (comprar y mantener)* | | | 79,3 % | 86,5 % | 1,09 | -95 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 1,04 | ≥ 0,40 | ✅ |
| Sharpe post-publicación | 1,15 | ≥ 0,30 | ✅ |
| Robustez de parámetros | 100 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 1,23 | ≥ 0,30 | ✅ |
| Sharpe con costes x2 | 1,27 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 95 % | ≥ 90 % | ✅ |
| Drawdown máximo | -71 % | mejor que -60 % | ❌ |
| Bate al SPY (test) | 0,42 | ≥ 0,00 | ✅ |

**Variantes de parámetros (Sharpe completo / test):** dias=20: 1,55 / 1,18; dias=50: 1,65 / 1,40; dias=100: 1,33 / 1,04; dias=150: 1,41 / 1,03; dias=200: 1,35 / 0,97

**Nota:** La peor caída (-71 %) va de diciembre de 2017 a marzo de 2019: el filtro de tendencia sale tarde del desplome de 2018 y recibe varias señales falsas durante el mercado bajista. En la caída de 2021-2022 perdió un 59 %, frente al ~75-80 % de comprar y mantener. Con una volatilidad del 57 % anual, el agente de riesgo deberá limitar mucho su tamaño en cartera.

## ❌ Filtro de 10 meses + control de volatilidad: RECHAZADA

**Referencia:** Faber (2007), A Quantitative Approach to Tactical Asset Allocation, JWM + Moreira y Muir (2017), Volatility-Managed Portfolios, JF. **Parámetros:** meses = 10, vol_objetivo = 0.15. **Universo:** SPY, VGK, EWJ, EEM, IEF, GLD, DBC.

![Filtro de 10 meses + control de volatilidad](faber_vol.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2007-01-31 | 19,9 | 3,8 % | 6,8 % | 0,38 | -16 % | 6,8 | 44 % | 59 % |
| Desarrollo (< 2018) | 2007-01-31 | 10,9 | 2,7 % | 6,7 % | 0,37 | -16 % | 6,3 | 42 % | 57 % |
| Test (2018+) | 2018-01-02 | 9,0 | 5,2 % | 6,9 % | 0,40 | -9 % | 7,4 | 46 % | 60 % |
| Desde la publicación | 2007-01-31 | 19,9 | 3,8 % | 6,8 % | 0,38 | -16 % | 6,8 | 44 % | 59 % |
| *Referencia (comprar y mantener)* | | | 6,0 % | 13,0 % | 0,41 | -38 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,40 | ≥ 0,40 | ❌ |
| Sharpe post-publicación | 0,38 | ≥ 0,30 | ✅ |
| Robustez de parámetros | 100 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 0,44 | ≥ 0,30 | ✅ |
| Sharpe con costes x2 | 0,34 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 12 % | ≥ 90 % | ❌ |
| Drawdown máximo | -16 % | mejor que -25 % | ✅ |
| Bate al SPY (test) | -0,05 | ≥ 0,00 | ❌ |

**Variantes de parámetros (Sharpe completo / test):** meses=8, vol_objetivo=0.1: 0,45 / 0,42; meses=8, vol_objetivo=0.15: 0,49 / 0,51; meses=8, vol_objetivo=0.2: 0,51 / 0,57; meses=10, vol_objetivo=0.1: 0,34 / 0,30; meses=10, vol_objetivo=0.15: 0,38 / 0,40; meses=10, vol_objetivo=0.2: 0,39 / 0,44; meses=12, vol_objetivo=0.1: 0,42 / 0,35; meses=12, vol_objetivo=0.15: 0,45 / 0,43; meses=12, vol_objetivo=0.2: 0,46 / 0,46

**Nota:** Aquí el control de volatilidad resta en vez de sumar: Faber ya sale de los activos en caída, y recortar además por volatilidad deja la cartera demasiado infrainvertida en las recuperaciones.

## ✅ Tendencia en cripto + control de volatilidad: APROBADA

**Referencia:** Liu y Tsyvinski (2021), Risks and Returns of Cryptocurrency, RFS + Moreira y Muir (2017), Volatility-Managed Portfolios, JF. **Parámetros:** dias = 100, vol_objetivo = 0.4. **Universo:** BTC-USD, ETH-USD, SOL-USD.

![Tendencia en cripto + control de volatilidad](crypto_trend_vol.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2015-04-05 | 11,7 | 43,2 % | 30,1 % | 1,27 | -40 % | 16,4 | 39 % | 35 % |
| Desarrollo (< 2018) | 2015-04-05 | 2,7 | 120,8 % | 42,4 % | 2,08 | -32 % | 5,5 | 53 % | 53 % |
| Test (2018+) | 2018-01-01 | 9,0 | 25,5 % | 25,2 % | 0,93 | -40 % | 19,8 | 38 % | 30 % |
| Desde la publicación | 2021-01-01 | 6,0 | 20,7 % | 24,6 % | 0,76 | -40 % | 24,2 | 39 % | 32 % |
| *Referencia (comprar y mantener)* | | | 79,3 % | 86,5 % | 1,09 | -95 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,93 | ≥ 0,40 | ✅ |
| Sharpe post-publicación | 0,76 | ≥ 0,30 | ✅ |
| Robustez de parámetros | 100 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 1,26 | ≥ 0,30 | ✅ |
| Sharpe con costes x2 | 1,19 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 93 % | ≥ 90 % | ✅ |
| Drawdown máximo | -40 % | mejor que -60 % | ✅ |
| Bate al SPY (test) | 0,21 | ≥ 0,00 | ✅ |

**Variantes de parámetros (Sharpe completo / test):** dias=50, vol_objetivo=0.3: 1,65 / 1,26; dias=50, vol_objetivo=0.4: 1,60 / 1,23; dias=50, vol_objetivo=0.6: 1,54 / 1,20; dias=100, vol_objetivo=0.3: 1,32 / 0,94; dias=100, vol_objetivo=0.4: 1,27 / 0,93; dias=100, vol_objetivo=0.6: 1,24 / 0,89; dias=200, vol_objetivo=0.3: 1,37 / 0,86; dias=200, vol_objetivo=0.4: 1,34 / 0,87; dias=200, vol_objetivo=0.6: 1,32 / 0,87

**Nota:** El control de volatilidad reduce la exposición media del 57 % al 36 % y la peor caída de -71 % a -40 %, con un Sharpe casi igual (1,28 frente a 1,34). Es la primera estrategia aprobada del sistema.

## 🟡 Tendencia multi-horizonte (1-3-12 meses): OBSERVACIÓN

**Referencia:** Hurst, Ooi y Pedersen (2017), A Century of Evidence on Trend-Following Investing, JPM. **Parámetros:** horizontes = (1, 3, 12). **Universo:** SPY, QQQ, VGK, EWJ, EEM, IEF, TLT, GLD, SLV, USO, DBC.

![Tendencia multi-horizonte (1-3-12 meses)](multi_horizonte.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2007-02-28 | 19,8 | 4,7 % | 6,0 % | 0,56 | -10 % | 11,2 | 39 % | 62 % |
| Desarrollo (< 2018) | 2007-02-28 | 10,8 | 3,8 % | 5,8 % | 0,60 | -10 % | 11,1 | 37 % | 63 % |
| Test (2018+) | 2018-01-02 | 9,0 | 5,8 % | 6,3 % | 0,52 | -8 % | 11,3 | 42 % | 60 % |
| Desde la publicación | 2017-09-01 | 9,3 | 6,0 % | 6,2 % | 0,56 | -8 % | 11,4 | 42 % | 60 % |
| *Referencia (comprar y mantener)* | | | 7,4 % | 14,1 % | 0,48 | -40 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,52 | ≥ 0,40 | ✅ |
| Sharpe post-publicación | 0,56 | ≥ 0,30 | ✅ |
| Robustez de parámetros | 100 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 0,52 | ≥ 0,30 | ✅ |
| Sharpe con costes x2 | 0,51 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 36 % | ≥ 90 % | ❌ |
| Drawdown máximo | -10 % | mejor que -30 % | ✅ |
| Bate al SPY (test) | 0,10 | ≥ 0,00 | ✅ |

**Variantes de parámetros (Sharpe completo / test):** horizontes=(1, 3, 12): 0,56 / 0,52; horizontes=(3, 6, 12): 0,61 / 0,56; horizontes=(1, 3, 6, 12): 0,58 / 0,53

**Nota:** Pasa todas las pruebas menos el Sharpe deflactado: con 20 años de datos, un Sharpe de 0,56 no basta para descartar la suerte tras 64 pruebas. Mejora claramente a la TSMOM de un solo horizonte (0,37).

## ❌ Efecto cambio de mes: RECHAZADA

**Referencia:** Lakonishok y Smidt (1988), RFS; Xu y McConnell (2008), The Turn-of-the-Month Effect, JFE. **Parámetros:** antes = 1, despues = 3. **Universo:** SPY, QQQ, VGK, EWJ, EEM.

![Efecto cambio de mes](cambio_de_mes.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2005-03-10 | 21,8 | 1,6 % | 8,4 % | 0,08 | -24 % | 60,1 | 57 % | 19 % |
| Desarrollo (< 2018) | 2005-03-10 | 12,8 | 0,6 % | 8,9 % | 0,07 | -24 % | 59,8 | 55 % | 19 % |
| Test (2018+) | 2018-01-02 | 9,0 | 3,0 % | 7,6 % | 0,09 | -11 % | 60,6 | 59 % | 19 % |
| Desde la publicación | 2005-03-10 | 21,8 | 1,6 % | 8,4 % | 0,08 | -24 % | 60,1 | 57 % | 19 % |
| *Referencia (comprar y mantener)* | | | 10,2 % | 21,3 % | 0,50 | -58 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,09 | ≥ 0,40 | ❌ |
| Sharpe post-publicación | 0,08 | ≥ 0,30 | ❌ |
| Robustez de parámetros | 0 % | ≥ 67 % | ❌ |
| Sharpe walk-forward | 0,01 | ≥ 0,30 | ❌ |
| Sharpe con costes x2 | -0,21 | ≥ 0,30 | ❌ |
| Sharpe deflactado (DSR) | 1 % | ≥ 90 % | ❌ |
| Drawdown máximo | -24 % | mejor que -25 % | ✅ |
| Bate al SPY (test) | -0,10 | ≥ 0,00 | ❌ |

**Variantes de parámetros (Sharpe completo / test):** antes=1, despues=2: 0,07 / -0,10; antes=1, despues=3: 0,08 / 0,09; antes=1, despues=4: -0,03 / 0,03; antes=2, despues=2: 0,21 / 0,20; antes=2, despues=3: 0,20 / 0,33; antes=2, despues=4: 0,09 / 0,24

## ❌ Efecto Halloween (noviembre-abril): RECHAZADA

**Referencia:** Bouman y Jacobsen (2002), The Halloween Indicator, AER. **Parámetros:** entrada = 11, salida = 4. **Universo:** SPY, QQQ, VGK, EWJ, EEM.

![Efecto Halloween (noviembre-abril)](halloween.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2005-03-10 | 21,8 | 6,4 % | 14,5 % | 0,41 | -31 % | 5,0 | 70 % | 49 % |
| Desarrollo (< 2018) | 2005-03-10 | 12,8 | 6,8 % | 14,2 % | 0,50 | -29 % | 5,1 | 68 % | 48 % |
| Test (2018+) | 2018-01-02 | 9,0 | 6,0 % | 14,9 % | 0,29 | -31 % | 5,0 | 73 % | 49 % |
| Desde la publicación | 2005-03-10 | 21,8 | 6,4 % | 14,5 % | 0,41 | -31 % | 5,0 | 70 % | 49 % |
| *Referencia (comprar y mantener)* | | | 10,2 % | 21,3 % | 0,50 | -58 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,29 | ≥ 0,40 | ❌ |
| Sharpe post-publicación | 0,41 | ≥ 0,30 | ✅ |
| Robustez de parámetros | 100 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 0,30 | ≥ 0,30 | ✅ |
| Sharpe con costes x2 | 0,40 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 17 % | ≥ 90 % | ❌ |
| Drawdown máximo | -31 % | mejor que -30 % | ❌ |
| Bate al SPY (test) | -0,07 | ≥ 0,00 | ❌ |

**Variantes de parámetros (Sharpe completo / test):** entrada=10, salida=4: 0,39 / 0,25; entrada=10, salida=5: 0,42 / 0,40; entrada=11, salida=4: 0,41 / 0,29; entrada=11, salida=5: 0,44 / 0,45

## 🟡 Cartera: Faber + cripto (con control de volatilidad): OBSERVACIÓN

**Referencia:** Combinación por paridad de riesgo de las estrategias en observación. **Parámetros:** tope_cripto = 0.25. **Universo:** BTC-USD, DBC, EEM, ETH-USD, EWJ, GLD, IEF, SOL-USD, SPY, VGK.

![Cartera: Faber + cripto (con control de volatilidad)](cartera.png)

| Periodo | Desde | Años | CAGR | Volatilidad | Sharpe | Peor caída | Operaciones/año | % aciertos | Exposición media |
|---|---|---|---|---|---|---|---|---|---|
| Completo | 2015-05-31 | 11,6 | 10,9 % | 8,1 % | 1,07 | -13 % | 23,7 | 40 % | 56 % |
| Desarrollo (< 2018) | 2015-05-31 | 2,6 | 15,9 % | 7,8 % | 1,89 | -9 % | 11,6 | 37 % | 61 % |
| Test (2018+) | 2018-01-01 | 9,0 | 9,5 % | 8,1 % | 0,84 | -13 % | 27,2 | 41 % | 55 % |
| Desde la publicación | 2026-11-23 | 0,1 | 18,9 % | 3,0 % | 4,30 | -0 % | 28,8 | 100 % | 11 % |
| *Referencia (comprar y mantener)* | | | 44,5 % | 63,7 % | 0,87 | -92 % | | | 100 % |

**Pruebas:**

| Prueba | Resultado | Umbral | |
|---|---|---|---|
| Sharpe en test | 0,84 | ≥ 0,40 | ✅ |
| Robustez de parámetros | 100 % | ≥ 67 % | ✅ |
| Sharpe walk-forward | 0,84 | ≥ 0,30 | ✅ |
| Sharpe con costes x2 | 0,97 | ≥ 0,30 | ✅ |
| Sharpe deflactado (DSR) | 77 % | ≥ 90 % | ❌ |
| Drawdown máximo | -13 % | mejor que -25 % | ✅ |
| Bate al SPY (test) | 0,33 | ≥ 0,00 | ✅ |

**Variantes de parámetros (Sharpe completo / test):** tope_cripto=0.15: 1,03 / 0,78; tope_cripto=0.25: 1,07 / 0,84; tope_cripto=0.35: 1,06 / 0,83

**Nota:** Composición fijada antes de ver resultados (incluye Faber con control de volatilidad, que luego salió rechazada). La referencia 'comprar y mantener' pesa cripto con 3 de 10 activos, por eso su CAGR es tan alto y su caída tan grande; no es una comparación justa de riesgo. Sin fecha de publicación: no hay periodo posterior a la publicación que evaluar.

