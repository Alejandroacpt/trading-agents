# «MACD + media de 200» en cripto (4 h)

- **Fecha:** 19 dic 2026 · **Prioridad de la guía:** 1-2 (táctico en cripto, velas de 4 h)
- **Fuente:** estrategia viral de YouTube «MACD + 200 EMA, tested 100 times» (canal Trading Rush, presentada con un 86 % de
  aciertos). Re-test independiente en EUR/USD (Trader's Second Brain: 1.034 operaciones, 34 % de aciertos, −79 %).
  Enlace: https://traderssecondbrain.com/strategies/macd-200-ema-tested-100-times
- **Reglas de la fuente:** solo a favor de la media exponencial de 200; compra cuando la línea MACD (12, 26) cruza al alza su
  señal (9) **por debajo de cero**; stop bajo el mínimo del retroceso; objetivo **1,5 veces el riesgo**.
- **Programación:** familia táctica nueva `macd_tendencia` (velas de 4 h, solo compras). Mínimo del retroceso = mínimo de las
  últimas 10 velas. Para el objetivo se añadió al simulador táctico la columna opcional `objetivo` (si la vela lo toca se sale a
  ese precio; si en la misma vela toca stop y objetivo, se supone el stop). Solo investigación.
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** rr ∈ {1,0, **1,5**, 2,0}.

## Resultado

### Cribado (ene-2021 a jun-2024) · ❌ NO PASA
Sharpe −0,65 · −12,4 % anual · caída máx. −40 % · 251 operaciones · correlación con lo que opera 0,15.
Pierde dinero, como en el re-test de la fuente en forex. No se valida.
