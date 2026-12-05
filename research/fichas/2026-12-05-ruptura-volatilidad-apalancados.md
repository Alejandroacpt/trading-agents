# Ruptura de volatilidad de Larry Williams en ETFs x3 e inversos

- **Fecha:** 5 dic 2026 · **Prioridad de la guía:** 1 (ETFs apalancados) y estrategias que ganen en caídas (los inversos también pueden romper al alza)
- **Fuente:** Larry Williams (1999), *Long-Term Secrets to Short-Term Trading* (la versión original era sobre futuros del S&P 500).
  Enlace: https://in.tradingview.com/script/ZHInQrDP-Larry-Williams-Volatility-Breakout-Jayadev-Rana/
- **Reglas:** las de `2026-12-05-ruptura-volatilidad-cripto.md` con la sesión de bolsa como día: nivel = apertura de la sesión + 0,5 × rango de la sesión anterior; compra con el primer cierre horario por encima; vende en la apertura de la sesión siguiente (compatible con la norma PDT: nunca se cierra el mismo día). Stop en la apertura de la sesión.
- **Mercado:** `apalancados` = TQQQ, UPRO, SOXL, TECL, TNA, SH, PSQ, SQQQ, SPXU (velas de 1 hora, costes y PDT de acciones). Ver nota: el 5 dic se fijó esta lista en el código porque `config/investigacion.yaml` ya contenía otros activos (ETFs chinos, ADRs, índices mundiales).
- Cribado: jul-2020 a jun-2024.

## Rejilla para la validación (FIJADA ANTES de ver resultados)
k ∈ {0,3, **0,5**, 0,7}.

## Resultado

### Cribado (sep-2020 a jun-2024) · ✅ PASA
Sharpe 1,35 · 41,4 % anual · caída −20 % · 2.433 operaciones · correlación con lo que opera 0,19.

### Validación completa (validador táctico, test desde jul-2024) · ❌ RECHAZADA

| | Desarrollo 2020-jun 2024 | Test jul 2024-dic 2026 | SPY en el test |
|---|---|---|---|
| Rentabilidad anual | 41,4 % | **−15,4 %** | 14,0 % |
| Sharpe | 1,35 | −0,36 | 0,62 |
| Peor caída | −20 % | −41 % | −19 % |
| Operaciones | 2.433 | 1.619 | — |

- Rejilla (Sharpe completo / test): k=0,3 0,44 / −0,38 · **k=0,5 0,64 / −0,36** · k=0,7 0,72 / −0,01.
- Falla Sharpe en test, walk-forward (0,04), costes x2 (0,11), DSR (0,11), caída (−41 %) y listón del SPY.
- Por años: 2020 +28,7 % · 2021 +9,5 % · **2022 +111 %** · 2023 +13,5 % · 2024 +3,8 % · 2025 −3,3 % · 2026 −27 %.
- **Qué falla:** casi todo el resultado del desarrollo es 2022 (año muy volátil en el que los inversos rompían al alza a
  diario). Fuera de ese régimen, con ~650 operaciones al año, el coste y los huecos nocturnos se lo comen. El cribado fue un
  falso positivo; para eso está la validación. Sin reajustes; no se propone.
