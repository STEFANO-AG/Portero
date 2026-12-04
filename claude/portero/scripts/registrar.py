#!/usr/bin/env python3
"""Registra una ejecución de El Portero en log.jsonl e imprime el consumo medido.

El Portero lo llama al final de cada ejecución con un formato de líneas (Claude Code bloquea
los comandos Bash que contienen JSON, por su mezcla de llaves y comillas):

    bash portero.sh registrar <<'FIN'
    tarea=Migrar la autenticación a JWT
    id=1 | subtarea=Explorar uso de sesiones | tipo=exploracion | puntaje=2 | desglose=0/2/0/0/0/0 | modelo=haiku | esfuerzo=low | ejecutor=ligero | escaladas=0 | resultado=completado | confianza=alta | intentos=haiku:low:18000:completado
    FIN

Campos por subtarea (obligatorios): subtarea, puntaje, modelo, esfuerzo, escaladas, resultado.
Opcionales: id, tipo, desglose (A/Al/P/R/C/I), ejecutor (portero, ligero, estandar, experto),
modelo_final, esfuerzo_final, confianza, tokens, sobredimensionada (si/no), notas e intentos
(modelo:esfuerzo:tokens:estado, separados por comas; el original y sus escaladas).

Solo se pueden medir los tokens de los subagentes (los da Claude Code al terminar cada uno). El trabajo
del propio Portero no es medible desde dentro: el consumo real está en /usage.

También acepta JSON ({"tarea": ..., "subtareas": [...]}) por la entrada estándar o con --archivo.
"""

import argparse
import datetime
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun  # noqa: E402

OBLIGATORIOS = ("subtarea", "puntaje", "modelo", "esfuerzo", "escaladas", "resultado")
MODELOS_LOG = comun.MODELOS + ("portero",)
EJECUTORES = comun.EJECUTORES
CAMPOS_ENTEROS = ("id", "puntaje", "escaladas", "tokens")
CLAVES_DESGLOSE = ("A", "Al", "P", "R", "C", "I")


def entero(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return valor  # la validación lo rechazará con un mensaje claro


def parsear_lineas(texto):
    """Convierte el formato de líneas 'clave=valor | clave=valor' en el mismo dict que el JSON."""
    datos = {"subtareas": []}
    for n, linea in enumerate(texto.splitlines(), 1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if linea.startswith("tarea="):
            datos["tarea"] = linea[len("tarea="):].strip()
            continue
        s = {}
        for parte in linea.split(" | "):
            clave, sep, valor = parte.partition("=")
            clave, valor = clave.strip(), valor.strip()
            if not sep or not clave:
                raise ValueError("línea %d: '%s' no es clave=valor" % (n, parte.strip()))
            if clave in CAMPOS_ENTEROS:
                valor = entero(valor)
            elif clave == "desglose":
                trozos = valor.split("/")
                valor = dict(zip(CLAVES_DESGLOSE, (entero(t) for t in trozos))) if len(trozos) == 6 else valor
            elif clave == "sobredimensionada":
                valor = valor.lower() in ("si", "sí", "true", "1", "yes")
            elif clave == "intentos":
                intentos = []
                for it in valor.split(","):
                    campos = [c.strip() for c in it.split(":")]
                    if not campos or not campos[0]:
                        continue
                    d = {"modelo": campos[0]}
                    if len(campos) > 1 and campos[1]:
                        d["esfuerzo"] = campos[1]
                    if len(campos) > 2 and campos[2].isdigit():
                        d["tokens"] = int(campos[2])
                    if len(campos) > 3 and campos[3]:
                        d["estado"] = campos[3]
                    intentos.append(d)
                valor = intentos
            s[clave] = valor
        datos["subtareas"].append(s)
    return datos


ejecutor_de = comun.ejecutor_de


def validar_subtarea(s, i):
    errores = []
    if not isinstance(s, dict):
        return ["subtarea %d: no es un objeto" % i]
    for campo in OBLIGATORIOS:
        if campo not in s:
            errores.append("subtarea %d: falta '%s'" % (i, campo))
    if errores:
        return errores
    if not isinstance(s["puntaje"], int) or not 0 <= s["puntaje"] <= 12:
        errores.append("subtarea %d: 'puntaje' debe ser un entero de 0 a 12" % i)
    for campo in ("modelo", "modelo_final"):
        if campo in s and s[campo] not in MODELOS_LOG:
            errores.append("subtarea %d: '%s' debe ser uno de %s" % (i, campo, ", ".join(MODELOS_LOG)))
    for campo in ("esfuerzo", "esfuerzo_final"):
        if campo in s and s[campo] not in comun.ESFUERZOS + ("-",):
            errores.append("subtarea %d: '%s' debe ser uno de %s" % (i, campo, ", ".join(comun.ESFUERZOS)))
    if "ejecutor" in s and s["ejecutor"] not in EJECUTORES:
        errores.append("subtarea %d: 'ejecutor' debe ser uno de %s" % (i, ", ".join(EJECUTORES)))
    if not isinstance(s["escaladas"], int) or s["escaladas"] < 0:
        errores.append("subtarea %d: 'escaladas' debe ser un entero >= 0" % i)
    if s["resultado"] not in comun.RESULTADOS:
        errores.append("subtarea %d: 'resultado' debe ser uno de %s" % (i, ", ".join(comun.RESULTADOS)))
    if "tokens" in s and s["tokens"] is not None and not isinstance(s["tokens"], int):
        errores.append("subtarea %d: 'tokens' debe ser un entero" % i)
    return errores


def intentos_de(s):
    """Lista de (modelo, tokens) de cada intento de subagente con tokens conocidos."""
    intentos = s.get("intentos")
    if isinstance(intentos, list) and intentos:
        out = []
        for it in intentos:
            if isinstance(it, dict) and isinstance(it.get("tokens"), int):
                out.append((it.get("modelo", s.get("modelo_final", s["modelo"])), it["tokens"]))
        return out
    if isinstance(s.get("tokens"), int):
        return [(s.get("modelo_final", s["modelo"]), s["tokens"])]
    return []


def calcular_consumo(subtareas, config):
    """Tokens medidos de los subagentes por modelo, y cuántas subtareas hizo el propio Portero."""
    por_modelo = {}
    del_portero = sin_tokens = 0
    usd = 0.0
    for s in subtareas:
        if ejecutor_de(s) == "portero":
            del_portero += 1
            continue
        its = intentos_de(s)
        if not its:
            sin_tokens += 1
        for modelo, tokens in its:
            d = por_modelo.setdefault(modelo, {"intentos": 0, "tokens": 0})
            d["intentos"] += 1
            d["tokens"] += tokens
            precio = comun.precio_mezcla(modelo, config)
            if precio is not None:
                usd += tokens * precio / 1e6
    return {"por_modelo": por_modelo, "del_portero": del_portero, "sin_tokens": sin_tokens,
            "tokens": sum(d["tokens"] for d in por_modelo.values()), "usd": usd}


def informe_consumo(c):
    if not c["por_modelo"] and not c["sin_tokens"]:
        return ("**Consumo:** sin subagentes; todo lo hizo el Portero (%d subtarea(s)). "
                "El consumo real de esta ejecución está en /usage." % c["del_portero"])
    lineas = ["### Consumo", ""]
    if c["por_modelo"]:
        lineas += ["| Subagentes | Intentos | Tokens medidos |", "|---|---|---|"]
        for modelo in comun.MODELOS:
            d = c["por_modelo"].get(modelo)
            if d:
                lineas.append("| %s | %d | %s |" % (comun.NOMBRE_MODELO[modelo], d["intentos"], comun.fmt_num(d["tokens"])))
        lineas.append("")
        lineas.append("Tokens de subagentes: **%s**." % comun.fmt_num(c["tokens"]))
    else:
        lineas.append("No se lanzó ningún subagente con recuento de tokens.")
    if c["sin_tokens"]:
        lineas.append("%d subtarea(s) de subagentes sin recuento de tokens." % c["sin_tokens"])
    lineas.append("Subtareas hechas por el propio Portero: %d. Su consumo (y el de planificar) no se puede medir "
                  "desde dentro: el total real de esta ejecución está en **/usage**." % c["del_portero"])
    if c["usd"]:
        lineas.append("_Si pagas por API, los subagentes costaron unos $%.4f (estimación a precio de lista)._" % c["usd"])
    return "\n".join(lineas)


def nueva_ejecucion():
    ahora = datetime.datetime.now(datetime.timezone.utc)
    return ahora, ahora.strftime("%Y%m%d-%H%M%S") + "-%04x" % random.randint(0, 0xFFFF)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Registra una ejecución de El Portero.")
    ap.add_argument("--log", default=comun.RUTA_LOG)
    ap.add_argument("--config", default=comun.RUTA_CONFIG)
    ap.add_argument("--archivo", help="Leer la entrada de este archivo en lugar de la entrada estándar")
    args = ap.parse_args(argv)

    if args.archivo:
        with open(args.archivo, encoding="utf-8") as f:
            texto = f.read()
    else:
        texto = sys.stdin.read()
    try:
        datos = json.loads(texto) if texto.lstrip()[:1] in ("{", "[") else parsear_lineas(texto)
    except ValueError as e:
        print("ERROR: entrada inválida, no se registró nada: %s" % e, file=sys.stderr)
        return 2
    if isinstance(datos, list):
        datos = {"subtareas": datos}
    subtareas = datos.get("subtareas") if isinstance(datos, dict) else None
    if not isinstance(subtareas, list) or not subtareas:
        print("ERROR: se esperaba al menos una subtarea", file=sys.stderr)
        return 2

    errores = []
    for i, s in enumerate(subtareas, 1):
        errores += validar_subtarea(s, i)
    if errores:
        print("ERROR: no se registró nada:\n  " + "\n  ".join(errores), file=sys.stderr)
        return 2

    ahora, ejecucion = nueva_ejecucion()
    fecha = ahora.strftime("%Y-%m-%dT%H:%M:%SZ")
    tarea = str(datos.get("tarea", ""))[:200]
    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)
    with open(args.log, "a", encoding="utf-8") as f:
        for i, s in enumerate(subtareas, 1):
            linea = {
                "fecha": fecha,
                "ejecucion": ejecucion,
                "tarea": tarea,
                "id": s.get("id", i),
                "subtarea": str(s["subtarea"])[:300],
                "puntaje": s["puntaje"],
                "desglose": s.get("desglose"),
                "modelo": s["modelo"],
                "esfuerzo": s["esfuerzo"],
                "ejecutor": ejecutor_de(s),
                "escaladas": s["escaladas"],
                "modelo_final": s.get("modelo_final", s["modelo"]),
                "esfuerzo_final": s.get("esfuerzo_final", s["esfuerzo"]),
                "resultado": s["resultado"],
                "confianza": s.get("confianza"),
                "tokens": sum(t for _, t in intentos_de(s)) or None,
                "sobredimensionada": bool(s.get("sobredimensionada", False)),
                "tipo": s.get("tipo"),
            }
            if s.get("notas"):
                linea["notas"] = str(s["notas"])[:300]
            f.write(json.dumps(linea, ensure_ascii=False) + "\n")

    config = comun.cargar_config(args.config)
    print("Registradas %d subtarea(s) en el log (ejecución %s)." % (len(subtareas), ejecucion))
    print()
    print(informe_consumo(calcular_consumo(subtareas, config)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
