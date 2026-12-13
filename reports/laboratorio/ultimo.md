# Laboratorio de estrategias · 2026-12-13

26 experimentos (familia × mercado). Pruebas acumuladas en el registro: **265** (el Sharpe deflactado se calcula con este total).

Forex medido **con carry** (diferencial de tipos de interés incluido).

> Las propuestas no se activan solas: hay que decidir si entran en `config/sistema.yaml`.

## Renta variable

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Tendencia multi-horizonte | 🟡 OBSERVACIÓN | 0,59 | 0,46 | -26 % | 70 % | 7 % / 13 % | Sharpe deflactado (DSR), Bate al SPY (test) |
| Momentum temporal mensual | 🟡 OBSERVACIÓN | 0,61 | 0,44 | -24 % | 74 % | 8 % / 13 % | Sharpe deflactado (DSR), Bate al SPY (test) |
| Tendencia por media móvil | ❌ RECHAZADA | 0,48 | 0,46 | -43 % | 45 % | 7 % / 13 % | Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura de canal (Donchian) | ❌ RECHAZADA | 0,45 | 0,33 | -28 % | 39 % | 5 % / 13 % | Sharpe en test, Sharpe deflactado (DSR), Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | 0,30 | -0,05 | -12 % | 13 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Bonos

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Ruptura de canal (Donchian) | ❌ RECHAZADA | 0,28 | 0,13 | -10 % | 7 % | 3 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Momentum temporal mensual | ❌ RECHAZADA | 0,29 | -0,11 | -16 % | 7 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Tendencia por media móvil | ❌ RECHAZADA | 0,09 | -0,18 | -16 % | 1 % | 1 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | -0,17 | -0,25 | -7 % | 0 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR) |
| Tendencia multi-horizonte | ❌ RECHAZADA | 0,21 | -0,33 | -13 % | 3 % | 1 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Materias primas

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Ruptura de canal (Donchian) | 🟡 OBSERVACIÓN | 0,53 | 0,81 | -27 % | 34 % | 12 % / 13 % | Sharpe deflactado (DSR) |
| Tendencia multi-horizonte | ❌ RECHAZADA | 0,43 | 0,70 | -41 % | 19 % | 11 % / 13 % | Sharpe walk-forward, Sharpe deflactado (DSR), Drawdown máximo |
| Momentum temporal mensual | ❌ RECHAZADA | 0,39 | 0,59 | -42 % | 15 % | 10 % / 13 % | Sharpe post-publicación, Sharpe walk-forward, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Tendencia por media móvil | ❌ RECHAZADA | 0,28 | 0,52 | -39 % | 6 % | 9 % / 13 % | Sharpe post-publicación, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | -0,21 | -0,06 | -26 % | 0 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Cripto

En vivo hoy: Tendencia en cripto + control de volatilidad (Sharpe test 0,93, peor caída -40 %).

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Ruptura de canal (Donchian) | 🟡 OBSERVACIÓN | 1,17 | 1,03 | -62 % | 88 % | 44 % / 13 % | Sharpe deflactado (DSR), Drawdown máximo |
| Tendencia por media móvil | 🟡 OBSERVACIÓN | 1,28 | 0,94 | -64 % | 94 % | 41 % / 13 % | Drawdown máximo |
| Tendencia multi-horizonte | 🟡 OBSERVACIÓN | 1,17 | 0,68 | -58 % | 85 % | 25 % / 13 % | Sharpe deflactado (DSR) |
| Momentum temporal mensual | 🟡 OBSERVACIÓN | 1,10 | 0,61 | -69 % | 79 % | 23 % / 13 % | Sharpe deflactado (DSR), Drawdown máximo |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | 0,12 | -0,05 | -38 % | 1 % | -1 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Forex

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Carry de divisas | ❌ RECHAZADA | 0,23 | 0,48 | -27 % | 6 % | 5 % / 13 % | Robustez de parámetros, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo |
| Tendencia por media móvil | ❌ RECHAZADA | 0,20 | 0,00 | -25 % | 4 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura de canal (Donchian) | ❌ RECHAZADA | 0,10 | -0,09 | -23 % | 1 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Momentum temporal mensual | ❌ RECHAZADA | -0,02 | -0,11 | -33 % | 0 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Tendencia multi-horizonte | ❌ RECHAZADA | 0,13 | -0,25 | -17 % | 2 % | 1 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | -0,24 | -0,42 | -17 % | 0 % | 2 % / 13 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR) |

## Propuestas

Ninguna esta semana: ningún experimento aprobado mejora lo que ya opera en su mercado.
