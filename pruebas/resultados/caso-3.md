# Caso 3: Añade validación de email al formulario de registro con su test

## Plan del Portero
**Tarea:** Añadir validación de formato de email al formulario de registro, con su test · **Puntaje global:** 5/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Validar el formato del email en `src/registro/formulario.js` (resolver el TODO de la línea 10) y añadir tests en `test/formulario.test.js`: emails inválidos rechazados y válidos aceptados | 5 (1/1/1/1/1/0) | Sonnet | medium | serie | Lógica nueva más tests. Elegir la regla de validación es A=1. Son 2 archivos, pero pequeños y ya localizados, así que no hace falta exploración. |
| 2 | Verificación: ejecutar `npm test` y comprobar que pasan los tests existentes y los nuevos | 1 (0/0/0/0/1/0) | Haiku | low | serie, después de 1 | Hay archivos modificados, así que la verificación es obligatoria. |

**Dependencias:** 1 → 2 · **Reglas aplicadas:** la rúbrica da 5 (Sonnet medium). R=1, así que no hay revisión con Opus. El código no está en un dominio Opus: es validación de formato, no seguridad. · **Avisos:** sin git, así que no hay `git diff` para revisar los cambios.

**Supuestos (ninguno cambia comportamiento visible de forma relevante):**
- Se mantiene el mensaje "El email es obligatorio" para email vacío o ausente. Para un email con formato inválido se añade un mensaje nuevo: "El email no tiene un formato válido".
- Se usa una regex pragmática (`algo@dominio.tld`, sin espacios), sin dependencias nuevas. No se aplica la RFC completa.
- Se recorta el email con `trim()` antes de validar, igual que con el nombre.
- Los tests existentes siguen igual. El primero espera solo el error "obligatorio" para `{}`, y eso se mantiene.

**Confirmación:** no hace falta (2 subtareas, sin Opus xhigh/max, sin Fable).

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1045_
