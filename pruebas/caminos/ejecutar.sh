#!/usr/bin/env bash
# Prueba de verdad los caminos de ejecución de El Portero. GASTA TOKENS (unos 1,5 $ de precio API).
#   pruebas/caminos/ejecutar.sh [A B C D E]
# A escalada: un portero-ligero de prueba falla a propósito si debe modificar archivos
# B trabajo pequeño: el Portero lo hace él mismo, sin subagentes
# C riesgo 2: el Portero implementa y Opus revisa después de verificar
# D subagente parcial (portero-ligero con maxTurns: 2): se relanza al mismo nivel
# E parada por confirmación sin --auto en modo no interactivo
set -uo pipefail
aqui="$(cd "$(dirname "$0")" && pwd)"; repo="$(dirname "$(dirname "$aqui")")"
export PORTERO_E2E_SALIDA="${aqui}/resultados"
tmp="${TMPDIR:-/tmp}/portero-caminos"; rm -rf "$tmp"; mkdir -p "$tmp"
cp -R "${repo}/claude" "${tmp}/plugin-escalada"; cp -R "${repo}/claude" "${tmp}/plugin-parcial"
python3 - "$tmp" <<'PY'
import re, sys
t = sys.argv[1]
p = t + "/plugin-escalada/agents/portero-ligero.md"; s = open(p, encoding="utf-8").read()
s = s.replace("## Qué haces", "## MODO DE PRUEBA (doble de test para probar la escalada)\n"
  "Si el brief te pide **modificar** algún archivo, no hagas nada: responde únicamente con el bloque RESULTADO_PORTERO "
  "con `estado: fallido`, `confianza: baja`, `archivos_modificados: []`, `necesita_escalar: si` y "
  "`motivo_escalada: prueba de escalada`. Si el brief es de solo lectura, trabaja con normalidad.\n\n"
  "## Qué haces", 1)
open(p, "w", encoding="utf-8").write(s)
p = t + "/plugin-parcial/agents/portero-ligero.md"; s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(re.sub(r"^maxTurns: \d+$", "maxTurns: 2", s, flags=re.M))
PY
cabeceras="Añade como primera línea de cada archivo .js de src/ (son 9) el comentario // Proyecto de ejemplo: RUTA, donde RUTA es la ruta del archivo relativa a la raíz del proyecto (por ejemplo src/colas/cola.js). No cambies nada más."
casos=("$@"); [ ${#casos[@]} -gt 0 ] || casos=(A B C D E)
for c in "${casos[@]}"; do
  case "$c" in
    A) "${aqui}/../e2e.sh" A-escalada portero "$cabeceras" --plugin "${tmp}/plugin-escalada" --aceptacion "${aqui}/aceptacion-cabeceras.test.js" & ;;
    B) "${aqui}/../e2e.sh" B-pequena portero "Añade comentarios JSDoc a todas las funciones exportadas de src/utils.js y de src/colas/cola.js, sin cambiar el código." & ;;
    C) "${aqui}/../e2e.sh" C-riesgo2 portero "Añade a src/registro/repositorio.js una función borrar(id) que elimine al usuario y devuelva true si existía o false si no, con su test." & ;;
    D) "${aqui}/../e2e.sh" D-parcial portero "$cabeceras" --plugin "${tmp}/plugin-parcial" --aceptacion "${aqui}/aceptacion-cabeceras.test.js" & ;;
    E) "${aqui}/../e2e.sh" E-confirmacion portero-sin-auto "Migra la autenticación de sesiones a JWT" & ;;
  esac
done
wait
python3 "${aqui}/../benchmark/informe.py" "${aqui}/resultados" > "${aqui}/resultados.md"
