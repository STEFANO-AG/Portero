# Caso 3: Añade validación de email al formulario de registro con su test

## Plan del Portero
**Tarea:** Añadir validación de email al formulario de registro, con su test · **Puntaje global:** 5/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Añadir la validación de email en `src/registro/formulario.js` y sus tests en `test/formulario.test.js` (casos válidos e inválidos, vacío y espacios). Seguir las convenciones del módulo y de los tests existentes. | 5 (1/1/1/1/1/0) | Sonnet | medium | serie | Hay que elegir la regla de validación (A=1). Son 2 archivos (Al=1). Hay lógica nueva y tests (P=1). Cambia el comportamiento visible del registro (R=1). Hay que leer el módulo y los tests actuales (C=1). Puntaje 5, rango Sonnet medium. |
| 2 | Verificación: detectar y ejecutar los tests y el linter relacionados con los archivos modificados, sin modificar nada. | 1 (0/0/0/0/1/0) | Haiku | low | serie, tras 1 | Verificación obligatoria porque la subtarea 1 escribe archivos. |

**Dependencias:** 1 → 2
**Reglas aplicadas:** verificación siempre; en duda se elige el nivel inferior, con escalada Sonnet → Opus high si falla.
**Avisos:**
- No uso exploración previa. Ya localicé los archivos (`src/registro/formulario.js`, `test/formulario.test.js`; el `repositorio.js` del mismo módulo podría tocar emails) y se los paso por ruta al subagente.
- No hay git en el proyecto, así que no habrá `git diff` para revisar cambios a medias en una escalada.
- Supuesto: la validación será estructural (formato `algo@dominio.tld`, sin espacios, con recorte previo de espacios) y devolverá un error del mismo estilo que el resto de validaciones del formulario. No se verificará que el dominio exista ni se tocará `auth/login.js`. Si quieres una regla distinta, como RFC completa, dominios bloqueados o mensajes concretos, dímelo antes de ejecutar.
- No hay variables de entorno que alteren el enrutado, y no hace falta confirmación (2 subtareas, sin Opus xhigh ni Fable).

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0977_
