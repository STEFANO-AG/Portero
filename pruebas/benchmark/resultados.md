| Ejecución | Aceptación | Tests del proyecto | Tokens (total / sin lecturas de caché) | Precio API | Tiempo | Subagentes (∥ = en paralelo) |
|---|---|---|---|---|---|---|
| T1-opus | ✅ | # pass 2 # fail 0 | 113.761 / 10.626 (Opus 113.761) | $0.112 | 11 s | — |
| T1-portero | ✅ | # pass 2 # fail 0 | 211.333 / 16.232 (Sonnet 211.333) | $0.093 | 15 s | — |
| T1-sonnet | ✅ | # pass 2 # fail 0 | 113.990 / 11.818 (Sonnet 113.990) | $0.060 | 8 s | — |
| T1~r2-opus | ✅ | # pass 2 # fail 0 | 113.784 / 10.061 (Opus 113.784) | $0.108 | 11 s | — |
| T2-opus | ✅ | # pass 5 # fail 0 | 199.781 / 16.056 (Opus 199.781) | $0.199 | 25 s | — |
| T2-portero | ✅ | # pass 4 # fail 0 | 262.054 / 19.925 (Sonnet 262.054) | $0.120 | 22 s | — |
| T2-sonnet | ✅ | # pass 5 # fail 0 | 160.026 / 17.101 (Sonnet 160.026) | $0.099 | 23 s | — |
| T2~r2-opus | ✅ | # pass 5 # fail 0 | 240.874 / 16.360 (Opus 240.874) | $0.213 | 29 s | — |
| T3-opus | ✅ | # pass 3 # fail 0 | 367.967 / 19.020 (Opus 367.967) | $0.270 | 44 s | — |
| T3-portero | ✅ | # pass 5 # fail 0 | 392.417 / 48.376 (Opus 145.761, Sonnet 246.656) | $0.382 | 83 s | experto opus/high → completado |
| T3-sonnet | ✅ | # pass 3 # fail 0 | 446.747 / 19.425 (Sonnet 446.747) | $0.144 | 34 s | — |
| T3~r2-opus | ✅ | # pass 3 # fail 0 | 408.200 / 19.596 (Opus 408.200) | $0.289 | 44 s | — |
| T4-opus | ✅ | # pass 8 # fail 0 | 252.598 / 25.394 (Opus 252.598) | $0.334 | 55 s | — |
| T4-portero | ✅ | # pass 6 # fail 0 | 372.756 / 26.744 (Sonnet 372.756) | $0.178 | 41 s | — |
| T4-sonnet | ✅ | # pass 5 # fail 0 | 241.467 / 20.883 (Sonnet 241.467) | $0.133 | 32 s | — |
| T4~r2-opus | ✅ | # pass 8 # fail 0 | 386.366 / 24.775 (Opus 386.366) | $0.356 | 59 s | — |
| T5-opus | ✅ | # pass 20 # fail 0 | 300.179 / 27.886 (Opus 300.179) | $0.374 | 65 s | — |
| T5-portero | ✅ | # pass 11 # fail 0 | 389.783 / 32.387 (Sonnet 389.783) | $0.216 | 52 s | — |
| T5-sonnet | ✅ | # pass 10 # fail 0 | 261.310 / 29.293 (Sonnet 261.310) | $0.190 | 49 s | — |

### Comparación (media por ejecución)

Tokens totales incluye las lecturas de caché; «nuevos» las excluye. Ninguna de las dos cifras es la fórmula exacta del límite de una suscripción (Anthropic no la publica), pero las dos crecen con él.

| Tarea | portero tokens | portero nuevos | portero $ | portero ok | sonnet tokens | sonnet nuevos | sonnet $ | sonnet ok | opus tokens | opus nuevos | opus $ | opus ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | 211.333 | 16.232 | 0.093 | 1/1 | 113.990 | 11.818 | 0.060 | 1/1 | 113.772 | 10.344 | 0.110 | 2/2 |
| T2 | 262.054 | 19.925 | 0.120 | 1/1 | 160.026 | 17.101 | 0.099 | 1/1 | 220.328 | 16.208 | 0.206 | 2/2 |
| T3 | 392.417 | 48.376 | 0.382 | 1/1 | 446.747 | 19.425 | 0.144 | 1/1 | 388.084 | 19.308 | 0.279 | 2/2 |
| T4 | 372.756 | 26.744 | 0.178 | 1/1 | 241.467 | 20.883 | 0.133 | 1/1 | 319.482 | 25.084 | 0.345 | 2/2 |
| T5 | 389.783 | 32.387 | 0.216 | 1/1 | 261.310 | 29.293 | 0.190 | 1/1 | 300.179 | 27.886 | 0.374 | 1/1 |
| **Suma de medias** | **1.628.343** | **143.664** | **0.988** | 5/5 | **1.223.540** | **98.520** | **0.626** | 5/5 | **1.341.844** | **98.830** | **1.314** | 9/9 |

Respecto a Opus directo:
- **portero**: tokens +21 %, nuevos +45 %, precio API -25 %.
- **sonnet**: tokens -9 %, nuevos -0 %, precio API -52 %.
