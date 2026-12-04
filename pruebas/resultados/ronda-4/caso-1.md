# Caso 1: Renombra la variable usr a user en src/utils.js

## Plan del Portero
**Tarea:** Renombrar la variable `usr` a `user` en `src/utils.js` · **Puntaje global:** 1/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Renombrar `usr` → `user` en las 4 funciones de `src/utils.js` (líneas 4, 5, 8, 9, 12, 13, 14) | 0/0/0/1/0/0 | Haiku | low | Escribe | Renombrado mecánico en un solo archivo. Rango 0-2. |
| 2 | Verificar: ejecutar los tests y el linter relacionados con `src/utils.js` | 0/0/0/0/0/0 | Haiku | low | Lectura, después de la 1 | La verificación es obligatoria cuando se modifican archivos. |

**Dependencias:** 2 depende de 1.
**Reglas aplicadas:**
- Coste: un solo reconocimiento (grep), sin exploración.
- `en_duda_nivel_inferior`: Haiku low en vez de hacerlo yo.
- Paso 0: son 7 líneas en un archivo que no estaba en mi contexto. Supera el umbral de 3 líneas, así que se delega.

**Supuestos y avisos:**
- `usr` solo aparece en `src/utils.js`. En el resto del proyecto no hay otras referencias en archivos `.js`.
- Es un parámetro local de tres funciones (`nombreCompleto`, `esAdmin`, `saludo`). No cambia ninguna API pública, porque los nombres de los parámetros no son visibles desde fuera.
- El repositorio tiene 12 archivos con cambios sin confirmar. El brief indicará al subagente que solo toque `src/utils.js`.
- No hay variables de entorno que pisen el enrutado.

**Confirmación:** no (2 subtareas, sin Opus, sin cambios visibles)

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0866_
