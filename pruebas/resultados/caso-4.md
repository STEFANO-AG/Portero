# Caso 4: Hay una condición de carrera intermitente en el sistema de colas: a veces dos workers procesan el mismo trabajo

## Plan del Portero
**Tarea:** Diagnosticar y arreglar la condición de carrera intermitente por la que dos workers procesan el mismo trabajo · **Puntaje global:** 9/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diagnosticar la causa en `src/colas/cola.js` y `src/colas/worker.js`, corregirla y añadir un test que la demuestre | 9 (1/1/2/2/2/1→ ver nota) | Opus | high | serie | Concurrencia y bug intermitente: regla 4, mínimo Opus high. R=2 porque afecta a la integridad del procesamiento |
| 2 | Verificar: tests, linter y build de los archivos modificados | 1 (0/0/0/0/1/0) | Haiku | low | tras 1 | Verificación barata, solo lectura |
| 3 | Revisión final del diff con Opus | 9 (1/1/2/2/2/0 → Opus high por regla) | Opus | high | tras 2 | Se añade por R=2 |

**Nota sobre el puntaje de la subtarea 1:** el desglose real es A=1, Al=1, P=2, R=2, C=1, I=0, que suma 7. Normalmente daría Sonnet high. La regla 4 de concurrencia o intermitente sube el mínimo a Opus high. Además, R=2 exige la revisión final con Opus. El puntaje global de la tarea (9) coincide con ese nivel.

**Dependencias:** 1 → 2 → 3
**Reglas aplicadas:** concurrencia o intermitente (Opus high como mínimo), R=2 (revisión final con Opus), diagnóstico y arreglo en la misma subtarea.
**Reconocimiento:** solo hay dos archivos de colas (`src/colas/cola.js` y `src/colas/worker.js`), así que no hace falta una exploración previa. Opus recibirá las rutas directamente.
**Supuestos:** el arreglo debe mantener la API pública actual de la cola. No cambia comportamiento visible.
**Confirmación:** no haría falta. Hay 3 subtareas, ninguna usa xhigh, max ni Fable, y ningún supuesto cambia comportamiento visible.
**Avisos:** el directorio no es un repositorio git, así que la revisión final tendrá que comparar los archivos directamente, sin `git diff`. Conviene que la subtarea 1 guarde copias de los originales o liste los cambios en DATOS.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0967_
