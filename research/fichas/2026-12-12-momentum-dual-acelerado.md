# Momentum dual acelerado (ADM)

- **Fuente**: Engineered Portfolio (2018), *Accelerating Dual Momentum Investing* (blog), muy difundido en
  YouTube y foros. Reglas: https://turingtrader-com.web.app/portfolios/ep-accelerating-dual-momentum ·
  script de TradingView «Accelerating Dual Momentum Score»: https://www.tradingview.com/script/LyF7R2tF/
- **Reglas (tal cual la fuente)**: cada fin de mes, puntuación = rendimiento de 1 mes + 3 meses + 6 meses de
  EEUU (S&P 500) y de acciones internacionales. Si alguna es positiva → 100 % en la de mayor puntuación; si las
  dos son negativas → 100 % en bonos del Tesoro largos.
- **Adaptación a los datos**: internacional = VGK (la fuente usa pequeñas empresas internacionales, SCZ/VINEX,
  que no tenemos); bonos largos = TLT (como la fuente).
- **Mercado / familia**: `multiactivo_tlt` (SPY, VGK, TLT), `momentum_acelerado`.
- **Rejilla FIJADA antes de validar**: horizontes ∈ {(1, 2, 4), **(1, 3, 6)**, (2, 4, 8)}.

## Resultado
**Cribado (12 dic 2026, 2005-09 a 2017-12): ✅ PASA** — Sharpe 0,78 · 12,9 % anual · caída máx. −22 % ·
correlación con lo que opera −0,01.

**Validación completa (12 dic 2026, rejilla de arriba, 265 pruebas en el registro): ❌ RECHAZADA**
(falla Sharpe deflactado, caída máxima y listón del SPY).

| | Completo (2005-26) | Desarrollo (< 2018) | Test (2018-26) |
|---|---|---|---|
| Rentabilidad anual | 12,5 % | 13,1 % | 11,8 % (SPY 13,2 %) |
| Sharpe | 0,70 | 0,78 | 0,60 (0,75 sin restar liquidez; SPY 0,61) |
| Peor caída | −32 % | −22 % | −32 % (SPY −34 %) |

- Pasa: Sharpe en test 0,60, robustez 3/3 variantes > 0,3 (0,56 / **0,70** / 0,42), walk-forward 0,62, costes x2 0,66.
- Falla: DSR 64 % (< 90 %), caída −32 % (> 30 % del mercado), no bate al SPY en test (−1,4 puntos de
  rentabilidad; Sharpe solo +0,14, hace falta +0,2).
- Por años 2018-26: +6,5 / +7,4 / **+40,5** / +26,4 / **−24,1** / +25,2 / +17,0 / +17,3 / +2,6 % (SPY: −4,6 / +31,2 /
  +18,3 / +28,7 / −18,2 / +26,2 / +24,9 / +17,7 / +4,2 %). 2022 es el fallo de fondo: el refugio en bonos largos
  (TLT) cayó a la vez que las acciones. Últimos 12 meses: +2,0 %.
- Correlación diaria con el SPY en test: 0,49 (59 % del tiempo en SPY, 25 % en VGK, 16 % en TLT); con la cripto, ~0.
- 75 cambios de activo en 2005-26.
- Conclusión: no se propone. Es una buena estrategia «defensiva» (menos caída que el SPY con rentabilidad parecida),
  pero no bate al índice, y el núcleo de la cartera ya es el índice.
