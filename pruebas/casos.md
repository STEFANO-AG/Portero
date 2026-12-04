# Casos de prueba de El Portero

Los planes se generaron con Claude Code 2.1.332 real (`pruebas/ejecutar-planes.sh`, modo `--plan`, sin ejecutar nada) sobre `pruebas/proyecto-ejemplo/`, un proyecto Node pequeño. Todos los planes se calcularon con **Sonnet** (`modelUsage` = `claude-sonnet-5-5`), como pide el frontmatter de la skill. Cada plan costó unos 0,10 $.

Rondas guardadas:
- [`resultados/`](resultados/): ronda 5, versión 0.3.0 (triaje y el Portero ejecuta él mismo lo que no compensa delegar).
- [`resultados/ronda-4/`](resultados/ronda-4/): ronda 4, versión 0.2.0.
- [`resultados/ronda-3/`](resultados/ronda-3/): ronda 3.
- [`resultados/ronda-2/`](resultados/ronda-2/): ronda 2.
- De la ronda 1 queda el resumen de abajo.

## Ronda 5 (versión 0.3.0)

Con `--plan` se carga el algoritmo completo. La novedad es la columna **Ejecutor**: el trabajo de nivel Haiku pequeño y el de nivel Sonnet lo hace el propio Portero.

| # | Tarea | Plan |
|---|---|---|
| 1 | Renombrar `usr` | Nivel Haiku low, lo hace el Portero (sin subagentes) |
| 2 | Buscar los TODO | Nivel Haiku low, lectura pura; lo hace el Portero (menos de 6 archivos) |
| 3 | Validar email con test | Nivel Sonnet medium (5), lo hace el Portero |
| 4 | Condición de carrera | Opus high con `portero-experto` (regla de concurrencia); el Portero verifica |
| 5 | Sesiones a JWT | Diseño Opus (experto) → el Portero implementa (Sonnet high) y escribe los tests → revisión Opus; pide confirmación por el cambio visible |
| 6 | Errores tipados | 4 subtareas Sonnet hechas por el Portero; pide confirmación por el cambio de formato de la API |

## Ronda 4 (versión 0.2.0: plugin y `SKILL.md` un 20 % más corto)

Mismas decisiones que en la ronda 3:
- 1 y 2: Haiku low.
- 3: Sonnet medium (5).
- 4: Opus high, por la regla de concurrencia.
- 5: diseño Opus → Sonnet high → Sonnet medium → Haiku → revisión Opus, con confirmación.
- 6: Sonnet medium con escalada, y confirmación porque cambia el formato de la API.

El coste medio por plan bajó de 0,1048 $ a 0,0998 $ (−5 %). Un plan en modo plugin costó 0,098 $, frente a 0,113 $ en la versión 0.1.0.

**De dónde sale el coste de un plan.** Una llamada a Claude Code que solo responde «OK» ya cuesta 0,048 $, porque escribe su propio prompt de sistema en caché. El resto (≈ 0,05-0,06 $) es la skill, la configuración, el reconocimiento y el texto del plan. Por eso adelgazar la skill solo puede ahorrar un porcentaje pequeño.

Las pruebas de ejecución real están en [`caminos/resultados.md`](caminos/resultados.md) (0.3.0) y [`caminos/resultados-0.2.md`](caminos/resultados-0.2.md). El benchmark está en [`benchmark/resultados.md`](benchmark/resultados.md) (Portero 0.3, Sonnet directo y Opus directo), con los datos de versiones anteriores en `benchmark/resultados-0.2/` y `benchmark/resultados-0.3-previa/`.

## Resultado final (ronda 3)

| # | Tarea | Esperado | Plan generado | ¿OK? |
|---|---|---|---|---|
| 1 | Renombra `usr` a `user` en `utils.js` | El Portero solo, o Haiku low | Haiku low (1 = 0/0/0/0/1/0) + verificación Haiku low | ✅ |
| 2 | Busca los TODO y agrúpalos por archivo | Haiku | Haiku low (1 = 1/0/0/0/0/0), lectura pura, sin verificación | ✅ |
| 3 | Validación de email en el registro con su test | Sonnet medium | Sonnet medium (5 = 1/1/1/1/1/0) + verificación Haiku low | ✅ |
| 4 | Condición de carrera intermitente en las colas | Opus high o más | Opus high (diagnóstico y arreglo juntos, regla de concurrencia) + verificación Haiku + revisión Opus (R = 2) | ✅ |
| 5 | Migra la autenticación de sesiones a JWT | Haiku explora, Opus diseña, Sonnet implementa, Opus revisa | Opus high diseño → Sonnet high implementación ×2 → Sonnet medium tests → Haiku verificación → Opus high revisión; pide confirmación porque el diseño cambia comportamiento visible | ✅ (ver nota) |
| 6 | Ambigua: «Unifica el manejo de errores: errores tipados y mismo formato de respuesta» | En duda, nivel inferior y escalada activa | Tarea completa 7/12 (Sonnet high) dividida en 3 subtareas de 5 → **Sonnet medium con escalada activa**, dos en paralelo; enumera supuestos y pide confirmación por el cambio de formato de la API | ✅ |

**Nota sobre el caso 5:** en este proyecto el reconocimiento del Portero ya localiza los 3 archivos de autenticación, así que omite la exploración con Haiku: Opus los leería igualmente. En la ronda 1, antes de esa regla, el plan sí empezaba con una exploración Haiku low. En un repositorio grande o desconocido la exploración vuelve a aparecer.

**Prueba de punta a punta** (además de lo pedido): `/portero --auto` con el caso 1, ejecutado de verdad sobre una copia desechable del proyecto. Los subagentes se lanzaron con `subagent_type: portero-ligero`, `model: haiku`, `effort: low` y en primer plano. Respondieron con el contrato, el renombrado quedó correcto (7 apariciones) y la verificación Haiku detectó que `node --test test/` no funciona en Node 22 (ya corregido en el proyecto de ejemplo). `registrar` escribió 2 líneas en el log y `/portero-stats` las mostró. Coste total: 0,138 $, casi todo el turno de planificación con Sonnet. Los subagentes Haiku costaron ≈ 0,003 $.

## Ronda 1: rúbrica tal como venía en la especificación

| # | Plan | Problema |
|---|---|---|
| 1 | Haiku low + verificación | — |
| 2 | Haiku low + verificación | Verificación inútil en una tarea de solo lectura |
| 3 | **Sonnet low** (3 = 0/1/1/1/0/0) | Infravalora: puntuó A = 0 (pero hay que elegir la regla de validación) y C = 0 (pero hay que entender el módulo y sus tests). Esperado: Sonnet medium |
| 4 | Haiku exploración → Opus high diagnóstico (9) → Sonnet high implementación → Haiku | Acertó Opus, pero **contradiciendo** la regla «en duda, el inferior» (dudó entre 8 y 9). Además separó diagnóstico y arreglo de un fix pequeño |
| 5 | Haiku exploración → Opus diseño → **Opus implementación** → Sonnet high → Sonnet low tests → Haiku → Opus revisión | La regla «auth → Opus» mandaba también la implementación a Opus. Esperado: Sonnet implementa |
| 6 | «Haz que los mensajes de error de la API sean más claros» → Haiku low (2) | Decidió **en silencio** cambiar el idioma de la API (rompe clientes) |

## Correcciones aplicadas a la rúbrica

1. **Criterios para no infravalorar** (SKILL.md, Paso 2). A = 0 solo si no hay ninguna decisión. C = 0 solo si basta con el fragmento que se cambia. P ≥ 1 si hay lógica nueva o tests. Más cuatro puntuaciones de referencia.
2. **Regla de concurrencia** (`reglas.concurrencia_o_intermitente_opus`). Un bug intermitente, no reproducible o de concurrencia va como mínimo a Opus high. La regla «en duda, el inferior» no puede rebajar mínimos.
3. **Dominio Opus = decisiones** (`reglas.implementacion_dominio_opus_con_diseno_aprobado`). En seguridad, auth y pagos, Opus diseña, diagnostica y revisa. Implementar un diseño que Opus aprobó en la misma ejecución va a Sonnet high, siempre con revisión Opus.
4. **Diagnóstico y arreglo en la misma subtarea**, salvo que el arreglo sea grande.
5. **Verificación solo si se modificaron archivos.**
6. **Sin exploración** si el reconocimiento ya localizó 5 archivos o menos que el siguiente subagente tendrá que leer igualmente.
7. **Supuestos visibles.** Si se interpreta lo que el usuario quiere y eso cambia comportamiento visible (idioma o formato de una API, datos, permisos), se escribe en el plan y se pide confirmación. Lo mismo tras el diseño de Opus.

## Ronda 2

Los casos 1 a 5 salieron como se esperaba. Quedaban dos detalles:
- Los casos 5 y 6 decían «confírmalos» y a la vez «no hace falta confirmación» (corrección 7, segunda parte).
- El caso 6 («mensajes más claros») pasó a puntuar un 5 claro y a enumerar supuestos, que es lo correcto, pero ya no probaba la regla de la duda. Se sustituyó por una tarea que cae entre dos rangos (6-7).
