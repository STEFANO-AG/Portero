#!/usr/bin/env python3
"""Resume una transcripción stream-json de `claude -p` (la escribe pruebas/e2e.sh)."""

import argparse
import json
import re


def leer(ruta):
    eventos = []
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            try:
                eventos.append(json.loads(linea))
            except ValueError:
                pass
    return eventos


def resumir(eventos):
    llamadas, por_mensaje, resultados = [], {}, {}
    final = {}
    for e in eventos:
        if e.get("type") == "assistant" and not e.get("parent_tool_use_id"):
            msg = e.get("message") or {}
            for b in msg.get("content") or []:
                if b.get("type") == "tool_use" and b.get("name") in ("Agent", "Task"):
                    inp = b.get("input") or {}
                    llamadas.append({"id": b.get("id"), "mensaje": msg.get("id"),
                                     "subagente": inp.get("subagent_type"), "modelo": inp.get("model"),
                                     "esfuerzo": inp.get("effort"), "fondo": inp.get("run_in_background"),
                                     "descripcion": inp.get("description")})
                    por_mensaje.setdefault(msg.get("id"), 0)
                    por_mensaje[msg.get("id")] += 1
                elif b.get("type") == "tool_use" and b.get("name") == "SendMessage":
                    llamadas.append({"id": b.get("id"), "mensaje": msg.get("id"), "subagente": "SendMessage",
                                     "descripcion": (b.get("input") or {}).get("message", "")[:80]})
        elif e.get("type") == "user" and not e.get("parent_tool_use_id"):
            for b in (e.get("message") or {}).get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    texto = b.get("content")
                    if isinstance(texto, list):
                        texto = " ".join(x.get("text", "") for x in texto if isinstance(x, dict))
                    resultados[b.get("tool_use_id")] = texto or ""
        elif e.get("type") == "result":
            final = e
    for ll in llamadas:
        texto = resultados.get(ll["id"], "")
        m = re.search(r"estado:\s*(\w+)", texto)
        ll["estado"] = m.group(1) if m else None
        m = re.search(r"necesita_escalar:\s*(\w+)", texto)
        ll["necesita_escalar"] = m.group(1) if m else None
        m = re.search(r"subagent_tokens:\s*(\d+)", texto)
        ll["tokens"] = int(m.group(1)) if m else None
        ll["paralelo"] = por_mensaje.get(ll["mensaje"], 1) > 1
    modelos = {k: round(v.get("costUSD", 0), 4) for k, v in (final.get("modelUsage") or {}).items()}
    tokens = {}
    for k, v in (final.get("modelUsage") or {}).items():
        nuevos = v.get("inputTokens", 0) + v.get("outputTokens", 0) + v.get("cacheCreationInputTokens", 0)
        tokens[k] = {"total": nuevos + v.get("cacheReadInputTokens", 0), "sin_lectura_cache": nuevos,
                     "salida": v.get("outputTokens", 0)}
    return {
        "coste_usd": final.get("total_cost_usd"),
        "coste_por_modelo": modelos,
        "tokens_por_modelo": tokens,
        "tokens_total": sum(t["total"] for t in tokens.values()),
        "tokens_sin_lectura_cache": sum(t["sin_lectura_cache"] for t in tokens.values()),
        "turnos": final.get("num_turns"),
        "error": final.get("is_error"),
        "llamadas": llamadas,
        "reporte": (final.get("result") or "")[-3000:],
    }


def actualizar(ruta_json):
    """Recalcula los campos derivados de la transcripción (.jsonl hermano) de un resumen existente."""
    with open(ruta_json, encoding="utf-8") as f:
        r = json.load(f)
    r.update(resumir(leer(ruta_json[:-5] + ".jsonl")))
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)


def main():
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--actualizar":
        for ruta in sys.argv[2:]:
            actualizar(ruta)
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("jsonl")
    for campo in ("nombre", "modo", "tarea", "tests-propios", "aceptacion", "diff", "log-portero"):
        ap.add_argument("--" + campo, default="")
    ap.add_argument("--duracion", type=int, default=0)
    a = ap.parse_args()
    r = resumir(leer(a.jsonl))
    log = []
    try:
        with open(a.log_portero, encoding="utf-8") as f:
            log = [json.loads(l) for l in f if l.strip()]
    except (OSError, ValueError):
        pass
    acept = a.aceptacion.strip()
    ok = None
    if acept.startswith("# pass"):
        ok = bool(re.search(r"# fail 0\b", acept)) and not re.search(r"# pass 0\b", acept)
    r.update({"nombre": a.nombre, "modo": a.modo, "tarea": a.tarea, "duracion_s": a.duracion,
              "tests_propios": a.tests_propios.strip(), "aceptacion": acept, "aceptacion_ok": ok,
              "diff": a.diff.strip(), "log_portero": log})
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
