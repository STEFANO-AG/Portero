# Caso 5: Migra la autenticación de sesiones a JWT

## Plan del Portero
**Tarea:** Migrar la autenticación de sesiones (express-session) a JWT · **Puntaje global:** 8/12 (dominio Opus: autenticación) · **Modo:** --plan

Reconocimiento: el código de auth es pequeño y son 5 archivos o menos (`src/auth/sesiones.js` 20 líneas, `src/auth/login.js` 17, `src/app.js` 14, `package.json`). No hace falta exploración con Haiku.

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diseño de la migración. Decide dónde viaja el token, algoritmo, secreto, expiración, logout/revocación y si hay refresh. Define también la interfaz de `requiereLogin` y qué cambia en `/perfil`. | 2/1/1/2/1/0 = 7 | Opus | high | Primero | Dominio autenticación: las decisiones van a Opus. |
| 2 | Implementar el diseño en `src/auth/sesiones.js`, `src/auth/login.js`, `src/app.js` y `package.json` (sustituir `express-session` por `jsonwebtoken`). | 1/1/1/2/1/0 = 6 | Sonnet | high | Tras 1 | R=2: mínimo Sonnet high. Implementa un diseño que Opus ya aprobó. |
| 3 | Tests de login, ruta protegida, token inválido, token expirado y logout. Los archivos nuevos van en `test/`. | 1/1/1/1/1/0 = 5 | Sonnet | medium | Tras 2 | Lógica nueva con tests. |
| 4 | Verificación: ejecutar tests, linter y build sobre lo modificado. | 0/1/0/0/0/0 = 1 | Haiku | low | Tras 3 | Mecánica y de solo lectura. |
| 5 | Revisión final del `git diff`: seguridad del manejo del token, secreto por defecto y expiración. | 2/1/1/2/1/0 = 7 | Opus | high | Tras 4 | Obligatoria por R=2 y por ser dominio de seguridad. |

**Dependencias:** 1 → 2 → 3 → 4 → 5. No hay paralelismo útil, porque todo depende del diseño y toca los mismos archivos.
**Reglas aplicadas:** dominio Opus para las decisiones, Sonnet high para implementar con el diseño aprobado, R=2 con revisión final de Opus, y escalada máx. 2 por subtarea.
**Supuestos y avisos:**
- El token pasa de cookie de sesión a cabecera `Authorization: Bearer`. Es un cambio visible para los clientes.
- `POST /login` devolverá `{ token }`. El logout pasa a ser del lado del cliente, salvo que el diseño decida una lista de revocación.
- La expiración se mantiene en 8 h, como el `maxAge` actual.
- El secreto por defecto `'cambiar-esto'` no se debería conservar. El diseño puede exigir `JWT_SECRET` y fallar si falta.
- Hay 12 archivos con cambios sin confirmar en el repositorio. Conviene confirmarlos o guardarlos antes de ejecutar, para que el diff de la revisión sea limpio.
- No hay variables de entorno que pisen el enrutado.

**Confirmación:** sí. Los supuestos cambian el comportamiento visible (cookie → Bearer, logout, formato de respuesta de `/login`). Tras el diseño de la subtarea 1 se mostrará el plan actualizado antes de implementar.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1115_
