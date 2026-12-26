# Compra de retrocesos en tendencia en ETFs x3 (media sesión)

- **Fecha:** 26 dic 2026 · **Prioridad de la guía:** 1 (táctico agresivo en ETFs x3 e inversos)
- **Fuente:** Connors y Alvarez (2008), *Short Term Trading Strategies That Work* / *High Probability ETF Trading* (2009):
  comprar retrocesos cortos (RSI corto en sobreventa) dentro de una tendencia alcista. Ya programada como familia táctica
  `retroceso_tendencia` (en el laboratorio solo en acciones y cripto); nunca probada en el mercado `apalancados`.
  Enlace: https://thechartist.com.au/wp-content/uploads/2024/12/504/ShortTermTradingStrategiesThatWork.pdf
- **Reglas (las de la familia, sin tocar):** tendencia diaria alcista (cierre diario de ayer > media de 50 días) y precio >
  media exponencial de 50 velas; entrada si el RSI de 3 velas < 25 con ORDEN LIMITADA al cierre de la vela de señal; salida
  al cerrar por encima de la media de 5 velas o tras 30 velas; stop 2,5 ATR(14).
- **Mercado:** `apalancados` (TQQQ, UPRO, SOXL, TECL, TNA, SH, PSQ, SQQQ, SPXU), velas de media sesión, costes y norma PDT.
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** umbral ∈ {15, **25**, 35} (la de la familia).

## Resultado

### Cribado (oct-2020 a jun-2024) · ❌ NO PASA (por poco)
Sharpe 0,44 · 4,5 % anual · caída máx. −14 % · 233 operaciones · correlación con lo que opera 0,15.

**Lectura.** Poco riesgo y poco parecido a lo que opera, pero gana poco para ser ETFs x3 (4,5 % al año) y no llega al Sharpe
0,5. No se valida ni se prueba con otros umbrales.
