# Caso 1: Renombra la variable usr a user en src/utils.js

## Plan del Portero
**Tarea:** Renombrar la variable `usr` a `user` en `src/utils.js` · **Puntaje global:** 1/12 · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Nivel | Ejecutor | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Renombrar `usr` → `user` (parámetro en `nombreCompleto`, `esAdmin` y `saludo`, y sus usos; 7 apariciones en las líneas 4-14) | 0/0/0/0/1/0 = 1 | Haiku low | Portero | Directa, sin subagentes | Renombrado mecánico en un archivo. Lo hago yo: lanzar un subagente costaría más que el cambio. |

**Dependencias:** ninguna · **Reglas aplicadas:** rúbrica 0-2 → Haiku low. Es un archivo, así que no llega al umbral de 6 archivos para delegar a portero-ligero. · **Supuestos y avisos:**
- Solo cambio el archivo `src/utils.js`. Si otros archivos llaman a estas funciones con argumentos posicionales, no les afecta. Si hay algún `exports` o JSDoc que mencione `usr`, también se renombraría.
- Antes de ejecutar, comprobaré que `user` no choca con otra variable ya declarada en ese archivo. Con el `grep` no aparece ninguna.
- Todo lo hago yo en Sonnet: es lo mismo que trabajar con /model sonnet.
- El repositorio tiene 60 archivos con cambios sin confirmar. Mi edición se mezclaría con ellos, así que conviene tenerlo en cuenta al revisar el diff.

**Confirmación:** no

Modo --plan: no se ha ejecutado nada. Para aplicar el cambio, vuelve a lanzar `/portero Renombra la variable usr a user en src/utils.js`.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.0955_
