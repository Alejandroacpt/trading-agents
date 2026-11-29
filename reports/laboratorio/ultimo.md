# Laboratorio de estrategias · 2026-11-29

26 experimentos (familia × mercado). Pruebas acumuladas en el registro: **231** (el Sharpe deflactado se calcula con este total).

Forex medido **con carry** (diferencial de tipos de interés incluido).

> Las propuestas no se activan solas: hay que decidir si entran en `config/sistema.yaml`.

## Renta variable

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Tendencia multi-horizonte | 🟡 OBSERVACIÓN | 0,59 | 0,47 | -26 % | 72 % | 7 % / 14 % | Sharpe deflactado (DSR), Bate al SPY (test) |
| Momentum temporal mensual | 🟡 OBSERVACIÓN | 0,62 | 0,46 | -24 % | 76 % | 8 % / 14 % | Sharpe deflactado (DSR), Bate al SPY (test) |
| Tendencia por media móvil | ❌ RECHAZADA | 0,48 | 0,46 | -43 % | 47 % | 7 % / 14 % | Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura de canal (Donchian) | ❌ RECHAZADA | 0,45 | 0,33 | -28 % | 41 % | 5 % / 14 % | Sharpe en test, Sharpe deflactado (DSR), Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | 0,30 | -0,06 | -12 % | 14 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Bonos

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Ruptura de canal (Donchian) | ❌ RECHAZADA | 0,28 | 0,13 | -10 % | 7 % | 3 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Momentum temporal mensual | ❌ RECHAZADA | 0,29 | -0,11 | -16 % | 8 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Tendencia por media móvil | ❌ RECHAZADA | 0,10 | -0,18 | -16 % | 1 % | 1 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | -0,17 | -0,24 | -7 % | 0 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR) |
| Tendencia multi-horizonte | ❌ RECHAZADA | 0,21 | -0,33 | -13 % | 4 % | 1 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Materias primas

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Ruptura de canal (Donchian) | 🟡 OBSERVACIÓN | 0,53 | 0,82 | -27 % | 36 % | 12 % / 14 % | Sharpe deflactado (DSR) |
| Tendencia multi-horizonte | 🟡 OBSERVACIÓN | 0,43 | 0,70 | -41 % | 20 % | 11 % / 14 % | Sharpe deflactado (DSR), Drawdown máximo |
| Momentum temporal mensual | ❌ RECHAZADA | 0,40 | 0,61 | -42 % | 16 % | 10 % / 14 % | Sharpe post-publicación, Sharpe walk-forward, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Tendencia por media móvil | ❌ RECHAZADA | 0,28 | 0,53 | -39 % | 6 % | 9 % / 14 % | Sharpe post-publicación, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | -0,20 | -0,06 | -26 % | 0 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Cripto

En vivo hoy: Tendencia en cripto + control de volatilidad (Sharpe test 0,93, peor caída -40 %).

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Ruptura de canal (Donchian) | 🟡 OBSERVACIÓN | 1,17 | 1,03 | -62 % | 89 % | 44 % / 14 % | Sharpe deflactado (DSR), Drawdown máximo |
| Tendencia por media móvil | 🟡 OBSERVACIÓN | 1,28 | 0,94 | -64 % | 94 % | 42 % / 14 % | Drawdown máximo |
| Tendencia multi-horizonte | 🟡 OBSERVACIÓN | 1,17 | 0,68 | -58 % | 86 % | 25 % / 14 % | Sharpe deflactado (DSR) |
| Momentum temporal mensual | 🟡 OBSERVACIÓN | 1,10 | 0,62 | -69 % | 80 % | 23 % / 14 % | Sharpe deflactado (DSR), Drawdown máximo |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | 0,12 | -0,05 | -38 % | 1 % | -1 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |

## Forex

En vivo hoy: ninguna estrategia.

| Familia | Veredicto | Sharpe completo | Sharpe test 2018+ | Peor caída | DSR | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|
| Carry de divisas | ❌ RECHAZADA | 0,23 | 0,46 | -27 % | 6 % | 5 % / 14 % | Robustez de parámetros, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo |
| Tendencia por media móvil | ❌ RECHAZADA | 0,19 | -0,04 | -25 % | 4 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Momentum temporal mensual | ❌ RECHAZADA | -0,03 | -0,13 | -33 % | 0 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura de canal (Donchian) | ❌ RECHAZADA | 0,09 | -0,14 | -23 % | 1 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Tendencia multi-horizonte | ❌ RECHAZADA | 0,12 | -0,29 | -17 % | 2 % | 1 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Bate al SPY (test) |
| Reversión a la media (RSI-2) | ❌ RECHAZADA | -0,25 | -0,43 | -17 % | 0 % | 2 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR) |

## Propuestas

Ninguna esta semana: ningún experimento aprobado mejora lo que ya opera en su mercado.
