# Caso 5: Migra la autenticación de sesiones a JWT

## Plan del Portero
**Tarea:** Migrar la autenticación de sesiones a JWT · **Puntaje global:** 10/12 · **Modo:** --plan

Reconocimiento (2 llamadas): el código de autenticación está en `src/auth/sesiones.js` y `src/auth/login.js`. `src/app.js` y `package.json` también hacen referencia a sesiones o auth. Ya hay 4 archivos localizados, así que no hace falta una exploración con Haiku. Se pasan las rutas directamente al diseño. Solo hay un test, `test/formulario.test.js`, y no cubre auth.

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diseño de la migración: formato del token (claims, expiración, refresh), algoritmo y gestión del secreto, revocación/logout, cambios en middleware y rutas, orden de implementación | 8 (2/1/1/2/1/0)* | Opus | high | primero | Dominio Opus (autenticación/seguridad): las decisiones de diseño van a Opus, con mínimo esfuerzo high |
| 2 | Implementar según el diseño: emitir y verificar JWT en `src/auth/login.js` y `src/auth/sesiones.js`, ajustar `src/app.js`, añadir la dependencia en `package.json` (provisional) | 7 (1/1/2/2/1/0) | Sonnet | high | tras 1 | R=2, así que mínimo Sonnet high. Implementa un diseño ya aprobado por Opus (`implementacion_dominio_opus_con_diseno_aprobado`) |
| 3 | Tests de emisión, verificación, expiración y token inválido (provisional; el archivo y el framework se concretan con el diseño) | 5 (1/1/1/1/1/0) | Sonnet | medium | tras 2 | Lógica nueva de tests (P=1), riesgo moderado |
| 4 | Verificación: ejecutar tests, linter y build de los archivos modificados | 1 (0/0/0/0/1/0) | Haiku | low | tras 3 | Verificación barata, solo lectura |
| 5 | Revisión final del diff de seguridad | 8 (1/1/1/2/1/0) | Opus | high | tras 4 | Hay R=2, así que se añade revisión final con Opus |

\* Ese puntaje (8) iría a Sonnet high por la rúbrica, pero la regla de dominio Opus lo sube a Opus high.

**Dependencias:** 1 → 2 → 3 → 4 → 5 · **Reglas aplicadas:** dominio Opus (autenticación), R=2 con mínimo Sonnet high, revisión final con Opus, verificación siempre · **Avisos:**
- Las subtareas 2 y 3 son provisionales: se concretan y puntúan con el resultado del diseño.
- Posibles supuestos a confirmar con el diseño. Cambian comportamiento visible: sesiones existentes invalidadas al desplegar, duración del token y estrategia de logout/revocación.
- El proyecto no es un repositorio git, así que la revisión final no puede usar `git diff`. Se pedirá al revisor que compare los archivos listados.
- Sin variables de entorno que pisen el enrutado.
- No hace falta confirmación: 5 subtareas, sin xhigh/max ni Fable.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1118_
