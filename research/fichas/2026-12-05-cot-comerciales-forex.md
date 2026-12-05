# Índice COT de los comerciales en divisas (Briese)

- **Fecha:** 5 dic 2026 · **Prioridad de la guía:** 3 (datos institucionales) y 4 (forex)
- **Fuente:** Briese (2008), *The Commitments of Traders Bible*; indicador «COT Index - Commercial Positioning» de TradingView (26 semanas, 75/25).
  Enlace: https://in.tradingview.com/script/vouxNO8g-COT-Index-Commercial-Positioning-Weekly/
- Mismas reglas que `2026-12-05-cot-comerciales-materias-primas.md`, en el mercado diario `forex` (EUR/USD, GBP/USD, USD/JPY, AUD/USD, USD/CHF, con carry), que admite cortos:
  índice ≥ 0,75 → comprado en la divisa; ≤ 0,25 → vendido; entre medias se mantiene.
- USD/JPY y USD/CHF van al revés que sus futuros (largo en futuros de yen = corto en USD/JPY): se invierte el índice.
- Solo investigación (Alpaca no opera divisas): una aprobada solo daría alertas. En forex se juzga por el Sharpe.

## Rejilla para la validación (FIJADA ANTES de ver resultados)
N ∈ {13, **26**, 52} semanas, umbrales 75/25.

## Resultado

### Cribado (2006-2017) · ❌ NO PASA
Sharpe −0,44 · −2,9 % anual · caída −39 % · correlación con lo que opera −0,02.
En divisas, seguir a los comerciales en sus extremos pierde dinero incluso con carry. No se valida.
