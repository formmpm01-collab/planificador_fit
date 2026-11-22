# Validación de la preparación del TFM

Revisión del **22/11/2026**, FitLife 1.1.1. Este documento presenta el estado actual; los resultados históricos siguen en las carpetas fechadas de evidencias.

| Comprobación | Estado y procedencia |
|---|---|
| Suite completa en código base `6de4230369386d8e023b3cd515656cf2fd9fff75` | 199 pasan el 22/11, sin omisiones; 86,08 % de líneas Python |
| PostgreSQL 17 desechable | 92 de integración pasan el 21/11; no se suman al total |
| Ruff y C901/B006/B012/B018/B904/C4 | Pasan; cero avisos C901 al umbral 10 |
| Bandit y dependencias | Ver resúmenes fechados de la revisión actual |
| Migraciones | Base vacía/existente y WAL cubiertos por suite y revisión PostgreSQL |
| Demo aislada | Prueba de proceso real incluida en suite; no abre perfil personal |
| macOS | Ejecutable real, reinicio, vault, recuperación y borrado, probado el 21/11 |
| Android | Actualización firmada 1.1.0 → 1.1.1; debug separado prueba Excel/SAF, descargas, copia y aviso, el 21/11 |
| iOS | Backend real en simulador y ARM64 sin firma compilado el 21/11; documentos/avisos completos y físico pendientes |
| Windows/Linux | Preparados, no aceptados nativamente |
| Presentación | 16 diapositivas académicas, estilo uniforme, diagramas editables y ausencia de transiciones y animaciones; hash y alcance de validación en evidencias |
| GitHub | Consulta devuelve 404; acceso y CI remota no verificados |
| Vídeo y campus | Explicación personal, publicación y envío pendientes |

[Calidad](CALIDAD.md) contiene recuentos y límites. [Evidencias 1.1.1](evidencias/cierre-1.1.1/) vincula binarios a smokes. [Revisión actual](evidencias/entrega-20261122/) conserva la repetición local y la documentación de entrega. [La ficha](ENTREGA.md) enumera los pasos personales restantes.

Esta revisión modifica documentación y presentación, no código ni recursos de la aplicación. Se mantienen sin cambios los paquetes y hashes probados de escritorio, Android e iOS. Una compilación para simulador o sin firma Apple no es un instalador de iPhone. Una suite local no acredita Actions ni certificación OWASP.
