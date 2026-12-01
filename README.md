# El Portero

Despachador de modelos y esfuerzo para **Claude Code**. Recibe una tarea, la divide en subtareas, puntúa la dificultad de cada una con una rúbrica y la delega al modelo y nivel de esfuerzo más baratos que puedan hacerla **bien**:

| Subagente | Modelo | Esfuerzo por defecto | Para |
|---|---|---|---|
| `portero-ligero` | Haiku | low | búsquedas, lecturas, renombrados, formateo, boilerplate, docstrings, ejecutar tests y resumir |
| `portero-estandar` | Sonnet | medium | funciones y features acotadas, refactors locales, tests unitarios, bugs con causa clara |
| `portero-experto` | Opus | high | arquitectura, bugs no reproducibles o de concurrencia, seguridad, rendimiento, migraciones, APIs, revisión crítica |

El Portero ajusta `model` y `effort` **en cada llamada**: por ejemplo, Sonnet high para una subtarea estándar pero delicada, u Opus xhigh solo para lo más crítico. Escala automáticamente si algo falla, verifica con tests y te muestra el ahorro estimado frente a hacerlo todo con Opus.

**¿Cuándo compensa?** En tareas de varios pasos de nivel Sonnet: en el [benchmark](#resultados-medidos) ahorró entre un 11 % y un 35 % frente a Opus, con la misma calidad. En tareas triviales o que son solo trabajo de Opus no ahorra: ahí planificar cuesta más de lo que se gana.

## Requisitos

- **Claude Code ≥ 2.1.292** (el parámetro `effort` por invocación de subagente llegó en esa versión). Probado con **2.1.332**.
- `bash` y `python3` (el log y `/portero-stats`; sin python3 el Portero funciona, pero sin log).

## Instalación

### Opción A: como plugin (recomendada)

Así queda disponible en **todos tus proyectos** y en cualquier chat de Claude Code (terminal, app de escritorio, VS Code). Dentro de una sesión de Claude Code:

```
/plugin marketplace add STEFANO-AG/Portero
```

```
/plugin install portero@portero
```

Desde Claude Code 2.1.275 también vale en un solo paso: `/plugin install portero --marketplace STEFANO-AG/Portero`. Desde la terminal, `claude plugin marketplace add STEFANO-AG/Portero` y `claude plugin install portero@portero`. Por defecto se instala para ti en todos los proyectos; con `--scope project` queda en el `.claude/settings.json` del repositorio, para todo el equipo.

- **Comandos:** `/portero` y `/portero-stats`. Si otro comando ya se llama igual, usa `/portero:portero` y `/portero:portero-stats`.
- **Repo privado:** Claude Code clona con las credenciales de git de tu máquina y nunca pregunta. Sirve una clave SSH cargada en `ssh-agent`, o `gh auth login` seguido de `gh auth setup-git`. Si no tienes clave SSH para GitHub, define `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`.
- **Actualizar:** `claude plugin update portero@portero`, o `/plugin` → pestaña **Installed** → **Update now**. La actualización automática viene desactivada en marketplaces de terceros; se activa en `/plugin` → **Marketplaces**.
- **Sesiones en la nube (claude.ai/code):** no cargan los plugins de tu máquina. Añádelo en **claude.ai/customize/plugins**, ya sea añadiendo el marketplace o subiendo el plugin (un zip de la carpeta `claude/`), y abre una sesión nueva.

### Opción B: copiar los archivos con `instalar.sh`

Copia El Portero dentro de un proyecto (`.claude/`) o en `~/.claude/`. Sirve si no quieres usar plugins, y también para sesiones en la nube: haz commit de `.claude/` y esas sesiones lo cargan con el repositorio.

```bash
git clone https://github.com/STEFANO-AG/Portero.git ~/portero
```

```bash
~/portero/instalar.sh /ruta/a/tu/proyecto
```

| Comando | Qué hace |
|---|---|
| `instalar.sh RUTA` | Instala en `RUTA/.claude/`. Sin ruta, en el directorio actual |
| `instalar.sh --personal` | Instala en `~/.claude/` (todos tus proyectos) |
| `instalar.sh RUTA` otra vez | Actualiza. **Conserva tu `config.json` y tu `log.jsonl`**; la configuración nueva queda en `config.json.nuevo` |
| `instalar.sh --forzar-config RUTA` | Actualiza también `config.json` (guarda copia en `.bak`) |
| `instalar.sh --desinstalar [--purgar] RUTA` | Lo quita. Con `--purgar`, también borra la configuración y el log |

### Dónde se guardan la configuración y el log

Se usa el primer sitio que aplique:
1. `.claude/portero/` del proyecto, si ese proyecto tiene su propio `config.json`. Sirve para ajustar un proyecto concreto: copia ahí el `config.json` y edítalo.
2. La carpeta `portero/` junto a la instalación hecha con `instalar.sh`.
3. `~/.claude/portero/`, si usas el plugin. La carpeta del plugin no sirve porque se reemplaza en cada actualización.

Si en ese sitio no hay `config.json`, se usan los valores por defecto que trae El Portero.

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
   - En seguridad, auth, pagos y borrado de datos, las decisiones las toma Opus y la implementación del diseño aprobado puede ir a Sonnet high.
   - Los bugs de concurrencia o intermitentes van a Opus.
   - En caso de duda se elige el nivel inferior, con la escalada activa.
4. **Muestra el plan** en una tabla y ejecuta, o pide confirmación con un diálogo.
5. **Ejecuta** con briefs autocontenidos, lanzando en paralelo las subtareas independientes.
6. **Escala**: si una subtarea vuelve con fallo, confianza baja o petición de escalar, la repite un nivel más arriba (como máximo 2 veces). Si se queda a medias por límite de turnos, la relanza una vez al mismo nivel. Si Opus falla, se para y te pregunta.
7. **Verifica** con Haiku (tests, linter y build). Si había riesgo 2, después Opus revisa el diff.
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

## Configuración: `config.json`

Se edita sin tocar `SKILL.md`: el Portero lo lee al empezar cada ejecución y manda sobre los valores por defecto.

| Clave | Qué controla |
|---|---|
| `rubrica.rangos` | Puntaje → modelo y esfuerzo. Por ejemplo, para subir 3-4 a Sonnet, cambia ese rango a `"modelo": "sonnet", "esfuerzo": "low"` |
| `reglas` | Reglas que pasan por encima del puntaje: mínimo con riesgo 2, dominios de Opus, implementación de diseños aprobados, concurrencia, lectura pura y elegir el nivel inferior en caso de duda |
| `nivel_por_defecto` | Nivel cuando no se puede puntuar (Sonnet medium) |
| `escalada` | Máximo de escaladas por subtarea (2) y a qué nivel se sube desde cada modelo |
| `confirmacion` | Si se pide confirmación, a partir de cuántas subtareas y con qué esfuerzos de Opus |
| `delegacion` | Umbral de líneas para que lo haga el Portero, llamadas de reconocimiento y largo de las secciones DATOS |
| `verificacion` | Modelo de la verificación y nivel de la revisión final con riesgo 2 |
| `fable` | Nivel opcional por encima de Opus. **Desactivado por defecto**; si lo activas, se ofrece cuando Opus falla y sustituye a Opus max en 11-12 con riesgo 2, siempre con confirmación |
| `precios_usd_por_millon` | Precios para estimar el ahorro (lista de la API, noviembre de 2026) |
| `aprendizaje` | Muestras mínimas y umbrales para las sugerencias de `/portero-stats` |

Después de editarlo, puedes validarlo con `python3 herramientas/validar.py <carpeta>` (desde un clon del repo).

## Log y aprendizaje

Cada ejecución añade una línea por subtarea a `log.jsonl`. Cada línea lleva fecha, subtarea, puntaje y su desglose, modelo y esfuerzo asignados y finales, escaladas, resultado, confianza, tokens y si la subtarea resultó sobredimensionada. `/portero-stats` lo resume y propone ajustes como «Haiku escala el 40 % de las veces en tareas con puntaje 3 o 4: sube ese rango a Sonnet medium.». Además, el Portero ve un resumen de calibración de una línea al planificar.

## Resultados medidos

Todo se midió con Claude Code 2.1.332 real. Los scripts están en `pruebas/` y se pueden repetir.

**Benchmark** ([`pruebas/benchmark/resultados.md`](pruebas/benchmark/resultados.md)). Cada tarea se ejecutó con `/portero --auto` (como plugin) y en una sesión normal de Claude Code con Opus, en una copia limpia del proyecto de ejemplo. Al final se pasó un test de aceptación que el agente no veía:

| Tarea | Repeticiones | Portero | Opus directo | Diferencia | Aceptación (Portero / Opus) |
|---|---|---|---|---|---|
| T1 Renombrar un parámetro (trivial) | 2 | 0,262 $ | 0,220 $ | +19 % | 2/2 · 2/2 |
| T2 Validar emails con tests | 2 | 0,365 $ | 0,412 $ | −11 % | 2/2 · 2/2 |
| T3 Condición de carrera en la cola (Opus) | 2 | 0,628 $ | 0,559 $ | +12 % | 2/2 · 2/2 |
| T4 Reintentos con backoff | 2 | 0,448 $ | 0,690 $ | −35 % | 2/2 · 2/2 |
| T5 Errores tipados en 3 módulos | 1 | 0,286 $ | 0,374 $ | −24 % | 1/1 · 1/1 |
| **Total** | 9 | **1,988 $** | **2,254 $** | **−12 %** | **9/9 · 9/9** |

- Misma calidad en todas las tareas. Opus directo escribió algo más de tests propios en T5 (20 frente a 11).
- El ahorro está en las tareas de nivel Sonnet. En las triviales y en las que son todo Opus, el turno de planificación (≈ 0,10 $) pesa más que lo que se ahorra; el Portero lo avisa en el plan.
- El Portero es más lento: entre 1,2 y 3,7 veces el tiempo de Opus directo.
- Son tareas pequeñas sobre un proyecto pequeño. En proyectos grandes los subagentes leen mucho más y el coste de planificar se mantiene, así que el ahorro debería ser mayor, pero no está medido.

**Caminos de ejecución** ([`pruebas/caminos/resultados.md`](pruebas/caminos/resultados.md)), probados de verdad:
- **Escalada:** Haiku falla → Sonnet medium lo completa, y el log lo registra.
- **Paralelo:** subagentes en el mismo mensaje.
- **Riesgo 2:** Sonnet high implementa y Opus revisa.
- **Subagente parcial:** se relanza al mismo nivel.
- **Parada por confirmación:** en modo no interactivo se para y sugiere `--auto`.

**Planes** ([`pruebas/casos.md`](pruebas/casos.md)): los 6 casos de prueba, con las correcciones que necesitó la rúbrica.

## Estructura del repo

```
.claude-plugin/marketplace.json   marketplace (este repo es a la vez marketplace y plugin)
claude/                           el plugin; instalar.sh copia su contenido a .claude/ o ~/.claude/
  .claude-plugin/plugin.json      manifiesto del plugin (versión = VERSION)
  skills/portero/                 SKILL.md (algoritmo, rúbrica, plantillas) + portero.sh (lanzador)
  skills/portero-stats/           SKILL.md + portero-stats.sh
  agents/                         portero-ligero.md, portero-estandar.md, portero-experto.md
  portero/config.json             configuración por defecto
  portero/scripts/                registrar.py, stats.py, comun.py (solo biblioteca estándar)
instalar.sh                       instalador, actualizador y desinstalador (opción B)
herramientas/validar.py           valida frontmatter, contrato, config y manifiestos contra la documentación
pruebas/                          pruebas unitarias, proyecto de ejemplo, planes, caminos y benchmark
```

## Pruebas

Gratis (las ejecuta la CI):

```bash
python3 -m unittest discover -s pruebas -v
```

```bash
python3 herramientas/validar.py
```

Con Claude Code real, gastan tokens:

| Script | Qué hace | Coste aprox. |
|---|---|---|
| `pruebas/ejecutar-planes.sh` | Plan de los 6 casos de prueba (`--plan`) | 0,60 $ |
| `pruebas/caminos/ejecutar.sh` | Escalada, paralelo, riesgo 2, parcial, confirmación | 1 $ |
| `pruebas/benchmark/ejecutar.sh` | Portero frente a Opus en T1-T5, con tests de aceptación | 2,5 $ por pasada |

## Limitaciones conocidas (Claude Code 2.1.332)

- **El `model: sonnet` de la skill solo se aplica cuando escribes `/portero`.** Si Claude la activa por su cuenta, la planificación corre en el modelo de la sesión (la documentación dice lo mismo para el modo plan, el modo auto y las restricciones de modelo). El Portero avisa en el plan cuando lo detecta.
- **El modelo, el esfuerzo y los permisos de la skill duran un solo turno.** Por eso los subagentes van en primer plano, las confirmaciones usan un diálogo y los subagentes que se quedan a medias se relanzan en vez de reanudarse. Comprobado: reanudar con SendMessage hacía que el resto corriera en Opus y sin permiso para registrar. En modo no interactivo (`claude -p`) no hay diálogo, así que usa `--auto` o `--plan`.
- **Planificar tiene un coste fijo de ≈ 0,10 $** (Claude Code más la skill, en Sonnet), y es más lento que hacerlo directamente. No compensa en tareas triviales.
- **Cambiar de modelo en una conversación larga cuesta:** Sonnet tiene que leer todo el contexto sin caché. Úsalo al principio de una sesión o tras `/clear`.
- **El ahorro del reporte es una estimación** que solo cuenta los subagentes; las cifras reales de coste son las del benchmark.
- **Variables que pisan el enrutado:** `CLAUDE_CODE_EFFORT_LEVEL` fija el esfuerzo de todo y `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` fija el modelo de los subagentes; el Portero avisa si las detecta. Un mod con hook `agent.spawn` que fije el modelo también pasa por encima del Portero.
- **Los alias `haiku`, `sonnet`, `opus` y `fable` apuntan al modelo que tu cuenta resuelva.** Con una suscripción, el «ahorro» se traduce en uso de tus límites, no en dólares.
- **Restricciones de seguridad de Claude Code**, descubiertas en las pruebas y resueltas en el diseño:
  - Los comandos inyectados en una skill no pueden llevar rutas con `..` y tienen que estar autorizados en `allowed-tools`, de ahí los lanzadores `.sh`.
  - Los comandos Bash con JSON (llaves y comillas) se bloquean, de ahí el formato de líneas del registro.
- Los subagentes no ven la conversación: la calidad depende de lo autocontenido que sea el brief.
