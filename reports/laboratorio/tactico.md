# Laboratorio táctico (velas de 1 hora) · 2026-12-20

12 experimentos. Pruebas acumuladas en el registro: **274**.

Simulación con stop en cada operación, tamaño por riesgo (1,5 % del capital del motor), entrada en la vela siguiente a la señal, costes por operación (cripto 0,25 %, acciones 0,05 %) y, en acciones, sin cierres el mismo día (norma PDT). Test desde julio de 2024; mínimo 100 operaciones.

| Experimento | Veredicto | Sharpe completo | Sharpe test | CAGR | Peor caída | Operaciones | % aciertos | Test: rent. / SPY | Qué falla |
|---|---|---|---|---|---|---|---|---|---|
| Ruptura horaria (canal de N velas) · Acciones y ETFs | 🟡 OBSERVACIÓN | 1,22 | 1,70 | 80,5 % | -18 % | 1340 | 55 % | 201 % / 14 % | Sharpe deflactado (DSR) |
| Momentum horario con stop dinámico · Acciones y ETFs | 🟡 OBSERVACIÓN | 0,84 | 1,17 | 41,3 % | -30 % | 2792 | 48 % | 95 % / 14 % | Sharpe deflactado (DSR), Drawdown máximo |
| Momentum con tendencia diaria (4 h) · Cripto | ❌ RECHAZADA | 0,14 | 0,41 | -0,7 % | -58 % | 958 | 30 % | 8 % / 14 % | Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura con tendencia diaria (4 h) · Cripto | ❌ RECHAZADA | 0,24 | 0,27 | 2,7 % | -45 % | 396 | 30 % | 4 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Retroceso en tendencia con orden limitada (4 h) · Cripto | ❌ RECHAZADA | -0,78 | -1,33 | -10,3 % | -59 % | 1238 | 57 % | -16 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura horaria (canal de N velas) · Cripto | ❌ RECHAZADA | -0,98 | -1,48 | -39,4 % | -97 % | 2359 | 21 % | -43 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Momentum horario con stop dinámico · Cripto | ❌ RECHAZADA | -2,92 | -3,21 | -71,3 % | -100 % | 6866 | 23 % | -70 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión horaria (RSI-2 con tendencia) · Acciones y ETFs | ❌ RECHAZADA | -2,90 | -6,01 | -37,6 % | -95 % | 4057 | 43 % | -60 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Reversión horaria (RSI-2 con tendencia) · Cripto | ❌ RECHAZADA | -6,14 | -8,08 | -71,7 % | -100 % | 7012 | 40 % | -76 % / 14 % | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe walk-forward, Sharpe con costes x2, Sharpe deflactado (DSR), Drawdown máximo, Bate al SPY (test) |
| Ruptura con tendencia diaria (media sesión) · Acciones y ETFs | ❌ RECHAZADA | 0,85 | - | 19,8 % | -14 % | 154 | 44 % | — | Sharpe en test, Sharpe deflactado (DSR) |
| Retroceso en tendencia con orden limitada (media sesión) · Acciones y ETFs | ❌ RECHAZADA | 0,27 | - | 2,6 % | -19 % | 817 | 61 % | — | Sharpe en test, Sharpe post-publicación, Robustez de parámetros, Sharpe con costes x2, Sharpe deflactado (DSR) |
| Momentum con tendencia diaria (media sesión) · Acciones y ETFs | ❌ RECHAZADA | 0,61 | - | 15,7 % | -17 % | 271 | 40 % | — | Sharpe en test, Sharpe deflactado (DSR) |

## Diagnóstico: ¿hay ventaja antes de costes?

Mismos experimentos (parámetros por defecto) sin costes. Si el Sharpe bruto es bueno y el neto malo, la idea tiene algo pero opera demasiado o con stops demasiado ajustados para sus costes.

| Experimento | Sharpe bruto | Sharpe neto | Operaciones | Duración media | Resultado medio por operación (neto) |
|---|---|---|---|---|---|
| Ruptura horaria (canal de N velas) · Acciones y ETFs | 1,29 | 1,22 | 1340 | 156 h | 1,55 % |
| Momentum horario con stop dinámico · Acciones y ETFs | 0,96 | 0,84 | 2792 | 83 h | 0,46 % |
| Momentum con tendencia diaria (4 h) · Cripto | 0,62 | 0,14 | 958 | 98 h | 0,06 % |
| Ruptura con tendencia diaria (4 h) · Cripto | 0,46 | 0,24 | 396 | 147 h | 0,54 % |
| Retroceso en tendencia con orden limitada (4 h) · Cripto | 0,55 | -0,78 | 1238 | 14 h | -0,20 % |
| Ruptura horaria (canal de N velas) · Cripto | 0,14 | -0,98 | 2359 | 36 h | -0,42 % |
| Momentum horario con stop dinámico · Cripto | 0,45 | -2,92 | 6866 | 14 h | -0,46 % |
| Reversión horaria (RSI-2 con tendencia) · Acciones y ETFs | -1,96 | -2,90 | 4057 | 33 h | -0,29 % |
| Reversión horaria (RSI-2 con tendencia) · Cripto | 0,76 | -6,14 | 7012 | 4 h | -0,43 % |
| Ruptura con tendencia diaria (media sesión) · Acciones y ETFs | 0,87 | 0,85 | 154 | 746 h | 2,64 % |
| Retroceso en tendencia con orden limitada (media sesión) · Acciones y ETFs | 0,45 | 0,27 | 817 | 100 h | 0,06 % |
| Momentum con tendencia diaria (media sesión) · Acciones y ETFs | 0,64 | 0,61 | 271 | 526 h | 1,17 % |

## Candidatas para el motor táctico

- 🟡 **Ruptura horaria (canal de N velas) · Acciones y ETFs** (`tac_ruptura_horaria__acciones`)
- 🟡 **Momentum horario con stop dinámico · Acciones y ETFs** (`tac_momentum_horario__acciones`)
