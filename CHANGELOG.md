# Cambios

## 0.3.0: gastar menos de tu límite de uso

La 0.2 ahorraba en **dólares a precio de API**, pero gastaba **más tokens** que trabajar directamente: +25 % en total y más del doble de tokens nuevos (+118 %) que Opus directo en el benchmark. Con una suscripción, eso agotaba antes los límites de 5 horas y semanal. Esta versión corrige la causa.

**Errores corregidos**
- **Se activaba solo.** Claude podía lanzar El Portero ante cualquier tarea grande sin que lo pidieras. Ahora solo se ejecuta cuando escribes `/portero` (`disable-model-invocation: true`).
- **Demasiados subagentes.** Cada subagente arranca en frío (unos 10-20 mil tokens antes de trabajar). Ahora:
  - el Portero, que ya corre en Sonnet, hace él mismo el trabajo de nivel Sonnet;
  - el trabajo mecánico pequeño lo hace también él, y solo delega en Haiku cuando el volumen es grande (6 archivos o más);
  - Opus solo entra cuando la rúbrica lo exige.
- **Verificación duplicada.** Se lanzaba un subagente Haiku solo para ejecutar los tests. Ahora el Portero los ejecuta con un comando.
- **Revisión de Opus innecesaria.** Ya no se revisa con Opus lo que hizo el propio Opus.
- **«Ahorro» engañoso en el reporte.** Comparaba los tokens de los subagentes con lo que habrían costado en Opus, como si Opus directo procesara los mismos tokens, y no contaba el turno de planificación. Ahora el reporte muestra solo los tokens medidos de los subagentes y remite a `/usage` para el total real.
- **`/portero-stats` cambiaba de modelo** (a Haiku) y obligaba a reprocesar toda la conversación. Ahora usa el modelo de la sesión.
- **Sin aviso de conversación larga.** Al usar `/portero` en una conversación larga, Sonnet tiene que reprocesarla entera. Ahora el plan lo avisa y recomienda usar `/clear` antes.
- **El registro fallaba a veces.** El comando llevaba la ruta del proyecto, y el modelo a veces la cambiaba por `$PWD`. Claude Code bloquea las variables entre comillas, así que el registro no se escribía y además se gastaban reintentos. Ahora el comando no lleva ruta: el lanzador busca `.claude/portero/` subiendo desde el directorio actual.
- **La regla de borrado era ambigua.** Ahora habla de «datos persistentes (base de datos, archivos o cuentas de usuarios reales)», y ante la duda se trata como riesgo alto.

**Mejoras**
- **Triaje en dos fases.** El `SKILL.md` que se carga siempre pasa de 15 KB a 4 KB. Solo decide si hace falta otro modelo: si no, el Portero hace la tarea directamente con un plan de una línea. El algoritmo completo (`algoritmo.md`) solo se carga cuando hace falta o con `--plan`.
- Columna **Ejecutor** en el plan (Portero o subagente) y campo `ejecutor` en el log y en `/portero-stats`.
- `portero-ligero` no carga `CLAUDE.md` (`omitClaudeMd`): el brief lleva lo que necesita.
- Nuevas claves de `config.json`: `ejecucion.sonnet_lo_hace_el_portero`, `ejecucion.haiku_delegar_desde_archivos`, `ejecucion.max_subagentes_en_paralelo` y `verificacion.sin_revision_si_lo_hizo_opus`.
- Benchmark con tres modos (Portero, Sonnet directo y Opus directo), medido en tokens además de en precio de API.

**Resultado:** en tareas de nivel Sonnet, la 0.3 genera un 45 % menos de tokens nuevos que la 0.2, pero todavía un 20 % más que pedirlas directamente con Sonnet. Ver «Resultados medidos» en el README.

## 0.2.0: plugin y pruebas reales

- Instalable como plugin: `/plugin marketplace add STEFANO-AG/Portero`.
- Configuración y log por proyecto, en la instalación o en `~/.claude/portero/`.
- **Corregido:** reanudar un subagente parcial con SendMessage sacaba la ejecución del turno de la skill (pasaba a Opus y perdía permisos). Ahora se relanza en primer plano.
- **Corregido:** la revisión de Opus se lanzaba en paralelo con la verificación; ahora va después.
- `SKILL.md` un 20 % más corto y configuración inyectada compacta.
- Pruebas de caminos (escalada, paralelo, riesgo 2, parcial, confirmación) y benchmark contra Opus.

## 0.1.0: primera versión

- Skill `/portero`, `/portero-stats`, tres subagentes (Haiku, Sonnet, Opus) con `model` y `effort` por invocación, contrato `RESULTADO_PORTERO`, rúbrica de 6 dimensiones, log y `instalar.sh`.
- **Corregido durante las pruebas:** los comandos inyectados con rutas `..` se rechazaban (de ahí los lanzadores `.sh`), y los comandos Bash con JSON se bloqueaban (de ahí el formato de líneas del registro).
