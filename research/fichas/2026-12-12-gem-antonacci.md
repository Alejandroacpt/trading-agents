# Momentum dual GEM (Antonacci)

- **Fuente**: Antonacci (2014), *Dual Momentum Investing* (McGraw-Hill); Antonacci (2012), *Risk Premia
  Harvesting Through Dual Momentum*, SSRN 2042750 (https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2042750).
  Resumen de reglas: https://freefloat.substack.com/p/global-equities-momentum
- **Reglas (tal cual la fuente)**: cada fin de mes, rendimiento de 12 meses de EEUU (SPY). Si supera al de las
  letras del Tesoro (momentum absoluto) → 100 % en el mejor de EEUU e internacional por rendimiento de 12 meses
  (momentum relativo). Si no → 100 % en bonos agregados.
- **Adaptación a los datos que hay** (como en VAA-G4): internacional = VGK (en lugar de ACWI ex-US / EFA);
  bonos = IEF (en lugar de AGG); letras = tipo a 3 meses de EEUU (FRED) acumulado en 12 meses.
- **Mercado / familia**: `multiactivo`, `momentum_dual`.
- **Rejilla FIJADA antes de validar**: meses ∈ {6, **12**, 18}.
- Ojo: VAA-G4 (misma familia de ideas, mismo mercado) se rechazó el 28 nov por rendir poco en 2018-26.

## Resultado
**Cribado (12 dic 2026, 2006-03 a 2017-12): ❌ NO PASA** — Sharpe 0,47 · 6,8 % anual · caída máx. −24 % ·
correlación −0,02. Falla por Sharpe (< 0,5). Como VAA-G4, protege en caídas pero rinde poco frente al SPY.
