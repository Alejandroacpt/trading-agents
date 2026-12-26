# «Double 7s» de Connors con el Nasdaq x3 (diario)

- **Fecha:** 26 dic 2026 · **Prioridad de la guía:** 1 (táctico agresivo que bata al SPY) y diversificar
- **Fuente y reglas:** las mismas que `2026-12-26-double-7s-spy.md` (Connors y Alvarez 2009, cap. 10), con la señal en el
  QQQ y la posición en su ETF x3 sintético (`QQQx3`, como TQQQ). Versión agresiva: la estrategia solo está dentro ~28 % del
  tiempo, en retrocesos cortos dentro de una tendencia alcista, así que el x3 no se lleva las caídas largas de 2000-02 y 2008
  (el filtro de la media de 200 lo saca) que tumbaron a las rotaciones apalancadas del 12 dic.
  Enlace: https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/
- **Mercado:** `indices_apalancados`, familia `extremos_n_dias` (`senal=QQQ`, `activo=QQQx3`, `dias=7`, `media=200`).
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** dias ∈ {5, **7**, 10}, media 200, señal QQQ, activo QQQx3.

## Resultado

### Cribado (dic-1999 a dic-2017) · ❌ NO PASA
Sharpe 0,31 · 4,1 % anual · **caída máx. −89 %** · correlación con lo que opera −0,01.

**Lectura.** La regla no tiene stop y solo sale con un máximo de 7 días: en un desplome largo (2000-02, 2008) entra en un
mínimo con el QQQ todavía sobre su media de 200 días y se queda dentro mientras el índice sigue cayendo, sin rebote que la
saque. Con un x3 eso es la ruina. Confirma la lección del 12 dic: sin stop, el x3 no perdona. No se valida.
