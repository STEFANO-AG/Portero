#!/usr/bin/env bash
# Benchmark: El Portero (/portero --auto, como plugin) frente a sesiones normales de Claude Code con Sonnet y con Opus.
# Cada tarea se ejecuta en una copia limpia de pruebas/proyecto-ejemplo; al terminar se pasa un test de
# aceptación que el agente no ha visto. GASTA TOKENS (unos 4 $ de precio API por pasada de los tres modos).
#
#   pruebas/benchmark/ejecutar.sh [T1 T2 T3 T4 T5]
#   PORTERO_REP=2 pruebas/benchmark/ejecutar.sh ...   # otra repetición (se guarda como T1~r2, etc.)
#   PORTERO_MODOS="portero sonnet" pruebas/benchmark/ejecutar.sh ...   # solo esos modos (por defecto los tres)
#
# Resultados: pruebas/benchmark/resultados/*.json y el resumen pruebas/benchmark/resultados.md
set -uo pipefail
aqui="$(cd "$(dirname "$0")" && pwd)"
export PORTERO_E2E_SALIDA="${aqui}/resultados"
tareas=("$@"); [ ${#tareas[@]} -gt 0 ] || tareas=(T1 T2 T3 T4 T5)
sufijo=""; [ "${PORTERO_REP:-1}" = 1 ] || sufijo="~r${PORTERO_REP}"
for t in "${tareas[@]}"; do
  for modo in ${PORTERO_MODOS:-portero sonnet opus}; do
    "${aqui}/../e2e.sh" "${t}${sufijo}" "$modo" "$(cat "${aqui}/tareas/${t}/tarea.txt")" \
      --aceptacion "${aqui}/tareas/${t}/aceptacion.test.js" &
  done
done
wait
python3 "${aqui}/informe.py" "${aqui}/resultados" > "${aqui}/resultados.md"
cat "${aqui}/resultados.md"
