# Efecto cambio de mes en el S&P 500

- **Fuentes**: McConnell y Xu (2008), *Equity Returns at the Turn of the Month*, Financial Analysts Journal 64(2)
  (https://papers.ssrn.com/sol3/papers.cfm?abstract_id=917884); Lakonishok y Smidt (1988); Quantified Strategies,
  *Turn of the Month Strategy* (https://quantifiedstrategies.substack.com/p/turn-of-the-month-strategy): invertido
  solo los 4 últimos días hábiles del mes y los 3 primeros del siguiente; S&P 500 desde 1960 ≈ 7 % anual
  (frente a 7,5 % comprar y mantener) estando invertido un 33 % del tiempo, caída máx. ≈ 27 % (frente a 56 %).
  Quantpedia: https://quantpedia.com/strategies/turn-of-the-month-in-equity-indexes
- **Reglas**: 100 % en SPY para ganar la rentabilidad de los 4 últimos días hábiles de cada mes y de los 3 primeros
  del siguiente (compra al cierre del 5.º día hábil antes de fin de mes, venta al cierre del 3.er día hábil);
  el resto del tiempo, liquidez. El calendario se conoce de antemano.
- **Mercado / familia**: `indices_apalancados`, `cambio_de_mes` (activo SPY).
- **Correlación esperada**: baja con la cripto; 1/3 del tiempo en el índice.
- **Rejilla FIJADA antes de validar**: (días antes, días después) ∈ {(3, 2), **(4, 3)**, (5, 4)}.
- Sin apalancamiento no puede ganar más que el SPY; solo podría pasar el listón por Sharpe (+0,2). Se criba
  igualmente con los parámetros de la fuente, y en paralelo la versión x3 (ficha aparte).

## Resultado
**Cribado (12 dic 2026, 1993-01 a 2017-12): ❌ NO PASA** — Sharpe 0,47 · 4,7 % anual · caída máx. −25 % ·
correlación −0,00. Falla por Sharpe (< 0,5). Coherente con la fuente (rinde menos que el índice estando
invertido un tercio del tiempo), pero con menos ventaja que en 1960-2017.
