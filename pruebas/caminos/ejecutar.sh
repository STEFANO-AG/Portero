#!/usr/bin/env bash
# Prueba de verdad los caminos de El Portero que la planificación no cubre. GASTA TOKENS (unos 2 $).
#   pruebas/caminos/ejecutar.sh [A B C D E]
# A escalada (un portero-ligero de prueba falla a propósito si debe modificar archivos)
# B subagentes en paralelo · C riesgo 2 con revisión de Opus
# D subagente parcial (portero-ligero con maxTurns: 2) · E parada por confirmación sin --auto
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
  "`motivo_escalada: prueba de escalada`. Si el brief es de solo lectura (verificación o búsqueda), trabaja con normalidad.\n\n"
  "## Qué haces", 1)
open(p, "w", encoding="utf-8").write(s)
p = t + "/plugin-parcial/agents/portero-ligero.md"; s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(re.sub(r"^maxTurns: \d+$", "maxTurns: 2", s, flags=re.M))
PY
b="${aqui}/../benchmark/tareas"
casos=("$@"); [ ${#casos[@]} -gt 0 ] || casos=(A B C D E)
for c in "${casos[@]}"; do
  case "$c" in
    A) "${aqui}/../e2e.sh" A-escalada portero "$(cat "$b/T1/tarea.txt")" --plugin "${tmp}/plugin-escalada" --aceptacion "$b/T1/aceptacion.test.js" & ;;
    B) "${aqui}/../e2e.sh" B-paralelo portero "Añade comentarios JSDoc a todas las funciones exportadas de src/utils.js y de src/colas/cola.js, sin cambiar el código." & ;;
    C) "${aqui}/../e2e.sh" C-riesgo2 portero "Añade a src/registro/repositorio.js una función borrar(id) que elimine al usuario y devuelva true si existía o false si no, con su test." & ;;
    D) "${aqui}/../e2e.sh" D-parcial portero "Añade comentarios JSDoc a todas las funciones exportadas de src/utils.js, src/colas/cola.js y src/registro/formulario.js, sin cambiar el código." --plugin "${tmp}/plugin-parcial" & ;;
    E) "${aqui}/../e2e.sh" E-confirmacion portero-sin-auto "Migra la autenticación de sesiones a JWT" & ;;
  esac
done
wait
