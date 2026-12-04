"""Utilidades compartidas por los scripts de El Portero (solo biblioteca estándar)."""

import json
import os

DIR_SCRIPTS = os.path.dirname(os.path.abspath(__file__))
DIR_PORTERO = os.path.dirname(DIR_SCRIPTS)
RUTA_CONFIG = os.path.join(DIR_PORTERO, "config.json")
RUTA_LOG = os.path.join(DIR_PORTERO, "log.jsonl")

MODELOS = ("haiku", "sonnet", "opus", "fable")
ESFUERZOS = ("low", "medium", "high", "xhigh", "max")
RESULTADOS = ("completado", "parcial", "fallido", "cancelado")
EJECUTORES = ("portero", "ligero", "estandar", "experto")
EJECUTOR_POR_MODELO = {"haiku": "ligero", "sonnet": "estandar", "opus": "experto", "fable": "experto"}
NOMBRE_EJECUTOR = {"portero": "El Portero", "ligero": "portero-ligero", "estandar": "portero-estandar",
                   "experto": "portero-experto"}
NOMBRE_MODELO = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus", "fable": "Fable", "portero": "Portero"}

# Valores por defecto si config.json falta o está incompleto (deben coincidir con config.json).
RANGOS_POR_DEFECTO = [
    {"min": 0, "max": 2, "modelo": "haiku", "esfuerzo": "low"},
    {"min": 3, "max": 4, "modelo": "haiku", "esfuerzo": "medium"},
    {"min": 5, "max": 6, "modelo": "sonnet", "esfuerzo": "medium"},
    {"min": 7, "max": 8, "modelo": "sonnet", "esfuerzo": "high"},
    {"min": 9, "max": 10, "modelo": "opus", "esfuerzo": "high"},
    {"min": 11, "max": 12, "modelo": "opus", "esfuerzo": "xhigh"},
]
PRECIOS_POR_DEFECTO = {
    "haiku": {"entrada": 0.10, "salida": 0.50},
    "sonnet": {"entrada": 2.00, "salida": 10.00},
    "opus": {"entrada": 4.00, "salida": 20.00},
    "fable": {"entrada": 8.00, "salida": 40.00},
}
SIGUIENTE_POR_DEFECTO = {
    "haiku": {"modelo": "sonnet", "esfuerzo": "medium"},
    "sonnet": {"modelo": "opus", "esfuerzo": "high"},
    "opus": None,
}
# Proporción de tokens de salida supuesta para pasar tokens totales a dólares (solo orientativo).
FRACCION_SALIDA = 0.15


def cargar_config(ruta=None):
    ruta = ruta or RUTA_CONFIG
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def ejecutor_de(s):
    """Quién hizo la subtarea. Compatible con logs antiguos (modelo=portero, sin campo ejecutor)."""
    if s.get("ejecutor"):
        return s["ejecutor"]
    if s.get("modelo") == "portero":
        return "portero"
    if s.get("intentos") or isinstance(s.get("tokens"), int):
        return EJECUTOR_POR_MODELO.get(s.get("modelo_final", s.get("modelo")), "estandar")
    return "portero"


def rangos(config):
    return (config.get("rubrica") or {}).get("rangos") or RANGOS_POR_DEFECTO


def rango_de(puntaje, config):
    for r in rangos(config):
        if r["min"] <= puntaje <= r["max"]:
            return r
    return None


def etiqueta_rango(r):
    return "%d-%d" % (r["min"], r["max"]) if r["min"] != r["max"] else str(r["min"])


def precios(config):
    p = dict(PRECIOS_POR_DEFECTO)
    for modelo, v in (config.get("precios_usd_por_millon") or {}).items():
        if modelo in MODELOS and isinstance(v, dict):
            p[modelo] = v
    return p


def precio_mezcla(modelo, config):
    """Dólares por millón de tokens totales, suponiendo FRACCION_SALIDA de salida."""
    p = precios(config).get(modelo)
    if not p:
        return None
    return p["entrada"] * (1 - FRACCION_SALIDA) + p["salida"] * FRACCION_SALIDA


def siguiente_nivel(modelo, config):
    sig = (config.get("escalada") or {}).get("siguiente")
    if not isinstance(sig, dict):
        sig = SIGUIENTE_POR_DEFECTO
    return sig.get(modelo)


def leer_log(ruta=None):
    """Devuelve (entradas, lineas_invalidas)."""
    ruta = ruta or RUTA_LOG
    entradas, invalidas = [], 0
    try:
        with open(ruta, encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    obj = json.loads(linea)
                except ValueError:
                    invalidas += 1
                    continue
                if isinstance(obj, dict):
                    entradas.append(obj)
                else:
                    invalidas += 1
    except OSError:
        pass
    return entradas, invalidas


CLAVES_SIN_USO_AL_PLANIFICAR = ("precios_usd_por_millon", "aprendizaje", "version")


def config_compacta(config):
    """La config sin notas ni claves que el Portero no usa al planificar, en JSON de una línea por sección."""
    def limpiar(v):
        if isinstance(v, dict):
            return {k: limpiar(x) for k, x in v.items() if not k.startswith("_")}
        if isinstance(v, list):
            return [limpiar(x) for x in v]
        return v
    c = limpiar(config)
    lineas = []
    for k, v in c.items():
        if k not in CLAVES_SIN_USO_AL_PLANIFICAR:
            lineas.append("  %s: %s" % (k, json.dumps(v, ensure_ascii=False, separators=(",", ":"))))
    return "\n".join(lineas)


def pct(parte, total):
    return 0.0 if not total else 100.0 * parte / total


def fmt_pct(x):
    return ("%.0f %%" % x).replace(".", ",")


def fmt_num(n):
    return "{:,}".format(int(n)).replace(",", ".")


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == "--compacta":
        cfg = cargar_config(sys.argv[2])
        if not cfg:
            sys.exit(1)
        print(config_compacta(cfg))
    else:
        print("uso: comun.py --compacta RUTA_CONFIG", file=sys.stderr)
        sys.exit(2)
