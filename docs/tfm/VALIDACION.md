# Validación de la preparación del TFM

**Actualización 1.1.0:** ver [implementación de deuda técnica](../DEUDA_TECNICA_1.1.0.md). Los resultados inferiores conservan la línea base anterior; esta revisión incorpora cifrado local, llaveros, recuperación y otras correcciones.

**Actualización posterior:** la revisión de [mantenibilidad y observabilidad](MANTENIBILIDAD_Y_OBSERVABILIDAD.md) eleva el resultado a 160 casos, 80 de integración PostgreSQL y 88,21 % de cobertura. Resuelve los nueve avisos C901 con umbral 10 y reconstruye los anfitriones compartidos 1.0.6. Las cifras inferiores y la presentación inicial conservan la línea base anterior.

Fecha: 15/11/2026.

**Ampliación posterior:** 152 casos pasan con todos los niveles habilitados, 76 de integración también pasan en PostgreSQL y cobertura Python de 87,10 %. Ver [CALIDAD.md](CALIDAD.md). Las cifras 96 y las 14 diapositivas de la tabla inferior corresponden a la preparación anterior; la presentación vigente tiene 22 diapositivas. Estos resultados amplían la revisión histórica, sin sustituirla ni atribuir nuevas pruebas físicas a los binarios.

| Comprobación ejecutada | Resultado |
|---|---|
| Regresión de demo antes de implementar el lanzador | Falla: lanzador inexistente |
| Regresión después de implementar | Pasa: base efímera, cuenta y cálculos correctos, limpieza y base centinela intacta |
| Suite completa con SQLite | 96 pasan |
| Suite completa con PostgreSQL 17 desechable | 96 pasan |
| Ruff sobre app/tests/scripts | Pasa |
| Bandit sobre app | Pasa con avisos `nosec` existentes, sin hallazgos bloqueantes |
| Demo en navegador Chromium | Login, rutina/dieta/compra visibles, lateral de escritorio y navegación inferior móvil, ambos temas y cierre normal |
| Regresión Linux reproducida en copia aislada | Base: 2 fallan y 2 pasan. Corrección: 4 pasan; evidencia retrospectiva, no prueba de toda la historia TDD |
| Presentación | 14 diapositivas, tablas y arquitectura editables, importación y geometría sin hallazgos ni avisos |

Persiste una advertencia de deprecación de FastAPI/Starlette TestClient con HTTPX; no produce fallos. Las dependencias de aplicación no han cambiado respecto de la auditoría histórica de 84 paquetes. Esa auditoría no se presenta como un análisis de toda la cadena nativa.

La ejecución PostgreSQL usa una base exclusiva desechable; la fixture recrea tablas. La demo utiliza SQLite propia incluso al ejecutar la suite con PostgreSQL. Por tanto, el resultado no afirma que el lanzador autónomo utilice PostgreSQL.

Se prepararon documentación, herramientas de demo y evidencias, sin modificar código ni recursos de la aplicación compartida. No se reconstruyeron binarios Android/iOS para cambios exclusivos de documentación/herramientas externas. Se mantienen los límites de aceptación de cada plataforma descritos en la memoria y el informe QA.

El estado de Actions en GitHub no pudo verificarse: el conector devuelve 404 para el repositorio. No se hizo push, publicación, cambio de visibilidad, invitación al revisor ni envío del formulario del campus. Las evidencias corresponden a un espacio de trabajo con cambios sin integrar; se debe registrar el commit final y ejecutar CI antes de entregar.
