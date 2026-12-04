#!/usr/bin/env python3
"""Informe en Markdown de las ejecuciones de pruebas/e2e.sh guardadas en uno o varios directorios.

    python3 informe.py DIR [DIR ...] > informe.md

Compara los modos presentes (portero, sonnet, opus) tarea a tarea con la media por ejecución. T1~r2 cuenta
como otra repetición de T1.
"""

import glob
import json
import os
import sys

CORTO = {"claude-haiku-5-5": "Haiku", "claude-sonnet-5-5": "Sonnet", "claude-opus-5-5": "Opus",
         "claude-fable-5-2": "Fable"}
ORDEN_MODOS = ("portero", "sonnet", "opus")


def corto_modelo(m):
    return CORTO.get(m, m.replace("claude-", ""))


def miles(n):
    return "{:,}".format(int(round(n))).replace(",", ".") if n is not None else "—"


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


def cargar(directorios):
    rs = []
    for d in directorios:
        for p in sorted(glob.glob(os.path.join(d, "*.json"))):
            with open(p, encoding="utf-8") as f:
                rs.append(json.load(f))
    return rs


def tabla_ejecuciones(rs):
    print("| Ejecución | Aceptación | Tests del proyecto | Tokens (total / sin lecturas de caché) | Precio API | Tiempo | Subagentes (∥ = en paralelo) |")
    print("|---|---|---|---|---|---|---|")
    for r in sorted(rs, key=lambda r: (r["nombre"], r["modo"])):
        modelos = ", ".join("%s %s" % (corto_modelo(m), miles(t["total"]))
                            for m, t in sorted((r.get("tokens_por_modelo") or {}).items()))
        print("| %s-%s | %s | %s | %s / %s (%s) | $%.3f | %d s | %s |" % (
            r["nombre"], r["modo"], acept(r), r["tests_propios"] or "—", miles(r.get("tokens_total")),
            miles(r.get("tokens_sin_lectura_cache")), modelos or "—", r["coste_usd"] or 0, r["duracion_s"],
            subagentes(r)))


def tabla_comparada(rs):
    por_tarea = {}
    for r in rs:
        if r["modo"] in ORDEN_MODOS and r.get("aceptacion_ok") is not None:
            por_tarea.setdefault(r["nombre"].split("~")[0], {}).setdefault(r["modo"], []).append(r)
    modos = [m for m in ORDEN_MODOS if any(m in v for v in por_tarea.values())]
    if len(modos) < 2:
        return

    def media(lista, campo):
        vals = [x.get(campo) for x in lista if x.get(campo) is not None]
        return sum(vals) / len(vals) if vals else None

    print("\n### Comparación (media por ejecución)\n")
    print("Tokens totales incluye las lecturas de caché; «nuevos» las excluye. Ninguna de las dos cifras es la fórmula "
          "exacta del límite de una suscripción (Anthropic no la publica), pero las dos crecen con él.\n")
    cab = ["Tarea"]
    for m in modos:
        cab += ["%s tokens" % m, "%s nuevos" % m, "%s $" % m, "%s ok" % m]
    print("| " + " | ".join(cab) + " |")
    print("|" + "---|" * len(cab))
    totales = {m: {"tokens": 0.0, "nuevos": 0.0, "usd": 0.0, "ok": 0, "n": 0} for m in modos}
    for t in sorted(por_tarea):
        fila = [t]
        for m in modos:
            lista = por_tarea[t].get(m, [])
            if not lista:
                fila += ["—"] * 4
                continue
            tok, nue, usd = media(lista, "tokens_total"), media(lista, "tokens_sin_lectura_cache"), media(lista, "coste_usd")
            ok = sum(1 for x in lista if x["aceptacion_ok"])
            fila += [miles(tok), miles(nue), "%.3f" % (usd or 0), "%d/%d" % (ok, len(lista))]
            tt = totales[m]
            tt["tokens"] += tok or 0
            tt["nuevos"] += nue or 0
            tt["usd"] += usd or 0
            tt["ok"] += ok
            tt["n"] += len(lista)
        print("| " + " | ".join(fila) + " |")
    fila = ["**Suma de medias**"]
    for m in modos:
        tt = totales[m]
        fila += ["**%s**" % miles(tt["tokens"]), "**%s**" % miles(tt["nuevos"]), "**%.3f**" % tt["usd"],
                 "%d/%d" % (tt["ok"], tt["n"])]
    print("| " + " | ".join(fila) + " |")
    if "opus" in modos:
        print("\nRespecto a Opus directo:")
        for m in modos:
            if m == "opus":
                continue
            o, x = totales["opus"], totales[m]
            if o["tokens"] and o["usd"]:
                print("- **%s**: tokens %+.0f %%, nuevos %+.0f %%, precio API %+.0f %%." % (
                    m, 100 * (x["tokens"] - o["tokens"]) / o["tokens"], 100 * (x["nuevos"] - o["nuevos"]) / o["nuevos"],
                    100 * (x["usd"] - o["usd"]) / o["usd"]))


def main(directorios):
    rs = cargar(directorios)
    tabla_ejecuciones(rs)
    tabla_comparada(rs)


if __name__ == "__main__":
    main(sys.argv[1:] or [os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")])
