# Caso 4: Hay una condición de carrera intermitente en el sistema de colas: a veces dos workers procesan el mismo trabajo

## Plan del Portero
**Tarea:** Corregir la condición de carrera intermitente en las colas, por la que dos workers procesan el mismo trabajo · **Puntaje global:** 6/12 (sube a Opus por regla) · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diagnosticar y corregir la reclamación no atómica de trabajos, y añadir un test de concurrencia. Archivos: `src/colas/cola.js` y `src/colas/worker.js`, más el archivo de tests que corresponda. | 1/1/2/1/1/0 = 6 | Opus | high | Primero | Es un bug intermitente entre procesos. La regla `concurrencia_o_intermitente_opus` obliga a Opus high como mínimo. Diagnóstico y arreglo van juntos. |
| 2 | Verificar: ejecutar tests y linter relacionados con los archivos modificados. | 0/0/0/0/0/0 = 0 | Haiku | low | Después de la 1 | Es mecánico y solo lee. |

**Dependencias:** la 2 depende de la 1. · **Reglas aplicadas:** `concurrencia_o_intermitente_opus`, `solo_lectura_haiku` (la verificación) y `en_duda_nivel_inferior` (R=1, así que no hay revisión final de Opus). · **Supuestos y avisos:**
- Hice un reconocimiento de una sola llamada. Solo encontré `src/colas/worker.js` y `src/colas/cola.js`, así que no hace falta una exploración previa con Haiku.
- Supongo que la corrección es de **atomicidad en la reclamación del trabajo** (un lock, un compare-and-set o un `UPDATE ... WHERE estado='pendiente'`). No cambia la API pública ni el comportamiento visible.
- Si el diagnóstico apunta a que el almacén externo (Redis o base de datos) necesita un cambio de esquema o de semántica, el experto debe parar y avisar, no decidirlo en silencio.
- Hay 12 archivos con cambios sin confirmar en el repositorio. Los subagentes deben tocar solo los archivos listados.
- No hay variables de entorno que pisen el enrutado. · **Confirmación:** no (2 subtareas, Opus high y sin cambios de comportamiento visible).

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0965_
