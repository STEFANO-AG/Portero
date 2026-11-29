# Caso 6: Unifica el manejo de errores: que todos los módulos lancen errores tipados y que la API responda siempre con el mismo formato

## Plan del Portero
**Tarea:** Errores tipados en todos los módulos y respuesta de la API siempre con el mismo formato · **Puntaje global:** 7/12 · **Modo:** --plan

Reconocimiento (1 llamada): 10 archivos en `src/` más 1 test. Hoy `src/api/errores.js` solo reconoce `err.tipo` con textos inconsistentes ("Bad request", "Error", "Internal error"). En `src/auth/login.js:8` y `src/auth/sesiones.js:15` se responde directamente con `res.status(401).json({ error: '...' })`, saltándose el manejador. `src/colas/worker.js:10` tiene un `catch` que habrá que revisar.

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Crear jerarquía de errores tipados (`AppError` y subclases: validación, no encontrado, conflicto, no autorizado, interno) y reescribir `manejarError` con un único formato de respuesta, más tests del manejador (`src/api/errores.js`, `test/`) | 5 (1/1/1/1/1/0) | Sonnet | medium | serie, primero | Hay que escribir lógica nueva y decidir el formato. Está acotado a 1-2 archivos. |
| 2a | Migrar `src/auth/*` y `src/app.js`: lanzar errores tipados y pasarlos por `next(err)` en lugar de `res.status().json()` | 5 (1/1/1/1/1/0) | Sonnet | medium | paralelo con 2b | Toca autenticación, pero solo la forma de responder. No cambia la lógica de seguridad, así que R=1 y no cae en dominio Opus. |
| 2b | Migrar `src/registro/*`, `src/colas/*` y `src/utils.js` a errores tipados, y ajustar el `catch` del worker | 5 (1/1/1/1/1/0) | Sonnet | medium | paralelo con 2a | No hay solape de archivos con 2a. |
| 3 | Verificación: tests, linter y build, sin modificar nada | 1 (0/1/0/0/0/0) | Haiku | low | serie, al final | Verificación mecánica. |

**Dependencias:** 1 → 2a, 2b → 3 · **Reglas aplicadas:** en caso de duda se elige el nivel inferior (Sonnet medium, con escalada activa); no hay R=2, así que no hay revisión final con Opus; el puntaje global es menor que 9 y no hay dominio Opus, así que no hace falta una fase de diseño con Opus · **Avisos:** no hay git, así que las escaladas no podrán revisar `git diff` y los subagentes tendrán que listar los archivos que tocan.

**Supuestos (cambian comportamiento visible, así que habría que confirmar antes de ejecutar):**
1. Formato único: `{ "error": { "codigo": "VALIDACION", "mensaje": "...", "detalles": [] } }`. Cambia el actual `{ "error": "texto" }`, y los clientes que lean `error` como cadena se romperían.
2. Los mensajes se mantienen en español. Los 500 no filtran detalles internos.
3. Los códigos HTTP actuales se conservan (400, 401, 404, 409, 500). Los 401 de login y sesiones pasan a ser errores tipados con el mismo código.
4. El `test/formulario.test.js` existente se adapta si depende del formato antiguo.

**Confirmación necesaria:** sí, por el cambio de formato de la API (supuesto 1).

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1087_
