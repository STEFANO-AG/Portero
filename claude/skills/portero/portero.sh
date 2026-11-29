#!/usr/bin/env bash
# Lanzador de El Portero. Claude Code rechaza los comandos inyectados en una skill que
# llevan rutas con "..", así que este script resuelve <raíz>/portero por dentro.
#
#   bash portero.sh contexto      # lo inyecta SKILL.md al cargarse (fecha, entorno, calibración, config)
#   bash portero.sh registrar     # lee la ejecución por la entrada estándar y la añade a log.jsonl
#   bash portero.sh stats [...]   # estadísticas (lo mismo que /portero-stats)

dir_skill="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dir_portero="$(cd "${dir_skill}/../.." && pwd)/portero"
py="$(command -v python3 || command -v python || true)"

case "${1:-}" in
  contexto)
    echo "- Fecha (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    vars="$(env | grep -E '^CLAUDE_CODE_(EFFORT_LEVEL|SUBAGENT_MODEL|SUBAGENT_MODEL_FORCE|SUBAGENT_EFFORT)=' | tr '\n' ' ')"
    echo "- Variables de entorno que pisan el enrutado: ${vars:-ninguna}"
    if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
      echo "- Repositorio: git, $(git status --porcelain 2>/dev/null | wc -l | tr -d ' ') archivos con cambios sin confirmar"
    else
      echo "- Repositorio: sin git"
    fi
    if [ -n "$py" ]; then
      echo "- $("$py" "${dir_portero}/scripts/stats.py" --resumen 2>/dev/null || echo 'Calibración: no disponible.')"
    else
      echo "- Calibración: no disponible (falta python3)."
    fi
    echo "- Log: ${dir_portero}/log.jsonl"
    echo
    echo "Configuración (\`config.json\`):"
    echo
    echo '```json'
    cat "${dir_portero}/config.json" 2>/dev/null || echo '{"aviso": "No se encontró config.json: usa los valores por defecto de SKILL.md."}'
    echo '```'
    exit 0
    ;;
  registrar|stats)
    accion="$1"; shift
    if [ -z "$py" ]; then
      echo "ERROR: no hay python3. Añade las líneas a mano en ${dir_portero}/log.jsonl" >&2
      exit 3
    fi
    [ "$accion" = registrar ] && exec "$py" "${dir_portero}/scripts/registrar.py" "$@"
    exec "$py" "${dir_portero}/scripts/stats.py" "$@"
    ;;
  *)
    echo "uso: portero.sh contexto | registrar | stats" >&2
    exit 2
    ;;
esac
