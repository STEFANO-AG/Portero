# El Portero

Skill y subagentes para **Claude Code** que reparten una tarea de varios pasos entre **Haiku, Sonnet y Opus** según la dificultad de cada parte, con escalada automática si algo falla, verificación y registro. Versión **0.3.0** ([cambios](CHANGELOG.md)).

> ## ⚠️ Antes de usarlo
>
> - **No es la forma más barata de trabajar.** En el [benchmark](#resultados-medidos), pedir la tarea directamente a Claude con Sonnet (`/model sonnet`) gastó **menos** que El Portero y sacó la misma calidad. El Portero cuesta ≈ 20 % más en tareas normales. A cambio, manda a Opus solo lo que lo necesita y a Haiku el trabajo mecánico en volumen, sin que cambies de modelo a mano.
> - **Si trabajas con Opus por defecto, el mayor ahorro es cambiar a Sonnet** (`/model sonnet`). La documentación de Claude dice que Opus usa bastante más cuota y que Sonnet sirve para la gran mayoría del trabajo de código.
> - **Úsalo justo después de `/clear`.** El Portero planifica en Sonnet. Si tu sesión está en otro modelo y la conversación es larga, Sonnet tiene que reprocesarla entera.
> - **Solo se ejecuta cuando escribes `/portero`.** No se activa solo.
> - **Mira tu consumo real con `/usage`** (pulsa `w` para ver la semana; desglosa por skill y subagente). El reporte del Portero solo puede medir los tokens de los subagentes.

## ¿Me conviene?

| Situación | Qué hacer |
|---|---|
| Tarea normal de código (una feature, un bug con causa clara, tests) | Pídela directamente con Sonnet. El Portero la haría él mismo en Sonnet, con un pequeño sobrecoste |
| Tarea con una parte difícil (bug intermitente o de concurrencia, seguridad, diseño) y el resto normal | `/portero`: manda esa parte a Opus y hace el resto en Sonnet |
| Trabajo mecánico en muchos archivos (6 o más) | `/portero`: lo manda a Haiku |
| Cambio con riesgo (borrar datos, seguridad, producción) | `/portero`: añade una revisión final de Opus |
| Quieres ver cómo repartiría una tarea, sin ejecutar nada | `/portero --plan <tarea>` |
| Una pregunta o un cambio de un par de líneas | Pídeselo a Claude directamente |

## Cómo funciona

```
/portero <tarea>
   │
   ▼
Triaje (Sonnet, SKILL.md corto): ¿hace falta algo distinto de Sonnet?
   │  · Opus: concurrencia o bug intermitente, seguridad/auth/pagos, borrar datos persistentes,
   │          arquitectura o APIs, migraciones, rendimiento a fondo
   │  · riesgo alto (datos persistentes, seguridad, producción)
   │  · volumen mecánico (6 archivos o más) · partes grandes en paralelo · --plan
   │
   ├── no (lo normal) ──► Camino directo: plan de una línea → lo hace el Portero → verifica con un comando
   │                                       → registra → reporte corto
   │
   └── sí ──► Algoritmo completo (algoritmo.md): rúbrica → plan con tabla → subagentes → escalada
                                               → verificación → revisión de Opus si hay riesgo → registro
```

**Por qué no delega todo.** Cada subagente arranca en frío: vuelve a procesar su propio prompt de sistema, sus herramientas y los archivos que lee, unos 10-20 mil tokens antes de trabajar. El Portero ya corre en Sonnet, así que hace él mismo el trabajo de nivel Sonnet (y el mecánico pequeño) y solo delega cuando hace falta otro modelo.

| Subagente | Modelo | Cuándo se usa |
|---|---|---|
| `portero-ligero` | Haiku (low) | Trabajo mecánico en 6 archivos o más, o leer y resumir salidas muy largas. No carga `CLAUDE.md` |
| `portero-estandar` | Sonnet (medium) | Solo para partes grandes en paralelo, o para aislar mucha lectura cuando la conversación ya es larga |
| `portero-experto` | Opus (high) | Lo que la rúbrica manda a Opus: diseño, concurrencia, seguridad, migraciones y la revisión final con riesgo |

**La rúbrica** (en el algoritmo completo) puntúa cada subtarea de 0 a 2 en seis dimensiones: ambigüedad, alcance, profundidad, riesgo, contexto e intentos previos. El total, de 0 a 12, da el nivel: 0-2 Haiku low; 3-4 Haiku medium o Sonnet low; 5-6 Sonnet medium; 7-8 Sonnet high; 9-10 Opus high; 11-12 Opus xhigh (max si el riesgo es 2). Encima del puntaje mandan estas reglas:
- La lectura pura es de nivel Haiku.
- Riesgo 2 obliga a Sonnet high como mínimo y a una revisión de Opus, salvo que el trabajo ya lo hiciera Opus.
- En seguridad, auth, pagos y borrado de datos, las decisiones las toma Opus.
- La concurrencia y los bugs intermitentes van a Opus.
- En caso de duda se elige el nivel inferior, con la escalada activa.

**Escalada:** si un subagente devuelve `fallido`, confianza baja o pide escalar, la subtarea sube un nivel (como máximo 2 veces). Si se queda a medias por límite de turnos, se relanza una vez al mismo nivel. Si Opus falla, el Portero se para y te pregunta.

Cada subagente termina con este contrato, y el Portero solo lee este bloque (más una sección `### DATOS` si la pidió):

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

## Instalación

Requisitos: **Claude Code 2.1.292 o posterior** (probado con 2.1.332), `bash` y `python3` (sin python3 funciona, pero sin log ni estadísticas).

### Opción A: como plugin (recomendada)

Queda disponible en **todos tus proyectos** (terminal, app de escritorio y VS Code). Dentro de Claude Code:

```
/plugin marketplace add STEFANO-AG/Portero
```

```
/plugin install portero@portero
```

- **Actualizar a una versión nueva:** `claude plugin update portero@portero` en la terminal, o `/plugin` → pestaña **Installed** → **Update now**. La actualización automática viene desactivada en marketplaces de terceros; se activa en `/plugin` → **Marketplaces**.
- **Repo privado:** Claude Code clona con las credenciales de git de tu máquina. Sirve una clave SSH cargada en `ssh-agent`, o `gh auth login` seguido de `gh auth setup-git`. Sin clave SSH para GitHub, define `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`.
- **Comandos:** `/portero` y `/portero-stats`. Si otro comando se llama igual, usa `/portero:portero` y `/portero:portero-stats`.
- **Sesiones en la nube (claude.ai/code):** no cargan los plugins de tu máquina. Añádelo en **claude.ai/customize/plugins** (añadiendo el marketplace o subiendo un zip de la carpeta `claude/`) y abre una sesión nueva.

### Opción B: copiar los archivos con `instalar.sh`

Para un proyecto concreto (en `.claude/`) o para tu carpeta personal (`~/.claude/`), sin plugins. También sirve para las sesiones en la nube: haz commit de `.claude/` y se cargan con el repositorio.

```bash
git clone https://github.com/STEFANO-AG/Portero.git ~/portero
```

```bash
~/portero/instalar.sh /ruta/a/tu/proyecto
```

| Comando | Qué hace |
|---|---|
| `instalar.sh RUTA` | Instala en `RUTA/.claude/` (sin ruta, en el directorio actual) |
| `instalar.sh --personal` | Instala en `~/.claude/` |
| `instalar.sh RUTA` otra vez | Actualiza. Conserva tu `config.json` y tu log; la configuración nueva queda en `config.json.nuevo` |
| `instalar.sh --forzar-config RUTA` | Actualiza también `config.json` (con copia `.bak`) |
| `instalar.sh --desinstalar [--purgar] RUTA` | Lo quita. Con `--purgar`, también la configuración y el log |

**Si actualizas desde la 0.2 con `instalar.sh`**, usa `--forzar-config` o copia a tu `config.json` las secciones nuevas `ejecucion` y `verificacion` desde `config.json.nuevo`.

## Uso

| Comando | Qué hace |
|---|---|
| `/portero <tarea>` | Triaje, plan y ejecución. Pide confirmación si hay más de 6 subtareas, si algo va a Opus xhigh/max o a Fable, o si algún supuesto cambia comportamiento visible |
| `/portero --auto <tarea>` | Igual, sin pedir confirmación nunca |
| `/portero --plan <tarea>` | Solo el plan completo, sin ejecutar ni registrar |
| `/portero-stats` | Quién hizo cada subtarea, escaladas por nivel y por puntaje, tokens de subagentes y sugerencias de ajuste |

**Qué verás.**
- **En una tarea normal:** una línea como «**Portero:** nivel Sonnet, 5/12 (A/Al/P/R/C/I = 1/1/1/1/1/0). Lo hago yo directamente.», el trabajo y un reporte corto con la verificación.
- **Cuando hace falta otro modelo:** una tabla de plan con el nivel y el ejecutor de cada subtarea, y al final un reporte con lo que hizo cada uno.
- **Si necesita confirmación:** te pregunta con un diálogo. En modo no interactivo (`claude -p`) se para y te sugiere `--auto`.

**Buenas prácticas para gastar menos:**
1. `/clear` antes de `/portero`, y otra vez al terminar la tarea.
2. Trabaja con `/model sonnet` y deja que el Portero suba a Opus solo lo que lo necesite.
3. Revisa `/usage` de vez en cuando.
4. Usa `/portero-stats` para ver si la rúbrica escala demasiado y ajustar `config.json`.

## Configuración: `config.json`

El Portero lo lee al empezar cada ejecución y manda sobre los valores por defecto. Se busca en este orden:
1. `.claude/portero/config.json` del proyecto, o de la carpeta superior más cercana que lo tenga.
2. La instalación hecha con `instalar.sh`.
3. `~/.claude/portero/`, si usas el plugin. La carpeta del plugin no sirve porque se reemplaza al actualizar.

| Clave | Qué controla |
|---|---|
| `rubrica.rangos` | Puntaje → modelo y esfuerzo |
| `reglas` | Las reglas que pasan por encima del puntaje (riesgo 2, dominios de Opus, concurrencia, lectura pura, duda) |
| `ejecucion` | `sonnet_lo_hace_el_portero` (true), `haiku_delegar_desde_archivos` (6) y `max_subagentes_en_paralelo` (3) |
| `escalada` | Máximo de escaladas por subtarea (2) y a qué nivel se sube desde cada modelo |
| `confirmacion` | Si se pide confirmación, a partir de cuántas subtareas y con qué esfuerzos de Opus |
| `verificacion` | Nivel de la revisión final con riesgo 2 y si se omite cuando el trabajo ya lo hizo Opus |
| `delegacion` | Llamadas de reconocimiento y largo de las secciones DATOS |
| `fable` | Nivel opcional por encima de Opus. **Desactivado**; si lo activas, siempre pide confirmación |
| `precios_usd_por_millon` | Solo para el coste aproximado si pagas por API |
| `aprendizaje` | Muestras mínimas y umbrales para las sugerencias de `/portero-stats` |

Para comprobar un `config.json` editado: `python3 herramientas/validar.py <carpeta>` desde un clon del repo.

## Log y estadísticas

Cada ejecución añade una línea por subtarea a `log.jsonl`, junto a `config.json`. Lleva fecha, subtarea, puntaje y desglose, nivel asignado y final, **ejecutor** (Portero o subagente), escaladas, resultado, confianza, tokens del subagente (si lo hubo) y si estaba sobredimensionada. `/portero-stats` lo resume y propone ajustes como «Haiku escala el 40 % de las veces en tareas con puntaje 3 o 4: sube ese rango a Sonnet medium.».

## Resultados medidos

Todo se midió con Claude Code 2.1.332 real, sobre copias limpias de `pruebas/proyecto-ejemplo/`. Cada tarea se comprobó al final con un test de aceptación que el agente no veía. Anthropic no publica la fórmula del límite de las suscripciones, así que se dan tres medidas:
- **Tokens:** todo lo procesado, incluidas las lecturas de caché.
- **Nuevos:** sin las lecturas de caché.
- **Precio de API.**

**Benchmark, suma de las 5 tareas** ([detalle](pruebas/benchmark/resultados.md)):

| Modo | Tokens | Nuevos | Precio API | Calidad |
|---|---|---|---|---|
| El Portero 0.2 | 1,67 M | 215 K | 1,14 $ | 9/9 |
| **El Portero 0.3** | 1,63 M | **144 K** | 0,99 $ | 5/5 |
| Sonnet directo | **1,22 M** | **99 K** | **0,63 $** | 5/5 |
| Opus directo | 1,34 M | 99 K | 1,31 $ | 9/9 |

Las tareas: T1 renombrar un parámetro; T2 validar emails con tests; T3 condición de carrera en una cola; T4 reintentos con backoff; T5 errores tipados en 3 módulos.

- **Tareas de nivel Sonnet (T1, T2, T4 y T5):** El Portero 0.3 generó un **20 % más de tokens nuevos que Sonnet directo** (95 K frente a 79 K) y un **45 % menos que la 0.2** (172 K). A precio de API: 0,61 $, frente a 0,48 $ de Sonnet directo y 1,04 $ de Opus directo.
- **Tarea de nivel Opus (T3):** El Portero la mandó a Opus y costó más (48 K nuevos y 0,38 $) que hacerla directamente con Opus (19 K y 0,28 $) o con Sonnet (19 K y 0,14 $), que **también la resolvió**.
- **Calidad igual en todo:** ningún modo falló un test de aceptación.
- **Alcance:** son tareas pequeñas en un proyecto pequeño, con una ejecución por modo en la 0.3. Es una medida orientativa, no una ley.

**Caminos de ejecución probados de verdad** ([detalle](pruebas/caminos/resultados.md)):
- **Escalada:** Haiku falla y el Portero completa la subtarea.
- **Trabajo pequeño:** sin subagentes.
- **Riesgo alto:** el Portero implementa y Opus revisa después de verificar.
- **Subagente parcial:** se relanza al mismo nivel.
- **Parada por confirmación:** en modo no interactivo se para y sugiere `--auto`.

**Planes de los 6 casos de prueba:** [`pruebas/casos.md`](pruebas/casos.md).

## Advertencias y limitaciones

- **Sobrecoste fijo.** Cada `/portero` añade el triaje (unos 5-8 mil tokens nuevos), y el algoritmo completo carga unos 3.500 tokens más. No compensa en tareas pequeñas.
- **Cambio de modelo.** El `model: sonnet` de la skill cambia el modelo durante ese turno. En una conversación larga con otro modelo eso obliga a reprocesarla entera (cada modelo tiene su propia caché). Úsalo tras `/clear`.
- **El modelo, el esfuerzo y los permisos de la skill duran un solo turno.** Por eso los subagentes van en primer plano, las confirmaciones usan un diálogo y los subagentes parciales se relanzan en vez de reanudarse con SendMessage (que sacaba la ejecución del turno).
- **Medición.** El Portero no puede medir su propio consumo desde dentro: el reporte solo da los tokens de los subagentes, y no hay cifra de «ahorro». El dato real está en `/usage`.
- **Variables que pisan el enrutado.** `CLAUDE_CODE_EFFORT_LEVEL` fija el esfuerzo de todo y `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` el modelo de los subagentes. El Portero lo avisa. Un mod con hook `agent.spawn` también pasa por encima.
- **Alias de modelo.** Los alias `haiku`, `sonnet`, `opus` y `fable` apuntan a lo que resuelva tu cuenta. Con suscripción, todo cuenta en los mismos límites de 5 horas y semanal.
- **Restricciones de seguridad de Claude Code**, resueltas en el diseño:
  - Los comandos inyectados en una skill no pueden llevar rutas con `..`, de ahí los lanzadores `.sh` autorizados en `allowed-tools`.
  - Se bloquean los comandos Bash con JSON o con variables entre comillas, de ahí el formato de líneas del registro y que haya que copiarlo tal cual.
- **Briefs.** Los subagentes no ven la conversación: la calidad depende de que el brief sea autocontenido.

## Solución de problemas

| Problema | Qué hacer |
|---|---|
| Se me gasta el límite muy rápido | `/usage` → `w` para ver qué skill o subagente consume. Usa `/clear` antes de `/portero`, trabaja en Sonnet y deja El Portero para tareas con partes difíciles |
| No aparece `/portero` | Abre una sesión nueva. Con el plugin, comprueba en `/plugin` → Installed que está activado. Si otro comando se llama igual, usa `/portero:portero` |
| No se instala el plugin desde un repo privado | Configura las credenciales de git (`gh auth login` y `gh auth setup-git`, o una clave SSH en `ssh-agent`) |
| «No se pudo registrar» en el reporte | Falta `python3`, o el comando de registro se modificó. Debe ir tal cual, sin variables ni otros comandos |
| `/portero-stats` dice que no hay datos | El log se crea en la primera ejecución completa (`--plan` no registra) |
| Tras actualizar, mi `config.json` no tiene las secciones nuevas | Con `instalar.sh`, usa `--forzar-config` o copia `ejecucion` y `verificacion` desde `config.json.nuevo` |

## Estructura del repo

```
.claude-plugin/marketplace.json   marketplace (el repo es a la vez marketplace y plugin)
claude/                           el plugin; instalar.sh copia su contenido a .claude/ o ~/.claude/
  .claude-plugin/plugin.json      manifiesto (versión = VERSION)
  skills/portero/SKILL.md         triaje y camino directo (lo que se carga siempre)
  skills/portero/algoritmo.md     algoritmo completo (se carga solo cuando hace falta)
  skills/portero/portero.sh       lanzador: contexto, algoritmo, registrar y stats
  skills/portero-stats/           SKILL.md + portero-stats.sh
  agents/                         portero-ligero.md, portero-estandar.md, portero-experto.md
  portero/config.json             configuración por defecto
  portero/scripts/                registrar.py, stats.py, comun.py (solo biblioteca estándar)
instalar.sh                       instalador, actualizador y desinstalador (opción B)
herramientas/validar.py           valida frontmatter, contrato, config y manifiestos contra la documentación
pruebas/                          pruebas unitarias, proyecto de ejemplo, planes, caminos y benchmark
CHANGELOG.md                      historial de versiones y errores corregidos
```

## Pruebas

Gratis (las ejecuta la CI de GitHub):

```bash
python3 -m unittest discover -s pruebas -v
```

```bash
python3 herramientas/validar.py
```

Con Claude Code real. Gastan tu uso:

| Script | Qué hace | Coste aprox. a precio de API |
|---|---|---|
| `pruebas/ejecutar-planes.sh` | Plan de los 6 casos de prueba (`--plan`) | 0,65 $ |
| `pruebas/caminos/ejecutar.sh` | Escalada, trabajo pequeño, riesgo alto, parcial y confirmación | 1,2 $ |
| `pruebas/benchmark/ejecutar.sh` | Portero, Sonnet directo y Opus directo en T1-T5, con tests de aceptación | 3 $ por pasada |
