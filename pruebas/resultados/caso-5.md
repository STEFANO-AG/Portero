# Caso 5: Migra la autenticación de sesiones a JWT

## Plan del Portero
**Tarea:** Migrar la autenticación de sesiones (express-session) a JWT · **Puntaje global:** 10/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Nivel | Ejecutor | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diseño de la migración: dónde se guarda el token (cabecera o cookie), expiración, refresh y revocación, gestión del secreto y algoritmo de firma, y compatibilidad con `req.session.usuarioId` | 2/1/1/2/1/0 = 7 (la tarea entera: 9-10 por dominio) | Opus high | portero-experto | Primero, sin implementar | Autenticación es dominio Opus: las decisiones de diseño van a Opus (reglas 3 y 2) |
| 2 | Implementar el diseño en `src/auth/login.js`, `src/auth/sesiones.js`, `src/app.js` y `package.json` (añadir `jsonwebtoken`, quitar `express-session`) | 1/1/1/2/1/0 = 6 | Sonnet high | Portero | Directo, con el diseño aprobado | Implementar un diseño aprobado por Opus (Sonnet high); son solo 3 archivos de 51 líneas |
| 3 | Tests de login, ruta protegida, token expirado y token manipulado en `test/` | 1/1/1/1/1/0 = 5 | Sonnet medium | Portero | Después de la 2 | Hoy solo existe `formulario.test.js`; no hay tests de auth |
| 4 | Revisión final del diff | — | Opus high | portero-experto | Después de verificar | R = 2 y no lo hizo Opus, así que la revisión es obligatoria |

**Dependencias:** 1 → 2 → 3 → verificación → 4.
**Reglas aplicadas:** autenticación = dominio Opus; R = 2 exige mínimo Sonnet high y revisión final de Opus; implementación con diseño aprobado en Sonnet high.

**Supuestos y avisos:**
- Se asume que los clientes enviarán `Authorization: Bearer <token>`. Si hoy dependen de una cookie de sesión, el cambio afecta al comportamiento visible.
- Se asume un secreto en una variable de entorno (`JWT_SECRET`), con HS256 y expiración corta. Falta decidir el refresh y la revocación (logout). Un JWT sin estado no se invalida solo, y el diseño debe resolverlo.
- El repositorio tiene 60 archivos con cambios sin confirmar. Conviene hacer un commit o stash antes de ejecutar, para aislar el diff de la migración.
- La subtarea 2 la hago yo en Sonnet. Solo se delega a Opus el diseño y la revisión.

**Confirmación:** sí. El diseño cambia el formato de autenticación de la API, que es comportamiento visible.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1124_
