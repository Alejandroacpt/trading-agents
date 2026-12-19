# «MACD + media de 200» en ETFs apalancados (media sesión)

- **Fecha:** 19 dic 2026 · **Prioridad de la guía:** 1 (táctico agresivo en ETFs x3 e inversos)
- **Fuente y reglas:** las mismas que `2026-12-19-macd-ema200-cripto.md` (YouTube «MACD + 200 EMA, tested 100 times», objetivo
  1,5R). Enlace: https://traderssecondbrain.com/strategies/macd-200-ema-tested-100-times
- **Mercado:** `apalancados` (TQQQ, UPRO, SOXL, TECL, TNA, SH, PSQ, SQQQ, SPXU), velas de media sesión, costes y norma PDT
  de acciones. Familia `macd_tendencia`.
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** rr ∈ {1,0, **1,5**, 2,0}.

## Resultado

### Cribado (oct-2020 a jun-2024) · ✅ PASA (justo)
Sharpe 0,51 · 4,4 % anual · caída máx. −15 % · 57 operaciones · correlación con lo que opera 0,15.

### Validación completa (validador táctico, test desde jul-2024) · ❌ RECHAZADA

| | Todo el periodo (oct-2020 a dic-2026) | Test jul-2024 a dic-2026 | SPY en el test |
|---|---|---|---|
| Rentabilidad anual | 0,1 % | **−5,9 %** | 13,8 % |
| Sharpe | 0,06 | −0,47 | 0,60 |
| Peor caída | −22 % | −22 % | −19 % |
| Operaciones | 103 | 46 | — |

- Rejilla (Sharpe completo / test): rr 1,0 −0,06 / −0,43 · **rr 1,5 0,06 / −0,47** · rr 2,0 0,18 / −0,25. Robustez 0 %.
- Walk-forward 0,05 · costes x2 0,03 · DSR 0,00. Falla 7 de 9 pruebas (solo pasa la caída y el número de operaciones).
- Por años: 2021 +5,9 % · 2022 −0,6 % · 2023 +6,3 % · 2024 +6,1 % · 2025 +1,0 % · **2026 −16,0 %**.
- 61 de 103 operaciones salen por stop y 42 por objetivo.

**Lectura.** El aprobado del cribado era ruido: en el test pierde dinero con cualquier objetivo. Descartada.
