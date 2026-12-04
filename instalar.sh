#!/usr/bin/env bash
# Instalador de El Portero para Claude Code.
#
#   ./instalar.sh [RUTA_PROYECTO]     instala en RUTA_PROYECTO/.claude (por defecto, el directorio actual)
#   ./instalar.sh --personal          instala en ~/.claude (todos tus proyectos)
#   ./instalar.sh --desinstalar [...] quita El Portero (conserva config.json y log.jsonl)
#
# Opciones:
#   --personal       destino ~/.claude en lugar del proyecto
#   --desinstalar    elimina skills, subagentes y scripts de El Portero
#   --purgar         con --desinstalar, borra también config.json y log.jsonl
#   --forzar-config  sustituye config.json por el de esta versión (guarda una copia .bak)
#   -h, --help       muestra esta ayuda
#
# Sin clonar el repo (repo público):
#   curl -fsSL https://raw.githubusercontent.com/STEFANO-AG/portero/main/instalar.sh | bash -s -- [opciones]
# Variables: PORTERO_REPO (owner/repo, por defecto STEFANO-AG/portero) y PORTERO_REF (rama o tag, por defecto main).

set -euo pipefail

REPO="${PORTERO_REPO:-STEFANO-AG/portero}"
REF="${PORTERO_REF:-main}"
VERSION_MINIMA="2.1.292"   # parámetro effort por invocación de subagentes

modo="instalar"; personal=0; purgar=0; forzar_config=0; proyecto=""

ayuda() { sed -n '2,19p' "${BASH_SOURCE[0]:-$0}" 2>/dev/null | sed 's/^# \{0,1\}//'; }
info()  { printf '  %s\n' "$*"; }
aviso() { printf '  AVISO: %s\n' "$*" >&2; }
fallo() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --personal) personal=1 ;;
    --desinstalar) modo="desinstalar" ;;
    --purgar) purgar=1 ;;
    --forzar-config) forzar_config=1 ;;
    -h|--help) ayuda; exit 0 ;;
    -*) fallo "opción desconocida: $1 (usa --help)" ;;
    *) [ -z "$proyecto" ] || fallo "solo se admite una ruta de proyecto"; proyecto="$1" ;;
  esac
  shift
done

if [ "$personal" = 1 ]; then
  [ -z "$proyecto" ] || fallo "--personal no admite ruta de proyecto"
  destino="${HOME}/.claude"; alcance="personal (todos tus proyectos)"
else
  proyecto="${proyecto:-$PWD}"
  [ -d "$proyecto" ] || fallo "no existe el directorio del proyecto: $proyecto"
  proyecto="$(cd "$proyecto" && pwd)"
  [ "$proyecto" != "$HOME" ] || fallo "la ruta es tu carpeta personal; usa --personal para instalar en ~/.claude"
  destino="${proyecto}/.claude"; alcance="proyecto ${proyecto}"
fi

AGENTES="portero-ligero portero-estandar portero-experto"
SKILLS="portero portero-stats"

if [ "$modo" = "desinstalar" ]; then
  echo "Desinstalando El Portero de ${destino} (${alcance})"
  for s in $SKILLS; do rm -rf "${destino}/skills/${s}"; done
  for a in $AGENTES; do rm -f "${destino}/agents/${a}.md"; done
  rm -rf "${destino}/portero/scripts" "${destino}/portero/VERSION" "${destino}/portero/config.json.nuevo"
  if [ "$purgar" = 1 ]; then
    rm -f "${destino}/portero/config.json" "${destino}/portero/config.json.bak" "${destino}/portero/log.jsonl"
    rmdir "${destino}/portero" 2>/dev/null || true
    info "Borrados también config.json y log.jsonl."
  elif [ -d "${destino}/portero" ]; then
    info "Se conservan ${destino}/portero/config.json y log.jsonl (usa --purgar para borrarlos)."
  fi
  echo "Hecho."
  exit 0
fi

# --- Origen de los archivos: el clon local o una descarga del repo ---
dir_script="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
temporal=""
limpiar() { [ -z "$temporal" ] || rm -rf "$temporal"; }
trap limpiar EXIT
if [ -n "$dir_script" ] && [ -f "${dir_script}/claude/skills/portero/SKILL.md" ]; then
  origen="$dir_script"
else
  temporal="$(mktemp -d)"
  echo "Descargando ${REPO}@${REF}..."
  if ! curl -fsSL "https://codeload.github.com/${REPO}/tar.gz/${REF}" | tar -xz -C "$temporal" 2>/dev/null; then
    command -v gh >/dev/null 2>&1 || fallo "no se pudo descargar ${REPO} (¿repo privado?). Clónalo y ejecuta ./instalar.sh desde el clon."
    gh api "repos/${REPO}/tarball/${REF}" | tar -xz -C "$temporal" || fallo "tampoco se pudo descargar con gh"
  fi
  origen="$(find "$temporal" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
  [ -f "${origen}/claude/skills/portero/SKILL.md" ] || fallo "la descarga no contiene claude/skills/portero/SKILL.md"
fi
src="${origen}/claude"
version="$(cat "${origen}/VERSION" 2>/dev/null || echo desconocida)"

echo "Instalando El Portero ${version} en ${destino} (${alcance})"

# --- Requisitos ---
if command -v claude >/dev/null 2>&1; then
  v_claude="$(claude --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1 || true)"
  if [ -n "$v_claude" ] && [ "$(printf '%s\n%s\n' "$VERSION_MINIMA" "$v_claude" | sort -V | head -n 1)" != "$VERSION_MINIMA" ]; then
    aviso "Claude Code ${v_claude} es anterior a ${VERSION_MINIMA}: el esfuerzo por invocación no funcionará y los subagentes usarán su esfuerzo por defecto. Actualiza con: claude update"
  else
    info "Claude Code ${v_claude:-?} (mínimo ${VERSION_MINIMA})"
  fi
else
  aviso "no encuentro 'claude' en el PATH; no puedo comprobar la versión (mínimo ${VERSION_MINIMA})."
fi
command -v python3 >/dev/null 2>&1 || aviso "no hay python3: /portero-stats no funcionará y el log se escribirá a mano."

# --- Copia ---
mkdir -p "${destino}/skills" "${destino}/agents" "${destino}/portero"
for s in $SKILLS; do
  rm -rf "${destino}/skills/${s}"
  cp -R "${src}/skills/${s}" "${destino}/skills/${s}"
done
for a in $AGENTES; do cp "${src}/agents/${a}.md" "${destino}/agents/${a}.md"; done
rm -rf "${destino}/portero/scripts"
cp -R "${src}/portero/scripts" "${destino}/portero/scripts"
find "${destino}/portero/scripts" -name '__pycache__' -prune -exec rm -rf {} + 2>/dev/null || true
printf '%s\n' "$version" > "${destino}/portero/VERSION"

config="${destino}/portero/config.json"
if [ ! -f "$config" ]; then
  cp "${src}/portero/config.json" "$config"
  info "config.json creado."
elif cmp -s "${src}/portero/config.json" "$config"; then
  info "config.json ya estaba al día."
elif [ "$forzar_config" = 1 ]; then
  cp "$config" "${config}.bak"
  cp "${src}/portero/config.json" "$config"
  info "config.json sustituido (copia anterior en config.json.bak)."
else
  cp "${src}/portero/config.json" "${config}.nuevo"
  info "Se conserva tu config.json. La versión nueva está en config.json.nuevo (compárala o usa --forzar-config)."
fi
info "log.jsonl: $( [ -f "${destino}/portero/log.jsonl" ] && echo "se conserva el existente" || echo "se creará en la primera ejecución" )"

# --- Validación ---
if command -v python3 >/dev/null 2>&1 && [ -f "${origen}/herramientas/validar.py" ]; then
  if python3 "${origen}/herramientas/validar.py" "$destino" >/dev/null; then
    info "Validación: correcta."
  else
    python3 "${origen}/herramientas/validar.py" "$destino" || true
    fallo "la instalación no supera la validación"
  fi
fi

if [ "$personal" = 0 ] && git -C "$proyecto" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  if ! git -C "$proyecto" check-ignore -q ".claude/portero/log.jsonl" 2>/dev/null; then
    info "Sugerencia: añade '.claude/portero/log.jsonl' a .gitignore si no quieres versionar el log."
  fi
fi

cat <<FIN

Listo. Claude Code suele detectar los archivos nuevos en las sesiones abiertas; si no ves /portero,
abre una sesión nueva en ${proyecto:-cualquier proyecto}. Después:
  /portero <tarea>          reparte la tarea (Haiku, Sonnet u Opus) y la ejecuta
  /portero --auto <tarea>   igual, sin pedir confirmación
  /portero --plan <tarea>   solo muestra el plan
  /portero-stats            estadísticas y sugerencias de calibración

Consejos: usa /portero justo después de /clear (planifica en Sonnet y en una conversación larga
tendría que reprocesarla entera) y mira tu consumo real con /usage. Solo se ejecuta cuando lo escribes.
Configuración: ${config}

Para tenerlo en todos tus proyectos sin copiar archivos, instálalo como plugin (ver README):
  /plugin marketplace add STEFANO-AG/Portero    y después    /plugin install portero@portero
FIN
