# Ruptura de Londres del rango asiático (forex, 1 h)

- **Fecha:** 19 dic 2026 · **Prioridad de la guía:** 4 (forex intradía; se juzga por el Sharpe)
- **Fuente:** script de TradingView «London BreakOut Classic» (una de las estrategias de forex más repetidas en BabyPips y
  Forex Factory). Enlace: https://www.tradingview.com/script/Fh42LHOM-London-BreakOut-Classic
- **Reglas de la fuente:** rango asiático = máximo y mínimo de 00:00 a 07:00 UTC. Durante la sesión de Londres, la primera
  vela que cierra fuera del rango da la entrada en la apertura de la siguiente (compra por arriba, venta por abajo), una al día.
  Stop en la mitad del rango, objetivo 1:1, cierre forzoso a las 23:00.
- **Programación:** familia táctica nueva `ruptura_asiatica` (velas de 1 h, 10 pares de Dukascopy, largos y cortos, usa la
  nueva columna `objetivo` del simulador). Ventana de entradas 07:00-16:00 UTC (la fuente no da la hora exacta de fin de la
  sesión de Londres; se fija la habitual, 16:00). La fuente usa velas de 1-15 minutos; aquí, de 1 hora (las que hay).
- **Rejilla para la validación (FIJADA ANTES de ver resultados):** rr ∈ {0,5, **1,0**, 2,0}.

## Resultado

### Cribado (ene-2016 a jun-2024) · ❌ NO PASA
Sharpe −4,29 · −13,4 % anual · caída máx. −70 % · 15.562 operaciones · correlación con lo que opera −0,09.
**Sin costes tampoco hay ventaja:** Sharpe bruto −0,24 (−0,9 % anual), 49,5 % de aciertos (6.681 stops, 6.519 objetivos, 2.520
cierres a las 23:00). Los costes de casi 1.900 operaciones al año hacen el resto. No se valida.
