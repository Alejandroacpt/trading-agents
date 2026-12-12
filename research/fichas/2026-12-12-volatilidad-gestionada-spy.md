# S&P 500 gestionado por volatilidad (Moreira y Muir), hasta x1,5

- **Fuente**: Moreira y Muir (2017), *Volatility-Managed Portfolios*, Journal of Finance 72(4); NBER w22208
  (https://www.nber.org/papers/w22208, PDF publicado: https://amoreira2.github.io/alan-moreira.github.io/VolPortfolios_published.pdf).
  En el mercado de EEUU: Sharpe 0,51-0,53 frente a 0,42 de comprar y mantener; con tope de apalancamiento 1,5
  (min(c/RV, 1,5)) el Sharpe no cambia (0,53) y el alfa es del 3,1 % anual.
- **Reglas (tal cual la fuente)**: cada fin de mes, exposición al índice para el mes siguiente = c / varianza
  realizada del mes (suma de rentabilidades diarias al cuadrado), con tope 1,5.
- **Única adaptación (para no mirar el futuro)**: la fuente elige c con toda la muestra; aquí c = varianza mensual
  media hasta ese mes (exposición 1 con la volatilidad normal). Exposición > 1 = parte en SPY y parte en el x2
  sintético (SPY (2 − e) + SPYx2 (e − 1)), así nunca se pasa del 100 % del capital.
- **Mercado / familia**: `indices_apalancados`, `volatilidad_gestionada`.
- **Rejilla FIJADA antes de validar**: tope ∈ {1,0, **1,5**, 2,0}.

## Resultado
**Cribado (12 dic 2026, 1993-12 a 2017-12): ❌ NO PASA** — Sharpe 0,61 · 9,4 % anual · caída máx. −48 % ·
correlación −0,02. Referencia: SPY comprar y mantener en el mismo periodo (1993-2017): 9,6 % anual, Sharpe 0,59, caída −55 %. Sube algo el Sharpe (como dice la fuente), pero no la rentabilidad, y la caída de 2008
es del −48 % (sep-2000 a mar-2003: en el mercado bajista 2000-02 la volatilidad no fue extrema y la exposición
siguió cerca de 1). Falla por la caída.
