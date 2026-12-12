# Efecto cambio de mes con el S&P 500 x3 (UPRO)

- **Fuente de la regla**: la de `2026-12-12-cambio-de-mes-spy.md` (McConnell y Xu 2008; Quantified Strategies).
  La ejecución con ETF x3 es una decisión propia FIJADA HOY antes de ver resultados: el cambio de mes solo está
  invertido 1/3 del tiempo, así que con x1 no puede batir al SPY en rentabilidad; con x3 la exposición media es
  ≈ 1 (3 × 1/3), parecida a tener el índice, pero concentrada en los días de más rentabilidad esperada.
- **Reglas**: las mismas, con 100 % en SPYx3 (UPRO sintético desde 1993) en esos 7 días.
- **Mercado / familia**: `indices_apalancados`, `cambio_de_mes --param activo=SPYx3`.
- **Rejilla FIJADA antes de validar**: (días antes, días después) ∈ {(3, 2), **(4, 3)**, (5, 4)}, activo SPYx3.

## Resultado
**Cribado (12 dic 2026, 1993-01 a 2017-12): ❌ NO PASA** — Sharpe 0,54 · 13,1 % anual · caída máx. −66 % ·
correlación −0,00. Falla por la caída: peor tramo de may-1998 a dic-2002 (los cambios de mes del mercado bajista 2000-02, por tres).
