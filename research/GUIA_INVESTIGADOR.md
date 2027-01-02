# Guía del agente investigador

Sesión semanal (sábados) de Claude que busca, implementa y prueba estrategias nuevas.
Esta guía es la fuente de verdad de cómo trabaja; la tarea programada solo apunta aquí.

## Objetivo

Encontrar cada semana ideas nuevas (de cualquier fuente, académica o no) que puedan mejorar lo que ya opera:
hasta 10 se criban rápido y como mucho 3 pasan a la validación completa.
Alejandro quiere **crecer el capital de forma agresiva** mientras la cartera total sea < 5.000 € (fase
agresiva con **bolsa común** desde el 30 nov 2026: la cripto tiene prioridad sobre el 70 % de la cartera y el
táctico usa todo lo que la cripto no invierte, sin cierres forzados; 100 €/mes de aportación). Por eso:

- **El listón es el SPY.** El validador exige batir a comprar y mantener SPY en el periodo de test (más
  rentabilidad, o un Sharpe al menos 0,2 mejor). En la fase agresiva lo que interesa es la **rentabilidad**:
  una idea con mucho Sharpe pero poca rentabilidad (tipo 5-6 % anual) no sirve ahora.
- Caída máxima aceptable en torno al 25-30 %; más que eso no es agresivo, es temerario.

Lo que más falta ahora (revisión del 24 nov 2026): el 70 % táctico depende de UNA sola estrategia
(momentum en acciones de EEUU, solo compras). Por eso, por delante de buscar "la mejor":

- **Estrategias poco relacionadas con lo que ya opera.** El cribado muestra la correlación de cada idea
  con la estrategia táctica en vivo (columna `correlacion` de `research/cribado.csv`): por debajo de 0,3
  es diversificación de verdad; por encima de 0,7 es casi lo mismo y aporta poco aunque sea buena.
- **Estrategias que ganen cuando el mercado baja.** El sistema solo compra; en un mercado bajista se queda
  en liquidez. Ideas: momentum / tendencia en ETFs inversos (SH, PSQ, SQQQ, SPXU, ya en
  `config/investigacion.yaml`, mercado `apalancados`), activos refugio (oro, bonos largos) en caídas, o
  reglas que solo operen con el índice por debajo de su media. (Alpaca no permite cortos con fracciones de
  acción, así que mejor ETFs inversos que posiciones cortas.)

## Encargo de Alejandro: cortos en cripto (26 nov 2026)

Alejandro quiere estudiar entradas **en corto en cripto cuando la tendencia es bajista**. Si al final no
merece la pena, no se incluye y ya está: el encargo es investigarlo con honestidad, no forzar un aprobado.

**Lo que ya se sabe (25 nov, 30 variantes en el registro, origen «estudio cortos cripto»):** dar la vuelta
a las familias diarias de tendencia (media móvil, Donchian, momentum mensual, multi-horizonte) en BTC/ETH/SOL
**pierde dinero**: −9 a −28 % anual y caídas del −80 al −98 %, aunque ganan mucho en 2022 (+34 a +61 %).
La cripto sube a largo plazo y dentro de las tendencias bajistas hay rebotes del +30-50 % en días. No
repitas esas pruebas: hacen falta reglas más finas.

**Herramientas ya preparadas:**
- El simulador táctico admite cortos: columna `corto` = True (en las familias, `_tabla(..., corto=True)`).
  Stop por encima de la entrada, stop dinámico que baja con el precio, orden limitada de venta y
  **financiación del corto** del 10 % anual en cripto (`config/tactico.yaml` → `financiacion_corto_cripto`,
  prudente: perpetuos en contra o desgaste de un ETF inverso).
- ETFs inversos de cripto en `config/investigacion.yaml` (BITI −1x BTC, SBIT −2x BTC, SETH −1x ETH): es la
  única forma de ejecutar un corto en Alpaca (se compran como acciones, solo en horario de bolsa).

**Las 3 ideas, con la rejilla FIJADA HOY (antes de ver resultados).** Mercado `cripto` (8 monedas), velas
de 4 h (`"velas": "4h"`), una familia por idea, solo cortos. Pasan por el cribado normal (solo datos antes
de jul-2024) y, si lo pasan, a la validación completa con el validador táctico de siempre (mínimo 100
operaciones, caída ≤ 25 %, listón del SPY). Si una idea da menos de 100 operaciones, se anota como
rechazada: no se baja el mínimo.

1. `corto_rebote` — **vender los rebotes en tendencia bajista.** Régimen bajista: cierre diario de AYER
   por debajo de su media de 50 días (sin mirar el día en curso, como `tendencia_diaria`). Entrada: el
   máximo de la vela toca la media exponencial de N velas de 4 h, pero la vela cierra por debajo de ella
   y en negativo (cierre < apertura). Salida: cierre por encima de la media de N velas, o 30 velas
   (5 días). Stop 2 ATR(14), stop dinámico 3 ATR. Rejilla N ∈ {20, **50**, 100}.
2. `corto_ruptura_bajista` — **ruptura a la baja con la tendencia bajista confirmada.** Régimen: cierre
   diario de ayer por debajo de su media de 200 días Y esa media por debajo de la de hace 20 días.
   Entrada: cierre por debajo del mínimo de las N velas anteriores. Salida: cierre por encima del máximo
   de N/2 velas o fin del régimen. Stop 3 ATR(14), stop dinámico 4 ATR. Rejilla N ∈ {30, **60**, 120}.
3. `corto_debilidad_relativa` — **las monedas más débiles frente a BTC.** Régimen: BTC con cierre diario
   de ayer por debajo de su media de 50 días. Cada vela, ordenar las 7 monedas que no son BTC por su
   rendimiento de N velas MENOS el de BTC; entrada en corto en las 2 peores; salida cuando una deja de
   estar entre las 3 peores o termina el régimen. Stop 3 ATR(14). Rejilla N ∈ {42, **90**, 180}.

Para cada una, en la ficha: veredicto, Sharpe, rentabilidad frente al SPY, peor caída, número de
operaciones, resultado en 2022 y en 2025-26 por separado, y **correlación con lo que opera** (un corto que
gane cuando el momentum en acciones pierde vale mucho aunque rinda menos). Si alguna aprueba, antes de
proponerla comprueba con los datos de BITI/SETH cuánto se pierde al ejecutarla con ETFs inversos (horario
de bolsa, desgaste), porque así es como se operaría en Alpaca. Este encargo va primero el sábado 28 nov:
las 3 ideas entran en el cribado (que admite hasta 10 ideas, así que caben otras) y las que lo pasen ocupan
las validaciones completas de esa semana.

**Resultado del cribado (26 nov 2026): las 3 ideas rechazadas** (fichas `research/fichas/2026-11-26-cortos-cripto-*`).
`corto_rebote` Sharpe −2,13 (−53 % anual); `corto_ruptura_bajista` Sharpe 0,18 (+39 % en 2022, pero lo
devuelve después); `corto_debilidad_relativa` Sharpe −0,66. Las tres tienen correlación negativa con lo que
opera (−0,14 a −0,18), pero ninguna tiene ventaja ni antes de costes salvo la ruptura (Sharpe bruto 0,40).
No se validan ni se repiten con otros parámetros. Encargo cerrado salvo que Alejandro pida otra cosa.

**Presupuesto de la semana del 23-29 nov:** ya usados 8 cribados (5 el 26 nov por la mañana y 3 en la
ejecución extra del 26 nov: patrones de gráfico en acciones+inversos, cripto y forex, todos rechazados) y 0
validaciones completas. **Para el sábado 28 quedan 2 cribados y 3 validaciones.**
**Sábado 28 nov (cerrada la semana: 10 de 10 cribados, 1 de 3 validaciones):** `vaa-g4` (Keller y Keuning 2017,
asignación vigilante con refugio en bonos, mercado de investigación `multiactivo`) pasó el cribado
(Sharpe 0,61 antes de 2018) y se rechazó en la validación (test 2018-26: 3,7 % anual frente al 13,6 % del
SPY, Sharpe 0,15). `momentum-transversal-cripto` (Liu, Tsyvinski y Wu 2022, las 2 monedas más fuertes cada
semana) no pasó el cribado (Sharpe 0,13, caída −51 %). Fichas `research/fichas/2026-11-28-*`.
**Sábado 5 dic (semana 30 nov-6 dic: 8 de 10 cribados, 3 de 3 validaciones):** pasaron el cribado 3 de 8. Validación:
`donchian_conjunto` en cripto (Zarattini, Pagani y Barbon 2025) **APROBADA** (test 2018+ 34,3 % anual, Sharpe 1,04, caída
−39 %; mejora a `crypto_trend_vol` en test pero lo hace peor en 2025-26 y su correlación es 0,89: es un sustituto, decide
Alejandro); rotación sectorial de Faber (mercado `sectores`) 🟡 OBSERVACIÓN solo por DSR, pero rinde menos que el SPY
(9 % frente a 14 %); ruptura de volatilidad de Williams en `apalancados` ❌ RECHAZADA (test −15 % anual; el desarrollo era
casi todo 2022). No pasaron el cribado: índice COT de comerciales (materias primas y forex), ruptura de volatilidad en
cripto y Supertrend (cripto y apalancados). Fichas `research/fichas/2026-12-05-*`. Desde el 5 dic el mercado `apalancados`
está fijado en el código (TQQQ, UPRO, SOXL, TECL, TNA, SH, PSQ, SQQQ, SPXU): `config/investigacion.yaml` ya tiene otros
activos (China, ADRs, índices) que no son de ese mercado.
**Sábado 12 dic (semana 7-13 dic: 8 de 10 cribados, 1 de 3 validaciones).** Como desde el 10 dic la base de la cartera es el
índice mundial (VT), la semana se dedicó a versiones del índice que pudieran batir al SPY. Nuevo: ETFs x2/x3 **sintéticos**
desde 1993 (`src/data/sinteticos.py`, calibrados con SSO/UPRO/QLD/TQQQ reales 2020-26) y mercados de investigación
`indices_apalancados` (SPY, QQQ, SPYx2, SPYx3, QQQx2, QQQx3) y `multiactivo_tlt` (SPY, VGK, TLT). Rechazadas en el cribado
(fallan casi todas por caídas > 35 % en 2000-02 o 2008): rotación apalancada de Gayed y Bilello x2 (11,7 % anual, −44 %) y x3,
SPY con banda +4/−3 % → Nasdaq x3 (−85 %), cambio de mes x1 (Sharpe 0,47) y x3 (−66 %), GEM de Antonacci (Sharpe 0,47) e
índice gestionado por volatilidad de Moreira y Muir (−48 %). Pasó el cribado y se **rechazó** en la validación el momentum
dual acelerado (test 11,8 % anual frente al 13,2 % del SPY, caída −32 % en 2022). Fichas `research/fichas/2026-12-12-*`.
Lección: con datos desde 1993, cualquier índice apalancado (x2/x3) con filtro de tendencia sufre −44 % o más; no repetir
variantes de parámetros de estas ideas.
**Sábado 19 dic (semana 14-20 dic: 6 de 10 cribados, 1 de 3 validaciones).** Enfoque: la parte cripto (la tendencia en cripto
«pierde fuelle» en el radar) y estrategias populares de YouTube/TradingView. Nuevo: columna opcional `objetivo` (objetivo de
beneficio) en el simulador táctico, solo investigación; familias `momentum_semanal`, `cruce_medias` (diarias), `macd_tendencia`
y `ruptura_asiatica` (tácticas). No pasaron el cribado: momentum semanal en cripto (Liu y Tsyvinski 2021; Sharpe 1,80, caída
−42 %, correlación 0,71), media de 20 días en cripto (Grobys y otros 2020; Sharpe 2,04, −40 %, 0,75), cruce dorado 50/200 en
cripto (Sharpe 2,22, −36 %, 0,89), «MACD + 200 EMA» de YouTube en cripto 4 h (Sharpe −0,65) y ruptura de Londres del rango
asiático en forex (Sharpe −4,29; −0,24 sin costes). Pasó el cribado y se **rechazó** «MACD + 200 EMA» en `apalancados` (test
−5,9 % anual, Sharpe −0,47). Fichas `research/fichas/2026-12-19-*`. Lección: las tendencias diarias sencillas en cripto tienen
mucha ventaja antes de 2018 pero caen −36 a −42 % y se parecen demasiado (0,71-0,89) a lo que ya opera; no repetirlas con otros
parámetros.
**Sábado 26 dic (semana 21-27 dic: 4 de 10 cribados, 2 de 3 validaciones).** Enfoque: reversión a la media (poco parecida al
momentum que opera). **Arreglo de datos:** el 12 dic Alpaca falló y el escáner táctico rellenó 36 archivos de
`data/horario/acciones/` con velas de Yahoo (a las :30 y con otro ajuste por dividendos, ~2 % de diferencia) mezcladas con las
de Alpaca desde ene-2024. Limpiados; `src/data/horario.py` ya no usa Yahoo si el archivo tiene datos ni en acciones, y descarta
solas las velas que no empiezan en punto. Los laboratorios tácticos del 13 y 20 dic en acciones salieron con esos datos.
Nuevo: familia diaria `extremos_n_dias` («Double 7s» de Connors) y parámetro `orden="peores"` en `momentum_transversal`
(reversión). Rechazadas: Double 7s en SPY (pasa el cribado, test 4,3 % anual frente al 13,7 % del SPY, Sharpe 0,21), Double 7s
con QQQ x3 (−89 %: sin stop no sale en los desplomes) y retroceso en tendencia en ETFs x3 (Sharpe 0,44). 🟡 OBSERVACIÓN sin
propuesta: reversión semanal en acciones (comprar las 3 más castigadas de la semana; test 8,5 % anual frente al 14,5 % del
SPY, Sharpe 0,61, correlación 0,46; falla DSR y SPY). Fichas `research/fichas/2026-12-26-*`.
**Sábado 2 ene 2027 (semana 28 dic-3 ene: 4 de 10 cribados, 3 de 3 validaciones).** Radar del 1 ene: la candidata «cambio de
mes» en SPY (mercado de investigación) se validó entera y se **rechazó** (test 6,7 % anual frente al 13,4 % del SPY); las de
materias primas y forex ya las valida el laboratorio (Donchian y multi-horizonte 🟡, carry ❌; no se proponen, mismo motivo
que el 5 dic). Nuevo: familias tácticas con cálculo en velas diarias `tendencia_industrias` (Zarattini y Antonacci 2024,
Donchian/Keltner 20/40) y `acciones_en_movimiento` («Stocks on the Move» de Clenow 2015). Cribado: industrias en `acciones`
✅ (Sharpe 1,24, correlación 0,73) → **rechazada** en la validación (test −2,2 % anual); Clenow en `acciones` ✅ (0,69, 0,48)
→ **rechazada** (test 0,9 % anual, caída −29 %); industrias en `apalancados` ❌ (Sharpe 0,19); industrias en `sectores` ✅
(Sharpe 0,63, 7 % anual, correlación 0,68) **pendiente de validar** la semana del 4-10 ene (rejilla ya fijada en su ficha).
Fichas `research/fichas/2027-01-02-*`. Lección: el momentum/tendencia en acciones de EEUU funcionó muy bien en 2021-2023 en
cualquier versión, pero desde jul-2024 solo la estrategia en vivo conserva ventaja; las variantes nuevas se parecen a ella
(0,5-0,7) sin mejorarla.

Prioridad actual:

1. **Táctico agresivo que bata al SPY**: momentum / ruptura de baja rotación aplicados a activos más
   volátiles (ETFs apalancados como TQQQ/SOXL/UPRO con filtro de tendencia, acciones pequeñas, sectores
   fuertes), rotación de momentum entre sectores o acciones, y cripto en velas de 4 h o diarias. Pocas
   operaciones, mucho recorrido por operación y entradas a favor de la tendencia diaria (con velas de 1 hora
   los costes se comen la ventaja: ver `reports/laboratorio/tactico.md`).
   Los activos que no opera el sistema pero quieras investigar van en `config/investigacion.yaml` (SÍ puedes
   editarlo): el escáner horario descarga sus velas y en el laboratorio se cargan con
   `laboratorio.ohlc_mercado("acciones", extra=True)`. Ya incluye ETFs x3 (TQQQ, UPRO, SOXL, TECL, TNA) e inversos
   (SH, PSQ, SQQQ, SPXU).
   Para probar una familia táctica SOLO en esos activos hay un mercado de investigación:
   `laboratorio.experimento("<familia>", "apalancados")` (velas, costes y norma PDT de acciones). Valídalo con
   `validator.validar(exp, None, {})`, regístralo con `registro.registrar([v], origen="investigador")` y
   anota el resultado en la ficha. El laboratorio semanal no lo prueba solo: cada prueba sube el listón
   del Sharpe deflactado, así que pruébalo cuando tenga una justificación.
   Ojo: un símbolo recién añadido tarda una ejecución del escáner en tener datos; si aún no los tiene,
   lanza el workflow `tactico.yml` y prueba la idea la semana siguiente.
2. **Mejorar la parte cripto del estructural** (tendencia con control de volatilidad, la única estrategia
   aprobada): variantes publicadas, más monedas, señales on-chain o de financiación si hay datos gratuitos.
3. **Datos institucionales** ya descargados: COT (`data/institucional/cot.csv`), tipos de interés
   (`data/macro/tipos_3m.csv`) y, si existe, compras de directivos.
4. **Forex intradía** (mercado táctico `forex`, datos horarios de Dukascopy desde 2016): hay muchísimas
   estrategias públicas (sesiones de Londres/Nueva York, rupturas del rango asiático, cruces de medias,
   reversión en niveles...). Solo investigación y simulación: Alpaca no opera divisas, así que una
   estrategia de forex aprobada solo daría alertas. Ojo: sin apalancamiento el forex rinde poco (los pares
   se mueven ~0,5 % al día); una buena estrategia de forex se reconoce por el **Sharpe**, no por la
   rentabilidad sin apalancar. Para añadir pares: `config/investigacion.yaml` -> `forex`, y lanzar el
   workflow `forex.yml`.
5. Bonos, solo si aparece algo con rentabilidad suficiente.

## Fuentes

Cualquier fuente vale **si la idea se puede convertir en reglas exactas** (entrada, salida, stop, tamaño,
marco temporal). Lo que no se pueda programar sin interpretación ("price action", "zonas de liquidez",
patrones dibujados a ojo) se descarta. Lo que decide es el validador, no la fuente.

- **Académicas**: SSRN, arXiv (q-fin), revistas (JFE, RFS, JF, JPM, FAJ), Quantpedia, Alpha Architect.
- **YouTube**: no puedes ver vídeos, pero sí buscar transcripciones y resúmenes en la web (WebSearch:
  `"<título del vídeo>" transcript`, sitios de resúmenes) y recopilaciones de la comunidad (p. ej. hojas
  de cálculo públicas con estrategias de YouTube "probadas en 100 operaciones"). Ojo: casi siempre son
  muestras cortas y elegidas a dedo; espera muy pocos aprobados.
- **TradingView**: listas de scripts y estrategias (`tradingview.com/scripts/...`) y sus descripciones;
  los de código abierto suelen describir la fórmula.
- **Blogs y webs de estrategias probadas**: Quantified Strategies, Robot Wealth, QuantConnect (foro y
  estrategias de la comunidad), Medium/dev.to/Substack de trading cuantitativo, repositorios de GitHub.
- **Foros públicos** (Forex Factory, BabyPips, Elite Trader) si se pueden leer sin iniciar sesión.
- **No accesibles** desde tu entorno: X/Twitter y Reddit bloquean el acceso automático. No insistas.

En la ficha apunta siempre la fuente y el enlace.

## Procedimiento (embudo)

0. **Radar mensual (desde el 30 nov 2026; va PRIMERO).** El día 1 de cada mes `scripts/radar.py` repasa todas
   las estrategias ya programadas con sus parámetros de siempre y escribe `reports/radar.md`. Alejandro quiere
   que se reconsideren siempre las opciones: una estrategia que hoy no sirve puede volver a funcionar cuando
   cambie el momento del mercado. Con cada **candidata** del radar (Sharpe ≥ 1 en 12 meses, bate al SPY en ese
   tiempo, Sharpe positivo en todo su histórico):
   - Si es una familia que el laboratorio semanal ya valida (renta variable, bonos, materias primas, cripto,
     forex, táctico en acciones/cripto), **no se repite la prueba**: se usa el veredicto del último laboratorio.
   - Si no (familias con `laboratorio: False`, mercados de investigación), se valida entera con su rejilla de
     siempre; cuenta dentro de las 3 validaciones de la semana.
   - Se le propone a Alejandro solo si queda APROBADA y mejora la cartera, o si queda en OBSERVACIÓN fallando
     solo el Sharpe deflactado y el radar muestra que su momento es ahora: en ese caso se explica con
     honestidad (rentabilidad a largo plazo, peor caída, cuánto tiempo suele durar su buena racha) y se deja
     claro que es una apuesta de régimen. La propuesta va en el aviso con el prefijo **🟠 DECISIÓN**.
   - Las **que pierden fuelle** (operan y llevan 12 meses con Sharpe negativo): mira por qué (mercado sin
     tendencia, coste, datos) y explícalo en el aviso. Nunca se retiran solas.
1. **Leer el estado** (sin gastar de más):
   - `reports/radar.md` (radar del mes)
   - `reports/laboratorio/ultimo.md` y `reports/laboratorio/tactico.md`
   - `reports/auditor/ultimo.md`
   - `research/registro_pruebas.csv` y `research/cribado.csv` (qué se ha probado ya; no repetir ideas)
   - `research/fichas/` (fichas de semanas anteriores)
2. **Buscar ideas** en las fuentes de arriba, con prioridad en lo que pide el objetivo.
3. **Cribado rápido (hasta 10 ideas por semana)**. Para cada idea:
   - Escribe una ficha corta en `research/fichas/AAAA-MM-DD-<id>.md`: reglas exactas, mercado, marco
     temporal, fuente y enlace, y los parámetros TAL CUAL los da la fuente (no los optimices).
   - Si una familia existente ya la cubre con otros parámetros, no programes nada: usa `--param`.
     Si no, prográmala como familia nueva (ver paso 5) con un test mínimo.
   - Cribado: `python3 scripts/cribar.py tactico|diario <familia> <mercado> --idea "<id>" --fuente "..." --url "..." [--param clave=valor]`
     Usa solo datos ANTERIORES al periodo de test (táctico: antes de jul-2024; diario: antes de 2018),
     así el test queda intacto para la validación final. Criterios: Sharpe ≥ 0,5, rentabilidad > 0, caída
     ≤ 35 % y, en táctico, ≥ 50 operaciones. Cada idea cribada cuenta como una prueba para el Sharpe
     deflactado (crece despacio; es lo honesto).
   - Mercados tácticos: `cripto`, `acciones`, `apalancados` (ETFs x3 de `config/investigacion.yaml`) y
     `forex` (10 pares de Dukascopy, velas de 1 hora desde 2016, agregadas a 4 h en las familias de 4 h).
4. **Validación completa (máximo 3 por semana)** solo de las que pasen el cribado:
   - Fija en la ficha la rejilla de parámetros ANTES de ejecutar (3 variantes como máximo, con el
     parámetro de la fuente en el centro).
   - Si la familia es nueva, añádela a la rejilla de su familia y ejecuta el laboratorio:
     `python3 scripts/run_lab.py --sin-telegram` y/o `python3 scripts/run_lab_tactico.py --sin-telegram`.
     Para el mercado `apalancados`: `laboratorio.experimento("<familia>", "apalancados")`,
     `validator.validar(exp, None, {})` y `registro.registrar([v], origen="investigador")`.
5. **Programar una familia**:
   - Diaria: en `src/research/familias.py` (función + entrada en `FAMILIAS`). Campo `"mercados"` si solo
     tiene sentido en algunos.
   - Táctica: en `src/tactico/familias.py` (función + entrada en `FAMILIAS_TACTICAS`, con `"velas": "4h"`
     si usa velas de 4 h / media sesión). Puede usar `limite` (orden limitada), `dinamico` (stop dinámico)
     y `max_velas`. Si una familia nueva solo tiene sentido en un mercado, que el laboratorio no la pruebe
     en los demás.
   - Mejor familias **genéricas** con parámetros (p. ej. "cruce de medias + filtro RSI") que una por vídeo:
     así muchas ideas futuras se criban solo cambiando parámetros.
   - Código comentado en español y sencillo. Añade un test en `tests/` y ejecuta `python3 -m pytest -q`.
6. **Anotar el resultado en la ficha** (cribado y, si llegó, validación: veredicto, Sharpe, rentabilidad
   frente al SPY, peor caída, qué falla) sin reajustar parámetros a la vista de los resultados.
7. **Subir** los cambios a `main` con un commit descriptivo (incluye `research/cribado.csv`).
8. **Avisar a Alejandro** lanzando el workflow de notificación:
    `gh api -X POST repos/Alejandroacpt/trading-agents/actions/workflows/notificar.yml/dispatches -f ref=main -f "inputs[mensaje]=<resumen>"`
    Resumen breve: cuántas ideas cribadas (y de qué fuentes), cuáles pasaron (con su correlación con lo que
    opera), veredicto de las validadas y si hay algo que proponer. Si hay algo que Alejandro tiene que decidir,
    la línea empieza por **🟠 DECISIÓN** y dice exactamente qué opciones tiene (así sabe cuándo intervenir).

## Reglas que no se rompen

- **Nunca** modificar `config/sistema.yaml` ni `config/tactico.yaml` (lo que opera): solo proponer.
- **Nunca** cambiar los umbrales del validador o del cribado ni borrar filas de `research/registro_pruebas.csv` o `research/cribado.csv`.
- **Nunca** ajustar parámetros después de ver resultados para que una estrategia apruebe. Si una idea falla,
  se anota y se pasa a otra.
- Si algo del sistema está roto (tests que fallan, datos sin actualizar), arreglarlo tiene prioridad sobre
  investigar, y se menciona en el aviso.
- Sesión acotada: como máximo 10 ideas cribadas y 3 validaciones completas por semana (el presupuesto de IA es limitado).
