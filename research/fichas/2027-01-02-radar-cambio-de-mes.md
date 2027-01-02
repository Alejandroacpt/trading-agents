# Radar 1 ene 2027 · candidata «Efecto cambio de mes» (SPY, índices apalancados)

- **Por qué se valida**: el radar del 1 ene la marcó como candidata (12 meses +13,0 %, Sharpe 1,18, frente al +7,3 % del SPY).
  Es de un mercado de investigación (`indices_apalancados`, `laboratorio: False`), así que el laboratorio semanal no la valida:
  validación completa con su rejilla de siempre {(3, 2), **(4, 3)**, (5, 4)} (guía, paso 0). Ficha original:
  `2026-12-12-cambio-de-mes-spy.md` (no pasó el cribado: Sharpe 0,47).

## Validación completa (2 ene 2027, validador diario, test desde 2018) · ❌ RECHAZADA

| | Todo (1993-2026) | Desarrollo (hasta 2017) | Test 2018-2026 | SPY en el test |
|---|---|---|---|---|
| Rentabilidad anual | 5,2 % | 4,7 % | **6,7 %** | 13,4 % |
| Sharpe | 0,46 | 0,47 | 0,43 | 0,62 |
| Peor caída | −25 % | −25 % | −15 % | −34 % |

- Rejilla (Sharpe completo / test): (3, 2) 0,26 / 0,19 · **(4, 3) 0,46 / 0,43** · (5, 4) 0,45 / 0,50.
  Walk-forward 0,39 · costes x2 0,23 · post-publicación (2008+) 0,52 · DSR 0,41 (287 pruebas).
- Falla: Sharpe con costes x2, DSR y el listón del SPY (6,7 % frente a 13,4 %).
- Por años en el test: 2018 +5,9 % · 2019 +5,9 % · 2020 +25,5 % · 2021 −2,9 % · 2022 −0,1 % · 2023 +15,7 % · 2024 −4,0 % ·
  2025 +4,5 % · 2026 +13,0 %.

**Lectura.** El buen año 2026 es el que la ha puesto en el radar, pero a largo plazo rinde la mitad que el SPY estando invertida
un tercio del tiempo. No se propone.
