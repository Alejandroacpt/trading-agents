# Índice COT de los comerciales en materias primas (Briese)

- **Fecha:** 5 dic 2026 · **Prioridad de la guía:** 3 (datos institucionales ya descargados) + diversificación
- **Fuente:** Stephen Briese (2008), *The Commitments of Traders Bible* (Wiley); parámetros del indicador público «COT Index - Commercial Positioning» de TradingView (26 semanas, umbrales 75/25).
  Enlaces: https://in.tradingview.com/script/vouxNO8g-COT-Index-Commercial-Positioning-Weekly/ · https://www.tradingview.com/script/MtGyb00L/
- **Idea:** los comerciales (productores y consumidores que cubren su riesgo) compran cuando el precio está bajo y venden cuando está alto. Cuando su posición neta toca un extremo de los últimos meses, el precio suele girar a su favor.

## Reglas exactas
- Índice COT = (neto comerciales − mínimo de N semanas) / (máximo − mínimo), de 0 a 1. N = 26 semanas.
- Comprado cuando el índice ≥ 0,75; fuera cuando ≤ 0,25; entre medias se mantiene la posición.
- El informe (martes) se usa desde el sábado siguiente (la CFTC lo publica el viernes por la tarde) y el motor ejecuta al cierre del día siguiente a la señal.
- Activos con COT: GLD (oro), SLV (plata), USO (petróleo WTI). DBC no tiene COT y no se opera. Reparto inverso a la volatilidad (común).

## Programación
- Familia diaria nueva `cot_comerciales` (`src/research/familias.py`), datos `data/institucional/cot.csv` (desde 2006). `laboratorio: False`.
- Cribado con datos 2006-2017.

## Rejilla para la validación (FIJADA ANTES de ver resultados)
N ∈ {13, **26**, 52} semanas, umbrales 75/25.

## Resultado

### Cribado (2006-2017) · ❌ NO PASA
Sharpe 0,20 · 2,4 % anual · caída −45 % · correlación con lo que opera 0,03.
Falla Sharpe (< 0,5) y caída (peor que −35 %). Diversificaría (correlación casi nula), pero no tiene ventaja suficiente:
en oro, plata y petróleo, comprar cuando los comerciales están en su extremo alcista de 26 semanas no compensa las caídas.
No se valida ni se prueba con otros parámetros.
