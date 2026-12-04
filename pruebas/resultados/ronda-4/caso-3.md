# Caso 3: Añade validación de email al formulario de registro con su test

## Plan del Portero
**Tarea:** Validar el formato del email en el registro, con su test · **Puntaje global:** 5/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Añadir la regla de formato de email en `validarRegistro` (`src/registro/formulario.js`, sustituye el TODO) y tests en `test/formulario.test.js`: emails inválidos rechazados, válido aceptado, y que el email vacío siga dando solo «obligatorio» | 1/1/1/1/1/0 = 5 | Sonnet | medium | Sonnet, primer plano | Una regla de validación con su test puntúa 5. Son dos archivos pequeños que ya conozco, así que el contexto del brief es mínimo. |
| 2 | Verificación: `npm test` (`node --test`) | n/a | Haiku | low | Haiku, después de la 1 | Es obligatoria cuando se modifican archivos. |

**Dependencias:** 2 depende de 1. No hay paralelismo, porque ambas partes tocan los mismos archivos y es una tarea pequeña. Dividirla en implementación y tests costaría más en briefs que lo que ahorra.

**Reglas aplicadas:** R = 1, así que no hay revisión de Opus. No es dominio Opus: es validación de formato, no autenticación. Sin exploración, porque ya se leyeron los dos archivos. Variables de entorno que pisen el enrutado: ninguna.

**Supuestos y avisos:**
- El formato se comprueba con una regex sencilla (`algo@dominio.tld`, sin espacios) y no con RFC completo.
- Se mantiene el mensaje de error con `campo: 'email'`. El texto nuevo sería «El email no tiene un formato válido».
- El email vacío sigue dando «El email es obligatorio», sin segundo error.
- No se normaliza el email (no hay `trim` ni `toLowerCase`). Si quieres normalizarlo, dímelo.
- Hay 12 archivos con cambios sin confirmar en el repositorio. La subtarea solo tocará los dos indicados.

**Confirmación:** no (2 subtareas, sin Opus xhigh/max, sin Fable y sin cambios visibles fuera de la validación pedida).

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0973_
