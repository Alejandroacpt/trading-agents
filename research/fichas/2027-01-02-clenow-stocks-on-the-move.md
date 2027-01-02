# «Stocks on the Move» de Clenow · Acciones y ETFs del táctico

- **Fuente**: Andreas Clenow (2015), *Stocks on the Move: Beating the Market with Hedge Fund Momentum Strategies*.
  Réplicas públicas: QuantConnect (https://www.quantconnect.com/forum/discussion/3136/andreas-f-clenow-momentum/),
  Quantopian (https://quantopian-archive.netlify.app/forum/threads/stocks-on-the-move-by-andreas-clenow),
  análisis crítico (https://chrischow.github.io/dataandstuff/2018-11-10-how-not-to-invest-clenow-momentum).
- **Reglas (velas diarias, rebalanceo los miércoles al cierre)**:
  - Puntuación = pendiente anualizada de la regresión del logaritmo del precio de 90 días × R².
  - Compra entre el 20 % mejor del universo (aquí 7 de 33) si el activo está sobre su media de 100 días y no ha
    tenido un movimiento diario de más del 15 % en 90 días, y solo si el SPY está sobre su media de 200 días.
  - Venta en el rebalanceo si sale del 20 % mejor, pierde su media de 100 días o tiene un hueco > 15 %.
  - Diferencias obligadas por el sistema: stop 3 ATR(20) diario y tamaño por riesgo (1,5 %, máx. 25 %, 5 posiciones)
    en lugar de la paridad de ATR con 0,1 % de la fuente; universo de 33 acciones y ETFs en vez del S&P 500.
- **Mercado / familia**: táctico `acciones`, familia `acciones_en_movimiento` (días 90).
- **Correlación esperada**: alta (momentum en el mismo universo que la estrategia en vivo).
- **Rejilla FIJADA antes de validar**: días ∈ {60, **90**, 125}.

## Resultado
**Cribado (2 ene 2027, oct-2020 a jun-2024): ✅ PASA** — Sharpe 0,69 · 10,0 % anual · caída máx. −29 % · 99 operaciones ·
correlación con lo que opera 0,48.

### Validación completa (validador táctico, test desde jul-2024) · ❌ RECHAZADA

| | Todo (oct-2020 a dic-2026) | Desarrollo (hasta jun-2024) | Test (jul-2024 a dic-2026) | SPY en el test |
|---|---|---|---|---|
| Rentabilidad anual | 6,3 % | 10,0 % | **0,9 %** | 13,4 % |
| Sharpe | 0,46 | 0,69 | **0,14** | 0,58 |
| Peor caída | −29 % | −29 % | −19 % | −19 % |
| Operaciones | 200 | 99 | 101 | — |

- Rejilla (Sharpe completo / test): días 60 0,36 / 0,09 · **días 90 0,46 / 0,14** · días 125 0,50 / −0,09.
  Robustez 100 %, walk-forward 0,45, costes x2 0,42, DSR 0,04 (297 pruebas).
- Falla: Sharpe en test, DSR, caída máxima (−29 % > 25 %) y el listón del SPY. Por años: 2021 +30,8 % · 2022 −23,6 % ·
  2023 +23,3 % · 2024 +11,9 % · 2025 +21,6 % · 2026 −13,1 %.

**Lectura.** Con 33 activos el 20 % mejor son 7 nombres y el filtro del SPY solo frena compras nuevas: en 2022 y 2026 las
posiciones abiertas caen con el mercado. Confirma lo que dicen las réplicas públicas (QuantConnect, Chow 2018): desde
2015 apenas mejora al índice. No se propone ni se repite con otros parámetros.
