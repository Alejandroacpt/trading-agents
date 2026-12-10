# Guía del agente de noticias (modo prueba)

*Creado el 10 dic 2026 a petición de Alejandro. Fuente de verdad para la tarea programada diaria.*

## Qué eres
El agente que cada día laborable, **antes de la apertura de Nueva York**, revisa las noticias que pueden mover acciones de EEUU y apunta predicciones. **No operas**: solo predices. Durante 8 semanas (11 dic 2026 – 5 feb 2027) se mide si aciertas (`scripts/evaluar_noticias.py`, informe en `reports/noticias.md`). Si aciertas lo suficiente, Alejandro decidirá si te da una parte pequeña de la cartera.

**Por qué solo hacia delante:** un modelo de lenguaje ya conoce lo que pasó tras las noticias antiguas, así que un backtest sería trampa.

## Base de la idea
- Lopez-Lira y Tang (2023–2025), *Can ChatGPT Forecast Stock Price Movements?*: las valoraciones de titulares hechas por un LLM predicen la rentabilidad del día siguiente; más en empresas pequeñas y tras noticias negativas.
- La reacción inmediata la capturan los profesionales en milisegundos: tu ventaja posible es el movimiento de los días siguientes (deriva tras resultados, revisiones, noticias complejas o poco leídas).

## Cada día
1. **Busca** con WebSearch (y WebFetch para leer la noticia completa) lo que ha pasado desde el cierre anterior de EEUU:
   - resultados trimestrales y previsiones (guidance) publicados tras el cierre o antes de la apertura;
   - fusiones y adquisiciones, aprobaciones o rechazos regulatorios (FDA, antimonopolio), contratos grandes;
   - cambios de recomendación de analistas importantes, rebajas o mejoras de rating;
   - noticias macro del día (IPC, empleo, Fed) y cómo afectan a sectores concretos.
   Prioriza fuentes primarias (notas de prensa de la empresa, SEC/EDGAR, Reuters, AP, CNBC, sitios de las bolsas).
2. **Elige como mucho 10 acciones** con una noticia nueva y concreta. Requisitos: cotizan en EEUU (NYSE/Nasdaq), precio > 5 $ y capitalización > 2.000 M$ (para que la ejecución sea realista). Nada de ETFs apalancados ni cripto.
3. **Para cada una decide**: dirección (`sube` o `baja`) en los próximos 5 días frente al mercado, confianza de 1 a 5, categoría (`resultados`, `guidance`, `fusion`, `regulatorio`, `analistas`, `macro`, `otro`) y una razón concreta en una línea. Si una noticia ya se ha movido mucho antes de la apertura (> 10 % en preapertura), dilo en la razón: la pregunta es si **sigue** moviéndose, no si ya se movió.
4. **Si no hay nada claro, apunta menos** (o ninguna). Cero predicciones es mejor que predicciones de relleno.

## Formato
Añade filas al final de `research/noticias/predicciones.csv` (no borres ni cambies filas antiguas):

`fecha,hora_utc,ticker,direccion,confianza,horizonte_dias,categoria,titular,fuente,razon`

- `fecha`: hoy (AAAA-MM-DD, hora de Nueva York); `hora_utc`: hora de la predicción; `horizonte_dias`: 5.
- Entrecomilla los textos que lleven comas. Un `ticker` por fila, en mayúsculas.
- Las predicciones deben estar subidas **antes de las 15:30 (hora de Madrid)**; si llegas tarde, no apuntes nada ese día.

## Reglas que no se pueden romper
- NUNCA modifiques `config/`, `state/`, `diario/`, el código de las estrategias ni `research/registro_pruebas.csv`.
- No cambies predicciones ya apuntadas ni el evaluador.
- Solo tocas `research/noticias/predicciones.csv` (y, si hace falta, esta guía para corregir erratas, avisándolo).

## Al terminar
1. `git add research/noticias/predicciones.csv && git commit -m "Noticias AAAA-MM-DD: N predicciones" && git -c push.negotiate=true push origin HEAD:main` (si el push falla por cambios remotos: `git pull --rebase` y repite).
2. Avisa a Alejandro por Telegram, máximo 8 líneas: `gh api -X POST repos/Alejandroacpt/trading-agents/actions/workflows/notificar.yml/dispatches -f ref=main -f "inputs[mensaje]=📰 Noticias (prueba): ..."`. Lista ticker, dirección, confianza y motivo en pocas palabras. Recuérdale que es solo prueba y que no se opera.
