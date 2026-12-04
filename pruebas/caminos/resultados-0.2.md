| Ejecución | Aceptación | Tests del proyecto | Coste | Tiempo | Coste por modelo | Subagentes (∥ = en paralelo) |
|---|---|---|---|---|---|---|
| A-escalada-portero | ✅ | # pass 2 # fail 0 | $0.179 | 57 s | Haiku $0.003, Sonnet $0.176 | ligero haiku/low → fallido; estandar sonnet/medium → completado; ligero haiku/low → completado |
| B-paralelo-portero | — | # pass 2 # fail 0 | $0.149 | 45 s | Haiku $0.006, Sonnet $0.143 | ligero haiku/low → completado ∥; ligero haiku/low → completado ∥; ligero haiku/low → completado |
| C-riesgo2-portero | — | # pass 6 # fail 0 | $0.311 | 75 s | Haiku $0.001, Opus $0.101, Sonnet $0.209 | estandar sonnet/high → completado; ligero haiku/low → completado ∥; experto opus/high → completado ∥ |
| D-parcial-portero | — | # pass 2 # fail 0 | $0.245 | 78 s | Haiku $0.008, Sonnet $0.237 | ligero haiku/low ∥; ligero haiku/low ∥; ligero haiku/low ∥; ligero haiku/low → completado ∥; ligero haiku/low → completado ∥; ligero haiku/low → completado ∥; ligero haiku/low; ligero haiku/low |
| E-confirmacion-portero-sin-auto | — | # pass 2 # fail 0 | $0.107 | 23 s | Sonnet $0.107 | — |
