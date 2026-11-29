# Caso 5: Migra la autenticación de sesiones a JWT

## Plan del Portero
**Tarea:** Migrar la autenticación de sesiones a JWT · **Puntaje global:** 10/12 (A2/Al1/P1/R2/C2/I0 → dominio Opus) · **Modo:** --plan

Reconocimiento: el código de auth está en `src/auth/sesiones.js` y `src/auth/login.js`. También lo usan `src/app.js` y `package.json`, que declara las dependencias. Hay un solo test, `test/formulario.test.js`, y no cubre auth. No hay git.

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diseño de la migración. Decide la librería JWT, la expiración, los refresh tokens, dónde se guarda el token, la revocación y qué pasa con las sesiones existentes. Propone subtareas. | 10 (2/1/1/2/2/0) | Opus | high | serie | Dominio auth, así que las decisiones van a Opus. Las rutas ya están localizadas, por lo que se omite la exploración con Haiku. |
| 2 | Implementar JWT en `sesiones.js` y `login.js`: emitir y verificar tokens, y quitar el almacén de sesiones. | provisional, ~7 (1/1/1/2/1/0) | Sonnet | high | serie, tras 1 | R=2 y diseño ya aprobado por Opus (`implementacion_dominio_opus_con_diseno_aprobado`). |
| 3 | Adaptar el middleware y las rutas de `src/app.js`, y añadir la dependencia en `package.json`. | provisional, ~5 (1/1/1/2/1/0) | Sonnet | high | serie, tras 2 | R=2 sube el mínimo a Sonnet high. Se puede fusionar con la 2 según el diseño. |
| 4 | Tests de emisión, verificación, expiración y token inválido. | provisional, ~5 (1/1/1/1/1/0) | Sonnet | medium | paralelo con 3 | Hay que escribir lógica nueva. |
| 5 | Verificación: tests, linter y build. | 1 | Haiku | low | serie | Se modificaron archivos. |
| 6 | Revisión final del diff. No hay git, así que se revisarán los archivos tocados. | 10 | Opus | high | serie | R=2 obliga a la revisión final con Opus. |

**Dependencias:** 1 → 2 → (3 ‖ 4) → 5 → 6
**Reglas aplicadas:** dominio Opus (auth), R=2 (Sonnet high como mínimo más revisión Opus), diseño con Opus por puntaje global ≥9.
**Avisos:**
- Las subtareas 2 a 4 son provisionales. Las concreto y puntúo con el diseño de la 1.
- **Pediría confirmación antes de implementar** (el plan lo exige salvo con `--auto`). El diseño decidirá cosas visibles, como invalidar las sesiones activas y cambiar cómo se guarda el cliente, y puede cambiar permisos.
- Supuestos a validar: el servidor es Node, como indica `package.json`. Los tokens se firman con un secreto o clave por variable de entorno. No hay clientes externos que dependan de la cookie de sesión.
- Sin git no hay `git diff` ni forma sencilla de revertir. Recomiendo copiar `src/` antes de ejecutar.
- Tokens y ahorro: sin datos de calibración. Calculo que casi todo el gasto irá a Opus (diseño y revisión), con ahorro moderado.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1103_
