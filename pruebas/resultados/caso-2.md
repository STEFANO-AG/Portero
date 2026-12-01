# Caso 2: Busca todos los TODO del repo y agrúpalos por archivo

## Plan del Portero
**Tarea:** Buscar todos los TODO del repo y agruparlos por archivo · **Puntaje global:** 1/12 · **Modo:** --plan

Reconocimiento (1 llamada): hay 7 coincidencias de `TODO` en 7 archivos.

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Listar cada TODO con su número de línea y texto, y agruparlos por archivo (solo lectura) | 0/1/0/0/0/0 = 1 | Haiku | low | `portero-ligero` | Lectura pura y mecánica. |

**Dependencias:** ninguna. No hay subtareas que modifiquen archivos, así que no hace falta verificación ni revisión con Opus.

**Reglas aplicadas:** lectura pura → Haiku.

**Supuestos y avisos:**
- Los archivos con TODO son `src/utils.js`, `src/app.js`, `src/auth/login.js`, `src/colas/worker.js`, `src/colas/cola.js`, `src/registro/formulario.js` y `.claude/agents/portero-ligero.md`.
- Supongo que cuentan solo las coincidencias de `TODO` en mayúsculas. No he buscado `FIXME` ni `todo` en minúsculas.
- El archivo `.claude/agents/portero-ligero.md` es configuración del propio Portero, no código del proyecto. Lo incluiría en el listado, marcado aparte.
- La tarea es tan pequeña que también podría hacerla yo mismo con una llamada más. Delegarla a Haiku ahorra poco, pero es lo previsto por la regla de lectura pura.

**Confirmación:** no

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1028_
