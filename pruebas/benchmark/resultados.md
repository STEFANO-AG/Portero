| Ejecución | Aceptación | Tests del proyecto | Coste | Tiempo | Coste por modelo | Subagentes (∥ = en paralelo) |
|---|---|---|---|---|---|---|
| T1-opus | ✅ | # pass 2 # fail 0 | $0.112 | 11 s | Opus $0.112 | — |
| T1-portero | ✅ | # pass 2 # fail 0 | $0.133 | 41 s | Haiku $0.003, Sonnet $0.130 | ligero haiku/low → completado; ligero haiku/low → completado |
| T1~r2-opus | ✅ | # pass 2 # fail 0 | $0.108 | 11 s | Opus $0.108 | — |
| T1~r2-portero | ✅ | # pass 2 # fail 0 | $0.129 | 41 s | Haiku $0.003, Sonnet $0.126 | ligero haiku/low → completado; ligero haiku/low → completado |
| T2-opus | ✅ | # pass 5 # fail 0 | $0.199 | 25 s | Opus $0.199 | — |
| T2-portero | ✅ | # pass 8 # fail 0 | $0.181 | 54 s | Haiku $0.001, Sonnet $0.180 | estandar sonnet/medium → completado; ligero haiku/low → completado |
| T2~r2-opus | ✅ | # pass 5 # fail 0 | $0.213 | 29 s | Opus $0.213 | — |
| T2~r2-portero | ✅ | # pass 9 # fail 0 | $0.184 | 53 s | Haiku $0.001, Sonnet $0.183 | estandar sonnet/medium → completado; ligero haiku/low → completado |
| T3-opus | ✅ | # pass 3 # fail 0 | $0.270 | 44 s | Opus $0.270 | — |
| T3-portero | ✅ | # pass 4 # fail 0 | $0.295 | 78 s | Haiku $0.002, Opus $0.158, Sonnet $0.135 | experto opus/high → completado; ligero haiku/low → completado |
| T3~r2-opus | ✅ | # pass 3 # fail 0 | $0.289 | 44 s | Opus $0.289 | — |
| T3~r2-portero | ✅ | # pass 4 # fail 0 | $0.333 | 85 s | Haiku $0.001, Opus $0.191, Sonnet $0.142 | experto opus/high → completado; ligero haiku/low → completado |
| T4-opus | ✅ | # pass 8 # fail 0 | $0.334 | 55 s | Opus $0.334 | — |
| T4-portero | ✅ | # pass 7 # fail 0 | $0.234 | 74 s | Haiku $0.001, Sonnet $0.232 | estandar sonnet/medium → completado; ligero haiku/low → completado |
| T4~r2-opus | ✅ | # pass 8 # fail 0 | $0.356 | 59 s | Opus $0.356 | — |
| T4~r2-portero | ✅ | # pass 8 # fail 0 | $0.214 | 68 s | Haiku $0.002, Sonnet $0.211 | estandar sonnet/medium → completado; ligero haiku/low → completado |
| T5-opus | ✅ | # pass 20 # fail 0 | $0.374 | 65 s | Opus $0.373 | — |
| T5-portero | ✅ | # pass 11 # fail 0 | $0.286 | 93 s | Haiku $0.001, Sonnet $0.285 | estandar sonnet/medium → completado; ligero haiku/low → completado |

### Portero frente a Opus (suma de repeticiones)

| Tarea | Repeticiones | Coste Portero | Coste Opus | Diferencia | Aceptación Portero | Aceptación Opus | Tiempo Portero / Opus |
|---|---|---|---|---|---|---|---|
| T1 | 2 | $0.262 | $0.220 | +19 % | 2/2 | 2/2 | 82 s / 22 s |
| T2 | 2 | $0.365 | $0.412 | -11 % | 2/2 | 2/2 | 107 s / 54 s |
| T3 | 2 | $0.628 | $0.559 | +12 % | 2/2 | 2/2 | 163 s / 88 s |
| T4 | 2 | $0.448 | $0.690 | -35 % | 2/2 | 2/2 | 142 s / 114 s |
| T5 | 1 | $0.286 | $0.374 | -24 % | 1/1 | 1/1 | 93 s / 65 s |
| **Total** | 9 | **$1.988** | **$2.254** | **-12 %** | 9/9 | 9/9 | |
