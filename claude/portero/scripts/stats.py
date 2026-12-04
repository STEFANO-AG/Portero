#!/usr/bin/env python3
"""Estadísticas de El Portero a partir de log.jsonl.

    python3 stats.py             # informe completo en Markdown (lo usa /portero-stats)
    python3 stats.py --resumen   # 1-3 líneas de calibración (las inyecta /portero al planificar)
    python3 stats.py --json      # datos en JSON
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun  # noqa: E402


def con_nivel(e):
    """Subtareas con un nivel de la rúbrica (las de logs antiguos con modelo=portero no lo tienen)."""
    return e.get("modelo") in comun.MODELOS


def analizar(entradas, config):
    niveladas = [e for e in entradas if con_nivel(e)]
    ejecuciones = sorted({e.get("ejecucion") for e in entradas if e.get("ejecucion")})
    fechas = sorted(e.get("fecha") for e in entradas if e.get("fecha"))

    def contar(clave, lista):
        c = {}
        for e in lista:
            c[clave(e)] = c.get(clave(e), 0) + 1
        return c

    por_nivel = {}
    for e in niveladas:
        clave = "%s/%s" % (e["modelo"], e.get("esfuerzo"))
        d = por_nivel.setdefault(clave, {"n": 0, "escaladas": 0, "fallidas": 0})
        d["n"] += 1
        d["escaladas"] += 1 if e.get("escaladas", 0) > 0 else 0
        d["fallidas"] += 1 if e.get("resultado") == "fallido" else 0

    por_rango = []
    for r in comun.rangos(config):
        de_rango = [e for e in niveladas if isinstance(e.get("puntaje"), int) and r["min"] <= e["puntaje"] <= r["max"]]
        por_modelo = {}
        for e in de_rango:
            d = por_modelo.setdefault(e["modelo"], {"n": 0, "escaladas": 0, "sobredimensionadas": 0, "fallidas": 0})
            d["n"] += 1
            d["escaladas"] += 1 if e.get("escaladas", 0) > 0 else 0
            d["sobredimensionadas"] += 1 if e.get("sobredimensionada") else 0
            d["fallidas"] += 1 if e.get("resultado") == "fallido" else 0
        por_rango.append({"rango": r, "n": len(de_rango), "por_modelo": por_modelo})

    tokens, usd = {}, 0.0
    for e in entradas:
        if comun.ejecutor_de(e) != "portero" and isinstance(e.get("tokens"), int):
            m = e.get("modelo_final", e.get("modelo"))
            tokens[m] = tokens.get(m, 0) + e["tokens"]
            precio = comun.precio_mezcla(m, config)
            if precio is not None:
                usd += e["tokens"] * precio / 1e6

    por_ejecutor = contar(comun.ejecutor_de, entradas)
    return {
        "total": len(entradas),
        "ejecuciones": len(ejecuciones),
        "desde": fechas[0] if fechas else None,
        "hasta": fechas[-1] if fechas else None,
        "por_ejecutor": por_ejecutor,
        "hechas_por_portero": por_ejecutor.get("portero", 0),
        "delegadas": len(entradas) - por_ejecutor.get("portero", 0),
        "por_nivel_asignado": contar(lambda e: e.get("modelo"), niveladas),
        "por_nivel_final": contar(lambda e: e.get("modelo_final", e.get("modelo")), niveladas),
        "por_resultado": contar(lambda e: e.get("resultado"), entradas),
        "por_nivel": por_nivel,
        "por_rango": por_rango,
        "tokens_subagentes": tokens,
        "usd_subagentes": usd,
    }


def sugerencias(a, config):
    ap = config.get("aprendizaje") or {}
    minimo = ap.get("min_muestras_para_sugerir", 5)
    u_esc = ap.get("umbral_tasa_escalada", 0.30)
    u_sob = ap.get("umbral_sobredimensionada", 0.30)
    out = []
    for pr in a["por_rango"]:
        r = pr["rango"]
        etiqueta = "%d o %d" % (r["min"], r["max"]) if r["max"] - r["min"] == 1 else comun.etiqueta_rango(r)
        for modelo, d in sorted(pr["por_modelo"].items()):
            if d["n"] < minimo:
                continue
            nombre = comun.NOMBRE_MODELO.get(modelo, modelo)
            tasa_esc = d["escaladas"] / d["n"]
            tasa_sob = d["sobredimensionadas"] / d["n"]
            if tasa_esc >= u_esc:
                sig = comun.siguiente_nivel(modelo, config)
                if sig:
                    destino = "%s %s" % (comun.NOMBRE_MODELO[sig["modelo"]], sig["esfuerzo"])
                    out.append("%s escala el %s de las veces en tareas con puntaje %s: sube ese rango a %s."
                               % (nombre, comun.fmt_pct(100 * tasa_esc), etiqueta, destino))
                else:
                    out.append("%s escala o falla el %s de las veces en tareas con puntaje %s: revisa los briefs "
                               "o habilita Fable para ese rango." % (nombre, comun.fmt_pct(100 * tasa_esc), etiqueta))
            if modelo in ("opus", "fable") and tasa_sob >= u_sob:
                out.append("%s resultó sobredimensionado en el %s de las subtareas con puntaje %s: "
                           "considera bajar ese rango a Sonnet high." % (nombre, comun.fmt_pct(100 * tasa_sob), etiqueta))
            if modelo in ("haiku", "sonnet") and tasa_esc == 0 and d["n"] >= 3 * minimo and r["min"] > 0:
                out.append("%s no escaló nunca en %d subtareas con puntaje %s: el rango está bien calibrado "
                           "(o se podría probar el nivel inferior)." % (nombre, d["n"], etiqueta))
    return out


def tabla(cabecera, filas):
    lineas = ["| " + " | ".join(cabecera) + " |", "|" + "---|" * len(cabecera)]
    lineas += ["| " + " | ".join(str(c) for c in f) + " |" for f in filas]
    return "\n".join(lineas)


def informe(a, sug, invalidas, ruta_log):
    if a["total"] == 0:
        return ("## Estadísticas del Portero\n\nTodavía no hay datos en `%s`. "
                "Se generan al usar `/portero <tarea>`." % ruta_log)
    L = ["## Estadísticas del Portero", ""]
    L.append("%d subtareas en %d ejecuciones (%s → %s)." % (
        a["total"], a["ejecuciones"], (a["desde"] or "?")[:10], (a["hasta"] or "?")[:10]))
    if invalidas:
        L.append("_Aviso: se ignoraron %d líneas no válidas del log._" % invalidas)

    L += ["", "### Quién hizo cada subtarea", ""]
    filas = [[comun.NOMBRE_EJECUTOR.get(k, k), n, comun.fmt_pct(comun.pct(n, a["total"]))]
             for k, n in sorted(a["por_ejecutor"].items(), key=lambda x: -x[1])]
    L.append(tabla(["Ejecutor", "Subtareas", "%"], filas))

    L += ["", "### Nivel asignado por la rúbrica", ""]
    filas = []
    for m in comun.MODELOS:
        ini, fin = a["por_nivel_asignado"].get(m, 0), a["por_nivel_final"].get(m, 0)
        if ini or fin:
            filas.append([comun.NOMBRE_MODELO[m], ini, fin])
    L.append(tabla(["Nivel", "Asignado", "Final (tras escalar)"], filas) if filas else "Sin datos de nivel.")

    L += ["", "### Tasa de escalada por nivel", ""]
    filas = []
    for clave in sorted(a["por_nivel"], key=lambda k: (comun.MODELOS.index(k.split("/")[0]),
                                                        comun.ESFUERZOS.index(k.split("/")[1])
                                                        if k.split("/")[1] in comun.ESFUERZOS else 9)):
        d = a["por_nivel"][clave]
        m, ef = clave.split("/")
        filas.append(["%s %s" % (comun.NOMBRE_MODELO[m], ef), d["n"],
                      comun.fmt_pct(comun.pct(d["escaladas"], d["n"])), comun.fmt_pct(comun.pct(d["fallidas"], d["n"]))])
    L.append(tabla(["Nivel inicial", "Subtareas", "Escalaron", "Fallaron al final"], filas) if filas
             else "Sin subtareas con nivel.")

    L += ["", "### Por rango de puntaje", ""]
    filas = []
    for pr in a["por_rango"]:
        r = pr["rango"]
        if not pr["n"]:
            filas.append([comun.etiqueta_rango(r), "%s %s" % (comun.NOMBRE_MODELO[r["modelo"]], r["esfuerzo"]), 0, "-", "-"])
            continue
        esc = sum(d["escaladas"] for d in pr["por_modelo"].values())
        sob = sum(d["sobredimensionadas"] for d in pr["por_modelo"].values())
        filas.append([comun.etiqueta_rango(r), "%s %s" % (comun.NOMBRE_MODELO[r["modelo"]], r["esfuerzo"]), pr["n"],
                      comun.fmt_pct(comun.pct(esc, pr["n"])), comun.fmt_pct(comun.pct(sob, pr["n"]))])
    L.append(tabla(["Puntaje", "Asignación actual", "Subtareas", "Escalaron", "Sobredimensionadas"], filas))

    L += ["", "### Consumo medido", ""]
    if a["tokens_subagentes"]:
        L.append("Tokens de subagentes: " + ", ".join("%s %s" % (comun.NOMBRE_MODELO.get(m, m), comun.fmt_num(t))
                                                    for m, t in sorted(a["tokens_subagentes"].items())) + ".")
    else:
        L.append("No hay tokens de subagentes registrados.")
    L.append("El trabajo del propio Portero no se puede medir desde dentro. Para ver cuánto de tu límite se lleva, "
             "usa **/usage** (pulsa `w` para ver la semana).")
    if a["usd_subagentes"]:
        L.append("_Si pagas por API, los subagentes costaron unos $%.4f (estimación a precio de lista)._" % a["usd_subagentes"])

    L += ["", "### Sugerencias de ajuste", ""]
    if sug:
        L += ["- " + s for s in sug]
        L.append("")
        L.append("Para aplicarlas, edita `rubrica.rangos` en `config.json`.")
    else:
        L.append("Ninguna por ahora (hace falta un mínimo de muestras por rango y modelo; "
                 "ver `aprendizaje.min_muestras_para_sugerir` en `config.json`).")
    return "\n".join(L)


def resumen(a, sug):
    n = sum(a["por_nivel_asignado"].values())
    if n == 0:
        return "Calibración: sin datos todavía."
    if not sug:
        return "Calibración: %d subtareas registradas, sin desviaciones relevantes." % n
    return "Calibración (%d subtareas registradas): %s" % (n, " ".join(sug[:3]))


def main(argv=None):
    p = argparse.ArgumentParser(description="Estadísticas de El Portero")
    p.add_argument("--log", default=comun.RUTA_LOG)
    p.add_argument("--config", default=comun.RUTA_CONFIG)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--resumen", action="store_true")
    g.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    config = comun.cargar_config(args.config)
    entradas, invalidas = comun.leer_log(args.log)
    a = analizar(entradas, config)
    sug = sugerencias(a, config)
    if args.json:
        a = dict(a, por_rango=[dict(pr, rango=comun.etiqueta_rango(pr["rango"])) for pr in a["por_rango"]])
        print(json.dumps(dict(a, sugerencias=sug, lineas_invalidas=invalidas), ensure_ascii=False, indent=2))
    elif args.resumen:
        print(resumen(a, sug))
    else:
        print(informe(a, sug, invalidas, args.log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
