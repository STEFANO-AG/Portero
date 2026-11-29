# Caso 1: Renombra la variable usr a user en src/utils.js

## Plan del Portero
**Tarea:** Renombrar la variable `usr` a `user` en `src/utils.js` · **Puntaje global:** 1/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Renombrar `usr` → `user` en `src/utils.js` (parámetro en `nombreCompleto`, `esAdmin` y `saludo`, y sus usos) | 1 (0/0/0/0/1/0) | Haiku | low | solo | Cambio mecánico en 1 archivo. C=1 porque hay que revisar las 3 funciones juntas |
| 2 | Verificar: tests, linter y build relacionados | 0 (0/0/0/0/0/0) | Haiku | low | después de 1 | Verificación barata, solo lectura |

**Dependencias:** 1 → 2 · **Reglas aplicadas:** ninguna de las que suben nivel (R=0, sin dominio Opus) · **Avisos:**
- Reconocimiento: `src/utils.js` tiene 21 líneas. `usr` aparece en 7 lugares, todos en las líneas 4-14, y no aparece en ningún otro `.js` del proyecto.
- En `nombreCompleto`, `esAdmin` y `saludo` (líneas 4, 5, 8, 9, 12, 13 y 14) `usr` es un parámetro local. El renombrado no cambia la API pública: los llamadores pasan los argumentos por posición.
- Esto son unas 7 líneas en un archivo que no tengo en contexto, así que en vez de hacerlo yo sale más barato delegarlo en Haiku.
- No hay variables de entorno que pisen el enrutado. El repositorio no usa git, así que la revisión del diff no está disponible y la verificación se limita a los tests y herramientas que existan.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0937_
