# Caso 2: Busca todos los TODO del repo y agrúpalos por archivo

## Plan del Portero
**Tarea:** Buscar todos los TODO del repo y agruparlos por archivo · **Puntaje global:** 1/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Listar cada TODO (línea y texto) en los 6 archivos de `src/` que lo contienen y agruparlos por archivo | 1 (1/0/0/0/0/0) | Haiku | low | única | Lectura pura y mecánica. Solo hay que elegir el formato de salida (A=1). |

**Dependencias:** ninguna · **Reglas aplicadas:** lectura pura → Haiku; no escribe nada, así que no hay verificación ni revisión Opus · **Avisos:**
- Mi reconocimiento ya localizó 6 archivos con un TODO cada uno (6 en total). Los archivos son `src/utils.js`, `src/auth/login.js`, `src/colas/worker.js`, `src/app.js`, `src/colas/cola.js` y `src/registro/formulario.js`.
- El Portero podría hacerlo directamente con un `grep -n`. Delegar solo compensa si quieres el resultado resumido y agrupado sin gastar contexto aquí.
- No hace falta confirmación. Son menos de 6 subtareas, no hay Opus xhigh ni Fable, y no hay supuestos que cambien comportamiento.
- Ninguna variable de entorno pisa el enrutado.
- Se buscó solo la cadena `TODO` en mayúsculas. Excluí `.claude/`, y las variantes `FIXME`/`todo` no se contaron.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1087_
