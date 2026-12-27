# Laboratorio táctico (velas de 1 hora) · 2026-12-27

12 experimentos. Pruebas acumuladas en el registro: **284**.

Simulación con stop en cada operación, tamaño por riesgo (1,5 % del capital del motor), entrada en la vela siguiente a la señal, costes por operación (cripto 0,25 %, acciones 0,05 %) y, en acciones, sin cierres el mismo día (norma PDT). Test desde julio de 2024; mínimo 100 operaciones.

| Experimento | Veredicto | Sharpe completo | Sharpe test | CAGR | Peor caída | Operaciones | % aciertos | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|---|---|
| Momentum con tendencia diaria (media sesión) · Acciones y ETFs | 🟡 OBSERVACIÓN | 0,99 | 1,06 | 13,5 % | -20 % | 527 | 38 % | 13 % / 15 % | Sharpe deflactado (DSR) |
| Momentum con tendencia diaria (4 h) · Cripto | ❌ RECHAZADA | 0,14 | 0,41 | -0,7 % | -58 % | 958 | 30 % | 8 % / 15 % | Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura con tendencia diaria (4 h) · Cripto | ❌ RECHAZADA | 0,24 | 0,26 | 2,7 % | -45 % | 396 | 30 % | 4 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura con tendencia diaria (media sesión) · Acciones y ETFs | ❌ RECHAZADA | 0,89 | 0,14 | 13,1 % | -18 % | 322 | 43 % | 1 % / 15 % | Sharpe en test, Sharpe deflactado (DSR), Bate al SPY (test) |
| Momentum horario con stop dinámico · Acciones y ETFs | ❌ RECHAZADA | 0,27 | 0,07 | 3,0 % | -30 % | 2673 | 39 % | -0 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura horaria (canal de N velas) · Acciones y ETFs | ❌ RECHAZADA | 0,43 | -0,50 | 5,6 % | -34 % | 1092 | 29 % | -8 % / 15 % | Sharpe en test, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Retroceso en tendencia con orden limitada (media sesión) · Acciones y ETFs | ❌ RECHAZADA | -0,35 | -0,98 | -4,2 % | -30 % | 1654 | 60 % | -10 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Retroceso en tendencia con orden limitada (4 h) · Cripto | ❌ RECHAZADA | -0,78 | -1,32 | -10,3 % | -59 % | 1238 | 57 % | -16 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión horaria (RSI-2 con tendencia) · Acciones y ETFs | ❌ RECHAZADA | -0,88 | -1,34 | -12,4 % | -58 % | 5283 | 50 % | -18 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura horaria (canal de N velas) · Cripto | ❌ RECHAZADA | -1,01 | -1,55 | -40,0 % | -97 % | 2370 | 21 % | -44 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Momentum horario con stop dinámico · Cripto | ❌ RECHAZADA | -2,95 | -3,28 | -71,6 % | -100 % | 6902 | 23 % | -71 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión horaria (RSI-2 con tendencia) · Cripto | ❌ RECHAZADA | -6,15 | -8,09 | -71,8 % | -100 % | 7045 | 40 % | -76 % / 15 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |

## Diagnóstico: ¿hay ventaja antes de costes?

Mismos experimentos (parámetros por defecto) sin costes. Si el Sharpe bruto es bueno y el neto malo, la idea tiene algo pero opera demasiado o con stops demasiado ajustados para sus costes.

| Experimento | Sharpe bruto | Sharpe neto | Operaciones | Duración media | Resultado medio por operación (neto) |
|---|---|---|---|---|---|
| Momentum con tendencia diaria (media sesión) · Acciones y ETFs | 1,12 | 0,99 | 527 | 422 h | 0,61 % |
| Momentum con tendencia diaria (4 h) · Cripto | 0,62 | 0,14 | 958 | 98 h | 0,06 % |
| Ruptura con tendencia diaria (4 h) · Cripto | 0,46 | 0,24 | 396 | 147 h | 0,54 % |
| Ruptura con tendencia diaria (media sesión) · Acciones y ETFs | 0,96 | 0,89 | 322 | 655 h | 1,46 % |
| Momentum horario con stop dinámico · Acciones y ETFs | 0,90 | 0,27 | 2673 | 79 h | 0,02 % |
| Ruptura horaria (canal de N velas) · Acciones y ETFs | 0,69 | 0,43 | 1092 | 185 h | 0,19 % |
| Retroceso en tendencia con orden limitada (media sesión) · Acciones y ETFs | 0,06 | -0,35 | 1654 | 63 h | -0,09 % |
| Retroceso en tendencia con orden limitada (4 h) · Cripto | 0,55 | -0,78 | 1238 | 14 h | -0,20 % |
| Reversión horaria (RSI-2 con tendencia) · Acciones y ETFs | 0,49 | -0,88 | 5283 | 34 h | -0,06 % |
| Ruptura horaria (canal de N velas) · Cripto | 0,12 | -1,01 | 2370 | 36 h | -0,42 % |
| Momentum horario con stop dinámico · Cripto | 0,43 | -2,95 | 6902 | 14 h | -0,46 % |
| Reversión horaria (RSI-2 con tendencia) · Cripto | 0,75 | -6,15 | 7045 | 4 h | -0,43 % |

## Candidatas para el motor táctico

- 🟡 **Momentum con tendencia diaria (media sesión) · Acciones y ETFs** (`tac_momentum_tendencia__acciones`)
