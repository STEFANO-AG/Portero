#!/usr/bin/env python3
"""Informe en Markdown de las ejecuciones de pruebas/e2e.sh guardadas en un directorio.

    python3 informe.py DIR_RESULTADOS > informe.md

Si hay pares NOMBRE-portero / NOMBRE-opus, añade la comparación de coste y calidad.
"""

import glob
import json
import os
import sys

CORTO = {"claude-haiku-5-5": "Haiku", "claude-sonnet-5-5": "Sonnet", "claude-opus-5-5": "Opus",
         "claude-fable-5-2": "Fable"}


def corto_modelo(m):
    return CORTO.get(m, m.replace("claude-", ""))


def subagentes(r):
    partes = []
    for ll in r["llamadas"]:
        if ll["subagente"] == "SendMessage":
            partes.append("SendMessage (reanudar)")
            continue
        nombre = (ll["subagente"] or "?").split(":")[-1].replace("portero-", "")
        txt = "%s %s/%s" % (nombre, ll.get("modelo") or "?", ll.get("esfuerzo") or "?")
        if ll.get("estado"):
            txt += " → " + ll["estado"]
        if ll.get("paralelo"):
            txt += " ∥"
        partes.append(txt)
    return "; ".join(partes) or "—"


def acept(r):
    if r["aceptacion_ok"] is None:
        return "—"
    return "✅" if r["aceptacion_ok"] else "❌ " + r["aceptacion"]


def main(directorio):
    rs = []
    for p in sorted(glob.glob(os.path.join(directorio, "*.json"))):
        with open(p, encoding="utf-8") as f:
            rs.append(json.load(f))
    print("| Ejecución | Aceptación | Tests del proyecto | Coste | Tiempo | Coste por modelo | Subagentes (∥ = en paralelo) |")
    print("|---|---|---|---|---|---|---|")
    for r in rs:
        modelos = ", ".join("%s $%.3f" % (corto_modelo(m), c) for m, c in sorted(r["coste_por_modelo"].items()))
        print("| %s-%s | %s | %s | $%.3f | %d s | %s | %s |" % (
            r["nombre"], r["modo"], acept(r), r["tests_propios"] or "—", r["coste_usd"] or 0, r["duracion_s"],
            modelos or "—", subagentes(r)))
    # Agrupa por tarea (T1~r2 cuenta como otra repetición de T1) solo las ejecuciones con su pareja.
    pares = {}
    for r in rs:
        pares.setdefault(r["nombre"], {})[r["modo"]] = r
    tareas = {}
    for nombre, v in pares.items():
        if "portero" in v and "opus" in v:
            tareas.setdefault(nombre.split("~")[0], []).append(v)
    if not tareas:
        return
    print("\n### Portero frente a Opus (suma de repeticiones)\n")
    print("| Tarea | Repeticiones | Coste Portero | Coste Opus | Diferencia | Aceptación Portero | Aceptación Opus | Tiempo Portero / Opus |")
    print("|---|---|---|---|---|---|---|---|")
    tp = to = 0.0
    okp = oko = n = 0
    for k in sorted(tareas):
        cp = sum(v["portero"]["coste_usd"] or 0 for v in tareas[k])
        co = sum(v["opus"]["coste_usd"] or 0 for v in tareas[k])
        ap = sum(1 for v in tareas[k] if v["portero"]["aceptacion_ok"])
        ao = sum(1 for v in tareas[k] if v["opus"]["aceptacion_ok"])
        sp = sum(v["portero"]["duracion_s"] for v in tareas[k])
        so = sum(v["opus"]["duracion_s"] for v in tareas[k])
        tp, to, okp, oko, n = tp + cp, to + co, okp + ap, oko + ao, n + len(tareas[k])
        dif = "%+.0f %%" % (100 * (cp - co) / co) if co else "—"
        print("| %s | %d | $%.3f | $%.3f | %s | %d/%d | %d/%d | %d s / %d s |" % (
            k, len(tareas[k]), cp, co, dif, ap, len(tareas[k]), ao, len(tareas[k]), sp, so))
    dif = "%+.0f %%" % (100 * (tp - to) / to) if to else "—"
    print("| **Total** | %d | **$%.3f** | **$%.3f** | **%s** | %d/%d | %d/%d | |" % (n, tp, to, dif, okp, n, oko, n))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados"))
