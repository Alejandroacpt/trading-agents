# Momentum temporal semanal en cripto (Liu y Tsyvinski)

- **Fecha:** 19 dic 2026 · **Prioridad de la guía:** 2 (mejorar la parte cripto; la tendencia en cripto «pierde fuelle» en el radar)
- **Fuente:** Liu y Tsyvinski (2021), *Risks and Returns of Cryptocurrency*, Review of Financial Studies 34(6); NBER w24877.
  Enlace: https://www.nber.org/papers/w24877
- **Qué dice la fuente:** el rendimiento de una semana de Bitcoin predice el de las 1-4 semanas siguientes (el quintil
  de semanas más alcistas rinde un 11,2 % la semana siguiente frente al 2,6 % del quintil más bajista).
- **Reglas programadas (tal cual la fuente, versión más simple):** cada domingo (cierre de la semana), comprado la semana
  siguiente si el rendimiento de los últimos **7 días** es positivo; si no, liquidez. Solo compras.
  Mercado `cripto` (BTC, ETH, SOL; reparto por volatilidad como el resto de familias).
- **Familia nueva:** `momentum_semanal` (`src/research/familias.py`), `dias=7`.
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** dias ∈ {4, **7**, 14}.

## Resultado

### Cribado (sep-2014 a dic-2017) · ❌ NO PASA (solo por la caída)
Sharpe 1,80 · 138,6 % anual · caída máx. **−42 %** (límite del cribado: −35 %) · correlación con lo que opera **0,71**.

**Lectura.** Tiene ventaja clara en el periodo de desarrollo, pero cae más de lo que admite el cribado y se parece mucho a la
tendencia en cripto que ya opera (0,71): sería casi un sustituto, no diversificación. No se valida ni se reajusta.
