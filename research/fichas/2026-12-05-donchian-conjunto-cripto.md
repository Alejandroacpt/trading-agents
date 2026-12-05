# Conjunto de canales de Donchian en cripto (Zarattini, Pagani y Barbon, 2025)

- **Fecha:** 5 dic 2026 (investigador semanal) · **Prioridad de la guía:** 2 (mejorar la parte cripto del estructural)
- **Fuente:** Zarattini, Pagani y Barbon (2025), *Catching Crypto Trends: A Tactical Approach for Bitcoin and Altcoins*, SSRN 5209907.
  Enlaces: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5209907 · resumen con las reglas: https://www.cxoadvisory.com/technical-trading/crypto-asset-trend-following-strategies/
- **Qué dice la fuente:** cartera de hasta 20 monedas líquidas, 2015–mar 2025, Sharpe > 1,5 neto y 18 % anual con costes del 0,10 %, alfa del 10,8 % anual frente a BTC. Sin prueba fuera de muestra (lo dicen los propios resúmenes).

## Reglas exactas (tal cual la fuente)
- Ventanas L ∈ {5, 10, 20, 30, 60, 90, 150, 250, 360} días.
- Para cada L: compra cuando el cierre diario supera el **máximo cierre** de los L días anteriores.
- Stop dinámico diario = máx(stop de ayer, punto medio entre el máximo y el mínimo cierre de esos L días); sale si el cierre cae por debajo.
- Señal del activo = media de las 9 ventanas (0 a 1). Solo largos.
- **Diferencia obligada:** la fuente dimensiona con objetivo de volatilidad del 25 % y apalancamiento hasta 2x; el sistema no se apalanca, así que se usa el reparto común de las familias diarias (inverso a la volatilidad, suma ≤ 100 %).

## Programación
- Familia diaria nueva `donchian_conjunto` (`src/research/familias.py`), mercado `cripto` (BTC, ETH, SOL de Yahoo). `laboratorio: False` (solo cribado).
- Cribado: `python3 scripts/cribar.py diario donchian_conjunto cripto` (solo datos antes de 2018: en la práctica BTC 2015-2017 y ETH desde nov-2017).

## Rejilla para la validación (FIJADA ANTES de ver resultados)
1. Ventanas cortas {5 … 150} (las 7 primeras)
2. **Las 9 de la fuente** (centro)
3. Ventanas largas {20 … 360} (las 7 últimas)

## Resultado

### Cribado (BTC 2015-2017 y ETH desde nov-2017) · ✅ PASA
Sharpe 2,49 · 243,6 % anual · caída −28 % · **correlación con lo que opera 0,92** (con la tendencia en cripto + control de
volatilidad: es casi la misma apuesta, no diversifica).

### Validación completa (validador diario, test desde 2018) · ✅ APROBADA (pasa todas las pruebas)

| | Conjunto de Donchian (fuente) | Estrategia cripto en vivo (`crypto_trend_vol`) | SPY |
|---|---|---|---|
| Test 2018-dic 2026: rentabilidad anual | **34,3 %** | 25,6 % | 13,6 % |
| Test: Sharpe | **1,04** | 0,93 | 0,63 |
| Peor caída (todo el periodo) | −39,1 % | −39,7 % | −34 % |
| Sharpe completo (2015-2026) | 1,44 | 1,28 | — |

- Rejilla (Sharpe completo / test): cortas 1,52 / 1,19 · **las 9 (fuente) 1,44 / 1,04** · largas 1,41 / 1,04. Robustez 100 %.
- Walk-forward 1,02 · costes x2 1,35 · DSR 0,98 · bate al SPY en el test (margen +0,29). Post-publicación: aún < 3 años (publicado en 2025), no se evalúa.
- Por años (conjunto / en vivo / SPY): 2018 −14 / −25 / −5 · 2019 +52 / +67 / +31 · 2020 +143 / +98 / +18 · 2021 +170 / +90 / +29 ·
  **2022 −22 / −24 / −18** · 2023 +73 / +52 / +26 · 2024 +41 / +34 / +25 · **2025 −9 / +7 / +18 · 2026 −6 / −3 / +8**.
  Últimos 12 meses: −7,4 % (en vivo −2,2 %).
- Correlación diaria con la estrategia en vivo: 0,89. Exposición media 40 % (en vivo 36 %). Rotación algo mayor (13,5 frente a 10,3 veces al año).
- Mezcla 50 % / 50 % con la estrategia en vivo (test 2018+): 30,3 % anual, Sharpe 1,12, caída −38,6 %.

**Lectura honesta.** Cumple el criterio del laboratorio para proponerla (aprobada, Sharpe de test mayor y caída no peor que
lo que opera en cripto), pero: (1) la ventaja viene sobre todo de 2020-2021 y 2023; en 2025-2026 lo hace peor que la
estrategia actual; (2) los autores diseñaron las reglas con datos hasta 2025, así que nuestro «test 2018+» no es
realmente fuera de muestra para ellos (lo dicen los propios resúmenes: sin prueba fuera de muestra); (3) con correlación
0,89 sería un **sustituto** de la estrategia cripto, no un diversificador. Sin reajustes. Se propone a Alejandro como
decisión sin prisa (hoy ambas estarían en liquidez: BTC, ETH y SOL por debajo de sus medias y de sus canales).
