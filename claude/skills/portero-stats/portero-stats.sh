#!/usr/bin/env bash
# Lanzador de /portero-stats. Delega en el lanzador de /portero (misma resolución de config y log)
# y nunca termina con error, para no abortar la skill.
#   bash portero-stats.sh [PROYECTO]
lanzador="$(cd "$(dirname "${BASH_SOURCE[0]}")/../portero" 2>/dev/null && pwd)/portero.sh"
if [ -f "$lanzador" ]; then
  bash "$lanzador" stats "${1:-$PWD}" || true
else
  echo "No se encuentra la skill portero junto a portero-stats (${lanzador})."
fi
exit 0
