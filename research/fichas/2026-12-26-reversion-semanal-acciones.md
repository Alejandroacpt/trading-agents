# Reversión semanal: comprar las acciones que más han caído en la semana (media sesión)

- **Fecha:** 26 dic 2026 · **Prioridad de la guía:** diversificar (lo contrario del momentum que opera)
- **Fuente:** Lehmann (1990), *Fads, Martingales, and Market Efficiency*, QJE 105(1); Jegadeesh (1990), *Evidence of
  Predictable Behavior of Security Returns*, JF 45(3). Versión de la biblioteca de Quantpedia/QuantConnect («Short Term
  Reversal Strategy in Stocks»): cada semana, entre las acciones grandes de EEUU, comprar el decil con peor rendimiento de la
  semana anterior (la versión académica además vende el mejor decil; aquí solo compras).
  Enlaces: https://www.jstor.org/stable/2937616 · https://www.quantconnect.com/research/15311/short-term-reversal-strategy-in-stocks/p1
- **Reglas:** universo táctico `acciones` (34 símbolos: grandes empresas de EEUU, índices y sectores). En la primera vela de
  cada semana se ordenan por su rendimiento de las 10 últimas velas de media sesión (= 1 semana) y se compran las 3 peores
  (≈ el decil); se vende la que deja de estar entre las 3 peores en el siguiente rebalanceo. Stop 3 ATR(14) de la familia.
- **Mercado:** `acciones`, familia `momentum_transversal` con el parámetro nuevo `orden=peores` (`velas=10`, `mejores=3`,
  `frecuencia=W`).
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** velas ∈ {5, **10**, 20}, 3 activos, semanal.

## Resultado

> **Aviso de datos (26 dic).** El primer cribado y la primera validación salieron con los datos horarios de acciones
> mezclados (velas de Yahoo a las :30 metidas el 12 dic: ver el aviso del investigador). Se repitieron con los datos limpios;
> los números de abajo son los buenos. La fila del cribado se reemplazó (misma idea y parámetros) y las pruebas del registro
> cuentan las dos tandas.

### Cribado (oct-2020 a jun-2024) · ✅ PASA
Sharpe 0,82 · 12,4 % anual · caída máx. −22 % · 527 operaciones · correlación con lo que opera 0,46.

### Validación completa (validador táctico, test desde jul-2024) · 🟡 OBSERVACIÓN (no se propone: no bate al SPY)

| | Todo (oct-2020 a dic-2026) | Test jul-2024 a dic-2026 | SPY en el test |
|---|---|---|---|
| Rentabilidad anual | 10,8 % | **8,5 %** | 14,5 % |
| Sharpe | 0,73 | 0,61 | 0,64 |
| Peor caída | −22 % | −17 % | −19 % |
| Operaciones | 885 | 358 | — |

- Rejilla (Sharpe completo / test): velas 5 0,30 / 0,07 · **velas 10 0,73 / 0,61** · velas 20 0,85 / 0,84. Robustez 67 % (justo).
- Walk-forward 1,09 · costes x2 0,53 · DSR 0,15 (listón por suerte: Sharpe 1,16).
- Falla: DSR y el listón del SPY (8,5 % frente a 14,5 %; Sharpe 0,61 frente a 0,64, no le saca 0,2).
- Por años: 2020 +14,5 % · 2021 +13,1 % · 2022 −15,2 % · 2023 +22,3 % · 2024 +13,4 % · 2025 +16,4 % · 2026 +6,2 %.
- 701 salidas por señal y 184 por stop.

**Lectura.** Es la idea más sólida de la semana (pasa 7 de 9 pruebas y aguanta el doble de costes), pero en el test rinde
menos que comprar el SPY y la correlación con el momentum que opera (0,46) es moderada: diversifica algo, no mucho. Con el
listón de la fase agresiva no se propone. Si algún día se busca un complemento de menos riesgo para el táctico, es la primera
candidata a revisar; no se prueba ahora con otros parámetros (la variante de 20 velas sale mejor en test, pero elegirla a la
vista sería ajustar).
