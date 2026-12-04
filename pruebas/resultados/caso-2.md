# Caso 2: Busca todos los TODO del repo y agrúpalos por archivo

## Plan del Portero
**Tarea:** buscar todos los TODO del repo y agruparlos por archivo · **Puntaje global:** 1/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Nivel | Ejecutor | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Localizar los TODO con `git grep -n TODO` y agruparlos por archivo | 1/0/0/0/0/0 | Haiku low | Portero | Directa | Lectura pura. Hay 6 coincidencias en 6 archivos, así que no compensa delegar. |

**Dependencias:** ninguna · **Reglas aplicadas:** solo lectura → Haiku, y el ejecutor es el Portero porque hay menos de 6 archivos · **Supuestos y avisos:** el reconocimiento solo contó las líneas con `TODO` en mayúsculas dentro de los archivos que git rastrea. No incluye `FIXME`, `todo` en minúsculas, ni archivos ignorados o sin añadir. Los 60 archivos con cambios sin confirmar sí se contarían si están rastreados. · **Confirmación:** no

Resumen del reconocimiento, con una coincidencia en cada archivo:
- `src/app.js`
- `src/auth/login.js`
- `src/colas/cola.js`
- `src/colas/worker.js`
- `src/registro/formulario.js`
- `src/utils.js`

Sin delegación, la ejecución real sería una sola llamada con `git grep -n TODO`. Tardaría muy poco.

Modo --plan: no se ha ejecutado nada.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0997_
