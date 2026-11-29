# Caso 2: Busca todos los TODO del repo y agrúpalos por archivo

## Plan del Portero
**Tarea:** Buscar todos los TODO del repo y agruparlos por archivo · **Puntaje global:** 1/12 · **Modo:** --plan

Mi reconocimiento ya localizó los TODO: 7 archivos con 1 coincidencia cada uno (7 en total).

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Modelo | Esfuerzo | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Leer los 7 archivos con TODO, extraer línea y texto de cada uno y devolverlos agrupados por archivo | 1 (0/1/0/0/0/0) | Haiku | low | única | Lectura pura y mecánica. Sin escritura, así que no hay verificación. |

Archivos que le pasaría con la ruta exacta:
- `src/utils.js`
- `src/app.js`
- `src/colas/worker.js`
- `src/colas/cola.js`
- `src/registro/formulario.js`
- `src/auth/login.js`
- `.claude/agents/portero-ligero.md`

**Dependencias:** ninguna · **Reglas aplicadas:** lectura pura → Haiku; en duda, nivel inferior.

**Avisos:**
- Supuesto: «TODO» se busca en mayúsculas y literal. No incluye `todo` ni `FIXME`. Los dos TODO de `.claude/agents/portero-ligero.md` y de otros archivos de `.claude/` forman parte de la configuración del Portero. Dime si quieres excluir `.claude/`.
- Paso 0: es una tarea barata, y hacerla yo mismo en sesión no sería más caro que delegarla. El plan sigue la rúbrica y la delega a Haiku.
- El repo no tiene git, y no hay variables de entorno que pisen el enrutado.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.1178_
