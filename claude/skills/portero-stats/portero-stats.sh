#!/usr/bin/env bash
# Lanzador de /portero-stats: resuelve <raíz>/portero sin rutas con ".." (Claude Code las rechaza
# en los comandos inyectados) y nunca termina con error, para no abortar la skill.
dir_portero="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/portero"
py="$(command -v python3 || command -v python || true)"
if [ -z "$py" ]; then
  echo "No se pudo calcular: falta python3. El log está en ${dir_portero}/log.jsonl"
  exit 0
fi
"$py" "${dir_portero}/scripts/stats.py" "$@" 2>&1 || echo "stats.py terminó con error (log: ${dir_portero}/log.jsonl)"
exit 0
