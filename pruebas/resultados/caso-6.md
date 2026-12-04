# Caso 6: Unifica el manejo de errores: que todos los módulos lancen errores tipados y que la API responda siempre con el mismo formato

## Plan del Portero
**Tarea:** Errores tipados en todos los módulos y respuesta de la API con un único formato · **Puntaje global:** 7/12 (A/Al/P/R/C/I = 2/1/1/1/1/0) · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Nivel | Ejecutor | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Crear `src/errores.js` con `ErrorApp` y subclases `ErrorValidacion` (400), `ErrorNoEncontrado` (404), `ErrorConflicto` (409) y `ErrorNoAutorizado` (401), con `codigo`, `status` y `mensaje` | 2/0/1/1/0/0 → 4 | Sonnet medium | Portero | secuencial | Es el diseño base. Sustituye al `err.tipo` en cadena. |
| 2 | Migrar los módulos para que lancen errores tipados: `registro/formulario.js`, `registro/repositorio.js`, `colas/*`, `utils.js` y `auth/*` | 1/1/1/1/1/0 → 5 | Sonnet medium | Portero | tras 1 | Son unos 7 archivos pequeños, con lógica normal. Lo hago yo. |
| 3 | Reescribir `manejarError` para responder siempre `{ error: { codigo, mensaje, detalles? } }`. Los errores desconocidos dan 500 con un mensaje genérico, sin filtrar la traza. `requiereLogin` y `login` pasan a `next(err)` | 2/1/1/1/1/0 → 6 | Sonnet medium | Portero | tras 1 | Cambia el formato visible de la API. |
| 4 | Tests: errores tipados, formato de respuesta y casos 400, 401, 404, 409 y 500 | 0/1/1/0/1/0 → 3 | Sonnet low | Portero | tras 2 y 3 | Hay un solo test hoy (`test/formulario.test.js`). |

**Dependencias:** 1 → 2 y 3 → 4 · **Reglas aplicadas:** nivel por defecto, y en duda el nivel inferior. No hay dominio Opus: solo se unifica el formato de los errores de auth y no se cambia su lógica. Con R = 1 no hace falta revisión de Opus. · **Subagentes:** ninguno. Son unos 180 líneas y 11 archivos, así que delegar costaría más que hacerlo. «Todo lo hago yo en Sonnet: es lo mismo que trabajar con /model sonnet.»

**Supuestos y avisos (cambian comportamiento visible):**
- **Formato nuevo** `{ "error": { "codigo": "VALIDACION", "mensaje": "...", "detalles": [...] } }`. Hoy es `{ "error": "texto" }`, así que cualquier cliente que lea `error` como cadena se romperá. Dime si prefieres otro formato (por ejemplo RFC 7807) o mantener `error` como cadena y añadir `codigo` al lado.
- **Idioma de los mensajes:** español. Hoy están mezclados («No autorizado» junto a «Bad request» y «Not found»).
- Los códigos HTTP actuales se mantienen: 400, 401, 404, 409 y 500.
- El 500 sigue haciendo `console.error` y devuelve un mensaje genérico.
- Los errores de `colas/worker.js` seguirán sin pasar por HTTP. Solo se tipan y se registran.
- Los errores de JSON mal formado de `express.json()` también salen en el formato único, con código 400.

**Confirmación:** sí (el formato de la API cambia). Con `--plan` no se pregunta ni se ejecuta.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1212_
