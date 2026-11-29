# El Portero

Despachador de modelos y esfuerzo para **Claude Code**. Recibe una tarea, la divide en subtareas, puntúa la dificultad de cada una con una rúbrica y la delega al modelo y nivel de esfuerzo más baratos que puedan hacerla **bien**:

| Subagente | Modelo | Esfuerzo por defecto | Para |
|---|---|---|---|
| `portero-ligero` | Haiku | low | búsquedas, lecturas, renombrados, formateo, boilerplate, docstrings, ejecutar tests y resumir |
| `portero-estandar` | Sonnet | medium | funciones y features acotadas, refactors locales, tests unitarios, bugs con causa clara |
| `portero-experto` | Opus | high | arquitectura, bugs no reproducibles o de concurrencia, seguridad, rendimiento, migraciones, APIs, revisión crítica |

El Portero ajusta `model` y `effort` **en cada llamada**: por ejemplo, Sonnet high para una subtarea estándar pero delicada, u Opus xhigh solo para lo más crítico. Escala automáticamente si algo falla, verifica con tests y te muestra el ahorro estimado frente a hacerlo todo con Opus.

## Requisitos

- **Claude Code ≥ 2.1.292** (el parámetro `effort` por invocación de subagente llegó en esa versión). Probado con **2.1.332**.
- `bash` y `python3` (el log y `/portero-stats`; sin python3 el Portero funciona, pero el log se escribe a mano).

## Instalación

En cualquier proyecto, cuando quieras:

```bash
git clone https://github.com/STEFANO-AG/portero.git ~/portero
```

```bash
~/portero/instalar.sh /ruta/a/tu/proyecto
```

Eso copia todo a `/ruta/a/tu/proyecto/.claude/`. Sin ruta, instala en el directorio actual. Otras opciones:

| Comando | Qué hace |
|---|---|
| `instalar.sh --personal` | Instala en `~/.claude/` (todos tus proyectos) |
| `instalar.sh RUTA` otra vez | Actualiza. **Conserva tu `config.json` y tu `log.jsonl`**; la configuración nueva queda en `config.json.nuevo` |
| `instalar.sh --forzar-config RUTA` | Actualiza también `config.json` (guarda copia en `.bak`) |
| `instalar.sh --desinstalar RUTA` | Quita skills, subagentes y scripts; conserva config y log |
| `instalar.sh --desinstalar --purgar RUTA` | Lo quita todo |

Si el repo es público también puedes instalar sin clonar:

```bash
curl -fsSL https://raw.githubusercontent.com/STEFANO-AG/portero/main/instalar.sh | bash -s -- /ruta/a/tu/proyecto
```

El instalador comprueba tu versión de Claude Code y valida la instalación (campos de frontmatter, contrato y `config.json`). Si quieres usarlo en sesiones de Claude Code en la nube (claude.ai/code), instálalo a nivel de proyecto y haz commit de `.claude/`: esas sesiones no cargan tu `~/.claude/` local.

## Uso

| Comando | Qué hace |
|---|---|
| `/portero <tarea>` | Planifica con Sonnet, te muestra el plan y lo ejecuta. Pide confirmación si hay más de 6 subtareas, si alguna usa Opus xhigh o max, si alguna usa Fable o si algún supuesto cambia comportamiento visible |
| `/portero --auto <tarea>` | Igual, sin pedir confirmación nunca |
| `/portero --plan <tarea>` | Solo muestra el plan, sin ejecutar ni registrar nada |
| `/portero-stats` | Distribución por modelo, tasa de escalada por nivel y por rango de puntaje, ahorro acumulado y sugerencias de ajuste de umbrales |

Claude también activa El Portero por su cuenta cuando le pides algo grande, de varios pasos o que toca varios archivos (ver limitaciones).

## Cómo decide

1. **¿Vale la pena delegar?** Si la tarea es trivial (de 1 a 3 líneas en un archivo que ya está en contexto), la hace el propio Portero.
2. **Descompone** en subtareas atómicas con sus dependencias: qué va en paralelo y qué en serie.
3. **Puntúa** cada subtarea de 0 a 2 en seis dimensiones (ambigüedad, alcance, profundidad, riesgo, contexto e intentos previos). El total, de 0 a 12, marca modelo y esfuerzo: 0-2 Haiku low; 3-4 Haiku medium o Sonnet low; 5-6 Sonnet medium; 7-8 Sonnet high; 9-10 Opus high; 11-12 Opus xhigh (max si el riesgo es 2). Encima del puntaje se aplican estas reglas:
   - La lectura pura va a Haiku.
   - Riesgo 2 obliga a Sonnet high como mínimo y a una revisión de Opus.
   - En seguridad, auth, pagos y borrado de datos, las decisiones las toma Opus.
   - Los bugs de concurrencia o intermitentes van a Opus.
   - En caso de duda se elige el nivel inferior, con la escalada activa.
4. **Muestra el plan** en una tabla y ejecuta, o pide confirmación con un diálogo.
5. **Ejecuta** con briefs autocontenidos, lanzando en paralelo las subtareas independientes.
6. **Escala**: si una subtarea vuelve con fallo, confianza baja o petición de escalar, la repite un nivel más arriba (como máximo 2 veces). Si Opus falla, se para y te pregunta.
7. **Verifica** con Haiku (tests, linter y build). Si había riesgo 2, Opus revisa el diff.
8. **Registra** la ejecución en `log.jsonl` y te da un reporte con el ahorro estimado.

Cada subagente termina con este contrato. El Portero solo lee este bloque, y una sección `### DATOS` si la pidió:

```
### RESULTADO_PORTERO
estado: completado | parcial | fallido
confianza: alta | media | baja
archivos_modificados: [lista]
resumen: <máximo 5 líneas>
riesgos_o_dudas: <o "ninguno">
necesita_escalar: si | no
motivo_escalada: <si aplica>
```

## Configuración: `.claude/portero/config.json`

Se edita sin tocar `SKILL.md`: el Portero lo lee al empezar cada ejecución y manda sobre los valores por defecto.

| Clave | Qué controla |
|---|---|
| `rubrica.rangos` | Puntaje → modelo y esfuerzo. Por ejemplo, para subir 3-4 a Sonnet, cambia ese rango a `"modelo": "sonnet", "esfuerzo": "low"` |
| `reglas` | Reglas que pasan por encima del puntaje: mínimo con riesgo 2, dominios de Opus, concurrencia, lectura pura y elegir el nivel inferior en caso de duda |
| `nivel_por_defecto` | Nivel cuando no se puede puntuar (Sonnet medium) |
| `escalada` | Máximo de escaladas por subtarea (2) y a qué nivel se sube desde cada modelo |
| `confirmacion` | Si se pide confirmación, a partir de cuántas subtareas y con qué esfuerzos de Opus |
| `delegacion` | Umbral de líneas para que lo haga el Portero, llamadas de reconocimiento y largo de las secciones DATOS |
| `verificacion` | Modelo de la verificación y nivel de la revisión final con riesgo 2 |
| `fable` | Nivel opcional por encima de Opus. **Desactivado por defecto**; si lo activas, se ofrece cuando Opus falla y sustituye a Opus max en 11-12 con riesgo 2, siempre con confirmación |
| `precios_usd_por_millon` | Precios para estimar el ahorro (lista de la API, noviembre de 2026) |
| `aprendizaje` | Muestras mínimas y umbrales para las sugerencias de `/portero-stats` |

Después de editarlo, puedes validarlo con `python3 ~/portero/herramientas/validar.py /ruta/a/tu/proyecto/.claude`.

## Log y aprendizaje

Cada ejecución añade una línea por subtarea a `.claude/portero/log.jsonl`. Cada línea lleva fecha, subtarea, puntaje y su desglose, modelo y esfuerzo asignados y finales, escaladas, resultado, confianza, tokens y si la subtarea resultó sobredimensionada. `/portero-stats` lo resume y propone ajustes como «Haiku escala el 40 % de las veces en tareas con puntaje 3 o 4: sube ese rango a Sonnet medium.». Además, el Portero ve un resumen de calibración de una línea al planificar.

Si no quieres versionar el log, añade `.claude/portero/log.jsonl` a tu `.gitignore`.

## Estructura del repo

```
instalar.sh                    instalador, actualizador y desinstalador
claude/                        se copia tal cual a <raíz> (.claude/ o ~/.claude/)
  skills/portero/              SKILL.md (algoritmo, rúbrica, plantillas) + portero.sh (lanzador)
  skills/portero-stats/        SKILL.md + portero-stats.sh
  agents/                      portero-ligero.md, portero-estandar.md, portero-experto.md
  portero/config.json          configuración
  portero/scripts/             registrar.py, stats.py, comun.py (solo biblioteca estándar)
herramientas/validar.py        valida frontmatter, contrato y config contra la documentación oficial
pruebas/                       pruebas unitarias, proyecto de ejemplo y los planes de los 6 casos (casos.md)
```

## Pruebas

```bash
python3 -m unittest discover -s pruebas -v
```

```bash
python3 herramientas/validar.py
```

```bash
pruebas/ejecutar-planes.sh
```

El último genera con Claude Code real los planes de los 6 casos de prueba en modo `--plan`. Gasta unos 0,60 $ en Sonnet. Los resultados y las correcciones de la rúbrica están en [`pruebas/casos.md`](pruebas/casos.md).

## Limitaciones conocidas (Claude Code 2.1.332)

- **El `model: sonnet` de la skill solo se aplica cuando escribes `/portero`.** Si Claude la activa por su cuenta, la planificación corre en el modelo de la sesión (la documentación dice lo mismo para el modo plan, el modo auto y las restricciones de modelo). El Portero avisa en el plan cuando lo detecta.
- **El modelo y el esfuerzo de la skill duran un solo turno.** Por eso los subagentes van en primer plano y las confirmaciones usan un diálogo (AskUserQuestion): así todo ocurre en el mismo turno. En modo no interactivo (`claude -p`) no hay diálogo, así que usa `--auto` o `--plan`.
- **Cambiar de modelo en una conversación larga cuesta.** Sonnet tiene que leer todo el contexto sin caché. El máximo ahorro se consigue usando `/portero` al principio de una sesión o tras `/clear`.
- **El ahorro es una estimación y solo cuenta los subagentes.** El turno de planificación del propio Portero no es medible desde dentro. En la prueba de punta a punta costó unos 0,13 $ en Sonnet: para tareas triviales sale más barato pedírselas a Claude directamente. El Portero compensa en tareas de varios pasos.
- **Variables que pisan el enrutado:** `CLAUDE_CODE_EFFORT_LEVEL` fija el esfuerzo de todo y `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` fija el modelo de los subagentes; el Portero avisa si las detecta. Un mod con hook `agent.spawn` que fije el modelo también pasa por encima del Portero.
- **Los alias `haiku`, `sonnet`, `opus` y `fable` apuntan al modelo que tu cuenta resuelva**, y los esfuerzos disponibles dependen del modelo. Los precios de `config.json` son los de lista de la API. Con una suscripción, el «ahorro» se traduce en uso de tus límites, no en dólares.
- **Restricciones de seguridad de Claude Code**, descubiertas en las pruebas y resueltas en el diseño:
  - Los comandos inyectados en una skill no pueden llevar rutas con `..` y tienen que estar autorizados en `allowed-tools`, de ahí los lanzadores `.sh`.
  - Los comandos Bash con JSON (llaves y comillas) se bloquean, de ahí el formato de líneas del registro.
- **No es un plugin:** como plugin, los comandos pasarían a llamarse `/portero:portero` y la configuración no sería por proyecto.
- Los subagentes no ven la conversación: la calidad depende de lo autocontenido que sea el brief. Si un subagente agota `maxTurns` (20/40/60), vuelve como `parcial` y el Portero lo reanuda o lo escala.
