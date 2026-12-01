#!/usr/bin/env bash
# Lanzador de El Portero. Claude Code rechaza los comandos inyectados en una skill que
# llevan rutas con "..", así que este script resuelve las rutas por dentro.
#
#   bash portero.sh contexto  [PROYECTO]   # lo inyecta SKILL.md al cargarse
#   bash portero.sh registrar [PROYECTO]   # lee la ejecución por stdin y la añade al log
#   bash portero.sh stats     [PROYECTO] [--resumen|--json]
#
# Dónde viven config.json y log.jsonl (el primero que aplique):
#   1. PROYECTO/.claude/portero/        si el proyecto tiene su propio config.json
#   2. <raíz>/portero/                  instalación con instalar.sh (personal o de proyecto)
#   3. ~/.claude/portero/               instalado como plugin (la carpeta del plugin se borra al actualizar)
# Si en el sitio elegido no hay config.json, se usan los valores por defecto que trae el código.

accion="${1:-}"
proyecto="${2:-}"
[ -n "$proyecto" ] && [ -d "$proyecto" ] || proyecto="$PWD"
[ $# -ge 2 ] && shift 2 || shift $#

dir_skill="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
raiz="$(cd "${dir_skill}/../.." && pwd)"
scripts="${raiz}/portero/scripts"
config_defecto="${raiz}/portero/config.json"

if [ -f "${raiz}/.claude-plugin/plugin.json" ]; then modo="plugin"; prefijo="portero:"; else modo="instalación"; prefijo=""; fi

if [ -f "${proyecto}/.claude/portero/config.json" ]; then
  datos="${proyecto}/.claude/portero"
elif [ "$modo" = "instalación" ]; then
  datos="${raiz}/portero"
else
  datos="${CLAUDE_CONFIG_DIR:-${HOME}/.claude}/portero"
fi
config="${datos}/config.json"
[ -f "$config" ] || config="$config_defecto"
log="${datos}/log.jsonl"
py="$(command -v python3 || command -v python || true)"

case "$accion" in
  contexto)
    echo "- Fecha (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ) · Modo: ${modo}"
    echo "- Subagentes: ${prefijo}portero-ligero (Haiku), ${prefijo}portero-estandar (Sonnet), ${prefijo}portero-experto (Opus y Fable)"
    vars="$(env | grep -E '^CLAUDE_CODE_(EFFORT_LEVEL|SUBAGENT_MODEL|SUBAGENT_MODEL_FORCE|SUBAGENT_EFFORT)=' | tr '\n' ' ')"
    echo "- Variables de entorno que pisan el enrutado: ${vars:-ninguna}"
    if git -C "$proyecto" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
      echo "- Repositorio: git, $(git -C "$proyecto" status --porcelain 2>/dev/null | wc -l | tr -d ' ') archivos con cambios sin confirmar"
    else
      echo "- Repositorio: sin git"
    fi
    if [ -n "$py" ]; then
      "$py" "${scripts}/stats.py" --log "$log" --config "$config" --resumen 2>/dev/null | sed 's/^/- /' || echo "- Calibración: no disponible."
      echo "- Configuración (${config}):"
      "$py" "${scripts}/comun.py" --compacta "$config" 2>/dev/null || cat "$config"
    else
      echo "- Calibración: no disponible (falta python3). Configuración (${config}):"
      cat "$config" 2>/dev/null || echo "(no hay config.json: usa los valores por defecto de SKILL.md)"
    fi
    exit 0
    ;;
  registrar)
    [ -n "$py" ] || { echo "ERROR: no hay python3. Añade las líneas a mano en ${log}" >&2; exit 3; }
    mkdir -p "$datos"
    exec "$py" "${scripts}/registrar.py" --log "$log" --config "$config" "$@"
    ;;
  stats)
    if [ -z "$py" ]; then echo "No se pudo calcular: falta python3. El log está en ${log}"; exit 0; fi
    "$py" "${scripts}/stats.py" --log "$log" --config "$config" "$@" 2>&1 || echo "stats.py terminó con error (log: ${log})"
    exit 0
    ;;
  *)
    echo "uso: portero.sh contexto|registrar|stats [PROYECTO]" >&2
    exit 2
    ;;
esac
