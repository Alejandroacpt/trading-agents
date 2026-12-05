# Supertrend (ATR 10 × 3) en cripto, velas de 4 h

- **Fecha:** 5 dic 2026 · **Prioridad de la guía:** 1 (cripto en velas de 4 h, a favor de la tendencia)
- **Fuente:** indicador Supertrend (Olivier Seban) con los parámetros por defecto de TradingView (ATR de Wilder de 10 velas, multiplicador 3) y su estrategia incorporada «Supertrend Strategy».
  Enlace: https://www.tradingview.com/script/r6dAP7yi-SuperTrend/ (script público de KivancOzbilgic: ATR 10, multiplicador 3)
- **Reglas exactas:** bandas = (máximo + mínimo)/2 ± 3 × ATR(10); la banda inferior solo sube y la superior solo baja mientras dura la tendencia. Compra cuando la tendencia gira al alza (cierre por encima de la banda superior); vende cuando gira a la baja (cierre por debajo de la inferior). Solo compras (Alpaca no permite cortos en cripto). Stop inicial = distancia a la banda inferior.
- **Programación:** familia táctica nueva `supertrend` (`"velas": "4h"`), mercado `cripto` (8 monedas). `laboratorio: False`.
- Cribado: ene-2021 a jun-2024.

## Rejilla para la validación (FIJADA ANTES de ver resultados)
periodo 10, multiplicador ∈ {2, **3**, 4}.

## Resultado

### Cribado (ene-2021 a jun-2024) · ❌ NO PASA
Sharpe 0,44 · 10,0 % anual · caída −55 % · 432 operaciones · correlación 0,18.
Falla Sharpe (< 0,5) y caída. Mismo patrón que las demás tendencias de 4 h en cripto (momentum, ruptura): algo de
ventaja, pero con caídas que la hacen inviable. No se valida.
