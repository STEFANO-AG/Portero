---
name: portero-stats
description: "Estadísticas de El Portero a partir de su log: distribución por modelo, tasa de escalada por nivel y por rango de puntaje, ahorro acumulado estimado y sugerencias de ajuste de los umbrales de config.json."
disable-model-invocation: true
model: haiku
effort: low
allowed-tools: Bash(bash "${CLAUDE_SKILL_DIR}/portero-stats.sh" *)
---

Muestra al usuario el informe siguiente **tal cual**: ya está en español y en Markdown. No añadas análisis propio. Si el informe dice que no hay datos o que no se pudo calcular, añade solo una línea con la causa probable.

!`bash "${CLAUDE_SKILL_DIR}/portero-stats.sh" "${CLAUDE_PROJECT_DIR}"`
