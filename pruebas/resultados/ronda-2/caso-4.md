# Caso 4: Hay una condición de carrera intermitente en el sistema de colas: a veces dos workers procesan el mismo trabajo

## Plan del Portero
**Tarea:** Diagnosticar y corregir la condición de carrera intermitente por la que dos workers procesan el mismo trabajo · **Puntaje global:** 6/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diagnosticar la causa, corregirla y añadir un test que la demuestre. Archivos: `src/colas/cola.js`, `src/colas/worker.js` y los tests de `test/`. | 6 (1/1/2/1/1/0) | Opus | high | serie | El puntaje daría Sonnet medium, pero la regla de concurrencia o bug intermitente fija Opus high como mínimo. Diagnóstico y arreglo van juntos. |
| 2 | Verificación: ejecutar tests, linter y build relacionados con los archivos modificados, sin modificar nada. | 1 (0/0/0/0/1/0) | Haiku | low | tras 1 | Verificación barata obligatoria porque la subtarea 1 modifica archivos. |

**Dependencias:** 1 → 2 · **Reglas aplicadas:**
- Concurrencia o intermitente: Opus high como mínimo.
- Diagnóstico y arreglo en la misma subtarea.
- Verificación con Haiku.
- No hace falta exploración: mi reconocimiento ya localizó los archivos (2) y se pasan por ruta en el brief.

**Avisos:**
- **Riesgo:** puntué R=1. Si estos trabajos implican pagos o borrado de datos, subiría a R=2. Entonces haría falta una revisión final con Opus y el arreglo no bajaría de Sonnet high.
- **Supuesto:** el arreglo debe garantizar que un trabajo lo reclame un solo worker de forma atómica. No debe cambiar la API pública de la cola.
- **Confirmación:** no hace falta, porque son 2 subtareas y ninguna usa xhigh, max ni Fable.
- **Escalada:** si Opus falla o pide escalar, me detengo y pregunto.
- **Variables de entorno:** ninguna pisa el enrutado.
- **Reconocimiento:** no hay git en el proyecto, así que el subagente no podrá usar `git diff`.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0981_
