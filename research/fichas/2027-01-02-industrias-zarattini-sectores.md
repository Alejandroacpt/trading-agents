# Tendencia por industrias (Zarattini y Antonacci 2024) · ETFs sectoriales

- **Fuente**: Zarattini y Antonacci (2024), *A Century of Profitable Industry Trends*, SSRN 4857230
  (https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4857230; resumen de los autores:
  https://concretumgroup.com/a-century-of-profitable-industry-trends/; reglas resumidas por CXO Advisory:
  https://www.cxoadvisory.com/technical-trading/industry-trend-following-over-the-long-run/ y réplica en arXiv 2412.14361:
  https://arxiv.org/html/2412.14361v1). 48 carteras de industrias de EEUU 1926-2024: 18,5 % anual, Sharpe 1,46
  (mercado 9,7 %, 0,63); comprobación con 31 ETFs sectoriales de SSGA.
- **Reglas (velas diarias, solo compras)**:
  - Banda superior = la menor de: máximo cierre de 20 días (Donchian) y EMA de 20 días + 2 × rango diario medio de
    20 días (Keltner). Compra cuando el cierre del día llega a la banda superior del día anterior.
  - Stop que solo sube = el mayor de: mínimo cierre de 40 días y EMA de 40 días − 2 × rango medio de 40 días.
    Venta cuando el cierre del día cae al stop o por debajo.
  - Orden al cierre del día → se ejecuta en la apertura siguiente (última vela de media sesión).
  - Tamaño: el del sistema (1,5 % de riesgo con la distancia al stop, máx. 25 % por posición, 5 posiciones).
    La fuente reparte por paridad de volatilidad con hasta 200 % de exposición: aquí no se apalanca.
- **Mercado / familia**: táctico `sectores` (11 ETFs SPDR, Alpaca desde 2020), familia `tendencia_industrias`
  (entrada 20, salida 40, k 2).
- **Correlación esperada**: alta con el momentum táctico en vivo (mismo universo de ETFs de EEUU, tendencia).
- **Rejilla FIJADA antes de validar**: entrada ∈ {10, **20**, 40} con salida = 2 × entrada y k = 2.

## Resultado
**Cribado (2 ene 2027, oct-2020 a jun-2024): ✅ PASA** — Sharpe 0,63 · 7,0 % anual · caída máx. −15 % · 65 operaciones ·
correlación con lo que opera 0,68.

**Sin validar esta semana** (las 3 validaciones se usaron en la candidata del radar y en las dos ideas con más rentabilidad).
Queda pendiente para la semana del 4-10 ene con la rejilla ya fijada arriba. Ojo: la misma familia en acciones se hundió en el
test (ficha `2027-01-02-industrias-zarattini-acciones.md`), y con un 7 % anual en el desarrollo es difícil que bata al SPY.
