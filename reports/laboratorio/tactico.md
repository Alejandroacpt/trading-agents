# Laboratorio táctico (velas de 1 hora) · 2026-12-06

12 experimentos. Pruebas acumuladas en el registro: **254**.

Simulación con stop en cada operación, tamaño por riesgo (1,5 % del capital del motor), entrada en la vela siguiente a la señal, costes por operación (cripto 0,25 %, acciones 0,05 %) y, en acciones, sin cierres el mismo día (norma PDT). Test desde julio de 2024; mínimo 100 operaciones.

| Experimento | Veredicto | Sharpe completo | Sharpe test | CAGR | Peor caída | Operaciones | % aciertos | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|---|---|
| Momentum con tendencia diaria (media sesión) · Acciones y ETFs | 🟡 OBSERVACIÓN | 0,98 | 1,04 | 13,4 % | -20 % | 520 | 38 % | 13 % / 14 % | Sharpe deflactado (DSR) |
| Momentum con tendencia diaria (4 h) · Cripto | ❌ RECHAZADA | 0,13 | 0,38 | -1,3 % | -58 % | 945 | 29 % | 7 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura con tendencia diaria (4 h) · Cripto | ❌ RECHAZADA | 0,26 | 0,33 | 3,4 % | -45 % | 387 | 30 % | 5 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura con tendencia diaria (media sesión) · Acciones y ETFs | ❌ RECHAZADA | 0,92 | 0,20 | 13,6 % | -15 % | 317 | 44 % | 2 % / 14 % | Sharpe en test, Sharpe deflactado (DSR), Bate al SPY (test) |
| Momentum horario con stop dinámico · Acciones y ETFs | ❌ RECHAZADA | 0,31 | 0,17 | 3,7 % | -30 % | 2644 | 39 % | 1 % / 14 % | Sharpe en test, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura horaria (canal de N velas) · Acciones y ETFs | ❌ RECHAZADA | 0,41 | -0,60 | 5,2 % | -33 % | 1085 | 30 % | -9 % / 14 % | Sharpe en test, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Retroceso en tendencia con orden limitada (media sesión) · Acciones y ETFs | ❌ RECHAZADA | -0,25 | -0,74 | -3,2 % | -26 % | 1640 | 60 % | -8 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión horaria (RSI-2 con tendencia) · Acciones y ETFs | ❌ RECHAZADA | -0,80 | -1,16 | -11,4 % | -57 % | 5244 | 50 % | -16 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Retroceso en tendencia con orden limitada (4 h) · Cripto | ❌ RECHAZADA | -0,81 | -1,41 | -10,7 % | -59 % | 1247 | 57 % | -17 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura horaria (canal de N velas) · Cripto | ❌ RECHAZADA | -1,16 | -2,03 | -43,8 % | -98 % | 2255 | 20 % | -53 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Momentum horario con stop dinámico · Cripto | ❌ RECHAZADA | -3,45 | -4,62 | -77,0 % | -100 % | 6754 | 22 % | -82 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión horaria (RSI-2 con tendencia) · Cripto | ❌ RECHAZADA | -6,06 | -7,84 | -71,5 % | -100 % | 6952 | 40 % | -76 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |

## Diagnóstico: ¿hay ventaja antes de costes?

Mismos experimentos (parámetros por defecto) sin costes. Si el Sharpe bruto es bueno y el neto malo, la idea tiene algo pero opera demasiado o con stops demasiado ajustados para sus costes.

| Experimento | Sharpe bruto | Sharpe neto | Operaciones | Duración media | Resultado medio por operación (neto) |
|---|---|---|---|---|---|
| Momentum con tendencia diaria (media sesión) · Acciones y ETFs | 1,11 | 0,98 | 520 | 421 h | 0,60 % |
| Momentum con tendencia diaria (4 h) · Cripto | 0,60 | 0,13 | 945 | 101 h | -0,00 % |
| Ruptura con tendencia diaria (4 h) · Cripto | 0,47 | 0,26 | 387 | 153 h | 0,49 % |
| Ruptura con tendencia diaria (media sesión) · Acciones y ETFs | 0,99 | 0,92 | 317 | 661 h | 1,57 % |
| Momentum horario con stop dinámico · Acciones y ETFs | 0,94 | 0,31 | 2644 | 80 h | 0,03 % |
| Ruptura horaria (canal de N velas) · Acciones y ETFs | 0,66 | 0,41 | 1085 | 184 h | 0,20 % |
| Retroceso en tendencia con orden limitada (media sesión) · Acciones y ETFs | 0,16 | -0,25 | 1640 | 63 h | -0,07 % |
| Reversión horaria (RSI-2 con tendencia) · Acciones y ETFs | 0,57 | -0,80 | 5244 | 34 h | -0,06 % |
| Retroceso en tendencia con orden limitada (4 h) · Cripto | 0,53 | -0,81 | 1247 | 15 h | -0,20 % |
| Ruptura horaria (canal de N velas) · Cripto | -0,09 | -1,16 | 2255 | 37 h | -0,51 % |
| Momentum horario con stop dinámico · Cripto | -0,15 | -3,45 | 6754 | 14 h | -0,54 % |
| Reversión horaria (RSI-2 con tendencia) · Cripto | 0,74 | -6,06 | 6952 | 4 h | -0,43 % |

## Candidatas para el motor táctico

- 🟡 **Momentum con tendencia diaria (media sesión) · Acciones y ETFs** (`tac_momentum_tendencia__acciones`)
