#!/usr/bin/env bash
# Genera con Claude Code real el plan de El Portero para las 6 tareas de prueba, sin ejecutarlas
# (modo --plan). Gasta tokens: unas 6 llamadas de planificación con Sonnet.
#
#   pruebas/ejecutar-planes.sh [N ...]    # por defecto, los 6 casos
#
# Deja cada plan en pruebas/resultados/caso-N.md, con el modelo y el coste que reporta Claude Code.
set -euo pipefail

aqui="$(cd "$(dirname "$0")" && pwd)"
proyecto="${aqui}/proyecto-ejemplo"
salida="${aqui}/resultados"
mkdir -p "$salida"
command -v jq >/dev/null || { echo "Necesito jq" >&2; exit 1; }

bash "${aqui}/../instalar.sh" --forzar-config "$proyecto" >/dev/null

declare -A CASOS=(
  [1]="Renombra la variable usr a user en src/utils.js"
  [2]="Busca todos los TODO del repo y agrúpalos por archivo"
  [3]="Añade validación de email al formulario de registro con su test"
  [4]="Hay una condición de carrera intermitente en el sistema de colas: a veces dos workers procesan el mismo trabajo"
  [5]="Migra la autenticación de sesiones a JWT"
  [6]="Unifica el manejo de errores: que todos los módulos lancen errores tipados y que la API responda siempre con el mismo formato"
)
casos=("$@"); [ ${#casos[@]} -gt 0 ] || casos=(1 2 3 4 5 6)

for n in "${casos[@]}"; do
  (
    cd "$proyecto"
    json="$(claude -p "/portero --plan ${CASOS[$n]}" --output-format json 2>/dev/null || true)"
    {
      echo "# Caso ${n}: ${CASOS[$n]}"
      echo
      echo "$json" | jq -r '.result // "SIN RESULTADO"'
      echo
      echo "---"
      echo "_Modelos usados: $(echo "$json" | jq -r '(.modelUsage // {}) | keys | join(", ")') · coste reportado: \$$(echo "$json" | jq -r '.total_cost_usd // 0 | . * 10000 | round / 10000')_"
    } > "${salida}/caso-${n}.md"
    echo "caso ${n} listo"
  ) &
done
wait
