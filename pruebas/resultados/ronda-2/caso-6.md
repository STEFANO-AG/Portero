# Caso 6: Haz que los mensajes de error de la API sean más claros

## Plan del Portero
**Tarea:** Hacer más claros los mensajes de error de la API · **Puntaje global:** 5/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Reescribir los mensajes de `src/api/errores.js` (400, 404, 409, 500) para que expliquen qué pasó y qué hacer. Mantener el campo `error` y añadir un `codigo` estable. Añadir un test del manejador en `test/`. | 5 (1/1/1/1/1/0) | Sonnet | medium | serie | Hay que decidir textos y formato (A=1). Se escribe un test nuevo (P=1). Cambia lo que ven los clientes (R=1). Con 5 puntos le toca Sonnet medium. |
| 2 | Verificación: ejecutar los tests y el linter relacionados con los archivos modificados, sin modificar nada. | 1 (0/0/0/0/1/0) | Haiku | low | tras 1 | Hay que verificar siempre que se modifican archivos. |

**Dependencias:** 1 → 2

**Reglas aplicadas:** el puntaje de 5 cae en Sonnet medium. Ninguna regla de riesgo 2 ni de dominio Opus aplica. No hace falta confirmación: hay 2 subtareas y ningún Opus xhigh.

**Reconocimiento:** hice 1 llamada a Bash. El manejador está en `src/api/errores.js` y tiene 10 líneas. Ahora devuelve textos genéricos: `Bad request`, `Not found`, `Error` e `Internal error`. Están en inglés, mientras el resto del proyecto usa español. Otros errores de la API están en `src/auth/login.js:8` y `src/auth/sesiones.js:15`; ya son claros. Solo hay un test, `test/formulario.test.js`, y no cubre el manejador de errores.

**Supuestos (confírmalos antes de ejecutar):**
1. Los mensajes pasan a español, como el resto del proyecto. Esto cambia lo que ven los clientes de la API.
2. Se mantiene la clave `error` con el texto legible, para no romper a los clientes actuales. Se añade `codigo` (por ejemplo `validacion`, `no_encontrado`, `conflicto`, `error_interno`).
3. En el 400 se incluye `err.detalles` o `err.message` si el error los trae. En el 500 no se filtran datos internos.
4. No se tocan `login.js` ni `sesiones.js`, porque sus mensajes ya son claros y están en el ámbito de autenticación.

**Avisos:** esta ejecución no usa git, así que no habrá `git diff` para revisar los cambios. Si el análisis de tokens sale distinto, el ahorro será una estimación.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1139_
