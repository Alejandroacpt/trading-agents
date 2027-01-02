# Tendencia por industrias (Zarattini y Antonacci 2024) · Acciones y ETFs del táctico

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
- **Mercado / familia**: táctico `acciones` (34 acciones y ETFs que opera el táctico, Alpaca desde 2020), familia `tendencia_industrias`
  (entrada 20, salida 40, k 2).
- **Correlación esperada**: alta (mismo universo que el momentum en vivo). La fuente es de industrias; aplicarla a acciones sueltas es una extensión.
- **Rejilla FIJADA antes de validar**: entrada ∈ {10, **20**, 40} con salida = 2 × entrada y k = 2.

## Resultado
**Cribado (2 ene 2027, oct-2020 a jun-2024): ✅ PASA** — Sharpe 1,24 · 19,2 % anual · caída máx. −19 % · 65 operaciones ·
correlación con lo que opera 0,73.

### Validación completa (validador táctico, test desde jul-2024) · ❌ RECHAZADA

| | Todo (oct-2020 a dic-2026) | Desarrollo (hasta jun-2024) | Test (jul-2024 a dic-2026) | SPY en el test |
|---|---|---|---|---|
| Rentabilidad anual | 10,0 % | 19,2 % | **−2,2 %** | 13,4 % |
| Sharpe | 0,75 | 1,24 | **−0,12** | 0,58 |
| Peor caída | −19 % | −19 % | −18 % | −19 % |
| Operaciones | 124 | 65 | 59 | — |

- Rejilla (Sharpe completo / test): entrada 10 0,54 / 0,05 · **entrada 20 0,75 / −0,12** · entrada 40 0,59 / −0,51.
  Robustez 100 %, walk-forward 0,69, costes x2 0,73, DSR 0,16 (294 pruebas).
- Falla: Sharpe en test, DSR y el listón del SPY. Por años: 2021 +22,9 % · 2022 −5,4 % · 2023 +37,1 % · 2024 +18,2 % ·
  2025 −5,4 % · 2026 −1,8 %.

**Lectura.** Muy buena hasta mediados de 2024 y sin ventaja desde entonces, justo cuando el momentum en vivo (correlación
0,73) sí ha funcionado. Con 5 posiciones y operaciones de ~86 días, la muestra es corta (124 operaciones): la buena racha de
2021-2023 puede ser casualidad del periodo. No se propone ni se repite con otros parámetros.
