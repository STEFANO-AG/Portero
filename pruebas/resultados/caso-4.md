# Caso 4: Hay una condición de carrera intermitente en el sistema de colas: a veces dos workers procesan el mismo trabajo

## Plan del Portero
**Tarea:** Corregir la condición de carrera por la que dos workers procesan el mismo trabajo · **Puntaje global:** 6/12 (A/Al/P/R/C/I = 1/1/2/1/1/0) · **Modo:** --plan

| # | Subtarea | Puntaje (A/Al/P/R/C/I) | Nivel | Ejecutor | Ejecución | Justificación |
|---|---|---|---|---|---|---|
| 1 | Diagnosticar y corregir `siguiente()` en `src/colas/cola.js`, y añadir un test de concurrencia en `test/` | 1/1/2/1/1/0 | Opus high | portero-experto | Subagente, primer plano | Bug intermitente y de concurrencia: la regla manda sobre el puntaje (6 daría Sonnet medium) |
| 2 | Verificar: ejecutar los tests y el linter del proyecto | – | – | Portero | Yo directamente | Un comando con la salida recortada |

**Hallazgo preliminar (sin modificar nada):** en `cola.js:11-15`, `siguiente()` lee el primer pendiente, hace `await reservar(trabajo)` (E/S simulada con retardo aleatorio de 0 a 5 ms) y solo después hace `pendientes.shift()`. Es un *check-then-act* con un `await` en medio. Dos workers pueden leer el mismo `pendientes[0]` antes de que alguno lo retire. El retardo aleatorio explica que sea intermitente. El arreglo probable es retirar el trabajo de forma síncrona antes del `await`, o serializar la reserva. Eso lo decide y lo confirma el experto con un test que reproduzca el fallo.

**Dependencias:** 2 depende de 1. · **Reglas aplicadas:** `concurrencia_o_intermitente_opus` y `en_duda_nivel_inferior`, que no rebaja los mínimos. · **Supuestos y avisos:**
- Se mantiene la API pública de `cola.js` (`encolar`, `siguiente`, `completar`, `estado`).
- No hay dominio de riesgo alto: es una cola en memoria, así que no pediría revisión final de Opus. El experto ya lo hace como Opus.
- El proyecto solo tiene `test/formulario.test.js`. Habrá que comprobar cómo se ejecutan los tests (`package.json`), y si no hay herramientas de verificación, lo diré en el reporte.
- Aviso de coste: un subagente arranca en frío con unos 10-20 mil tokens. Aun así Opus es obligatorio por la regla de concurrencia.

**Confirmación:** no (1 subtarea, Opus high, sin supuestos que cambien comportamiento visible).

Modo --plan: no se ha ejecutado nada ni se ha registrado. Para ejecutarlo, lanza `/portero Hay una condición de carrera intermitente en el sistema de colas: a veces dos workers procesan el mismo trabajo`.

---
_Modelos usados: claude-sonnet-5-5 · coste reportado: $0.115_
