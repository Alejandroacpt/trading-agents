# «Double 7s» de Connors en el SPY (diario)

- **Fecha:** 26 dic 2026 · **Prioridad de la guía:** diversificar (reversión a la media, poco parecida al momentum que opera)
- **Fuente:** Connors y Alvarez (2009), *Short Term Trading Strategies That Work*, cap. 10 «Double 7s». Re-test de
  StrategyQuant en el SPY (1993-2026, sin costes): Sharpe 0,85, caída máx. −12,5 %, exposición ~28 %, 333 operaciones.
  Enlaces: https://c.mql5.com/forextsd/forum/56/sttstw_chap10.pdf ·
  https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/
- **Reglas exactas (tal cual la fuente):** diario. Entrada: cierre del SPY por encima de su media de 200 días y cierre igual
  o menor que el mínimo de los 7 últimos cierres (incluido el de hoy). Salida: cierre igual o mayor que el máximo de los 7
  últimos cierres. Sin stop ni salida por tiempo. 100 % del capital dentro; fuera, liquidez.
- **Diferencia con la fuente:** la fuente compra al mismo cierre de la señal; el motor ejecuta al cierre siguiente (el sistema
  decide con los cierres del día). Es lo que se podría operar de verdad.
- **Mercado:** `indices_apalancados`, familia nueva `extremos_n_dias` (`senal=SPY`, `activo=SPY`, `dias=7`, `media=200`).
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** dias ∈ {5, **7**, 10}, media 200.

## Resultado

### Cribado (nov-1993 a dic-2017) · ✅ PASA
Sharpe 0,82 · 7,8 % anual · caída máx. −18 % · correlación con lo que opera 0,01 (diversifica de verdad).

### Validación completa (validador diario, test desde 2018) · ❌ RECHAZADA

| | Todo (1993-2026) | Desarrollo (hasta 2017) | Test 2018-2026 | SPY en el test |
|---|---|---|---|---|
| Rentabilidad anual | 6,9 % | 7,8 % | **4,3 %** | 13,7 % |
| Sharpe | 0,64 | 0,82 | **0,21** | 0,64 |
| Peor caída | −18 % | −18 % | −13 % | −34 % |
| Operaciones | 332 | 246 | 86 | — |

- Rejilla (Sharpe completo / test): dias 5 0,55 / 0,37 · **dias 7 0,64 / 0,21** · dias 10 0,49 / 0,24. Robustez 100 %.
- Walk-forward 0,50 · costes x2 0,44 · post-publicación (2009+) 0,42 · DSR 0,79 (284 pruebas).
- Falla: Sharpe en test (0,21 < 0,4), DSR y el listón del SPY (4,3 % frente a 13,7 %).
- Por años en el test: 2018 −5,8 % · 2019 +6,8 % · 2020 −0,8 % · 2021 +17,7 % · 2022 −9,4 % · 2023 +6,8 % · 2024 +8,5 % ·
  2025 +12,5 % · 2026 +5,0 %.

**Lectura.** Es lo que se esperaba de una reversión con el índice: poca caída y casi ninguna relación con el momentum, pero
rinde la tercera parte que el SPY y desde 2018 el Sharpe se hunde (la versión con ejecución al cierre siguiente pierde parte
del rebote del primer día). No sirve en la fase agresiva. No repetir con otros parámetros.
