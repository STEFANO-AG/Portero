# Caso 3: Añade validación de email al formulario de registro con su test

## Plan del Portero
**Tarea:** Validar el formato del email en el registro, con su test · **Puntaje global:** 5/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Nivel | Ejecutor | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Sustituir el `TODO` de `src/registro/formulario.js` por una validación de formato de email | 1/1/1/1/1/0 = 5 | Sonnet medium | Portero | Directa | Regla acotada en 2 archivos, sin datos persistentes ni seguridad |
| 2 | Añadir tests en `test/formulario.test.js`: emails inválidos y vacío, con un único error por campo | (incluida en 1) | Sonnet medium | Portero | Directa | Mismo módulo. Se agrupa para no abrir otro ejecutor |

**Dependencias:** el 2 va después del 1. Después ejecuto `npm test` con la salida recortada.
**Reglas aplicadas:** ninguna de dominio Opus. R=1 porque el cambio altera el comportamiento del registro, sin tocar datos ni seguridad. En duda, el nivel inferior.
**Supuestos y avisos:**
- Uso una regex simple, `^[^\s@]+@[^\s@]+\.[^\s@]+$` sobre el valor con `trim()`, sin dependencias nuevas.
- Mensaje de error en español: «El email no tiene un formato válido».
- Un email vacío sigue dando «El email es obligatorio». El formato solo se valida si hay valor, así que no hay dos errores en el mismo campo.
- Los tests existentes siguen pasando. `validarRegistro({})` mantiene el orden `nombre, email, password`.
- Ningún supuesto cambia comportamiento visible de forma relevante, así que no hace falta confirmar.
- Todo lo hago yo en Sonnet: es lo mismo que trabajar con /model sonnet.

**Confirmación:** no

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1126_
