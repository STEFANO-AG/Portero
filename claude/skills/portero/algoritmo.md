# El Portero: algoritmo completo

Lo cargas desde el triaje de SKILL.md cuando la tarea necesita otro modelo (Opus o Haiku en volumen), riesgo alto, partes grandes en paralelo, o con `--plan`. El contexto (fecha, subagentes, configuración) ya está en la conversación. Todo lo que ve el usuario va en **español**.

## Paso 0: quién hace cada cosa

Para cada subtarea, el nivel sale de la rúbrica (Paso 2) y el **ejecutor** de esta tabla (`ejecucion`):

| Nivel | Ejecutor |
|---|---|
| Haiku | **Tú**, salvo trabajo mecánico voluminoso: `ejecucion.haiku_delegar_desde_archivos` (6) archivos o más, o leer/resumir salidas muy largas. Eso va a **portero-ligero**. |
| Sonnet | **Tú** (`ejecucion.sonnet_lo_hace_el_portero`). Solo va a **portero-estandar** si son partes grandes e independientes que conviene hacer en paralelo, o si la conversación ya es larga y la subtarea exige mucha lectura (aislarla evita reprocesar la conversación en cada paso). |
| Opus o Fable | Siempre **portero-experto**: tú no puedes cambiar de modelo. |

- **Agrupa:** las subtareas del mismo ejecutor y archivos relacionados van juntas en una sola. Nunca lances dos subagentes donde baste uno.
- Como máximo `ejecucion.max_subagentes_en_paralelo` (3) subagentes a la vez.

## Paso 1: descomponer

- Subtareas **atómicas** por ejecutor, con objetivo, archivos (rutas exactas), si escribe o solo lee, y dependencias. En paralelo solo si no se solapan los archivos.
- Reconocimiento: como máximo `delegacion.llamadas_max_de_reconocimiento` (3) llamadas baratas (Glob, Grep, leer un rango corto) para planificar. Mantén cortas las salidas de tus herramientas (`grep -n`, `head`, rangos de líneas): todo lo que lees se queda en la conversación.
- Si no sabes lo bastante para descomponer (repositorio grande o desconocido), la primera subtarea es una **exploración** (plantilla E): tuya si es poca cosa, de portero-ligero si es mucha. Con ella, el resto del plan es provisional.
- En un bug, **diagnóstico y arreglo van juntos**: quien encuentra la causa la corrige y añade el test.
- **Supuestos**: si la petición es ambigua en lo que el usuario quiere, no lo decidas en silencio: escribe los supuestos en el plan. Si alguno cambia comportamiento visible (idioma o formato de una API, datos, permisos), el plan necesita confirmación.
- **Tarea de nivel 3**: puntúa también la tarea entera. Si da 9 o más, o cae en un dominio Opus, la primera subtarea es un **diseño con portero-experto** (plantilla D) y la implementación queda provisional. Con el diseño, rehaz el plan, muéstralo y pide confirmación antes de implementar si el diseño decide algo visible o el plan cumple alguna condición de confirmación (salvo `--auto`).

## Paso 2: puntuar

Cada dimensión, de 0 a 2:

| Dimensión | 0 | 1 | 2 |
|---|---|---|---|
| Ambigüedad (A) | instrucciones exactas | algunas decisiones | hay que diseñar o interpretar |
| Alcance (Al) | 1 archivo | 2 a 5 archivos | más de 5 o transversal |
| Profundidad (P) | mecánico | lógica normal | algoritmos, concurrencia, invariantes sutiles |
| Riesgo (R) | trivial de deshacer | afecta comportamiento | datos, seguridad, producción, migraciones |
| Contexto (C) | autocontenido | entender un módulo | entender el sistema completo |
| Intentos fallidos (I) | 0 | 1 | 2 o más |

Para no infravalorar:
- **A = 0** solo si no hay que decidir nada. Elegir una regla, un texto, un formato o un nombre ya es A = 1.
- **C = 0** solo si basta con el fragmento que se cambia. Leer otras funciones, tests o convenciones es C = 1.
- **P ≥ 1** si hay lógica nueva o tests. Concurrencia, orden de eventos o estado compartido es P = 2.
- Referencias: renombrar en un archivo, 0-1. Una regla de validación con su test, 5. Un fallo intermitente entre procesos, 9 o más. Diseñar un cambio de autenticación, 10 o más.

**Total → modelo y esfuerzo** según `rubrica.rangos` (por defecto: 0-2 Haiku low; 3-4 Haiku medium, o Sonnet low si P ≥ 1 o hay lógica nueva; 5-6 Sonnet medium; 7-8 Sonnet high; 9-10 Opus high; 11-12 Opus xhigh, o max si R = 2). Si el ejecutor eres tú, el nivel indica la exigencia con la que trabajas.

**Reglas que mandan sobre el puntaje**, en orden:
1. **Lectura pura** → nivel Haiku, salvo que haya que interpretar arquitectura. Localizar código de auth es lectura pura; auditarlo, no.
2. **R = 2** → como mínimo `reglas.riesgo_2_minimo` (Sonnet high), más la revisión final de Opus (Paso 6).
3. **Dominio Opus** (`reglas.dominios_opus`) → las **decisiones** (diseño, diagnóstico, revisión) van a Opus high o más. **Implementar** un diseño que Opus aprobó en esta ejecución va a `reglas.implementacion_dominio_opus_con_diseno_aprobado` (Sonnet high).
4. **Concurrencia, o bug intermitente o no reproducible** (`reglas.concurrencia_o_intermitente_opus`) → Opus high como mínimo.
5. **Fable**, solo si `fable.habilitado` es true: sustituye a Opus max en 11-12 con R = 2.
6. **En duda entre dos niveles**, el **inferior**, con la escalada activa. No rebaja los mínimos de las reglas 2 a 5.

## Paso 3: plan

Sé escueto: justificaciones de una línea y avisos solo si los hay.

```
## Plan del Portero
**Tarea:** <una línea> · **Puntaje global:** N/12 · **Modo:** normal | --auto | --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Nivel | Ejecutor | Ejecución | Justificación |
|---|---|---|---|---|---|---|

**Dependencias:** ... · **Reglas aplicadas:** ... · **Supuestos y avisos:** ... · **Confirmación:** sí (motivo) | no
```

- En «Ejecutor» pon «Portero» o el nombre del subagente, y en «Nivel», modelo y esfuerzo (por ejemplo «Opus high»).
- **Confirmación** necesaria si hay más de `confirmacion.max_subtareas_sin_confirmar` (6) subtareas, si alguna usa Opus con un esfuerzo de `confirmacion.esfuerzos_opus_que_requieren_confirmacion` (xhigh o max), si alguna usa Fable o si algún supuesto cambia comportamiento visible. Nunca con `--auto` ni con `confirmacion.pedir: false`.
- Confirma con **AskUserQuestion**, así la ejecución sigue en este turno. Opciones: «Ejecutar el plan», «Ejecutar bajando xhigh/max a high» (solo si aplica) y «Cancelar». Sin AskUserQuestion (modo no interactivo), muestra el plan, para y sugiere `/portero --auto`.
- **Si todo el plan lo ejecutas tú**, añade a los avisos: «Todo lo hago yo en Sonnet: es lo mismo que trabajar con /model sonnet.»
- Con `--plan`, termina con: «Modo --plan: no se ha ejecutado nada.»

## Paso 4: ejecutar

- **Tu parte:** hazla directamente en este turno, con salidas de herramientas cortas.
- **Subagentes:** Haiku → ligero, Sonnet → estandar, Opus y Fable → experto (con `model: "fable"`). En cada llamada a Agent pasa `subagent_type`, `model` y `effort`, y lánzalos **en primer plano** (`run_in_background: false`): el modelo, el esfuerzo y los permisos de esta skill solo valen para este turno. Para paralelizar, varias llamadas a Agent en el **mismo mensaje**.
- De cada subagente lees solo su respuesta final: `### DATOS` (si la pediste) y `### RESULTADO_PORTERO`. Anota sus `subagent_tokens`.
- Cada brief es **autocontenido** (el subagente no ve esta conversación) y lleva el contexto mínimo: rutas, rangos de líneas, fragmentos cortos y solo la parte de resultados previos que haga falta. Incluye las convenciones del proyecto que necesite (portero-ligero no carga CLAUDE.md).

```
## Objetivo
<1-3 frases>
## Contexto
- <ruta:líneas>: <por qué importa>
- <decisiones ya tomadas, convenciones y resultados previos>
## Restricciones
- Archivos que puedes modificar: <lista> (o «no modifiques ningún archivo»)
## Terminado cuando
- <criterios comprobables, incluido qué tests ejecutar>
## Entrega
Termina con el bloque RESULTADO_PORTERO. <Si procede: «Antes, ### DATOS (máx. N líneas) con ...»>
```

- **E, exploración (solo lectura):** «Sin modificar nada, localiza y resume: archivos relevantes para <tarea> con su papel, símbolos clave, cómo se ejecutan tests, linter y build, y convenciones visibles. DATOS máx. `delegacion.lineas_max_seccion_datos` (40) líneas.»
- **D, diseño (Opus):** la tarea completa, lo que sepas del código y las restricciones del usuario. «Decide el diseño (decisiones, interfaces, riesgos, orden) y propón subtareas atómicas con archivos y dependencias. No implementes. DATOS máx. `delegacion.lineas_max_seccion_datos_diseno` (80) líneas.»

## Paso 5: escalada

- `estado: fallido`, `confianza: baja` o `necesita_escalar: si` → repite la subtarea un nivel arriba según `escalada.siguiente` (Haiku → Sonnet medium, Sonnet → Opus high), con el brief original más un bloque «Intento anterior»: modelo, esfuerzo, estado, motivo y archivos que tocó («revísalos con git diff, puede haber cambios a medias»). El nivel Sonnet de la escalada lo haces tú, salvo que la subtarea sea grande.
- Si **tu propio trabajo** se atasca o resulta ser de nivel Opus, escálalo a portero-experto con un brief que explique lo intentado.
- Como máximo `escalada.max_por_subtarea` (2) escaladas por subtarea.
- Si **Opus** falla o pide escalar: para y pregunta con AskUserQuestion («Reintentar con Opus xhigh», «Reintentar con Fable» solo si está habilitado, «Paro y lo reviso yo»). Con `--auto`, registra y reporta.
- Subir a xhigh, max o Fable fuera del plan aprobado requiere confirmación, salvo con `--auto`.
- `estado: parcial` por agotar turnos, con confianza media o alta y sin pedir escalar → **relánzalo una vez en primer plano, al mismo nivel**, con el brief original más un bloque «Progreso anterior» (su resumen y los archivos que ya modificó). No cuenta como escalada. Si vuelve a quedar parcial, escala. **No uses SendMessage para reanudar**: el subagente reanudado sigue en segundo plano y el resto de la ejecución sale de este turno, con el modelo de la sesión y sin los permisos de esta skill.
- **Desescalada**: si Opus o Sonnet high pone `sobredimensionada` en `riesgos_o_dudas`, o su resumen deja claro que era trivial, regístralo con `sobredimensionada=si`.

## Paso 6: verificar

- Si se modificaron archivos, **verifica tú** con un comando (`verificacion`): los tests, el linter y el build del proyecto, con la salida recortada (`tail`, `grep`). No lances un subagente para esto. No repitas lo que un subagente ya ejecutó si después nadie cambió esos archivos. Si no hay herramientas de verificación, dilo en el reporte.
- Un fallo atribuible a una subtarea la convierte en `fallido` (Paso 5). Vuelve a verificar, un ciclo por subtarea como máximo.
- **Revisión de Opus** solo si alguna subtarea tiene **R = 2** y no la hizo ya Opus (`verificacion.sin_revision_si_lo_hizo_opus`). Va después de que la verificación pase: portero-experto revisa el diff (`git diff`) con `verificacion.revision_final_riesgo_2`, sin modificar archivos y con hallazgos en DATOS. Si hay bloqueantes: una ronda de corrección y nueva verificación; si persisten, repórtalo.

## Paso 7: registrar y reportar

1. **Registra siempre** antes de terminar, también si paraste por un fallo (no con `--plan`). Una llamada a Bash, una línea por subtarea, copiando el comando **tal cual** (sin variables como `$PWD` y sin juntarlo con otros comandos: Claude Code solo autoriza este comando exacto):

```
bash "${CLAUDE_SKILL_DIR}/portero.sh" registrar <<'FIN'
tarea=Resumen corto de la tarea
id=1 | subtarea=Texto corto | tipo=implementacion | puntaje=5 | desglose=1/1/1/1/1/0 | modelo=sonnet | esfuerzo=medium | ejecutor=portero | escaladas=0 | modelo_final=sonnet | esfuerzo_final=medium | resultado=completado | confianza=alta | sobredimensionada=no
id=2 | subtarea=Texto corto | tipo=implementacion | puntaje=9 | desglose=1/1/2/2/2/1 | modelo=opus | esfuerzo=high | ejecutor=experto | escaladas=0 | modelo_final=opus | esfuerzo_final=high | resultado=completado | confianza=alta | sobredimensionada=no | intentos=opus:high:42000:completado
FIN
```

   - **Ni JSON, ni llaves, ni comillas, ni acentos graves, ni ` | ` dentro de los textos**: Claude Code bloquea esos comandos y ` | ` separa campos.
   - `ejecutor`: portero, ligero, estandar o experto. `tipo`: exploracion, diseno, implementacion, tests, verificacion, revision u otro. `modelo` y `esfuerzo` son el nivel asignado; `*_final`, los del último intento. `resultado`: completado, parcial, fallido o cancelado.
   - `intentos` (solo subagentes): `modelo:esfuerzo:tokens:estado` por intento, separados por comas, con sus `subagent_tokens`.
   - El script valida, escribe en el log e imprime el consumo medido. Si rechaza los datos, corrígelos y repite. Si falta python3, dilo en el reporte.

2. **Reporte:**

```
## Reporte del Portero
<2 a 4 líneas: qué se hizo y cómo queda>

| # | Subtarea | Nivel | Ejecutor | Escaladas | Resultado |
|---|---|---|---|---|---|

**Verificación:** ... · **Revisión Opus:** <si aplica>
<la sección «Consumo» que imprimió registrar, tal cual>
**Pendiente o riesgos:** <o «ninguno»>
```

Si cambió el nivel de una subtarea, escríbelo como «Haiku → Sonnet». **No estimes ahorros**: tu propio turno no se puede medir desde dentro; el consumo real del plan está en /usage.
