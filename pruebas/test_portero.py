"""Pruebas de los scripts de El Portero: python3 -m unittest discover -s pruebas -v"""

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

RAIZ_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ_REPO, "claude")
sys.path.insert(0, os.path.join(SRC, "portero", "scripts"))
sys.path.insert(0, os.path.join(RAIZ_REPO, "herramientas"))
sys.path.insert(0, os.path.join(RAIZ_REPO, "pruebas"))

import registrar  # noqa: E402
import stats  # noqa: E402
import validar  # noqa: E402

CONFIG = os.path.join(SRC, "portero", "config.json")


def subtarea(**kw):
    base = {"subtarea": "x", "puntaje": 3, "modelo": "haiku", "esfuerzo": "medium",
            "escaladas": 0, "resultado": "completado"}
    base.update(kw)
    return base


class Temporal(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.log = os.path.join(self.dir, "log.jsonl")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def registrar(self, datos):
        ruta = os.path.join(self.dir, "entrada.json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = registrar.main(["--log", self.log, "--config", CONFIG, "--archivo", ruta])
        return code, out.getvalue(), err.getvalue()

    def lineas_log(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]


class TestRegistrar(Temporal):
    def test_registra_una_linea_por_subtarea(self):
        code, out, _ = self.registrar({"tarea": "t", "subtareas": [
            subtarea(id=1, tokens=1000),
            subtarea(id=2, modelo="sonnet", esfuerzo="high", escaladas=1, modelo_final="opus",
                     esfuerzo_final="high", resultado="completado",
                     intentos=[{"modelo": "sonnet", "tokens": 2000}, {"modelo": "opus", "tokens": 3000}]),
        ]})
        self.assertEqual(code, 0)
        lineas = self.lineas_log()
        self.assertEqual(len(lineas), 2)
        self.assertEqual(len({l["ejecucion"] for l in lineas}), 1)
        for campo in ("fecha", "subtarea", "puntaje", "modelo", "esfuerzo", "escaladas", "resultado"):
            self.assertIn(campo, lineas[0])
        self.assertEqual(lineas[1]["tokens"], 5000)
        self.assertEqual(lineas[1]["modelo_final"], "opus")
        self.assertEqual(lineas[1]["ejecutor"], "experto")  # deducido del último intento (escaló a Opus)
        self.assertIn("### Consumo", out)
        self.assertNotIn("ahorro", out.lower())

    def test_calculo_de_consumo(self):
        config = registrar.comun.cargar_config(CONFIG)
        c = registrar.calcular_consumo([subtarea(tokens=1000), subtarea(modelo="opus", esfuerzo="high", tokens=3000),
                                        subtarea(modelo="sonnet", esfuerzo="medium", ejecutor="portero")], config)
        self.assertEqual(c["tokens"], 4000)
        self.assertEqual(c["por_modelo"]["haiku"]["tokens"], 1000)
        self.assertEqual(c["del_portero"], 1)
        self.assertGreater(c["usd"], 0)
        self.assertNotIn("ahorro", registrar.informe_consumo(c).lower())

    def test_consumo_sin_subagentes_en_una_linea(self):
        config = registrar.comun.cargar_config(CONFIG)
        c = registrar.calcular_consumo([subtarea(modelo="sonnet", esfuerzo="medium", ejecutor="portero")], config)
        texto = registrar.informe_consumo(c)
        self.assertEqual(texto.count("\n"), 0)
        self.assertIn("/usage", texto)

    def test_portero_y_sin_tokens(self):
        config = registrar.comun.cargar_config(CONFIG)
        c = registrar.calcular_consumo([subtarea(modelo="portero", esfuerzo="-"), subtarea(ejecutor="ligero")], config)
        self.assertEqual(c["del_portero"], 1)
        self.assertEqual(c["sin_tokens"], 1)
        self.assertIn("/usage", registrar.informe_consumo(c))

    def test_rechaza_ejecutor_desconocido(self):
        code, _, err = self.registrar({"subtareas": [subtarea(ejecutor="becario")]})
        self.assertEqual(code, 2)
        self.assertIn("ejecutor", err)

    def test_rechaza_datos_invalidos_sin_escribir_nada(self):
        for mala in (subtarea(modelo="gpt"), subtarea(puntaje=13), subtarea(resultado="ok"),
                     {"subtarea": "falta todo"}):
            code, _, err = self.registrar({"subtareas": [subtarea(), mala]})
            self.assertEqual(code, 2, mala)
            self.assertIn("no se registró nada", err)
        self.assertEqual(self.lineas_log(), [])

    def test_formato_de_lineas(self):
        ruta = os.path.join(self.dir, "entrada.txt")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("tarea=Migrar a JWT\n"
                    "id=1 | subtarea=Explorar src/auth/*.js | tipo=exploracion | puntaje=2 | desglose=0/2/0/0/0/0"
                    " | modelo=haiku | esfuerzo=low | ejecutor=ligero | escaladas=0 | resultado=completado | intentos=haiku:low:1000:completado\n"
                    "id=3 | subtarea=Hecha por el Portero | puntaje=5 | modelo=sonnet | esfuerzo=medium | ejecutor=portero"
                    " | escaladas=0 | resultado=completado\n"
                    "\n# comentario\n"
                    "id=2 | subtarea=Diseño: access y refresh | puntaje=10 | modelo=sonnet | esfuerzo=high | escaladas=1"
                    " | modelo_final=opus | esfuerzo_final=high | resultado=completado | sobredimensionada=si"
                    " | intentos=sonnet:high:2000:fallido, opus:high::completado\n")
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = registrar.main(["--log", self.log, "--config", CONFIG, "--archivo", ruta])
        self.assertEqual(code, 0)
        lineas = {l["id"]: l for l in self.lineas_log()}
        l1, l2 = lineas[1], lineas[2]
        self.assertEqual(lineas[3]["ejecutor"], "portero")
        self.assertIsNone(lineas[3]["tokens"])
        self.assertEqual(l1["tarea"], "Migrar a JWT")
        self.assertEqual(l1["desglose"], {"A": 0, "Al": 2, "P": 0, "R": 0, "C": 0, "I": 0})
        self.assertEqual(l1["tokens"], 1000)
        self.assertEqual(l2["subtarea"], "Diseño: access y refresh")
        self.assertTrue(l2["sobredimensionada"])
        self.assertEqual(l2["tokens"], 2000)  # el intento de Opus no tenía tokens
        self.assertIn("Subtareas hechas por el propio Portero: 1", out.getvalue())

    def test_formato_de_lineas_invalido(self):
        ruta = os.path.join(self.dir, "entrada.txt")
        for texto in ("id=1 | subtarea=x | puntaje=tres | modelo=haiku | esfuerzo=low | escaladas=0 | resultado=completado\n",
                      "esto no es clave valor\n"):
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(texto)
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(registrar.main(["--log", self.log, "--archivo", ruta]), 2)
        self.assertEqual(self.lineas_log(), [])

    def test_json_invalido(self):
        ruta = os.path.join(self.dir, "x.json")
        with open(ruta, "w") as f:
            f.write("{no es json")
        with redirect_stderr(io.StringIO()):
            self.assertEqual(registrar.main(["--log", self.log, "--archivo", ruta]), 2)


class TestStats(Temporal):
    def escribir_log(self, entradas):
        with open(self.log, "w", encoding="utf-8") as f:
            for e in entradas:
                f.write(json.dumps(dict({"fecha": "2026-11-29T10:00:00Z", "ejecucion": "e1"}, **e)) + "\n")

    def correr(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            stats.main(["--log", self.log, "--config", CONFIG] + list(args))
        return out.getvalue()

    def test_sin_datos(self):
        self.assertIn("Todavía no hay datos", self.correr())
        self.assertIn("sin datos", self.correr("--resumen"))

    def test_sugerencia_subir_rango_si_haiku_escala(self):
        # 10 subtareas Haiku con puntaje 3-4, 4 escalan (40 %) → sugerir Sonnet.
        self.escribir_log([subtarea(puntaje=3 + i % 2, escaladas=1 if i < 4 else 0) for i in range(10)])
        informe = self.correr()
        self.assertIn("Haiku escala el 40 % de las veces en tareas con puntaje 3 o 4: sube ese rango a Sonnet medium.",
                      informe)
        self.assertIn("Quién hizo cada subtarea", informe)
        self.assertIn("Tasa de escalada por nivel", informe)
        self.assertIn("Haiku escala el 40 %", self.correr("--resumen"))

    def test_sugerencia_bajar_si_opus_sobredimensionado(self):
        self.escribir_log([subtarea(puntaje=9, modelo="opus", esfuerzo="high", sobredimensionada=i < 3)
                           for i in range(6)])
        self.assertIn("Opus resultó sobredimensionado en el 50 %", self.correr())

    def test_sin_sugerencias_con_pocas_muestras(self):
        self.escribir_log([subtarea(escaladas=1) for _ in range(3)])
        self.assertIn("Ninguna por ahora", self.correr())

    def test_json_y_lineas_invalidas(self):
        self.escribir_log([subtarea(tokens=1000), subtarea(modelo="portero", esfuerzo="-")])
        with open(self.log, "a") as f:
            f.write("basura\n")
        datos = json.loads(self.correr("--json"))
        self.assertEqual(datos["total"], 2)
        self.assertEqual(datos["delegadas"], 1)
        self.assertEqual(datos["hechas_por_portero"], 1)
        self.assertEqual(datos["lineas_invalidas"], 1)

    def test_registrar_y_stats_juntos(self):
        self.registrar({"tarea": "t", "subtareas": [subtarea(tokens=500), subtarea(modelo="opus", esfuerzo="high",
                                                                                   puntaje=10, tokens=800)]})
        informe = self.correr()
        self.assertIn("2 subtareas en 1 ejecuciones", informe)
        self.assertIn("Consumo medido", informe)
        self.assertNotIn("ahorro", informe.lower())


class TestValidar(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.raiz = os.path.join(self.dir, "claude")
        shutil.copytree(SRC, self.raiz)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def editar(self, rel, viejo, nuevo):
        ruta = os.path.join(self.raiz, rel)
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
        self.assertIn(viejo, texto)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto.replace(viejo, nuevo, 1))

    def test_repo_valido(self):
        v = validar.validar(SRC)
        self.assertEqual(v.errores, [])

    def test_detecta_campo_mal_escrito(self):
        self.editar("agents/portero-ligero.md", "maxTurns:", "maxturns:")
        errores = " ".join(validar.validar(self.raiz).errores)
        self.assertIn("campos que Claude Code ignoraría: maxturns", errores)

    def test_detecta_agent_en_tools(self):
        self.editar("agents/portero-experto.md", "tools: Read,", "tools: Agent, Read,")
        self.assertIn("no debe incluir Agent", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_contrato_alterado(self):
        self.editar("agents/portero-estandar.md", "necesita_escalar: si | no", "escalar: si | no")
        self.assertIn("contrato", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_rangos_con_hueco(self):
        self.editar("portero/config.json", '"min": 5,  "max": 6', '"min": 6,  "max": 6')
        self.assertIn("sin huecos", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_dos_puntos_en_comando_inyectado(self):
        self.editar("skills/portero/SKILL.md", '!`bash "${CLAUDE_SKILL_DIR}/portero.sh" contexto "${CLAUDE_PROJECT_DIR}"`',
                    '!`cat "${CLAUDE_SKILL_DIR}/../../portero/config.json"`')
        errores = " ".join(validar.validar(self.raiz).errores)
        self.assertIn("contiene '..'", errores)
        self.assertIn("no está autorizado", errores)

    def test_detecta_lanzador_ausente(self):
        os.remove(os.path.join(self.raiz, "skills", "portero-stats", "portero-stats.sh"))
        self.assertIn("falta portero-stats.sh", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_algoritmo_ausente(self):
        os.remove(os.path.join(self.raiz, "skills", "portero", "algoritmo.md"))
        self.assertIn("falta algoritmo.md", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_activacion_automatica(self):
        self.editar("skills/portero/SKILL.md", "disable-model-invocation: true\n", "")
        self.assertIn("disable-model-invocation", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_cambio_de_modelo_en_stats(self):
        self.editar("skills/portero-stats/SKILL.md", "effort: low\n", "model: haiku\neffort: low\n")
        self.assertIn("no debe fijar 'model'", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_dolar_posicional_en_skill(self):
        self.editar("skills/portero/SKILL.md", "# El Portero\n", "# El Portero\nCuesta $1.\n")
        self.assertIn("argumento", " ".join(validar.validar(self.raiz).errores))


class TestPlugin(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.repo = os.path.join(self.dir, "repo")
        shutil.copytree(RAIZ_REPO, self.repo, ignore=shutil.ignore_patterns(".git", "pruebas", "dist"))
        self.raiz = os.path.join(self.repo, "claude")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_manifiestos_validos(self):
        v = validar.validar(self.raiz)
        self.assertEqual(v.errores, [])
        self.assertTrue(any(m.startswith("plugin portero") for m in v.ok))

    def test_detecta_version_desincronizada(self):
        with open(os.path.join(self.repo, "VERSION"), "w") as f:
            f.write("9.9.9\n")
        self.assertIn("no coincide con VERSION", " ".join(validar.validar(self.raiz).errores))

    def test_detecta_source_incorrecto(self):
        ruta = os.path.join(self.repo, ".claude-plugin", "marketplace.json")
        with open(ruta, encoding="utf-8") as f:
            mk = json.load(f)
        mk["plugins"][0]["source"] = "./otro"
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(mk, f)
        self.assertIn("marketplace.json", " ".join(validar.validar(self.raiz).errores))

    def test_config_compacta_sin_notas_ni_precios(self):
        c = registrar.comun.config_compacta(registrar.comun.cargar_config(CONFIG))
        self.assertNotIn("_nota", c)
        self.assertNotIn("precios_usd_por_millon", c)
        self.assertIn("rubrica:", c)
        self.assertIn("reglas:", c)


@unittest.skipIf(shutil.which("bash") is None, "requiere bash")
class TestLanzador(unittest.TestCase):
    """Dónde lee config y escribe el log el lanzador, según cómo esté instalado El Portero."""

    LINEA = ("id=1 | subtarea=x | puntaje=1 | modelo=haiku | esfuerzo=low | escaladas=0 | "
             "resultado=completado | intentos=haiku:low:100:completado\n")

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.home = os.path.join(self.dir, "home")
        self.proyecto = os.path.join(self.dir, "proyecto")
        os.makedirs(self.home)
        os.makedirs(self.proyecto)
        self.env = dict(os.environ, HOME=self.home)
        self.env.pop("CLAUDE_CONFIG_DIR", None)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def lanzar(self, raiz, *args, entrada=None):
        r = subprocess.run(["bash", os.path.join(raiz, "skills", "portero", "portero.sh")] + list(args),
                           input=entrada, cwd=self.proyecto, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def test_modo_plugin_usa_la_carpeta_global(self):
        out = self.lanzar(SRC, "contexto", self.proyecto)
        self.assertIn("Modo: plugin", out)
        self.assertIn("portero:portero-ligero", out)
        self.assertIn(os.path.join(SRC, "portero", "config.json"), out)  # sin config propia: la del plugin
        self.lanzar(SRC, "registrar", self.proyecto, entrada=self.LINEA)
        self.assertTrue(os.path.isfile(os.path.join(self.home, ".claude", "portero", "log.jsonl")))
        self.assertFalse(os.path.exists(os.path.join(SRC, "portero", "log.jsonl")))
        self.assertIn("1 subtareas", self.lanzar(SRC, "stats", self.proyecto))

    def test_config_del_proyecto_manda(self):
        dest = os.path.join(self.proyecto, ".claude", "portero")
        os.makedirs(dest)
        shutil.copy(CONFIG, dest)
        out = self.lanzar(SRC, "contexto", self.proyecto)
        self.assertIn(os.path.join(dest, "config.json"), out)
        self.lanzar(SRC, "registrar", self.proyecto, entrada=self.LINEA)
        self.assertTrue(os.path.isfile(os.path.join(dest, "log.jsonl")))

    def test_registrar_sin_ruta_desde_una_subcarpeta(self):
        dest = os.path.join(self.proyecto, ".claude", "portero")
        os.makedirs(dest)
        shutil.copy(CONFIG, dest)
        sub = os.path.join(self.proyecto, "src", "colas")
        os.makedirs(sub)
        r = subprocess.run(["bash", os.path.join(SRC, "skills", "portero", "portero.sh"), "registrar"],
                           input=self.LINEA, cwd=sub, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(dest, "log.jsonl")))

    def test_instalacion_clasica_usa_su_raiz(self):
        r = subprocess.run(["bash", os.path.join(RAIZ_REPO, "instalar.sh"), "--personal"],
                           cwd=self.proyecto, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        raiz = os.path.join(self.home, ".claude")
        out = self.lanzar(raiz, "contexto", self.proyecto)
        self.assertIn("Modo: instalación", out)
        self.assertIn("- Subagentes: portero-ligero", out)
        self.lanzar(raiz, "registrar", self.proyecto, entrada=self.LINEA)
        self.assertTrue(os.path.isfile(os.path.join(raiz, "portero", "log.jsonl")))

    def test_algoritmo_sustituye_rutas(self):
        raro = os.path.join(self.dir, "mi proyecto & más")
        os.makedirs(raro)
        out = self.lanzar(SRC, "algoritmo", raro)
        dir_skill = os.path.join(SRC, "skills", "portero")
        self.assertIn('bash "%s/portero.sh" registrar <<' % dir_skill, out)
        self.assertNotIn("${CLAUDE_SKILL_DIR}", out)
        self.assertNotIn("${CLAUDE_PROJECT_DIR}", out)
        self.assertIn("## Paso 2: puntuar", out)

    def test_stats_sin_proyecto_no_falla(self):
        out = subprocess.run(["bash", os.path.join(SRC, "skills", "portero-stats", "portero-stats.sh")],
                             cwd=self.proyecto, env=self.env, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0)
        self.assertIn("Todavía no hay datos", out.stdout)


class TestResumenE2E(unittest.TestCase):
    """El resumidor de transcripciones que alimenta el benchmark."""

    def test_detecta_llamadas_paralelas_estado_y_coste(self):
        import e2e_resumen
        bloque = "### RESULTADO_PORTERO\nestado: completado\nnecesita_escalar: no\n<usage>subagent_tokens: 1234</usage>"
        eventos = [
            {"type": "assistant", "parent_tool_use_id": None, "message": {"id": "m1", "content": [
                {"type": "tool_use", "id": "t1", "name": "Agent",
                 "input": {"subagent_type": "portero:portero-ligero", "model": "haiku", "effort": "low"}},
                {"type": "tool_use", "id": "t2", "name": "Agent",
                 "input": {"subagent_type": "portero:portero-ligero", "model": "haiku", "effort": "low"}}]}},
            {"type": "assistant", "parent_tool_use_id": "t1", "message": {"id": "sub", "content": [
                {"type": "tool_use", "id": "x", "name": "Agent", "input": {}}]}},
            {"type": "user", "parent_tool_use_id": None, "message": {"content": [
                {"type": "tool_result", "tool_use_id": "t1", "content": bloque},
                {"type": "tool_result", "tool_use_id": "t2", "content": [{"type": "text", "text": "estado: fallido"}]}]}},
            {"type": "result", "total_cost_usd": 0.5, "num_turns": 3,
             "modelUsage": {"claude-haiku-5-5": {"costUSD": 0.01}, "claude-sonnet-5-5": {"costUSD": 0.49}}},
        ]
        r = e2e_resumen.resumir(eventos)
        self.assertEqual(r["coste_usd"], 0.5)
        self.assertEqual(len(r["llamadas"]), 2)  # la llamada del subagente anidado no cuenta
        self.assertTrue(all(ll["paralelo"] for ll in r["llamadas"]))
        self.assertEqual([ll["estado"] for ll in r["llamadas"]], ["completado", "fallido"])
        self.assertEqual(r["llamadas"][0]["tokens"], 1234)
        self.assertEqual(r["coste_por_modelo"]["claude-sonnet-5-5"], 0.49)


@unittest.skipIf(shutil.which("bash") is None, "requiere bash")
class TestInstalador(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.proyecto = os.path.join(self.dir, "proyecto")
        os.makedirs(self.proyecto)
        self.env = dict(os.environ, HOME=os.path.join(self.dir, "home"))
        os.makedirs(self.env["HOME"])

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def instalar(self, *args):
        r = subprocess.run(["bash", os.path.join(RAIZ_REPO, "instalar.sh")] + list(args),
                           cwd=self.proyecto, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def test_instala_en_proyecto_y_valida(self):
        out = self.instalar()
        destino = os.path.join(self.proyecto, ".claude")
        self.assertIn("Validación: correcta", out)
        self.assertEqual(validar.validar(destino).errores, [])
        self.assertTrue(os.path.isfile(os.path.join(destino, "portero", "VERSION")))

    def test_reinstalar_conserva_config_y_log(self):
        self.instalar()
        config = os.path.join(self.proyecto, ".claude", "portero", "config.json")
        log = os.path.join(self.proyecto, ".claude", "portero", "log.jsonl")
        with open(config, encoding="utf-8") as f:
            c = json.load(f)
        c["confirmacion"]["max_subtareas_sin_confirmar"] = 9
        with open(config, "w", encoding="utf-8") as f:
            json.dump(c, f)
        with open(log, "w") as f:
            f.write('{"x": 1}\n')
        out = self.instalar()
        self.assertIn("config.json.nuevo", out)
        with open(config, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["confirmacion"]["max_subtareas_sin_confirmar"], 9)
        self.assertTrue(os.path.exists(log))
        self.instalar("--forzar-config")
        self.assertTrue(os.path.exists(config + ".bak"))

    def test_personal(self):
        self.instalar("--personal")
        self.assertTrue(os.path.isfile(os.path.join(self.env["HOME"], ".claude", "agents", "portero-experto.md")))

    def test_desinstalar_y_purgar(self):
        self.instalar()
        destino = os.path.join(self.proyecto, ".claude")
        self.instalar("--desinstalar")
        self.assertFalse(os.path.exists(os.path.join(destino, "skills", "portero")))
        self.assertFalse(os.path.exists(os.path.join(destino, "agents", "portero-ligero.md")))
        self.assertTrue(os.path.exists(os.path.join(destino, "portero", "config.json")))
        self.instalar("--desinstalar", "--purgar")
        self.assertFalse(os.path.exists(os.path.join(destino, "portero")))


if __name__ == "__main__":
    unittest.main()
