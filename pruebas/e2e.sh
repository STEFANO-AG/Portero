#!/usr/bin/env bash
# Ejecuta de verdad una tarea sobre una copia desechable de pruebas/proyecto-ejemplo y resume el resultado.
# GASTA TOKENS.
#
#   pruebas/e2e.sh NOMBRE MODO "TAREA" [opciones]
#
# MODO:
#   portero   /portero --auto TAREA, con El Portero cargado como plugin desde ./claude
#   opus      la TAREA tal cual, en una sesión normal de Claude Code con Opus (línea base)
#   sonnet    la TAREA tal cual, en una sesión normal con Sonnet (la alternativa barata sin Portero)
#   portero-sin-auto   /portero TAREA (para probar la parada por confirmación en modo no interactivo)
#
# Opciones:
#   --config ARCHIVO      config.json del proyecto (para forzar caminos, p. ej. una escalada)
#   --plugin DIR          raíz del plugin (por defecto ./claude)
#   --aceptacion ARCHIVO  test de node oculto que se copia y ejecuta al terminar
#
# Deja en $PORTERO_E2E_SALIDA (por defecto pruebas/benchmark/resultados) NOMBRE-MODO.jsonl (transcripción)
# y NOMBRE-MODO.json (resumen: coste, modelos, llamadas a subagentes, tests).
set -uo pipefail

aqui="$(cd "$(dirname "$0")" && pwd)"
repo="$(dirname "$aqui")"
[ $# -ge 3 ] || { sed -n '2,20p' "$0"; exit 2; }
nombre="$1"; modo="$2"; tarea="$3"; shift 3
config=""; plugin="${repo}/claude"; aceptacion=""
while [ $# -gt 0 ]; do
  case "$1" in
    --config) config="$2"; shift ;;
    --plugin) plugin="$2"; shift ;;
    --aceptacion) aceptacion="$2"; shift ;;
    *) echo "opción desconocida: $1" >&2; exit 2 ;;
  esac
  shift
done

salida="${PORTERO_E2E_SALIDA:-${aqui}/benchmark/resultados}"
trabajo="${PORTERO_E2E_TRABAJO:-${TMPDIR:-/tmp}/portero-e2e}/${nombre}-${modo}"
mkdir -p "$salida"
rm -rf "$trabajo"
mkdir -p "$(dirname "$trabajo")"
cp -R "${aqui}/proyecto-ejemplo" "$trabajo"
rm -rf "${trabajo}/.claude" "${trabajo}/node_modules"
git -C "$trabajo" init -q
git -C "$trabajo" add -A
git -C "$trabajo" -c user.name=e2e -c user.email=e2e@localhost commit -qm base

permisos=(--permission-mode acceptEdits --allowedTools "Bash(node *)" "Bash(npm *)" "Bash(git diff*)" "Bash(git status*)" "Bash(git log*)")
base="${salida}/${nombre}-${modo}"
inicio=$(date +%s)
case "$modo" in
  portero|portero-sin-auto)
    # Config del proyecto: así el log queda dentro de la copia y no en ~/.claude/portero.
    mkdir -p "${trabajo}/.claude/portero"
    cp "${config:-${plugin}/portero/config.json}" "${trabajo}/.claude/portero/config.json"
    printf '.claude/\n' >> "${trabajo}/.git/info/exclude"
    flag="--auto "; [ "$modo" = portero-sin-auto ] && flag=""
    (cd "$trabajo" && timeout 1800 claude -p --plugin-dir "$plugin" "/portero ${flag}${tarea}" \
      "${permisos[@]}" --output-format stream-json --verbose < /dev/null > "${base}.jsonl" 2> "${base}.err")
    ;;
  opus|sonnet)
    (cd "$trabajo" && timeout 1800 claude -p --model "$modo" "$tarea" \
      "${permisos[@]}" --output-format stream-json --verbose < /dev/null > "${base}.jsonl" 2> "${base}.err")
    ;;
  *) echo "modo desconocido: $modo" >&2; exit 2 ;;
esac
duracion=$(( $(date +%s) - inicio ))

# Tests del proyecto y test de aceptación oculto (no estaba en la copia durante la ejecución).
propios=$(cd "$trabajo" && node --test 2>&1 | grep -E '^# (pass|fail) ' | tr '\n' ' ')
acept="sin test de aceptación"
if [ -n "$aceptacion" ]; then
  mkdir -p "${trabajo}/aceptacion"
  cp "$aceptacion" "${trabajo}/aceptacion/aceptacion.test.js"
  acept=$(cd "$trabajo" && node --test aceptacion/aceptacion.test.js 2>&1 | grep -E '^# (pass|fail) ' | tr '\n' ' ')
fi
diffstat=$(git -C "$trabajo" diff --stat HEAD -- . ':(exclude).claude' | tail -1)

python3 "${aqui}/e2e_resumen.py" "${base}.jsonl" --nombre "$nombre" --modo "$modo" --tarea "$tarea" \
  --duracion "$duracion" --tests-propios "$propios" --aceptacion "$acept" --diff "$diffstat" \
  --log-portero "${trabajo}/.claude/portero/log.jsonl" > "${base}.json"
echo "${nombre}-${modo}: $(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("coste $%.3f · aceptación: %s · %ds" % (d["coste_usd"] or 0, d["aceptacion"], d["duracion_s"]))' "${base}.json")"
