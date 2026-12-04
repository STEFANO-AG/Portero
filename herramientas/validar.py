#!/usr/bin/env python3
"""Valida una instalación de El Portero (o la carpeta claude/ del repo).

Claude Code ignora sin avisar los campos de frontmatter que no reconoce, así que un
error tipográfico (p. ej. "maxturns") rompería el enrutado en silencio. Este script
comprueba los campos contra la lista documentada para Claude Code v2.1.332
(code.claude.com/docs/en/sub-agents y /skills), los valores de model y effort, que
ningún subagente pueda lanzar otros subagentes, el contrato de respuesta y config.json.

    python3 herramientas/validar.py [RAÍZ]     # RAÍZ por defecto: ./claude
"""

import json
import os
import re
import sys

CAMPOS_AGENTE = {
    "name", "description", "tools", "disallowedTools", "model", "permissionMode", "maxTurns",
    "autoCompactWindow", "skills", "mcpServers", "hooks", "memory", "background", "omitClaudeMd",
    "effort", "isolation", "color", "initialPrompt", "experimental",
}
CAMPOS_SKILL = {
    "name", "description", "when_to_use", "argument-hint", "arguments", "disable-model-invocation",
    "user-invocable", "allowed-tools", "disallowed-tools", "model", "effort", "context", "agent",
    "background", "hooks", "paths", "shell", "metadata", "license", "compatibility",
}
ALIAS_MODELO = {"haiku", "sonnet", "opus", "fable", "inherit"}
ESFUERZOS = {"low", "medium", "high", "xhigh", "max"}
COLORES = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
HERRAMIENTAS_QUE_DELEGAN = {"Agent", "Task", "Skill"}
LIMITE_LISTADO_SKILL = 1536

AGENTES = {
    "portero-ligero": {"model": "haiku", "effort": "low"},
    "portero-estandar": {"model": "sonnet", "effort": "medium"},
    "portero-experto": {"model": "opus", "effort": "high"},
}
# None = el campo no debe estar. portero-stats no fija modelo: cambiar de modelo obliga a reprocesar
# toda la conversación. Ninguna se activa sola: solo cuando el usuario escribe el comando.
SKILLS = {
    "portero": {"model": "sonnet", "effort": "medium", "disable-model-invocation": "true"},
    "portero-stats": {"model": None, "effort": "low", "disable-model-invocation": "true"},
}
CONTRATO = """### RESULTADO_PORTERO
estado: completado | parcial | fallido
confianza: alta | media | baja
archivos_modificados: [lista]
resumen: <máximo 5 líneas>
riesgos_o_dudas: <o "ninguno">
necesita_escalar: si | no
motivo_escalada: <si aplica>"""


class Validacion:
    def __init__(self):
        self.errores, self.ok = [], []

    def error(self, msg):
        self.errores.append(msg)

    def bien(self, msg):
        self.ok.append(msg)


def leer_frontmatter(ruta):
    """Parser mínimo para frontmatter de una línea por campo (es lo que usan estos archivos)."""
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    if not texto.startswith("---\n"):
        raise ValueError("el frontmatter debe empezar en la primera línea con ---")
    fin = texto.find("\n---\n", 4)
    if fin < 0:
        raise ValueError("no se encuentra el cierre --- del frontmatter")
    campos = {}
    for n, linea in enumerate(texto[4:fin].splitlines(), 2):
        if not linea.strip() or linea.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][\w-]*):\s?(.*)$", linea)
        if not m:
            raise ValueError("línea %d no es 'campo: valor': %r" % (n, linea))
        clave, valor = m.group(1), m.group(2).strip()
        if valor.startswith('"'):
            if not valor.endswith('"') or len(valor) < 2:
                raise ValueError("línea %d: comillas sin cerrar" % n)
            valor = valor[1:-1]
        elif ": " in valor or valor.endswith(":"):
            raise ValueError("línea %d: el valor de '%s' contiene ': ' y debe ir entre comillas" % (n, clave))
        if clave in campos:
            raise ValueError("campo duplicado: %s" % clave)
        campos[clave] = valor
    try:  # Si PyYAML está disponible, comprobación estricta adicional.
        import yaml  # type: ignore
        yaml.safe_load(texto[4:fin])
    except ImportError:
        pass
    return campos, texto[fin + 5:]


def lista(valor):
    return [t.strip() for t in valor.split(",") if t.strip()]


def comandos_inyectados(cuerpo):
    """Comandos !`...` (al inicio de línea o tras un espacio) y bloques ```! de una skill."""
    cmds = [m.group(1) for m in re.finditer(r"(?:^|(?<=\s))!`([^`]+)`", cuerpo, re.M)]
    for m in re.finditer(r"^```!\n(.*?)^```", cuerpo, re.M | re.S):
        cmds += [l for l in m.group(1).splitlines() if l.strip()]
    return cmds


def validar_agente(v, raiz, nombre, esperado):
    ruta = os.path.join(raiz, "agents", nombre + ".md")
    if not os.path.isfile(ruta):
        return v.error("falta el subagente %s" % ruta)
    try:
        fm, cuerpo = leer_frontmatter(ruta)
    except Exception as e:  # noqa: BLE001
        return v.error("%s: frontmatter inválido: %s" % (nombre, e))
    n_err = len(v.errores)
    desconocidos = set(fm) - CAMPOS_AGENTE
    if desconocidos:
        v.error("%s: campos que Claude Code ignoraría: %s" % (nombre, ", ".join(sorted(desconocidos))))
    if fm.get("name") != nombre:
        v.error("%s: name debe ser '%s' (es %r)" % (nombre, nombre, fm.get("name")))
    if not fm.get("description"):
        v.error("%s: falta description (sin ella Claude Code no carga el subagente)" % nombre)
    for campo in ("model", "effort"):
        if fm.get(campo) != esperado[campo]:
            v.error("%s: %s debe ser '%s' (es %r)" % (nombre, campo, esperado[campo], fm.get(campo)))
    if not fm.get("tools"):
        v.error("%s: define 'tools' explícitamente; si falta, hereda todas, incluida Agent" % nombre)
    else:
        delegan = HERRAMIENTAS_QUE_DELEGAN & {re.sub(r"\(.*\)$", "", t) for t in lista(fm["tools"])}
        if delegan:
            v.error("%s: 'tools' no debe incluir %s (solo el Portero delega)" % (nombre, ", ".join(sorted(delegan))))
    if "Agent" not in lista(fm.get("disallowedTools", "")):
        v.error("%s: añade Agent a disallowedTools" % nombre)
    mt = fm.get("maxTurns", "")
    if not mt.isdigit() or int(mt) <= 0:
        v.error("%s: maxTurns debe ser un entero positivo (es %r)" % (nombre, mt))
    if "color" in fm and fm["color"] not in COLORES:
        v.error("%s: color no válido: %s" % (nombre, fm["color"]))
    if CONTRATO not in cuerpo:
        v.error("%s: el cuerpo no contiene el contrato RESULTADO_PORTERO exacto" % nombre)
    if len(v.errores) == n_err:
        v.bien("subagente %s (%s, %s, maxTurns %s)" % (nombre, fm.get("model"), fm.get("effort"), mt))


def validar_skill(v, raiz, nombre, esperado):
    ruta = os.path.join(raiz, "skills", nombre, "SKILL.md")
    if not os.path.isfile(ruta):
        return v.error("falta la skill %s" % ruta)
    try:
        fm, cuerpo = leer_frontmatter(ruta)
    except Exception as e:  # noqa: BLE001
        return v.error("skill %s: frontmatter inválido: %s" % (nombre, e))
    n_err = len(v.errores)
    desconocidos = set(fm) - CAMPOS_SKILL
    if desconocidos:
        v.error("skill %s: campos que Claude Code ignoraría: %s" % (nombre, ", ".join(sorted(desconocidos))))
    if fm.get("name") != nombre:
        v.error("skill %s: name debe ser '%s'" % (nombre, nombre))
    for campo, valor in esperado.items():
        if valor is None and campo in fm:
            v.error("skill %s: no debe fijar '%s' (es %r)" % (nombre, campo, fm[campo]))
        elif valor is not None and str(fm.get(campo, "")).lower() != valor:
            v.error("skill %s: %s debe ser '%s' (es %r)" % (nombre, campo, valor, fm.get(campo)))
    largo = len(fm.get("description", "")) + len(fm.get("when_to_use", ""))
    if largo > LIMITE_LISTADO_SKILL:
        v.error("skill %s: description + when_to_use = %d caracteres (> %d, se truncaría)"
                % (nombre, largo, LIMITE_LISTADO_SKILL))
    # $0, $1... en el cuerpo se sustituirían por argumentos posicionales.
    for m in re.finditer(r"(?<!\\)\$\d", cuerpo):
        v.error("skill %s: '%s' en el cuerpo se sustituiría por un argumento (escápalo como \\$)" % (nombre, m.group()))
    # Los comandos inyectados pasan la comprobación de permisos de Claude Code: sin '..' y
    # cubiertos por una regla Bash de allowed-tools (si no, la skill entera se aborta).
    reglas = re.findall(r"Bash\(([^)]*)\)", fm.get("allowed-tools", ""))
    if ".." in fm.get("allowed-tools", ""):
        v.error("skill %s: allowed-tools contiene '..', que Claude Code rechaza" % nombre)
    for cmd in comandos_inyectados(cuerpo):
        if ".." in cmd:
            v.error("skill %s: el comando inyectado %r contiene '..' y Claude Code lo rechaza" % (nombre, cmd))
        if not any(cmd == r or (r.endswith(" *") and (cmd == r[:-2] or cmd.startswith(r[:-1]))) for r in reglas):
            v.error("skill %s: el comando inyectado %r no está autorizado en allowed-tools" % (nombre, cmd))
        lanzador = re.search(r"\$\{CLAUDE_SKILL_DIR\}/([\w.-]+)", cmd)
        if lanzador and not os.path.isfile(os.path.join(os.path.dirname(ruta), lanzador.group(1))):
            v.error("skill %s: falta %s, que usa un comando inyectado" % (nombre, lanzador.group(1)))
    # El registro debe usar el lanzador autorizado, y el algoritmo completo (si lo hay) debe existir.
    cuerpo_total = cuerpo
    ruta_alg = os.path.join(os.path.dirname(ruta), "algoritmo.md")
    if "portero.sh\" algoritmo" in cuerpo:
        if not os.path.isfile(ruta_alg):
            v.error("skill %s: falta algoritmo.md, que carga el triaje" % nombre)
        else:
            with open(ruta_alg, encoding="utf-8") as f:
                cuerpo_total += f.read()
    if nombre == "portero" and 'bash "${CLAUDE_SKILL_DIR}/portero.sh" registrar' not in cuerpo:
        v.error("skill %s: el camino directo debe registrar con el lanzador autorizado" % nombre)
    if nombre == "portero" and "RESULTADO_PORTERO" not in cuerpo_total:
        v.error("skill %s: el algoritmo no menciona el contrato RESULTADO_PORTERO" % nombre)
    if len(v.errores) == n_err:
        v.bien("skill %s (%s, %s, solo manual, listado %d/%d caracteres)" % (
            nombre, fm.get("model", "modelo de la sesión"), fm.get("effort"), largo, LIMITE_LISTADO_SKILL))


def validar_config(v, raiz):
    ruta = os.path.join(raiz, "portero", "config.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            c = json.load(f)
    except (OSError, ValueError) as e:
        return v.error("config.json: %s" % e)
    n_err = len(v.errores)
    rangos = (c.get("rubrica") or {}).get("rangos") or []
    cubierto = []
    for r in rangos:
        if r.get("modelo") not in ALIAS_MODELO - {"inherit"} or r.get("esfuerzo") not in ESFUERZOS:
            v.error("config.json: rango %s-%s con modelo/esfuerzo no válidos" % (r.get("min"), r.get("max")))
        alt = r.get("alternativa")
        if alt and (alt.get("modelo") not in ALIAS_MODELO or alt.get("esfuerzo") not in ESFUERZOS):
            v.error("config.json: alternativa no válida en el rango %s-%s" % (r.get("min"), r.get("max")))
        cubierto += list(range(r.get("min", 0), r.get("max", -1) + 1))
    if sorted(cubierto) != list(range(13)):
        v.error("config.json: rubrica.rangos debe cubrir 0..12 sin huecos ni solapes")
    for modelo, agente in (c.get("agentes") or {}).items():
        if not os.path.isfile(os.path.join(raiz, "agents", agente + ".md")):
            v.error("config.json: agentes.%s apunta a %s, que no existe" % (modelo, agente))
    for modelo, sig in ((c.get("escalada") or {}).get("siguiente") or {}).items():
        if sig is not None and (sig.get("modelo") not in ALIAS_MODELO or sig.get("esfuerzo") not in ESFUERZOS):
            v.error("config.json: escalada.siguiente.%s no válido" % modelo)
    for modelo in ("haiku", "sonnet", "opus", "fable"):
        p = (c.get("precios_usd_por_millon") or {}).get(modelo) or {}
        if not isinstance(p.get("entrada"), (int, float)) or not isinstance(p.get("salida"), (int, float)):
            v.error("config.json: faltan precios de %s" % modelo)
    if not isinstance((c.get("fable") or {}).get("habilitado"), bool):
        v.error("config.json: fable.habilitado debe ser true o false")
    if len(v.errores) == n_err:
        v.bien("config.json (%d rangos, fable %s)" % (len(rangos), "activado" if c["fable"]["habilitado"]
                                                       else "desactivado"))


def validar_plugin(v, raiz):
    """Si <raiz> es también la raíz de un plugin, comprueba el manifiesto y el marketplace del repo."""
    ruta = os.path.join(raiz, ".claude-plugin", "plugin.json")
    if not os.path.isfile(ruta):
        return
    n_err = len(v.errores)
    try:
        with open(ruta, encoding="utf-8") as f:
            p = json.load(f)
    except (OSError, ValueError) as e:
        return v.error("plugin.json: %s" % e)
    if p.get("name") != "portero":
        v.error("plugin.json: name debe ser 'portero' (los subagentes se llaman portero:portero-*)")
    if not re.match(r"^\d+\.\d+\.\d+$", str(p.get("version", ""))):
        v.error("plugin.json: version debe ser X.Y.Z")
    repo = os.path.dirname(os.path.abspath(raiz))
    ruta_version = os.path.join(repo, "VERSION")
    if os.path.isfile(ruta_version):
        with open(ruta_version, encoding="utf-8") as f:
            version = f.read().strip()
        if version != p.get("version"):
            v.error("plugin.json: version %s no coincide con VERSION %s" % (p.get("version"), version))
    ruta_mk = os.path.join(repo, ".claude-plugin", "marketplace.json")
    if os.path.isfile(ruta_mk):
        try:
            with open(ruta_mk, encoding="utf-8") as f:
                mk = json.load(f)
        except (OSError, ValueError) as e:
            return v.error("marketplace.json: %s" % e)
        entrada = [x for x in mk.get("plugins", []) if x.get("name") == "portero"]
        fuente = "./" + os.path.basename(os.path.abspath(raiz))
        if not mk.get("name") or not (mk.get("owner") or {}).get("name"):
            v.error("marketplace.json: faltan name u owner.name")
        if not entrada or entrada[0].get("source") != fuente:
            v.error("marketplace.json: falta la entrada 'portero' con source '%s'" % fuente)
    if len(v.errores) == n_err:
        v.bien("plugin portero %s%s" % (p.get("version"), " + marketplace" if os.path.isfile(ruta_mk) else ""))


def validar(raiz):
    v = Validacion()
    validar_plugin(v, raiz)
    for nombre, esperado in AGENTES.items():
        validar_agente(v, raiz, nombre, esperado)
    for nombre, esperado in SKILLS.items():
        validar_skill(v, raiz, nombre, esperado)
    validar_config(v, raiz)
    for script in ("comun.py", "registrar.py", "stats.py"):
        if not os.path.isfile(os.path.join(raiz, "portero", "scripts", script)):
            v.error("falta portero/scripts/%s" % script)
    return v


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    raiz = argv[0] if argv else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "claude")
    v = validar(os.path.expanduser(raiz))
    for m in v.ok:
        print("OK     " + m)
    for e in v.errores:
        print("ERROR  " + e)
    print("\n%s: %d comprobaciones correctas, %d errores." % ("VÁLIDO" if not v.errores else "NO VÁLIDO",
                                                            len(v.ok), len(v.errores)))
    return 1 if v.errores else 0


if __name__ == "__main__":
    sys.exit(main())
