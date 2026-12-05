# Ruptura de volatilidad de Larry Williams en cripto

- **Fecha:** 5 dic 2026 · **Prioridad de la guía:** 1 (cripto) · poco relacionada con el momentum en acciones
- **Fuente:** Larry Williams (1999), *Long-Term Secrets to Short-Term Trading* (Wiley); versión cripto muy difundida en GitHub y TradingView (k = 0,5, venta en la apertura del día siguiente).
  Enlaces: https://in.tradingview.com/script/ZHInQrDP-Larry-Williams-Volatility-Breakout-Jayadev-Rana/ · https://in.tradingview.com/script/vzWeDyXd-Volatility-Breakout-Strategy
- **Reglas exactas:** nivel de compra del día = apertura del día (00:00 UTC) + k × (máximo − mínimo del día anterior), k = 0,5. Compra la primera vez que una vela de 1 hora cierra por encima del nivel (se ejecuta en la apertura de la siguiente); vende en la apertura del día siguiente. Una entrada al día como mucho.
- **Stop:** la fuente no usa stop intradía; el simulador exige uno, así que se pone en la apertura del día (si vuelve ahí, la ruptura ha fallado).
- **Programación:** familia táctica nueva `ruptura_volatilidad` (velas de 1 hora), mercado `cripto` (8 monedas, costes 0,25 % por lado). `laboratorio: False`.
- Cribado: ene-2021 a jun-2024.

## Rejilla para la validación (FIJADA ANTES de ver resultados)
k ∈ {0,3, **0,5**, 0,7}.

## Resultado

### Cribado (ene-2021 a jun-2024) · ❌ NO PASA
Sharpe −1,82 · −49,7 % anual · caída −93 % · 2.335 operaciones · correlación 0,13.
Con un 0,25 % de coste por lado y una operación casi diaria por moneda, los costes se comen cualquier ventaja (igual que el
resto de familias de 1 hora en cripto). No se valida.
