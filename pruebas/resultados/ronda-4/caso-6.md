# Caso 6: Unifica el manejo de errores: que todos los módulos lancen errores tipados y que la API responda siempre con el mismo formato

## Plan del Portero
**Tarea:** Errores tipados en todos los módulos y respuesta de la API siempre con el mismo formato · **Puntaje global:** 7/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Crear la jerarquía de errores tipados (`AppError` con `tipo`, `codigo` y `status`, más validación, no encontrado, conflicto, no autorizado e interno). Reescribir `src/api/errores.js` y registrarlo en `src/app.js` para que responda siempre `{error:{codigo,mensaje}}` | 2/1/1/1/1/0 = 6 | Sonnet | medium | Primero | Hay que diseñar el formato y la jerarquía. Es lógica nueva y toca pocos archivos. |
| 2 | Migrar `src/registro/formulario.js`, `src/registro/repositorio.js` y `src/utils.js` a errores tipados. Actualizar `test/formulario.test.js` | 1/1/1/1/1/0 = 5 | Sonnet | medium | Paralelo con 3 y 4 | Hay lógica y tests. Ya existe un diseño que seguir. |
| 3 | Migrar `src/colas/cola.js` y `src/colas/worker.js`. El `catch` del worker debe conservar y propagar el tipo de error | 1/1/1/1/1/0 = 5 | Sonnet | medium | Paralelo con 2 y 4 | Si el worker resulta tener concurrencia o reintentos delicados, subo a Opus high. |
| 4 | Migrar `src/auth/login.js` y `src/auth/sesiones.js`. Los 401 pasan a lanzar un error tipado y dejan de responder directamente | 1/1/1/1/1/0 = 5 | Sonnet | high | Paralelo con 2 y 3 | Es un módulo de autenticación. Solo cambia cómo se emiten los errores, no la lógica de acceso. Subo a high por precaución. |
| 5 | Verificación: ejecutar tests, linter y comprobar que no queda ningún `res.status(...).json` de error fuera del manejador central | 0/1/0/0/1/0 = 2 | Haiku | low | Última | Solo lectura y ejecución. |

**Dependencias:** 1 → (2, 3, 4 en paralelo) → 5 · **Reglas aplicadas:** lectura pura y ejecución en Haiku; autenticación como dominio Opus (aquí no se decide lógica de acceso, así que implemento en Sonnet high); en duda, el nivel inferior con escalada activa (Sonnet → Opus high).

**Supuestos y avisos:**
- **Formato único de respuesta:** `{ "error": { "codigo": "VALIDACION", "mensaje": "..." } }`. Hoy el campo `error` es un texto suelto y los mensajes son inconsistentes ("Bad request", "Error", "Credenciales inválidas"). El cambio rompe a quien lea `error` como cadena.
- **Idioma de los mensajes:** se unifican en español, y los códigos de estado HTTP se mantienen (400, 401, 404, 409, 500). Hoy hay mezcla de inglés y español.
- **Errores no tipados:** pasan a 500 con mensaje genérico, sin filtrar detalles internos.
- El reconocimiento no encontró `throw` en `registro/` ni en `utils.js`. Si esos módulos devuelven `null` o códigos en vez de lanzar, la subtarea 2 será más grande de lo previsto.
- El `README.md` no se toca, salvo que pidas documentar el formato.

**Confirmación:** sí. El formato de la API cambia y es visible para los clientes.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1044_
