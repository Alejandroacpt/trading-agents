# Rotación sectorial por momentum (Faber, 2010)

- **Fecha:** 5 dic 2026 · **Prioridad de la guía:** 1 (rotación de momentum entre sectores)
- **Fuente:** Faber (2010), *Relative Strength Strategies for Investing*, SSRN 1585517; versión con los SPDR sectoriales de StockCharts ChartSchool.
  Enlaces: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1585517 · https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/fabers-sector-rotation-trading-strategy
- **Reglas de la fuente (versión base):** cada mes se ordenan los sectores por su rendimiento de **3 meses** y se compran los **3 mejores** a partes iguales; se vende el que sale del top 3. (StockCharts añade un filtro de SPY sobre su media de 10 meses como «retoque»; no es la versión base del paper y no se usa.)

## Programación
- Familia táctica existente `momentum_transversal` con un parámetro nuevo `frecuencia="M"` (rebalanceo en la primera vela de cada mes).
- Mercado de investigación nuevo `sectores`: los 11 SPDR sectoriales (XLK, XLF, XLE, XLV, XLI, XLY, XLP, XLU, XLB, XLRE, XLC), velas de media sesión, costes y norma PDT de acciones.
- Parámetros: `velas=126` (126 medias sesiones = 63 sesiones ≈ 3 meses), `mejores=3`, `frecuencia=M`.
- Diferencias obligadas por el simulador: tamaño por riesgo (1,5 % por operación con stop 3 ATR, tope de peso por posición) en vez de un tercio exacto, y stop de protección.
- Cribado: datos de jul-2020 a jun-2024.

## Rejilla para la validación (FIJADA ANTES de ver resultados)
velas ∈ {42 (1 mes), **126 (3 meses)**, 252 (6 meses)}, mejores = 3, frecuencia mensual.

## Resultado

### Cribado (oct-2020 a jun-2024) · ✅ PASA
Sharpe 1,09 · 12,8 % anual · caída −11 % · 69 operaciones · correlación con lo que opera 0,66.

### Validación completa (validador táctico, test desde jul-2024) · 🟡 OBSERVACIÓN (falla solo el Sharpe deflactado)

| | Desarrollo 2020-jun 2024 | Test jul 2024-dic 2026 | SPY en el test |
|---|---|---|---|
| Rentabilidad anual | 12,8 % | **9,0 %** | 14,0 % |
| Sharpe | 1,09 | 0,95 | 0,62 |
| Peor caída | −11 % | −9 % | −19 % |
| Operaciones | 69 | 40 (109 en total) | — |

- Rejilla (Sharpe completo / test): 1 mes 0,99 / 0,96 · **3 meses (fuente) 1,03 / 0,95** · 6 meses 0,64 / 0,62. Robustez 100 %.
- Walk-forward 1,01 · costes x2 0,99 · DSR 0,39 (falla) · «bate al SPY» por Sharpe (0,95 frente a 0,62 + 0,2), **no por rentabilidad**.
- Por años: 2020 (desde oct) +7,8 % · 2021 +20,8 % · **2022 +2,7 %** (SPY −18 %) · 2023 +13,5 % · 2024 +8,6 % · 2025 +5,8 % · 2026 +9,9 %.

**Lectura.** Estrategia tranquila y robusta (caídas de un dígito, aguantó 2022), pero rinde menos que el SPY: en la
fase agresiva no sirve (la guía descarta ideas con mucho Sharpe y poca rentabilidad). Correlación 0,66 con el momentum en
vivo: diversifica poco. No se propone. Interesante para cuando la cartera pase de la fase agresiva.
