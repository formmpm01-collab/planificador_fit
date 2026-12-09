# Pruebas de uso de FitLife — 9 de diciembre de 2026

Versión comprobada: **1.7.4**. Ejecución local; no acredita una ejecución nueva de GitHub Actions. No se ha modificado código, esquema ni recursos de la aplicación en esta intervención.

## Perfil local autorizado

Se ha completado el perfil abierto con **datos ficticios verosímiles**, sin etiquetas de muestra en los nuevos registros. No son mediciones reales ni recomendaciones personales. Se han añadido 4 entrenamientos con resultados por serie, 16 comidas, 6 medidas históricas de peso, 24 marcas de hábitos, 10 tareas, 5 eventos y 2 recordatorios.

El perfil contiene ahora 27 entrenamientos, 109 comidas, 4 rutinas, 4 dietas, 7 medidas, 27 tareas y 14 eventos. Se conservan los 17 artículos pendientes y el histórico de compras. Se han retirado etiquetas de muestra de 213 recursos cuya procedencia generada estaba acreditada por los manifiestos anteriores. No se han editado registros ajenos a esos manifiestos para quitar etiquetas.

Se conservan los ajustes, objetivos, hábitos definidos, credenciales, sesiones y los cuatro borradores/sesiones del diario. Los históricos inmutables de auditoría y compras conservan sus instantáneas originales. La copia SQLite consistente y el manifiesto con valores anteriores e identificadores están en `.private/profile-usage-20261209/`, con permisos privados y excluidos de Git. No publicar estos archivos: pueden incluir credenciales y datos locales. La carga se realiza en una transacción; su repetición no añade duplicados. Se ha comprobado con una segunda ejecución.

La recarga del navegador personal muestra el contenido guardado: comidas de hoy, entrenamiento, progreso semanal, tareas y agenda. La actividad ya iniciada permanece disponible. No se reinició ni borró la base personal.

## Resultados

| Comprobación | Resultado y alcance |
|---|---|
| PyTest completo con E2E y sistema | **301 pasan**, cobertura Python **87,21 %** |
| Integración PostgreSQL desechable | **116 pasan**, 185 casos de otros niveles excluidos |
| Migraciones | SQLite vacío/existente en suite; PostgreSQL vacío hasta `head` y `alembic check` sin diferencias |
| Navegador Chromium | `scripts/browser_smoke.py` pasa: CRUD, objetivos, hábitos, favoritos, copiar semana, filtros, recordatorios, copias cifradas, desbloqueo sin conexión, contraseña y recuperación, Excel, compras, calendario, temas, móvil y teclado |
| Ejecutable macOS con cinco perfiles | API, Excel, copia cifrada, persistencia tras reinicio y SPA en Chromium; **20 lecturas cruzadas denegadas**; sin errores JavaScript |
| WebKit | Registro, recursos, rutas, formularios, teclado, temas y tamaños de 320 a 1920 px pasan |
| Firefox | **Pendiente**: el binario Playwright Firefox 1555 termina antes de cargar FitLife con `Could not find profile folder`; persiste usando `/private/tmp` |
| Ruff y complejidad C901 | Pasan |
| Bandit | Sin hallazgos; aparecen advertencias del analizador sobre comentarios/supresiones existentes |
| pip-audit | Sin vulnerabilidades conocidas en las dependencias comprobadas; no equivale a garantía o certificación OWASP |
| Carga del perfil | Persistencia, no duplicación, nutrientes desde gramos, volumen por series, resumen y conservación de ajustes/diario comprobados |

Los 116 casos PostgreSQL son una segunda ejecución de casos incluidos en los 301; no se presentan como 116 comportamientos distintos adicionales. Los informes de artefactos incluyen JUnit, cobertura e inventario por nivel de prueba.

## Funcionalidades cubiertas

- Identidad: registro, inicio/cierre de sesión, aislamiento, renovación/revocación, contraseña, recuperación y borrado en cuentas desechables.
- Entrenamiento: rutinas, series y tiempos, sesión guiada, borradores, finalizar/reintentar, descanso, histórico y progreso.
- Nutrición: alimentos y macros por 100 g, dietas, consumo desde plan con instantánea editable, cantidades, objetivos y ordenación del histórico.
- Excel: plantillas e importación de rutinas/dietas y sesiones por series, validación, fórmulas, VBA, errores e idempotencia.
- Organización: tareas en lista/tablero, prioridades, cambios de estado, conflictos/versiones, agenda y recordatorios con zonas horarias.
- Compra: supermercados, pendientes, compra/restauración, historial, descarga y aviso del resumen.
- Herramientas personales: hábitos, favoritos, copiar semana, metas, ajustes, copias cifradas y resumen sin conexión.
- Proveedores: AEMET/IGN y Groq con proveedores simulados, consentimiento, aislamiento, cifrado, cuota, concurrencia, reintentos y caída del proveedor. No se ha gastado cuota personal de IA ni se han enviado datos del perfil.
- Seguridad/operación: vault, llavero, rollback/fallo de disco, concurrencia, XSS, restricciones de entradas, CSRF, cabeceras, límites y privacidad de logs, según las pruebas existentes.

## Plataformas y límites

**Escritorio:** comprobados el servidor local y el ejecutable macOS con cinco perfiles en un almacén temporal; las interacciones automatizadas del ejecutable usan Chromium conectado a su backend. No acredita interacción completa de la ventana pywebview ni ejecución en Windows/Linux.

**Android e iOS:** no se han cambiado fuentes ni se han reconstruido o vuelto a probar sus contenedores nativos en esta intervención de datos locales. Los datos añadidos pertenecen a la instalación local abierta; no se copian automáticamente a instalaciones autónomas del móvil. La comprobación de navegador con tamaño móvil y WebKit no sustituye pruebas de APK, simulador o dispositivo físico. Se mantiene la situación de entrega documentada en `VALIDACION_1.7.4.md`.

## Evidencias locales

- `artifacts/quality/usage-20261209-summary.json`: resumen agregado sin credenciales ni identificadores personales.
- `artifacts/quality/usage-20261209-all.xml`: 301 casos ejecutados.
- `artifacts/quality/usage-20261209-coverage.json`: cobertura.
- `artifacts/quality/usage-20261209-inventory.json`: niveles y aspectos de las pruebas.
- `artifacts/quality/usage-20261209-postgresql.xml`: segunda ejecución de integración.
- `artifacts/quality/usage-20261209-desktop-five/report.json`: cinco perfiles y SHA-256 del ejecutable probado.
- `artifacts/quality/usage-20261209-cross-browser.json`: WebKit y bloqueo de Firefox.

El informe del runner de cinco perfiles contenía fecha/versión históricas fijas; sus metadatos de esta ejecución se han corregido con fecha actual y versión del proyecto. No se ha modificado el runner ni los binarios.
