# Mantenibilidad, refactor y observabilidad

**Actualización 1.1.0:** ver [implementación de deuda técnica](../DEUDA_TECNICA_1.1.0.md). Los resultados inferiores conservan la línea base anterior; esta revisión incorpora cifrado local, llaveros, recuperación y otras correcciones.

Revisión del 15/11/2026. Sustituye el diagnóstico de complejidad pendiente de la primera ampliación de calidad. Las evidencias anteriores se conservan como línea base; no deben confundirse con el estado actual.

## Resultado verificable

| Control | Antes | Después |
|---|---:|---:|
| Funciones Python con C901 > 10 | 9 | **0** |
| Suite completa, incluidos E2E y sistema | 152 | **160 pasan, 0 omitidos** |
| Integración repetida en PostgreSQL | 76 | **80 pasan** |
| Cobertura de líneas Python | 87,10 % | **88,21 %** |
| Reglas adicionales B006/B012/B018/B904/C4 | Sin puerta específica | **0 hallazgos en app/** |

Los niveles exclusivos actuales son 43 unitarias, 28 de componentes, 80 de integración, 4 de sistema y 5 E2E. Seguridad (47) y observabilidad (5) son etiquetas transversales: no se suman otra vez. La cobertura no incluye JavaScript ni código nativo. Ruff, Bandit y pip-audit pasan; la auditoría de dependencias no encuentra vulnerabilidades conocidas en la consulta realizada, sin garantizar ausencia de vulnerabilidades futuras.

## Refactor realizado y motivos

- **Excel:** una apertura común verifica límites y VBA y cierra siempre el libro mediante un contexto. La lectura de encabezados, filas y valores se separa de la conversión de cada tipo de plan.
- **Excel por series:** el estado de una hoja queda encapsulado en `_SheetPreview`. Se separan columnas, ejercicios, sesiones y advertencias, conservando series pendientes, fechas ausentes y reglas de volumen.
- **Copias:** decodificación y validación completas antes de restaurar; funciones distintas para recursos, compras y hábitos. Se conserva cifrado, mapeo de relaciones e importación repetible.
- **Persistencia:** `storage_values` centraliza la serialización de fechas y objetos anidados usada en creación, sustitución y restauración.
- **Agenda y copia semanal:** funciones pequeñas para filtros, recurrencias, solapamiento y desplazamiento de fechas. Se conservan límites de expansión, zona horaria y tratamiento del cambio de hora.
- **HTTP:** la protección y el registro salen de `main.py` a `app/core/http_policy.py`, donde cubren también rechazos tempranos y errores inesperados.

No se subió el umbral ni se silenciaron avisos C901. Se añadió una regresión que ejecuta esa regla y una puerta explícita en CI. La complejidad ciclomática ayuda a localizar ramas difíciles de mantener; no mide por sí sola calidad, acoplamiento o claridad. [Referencia de Ruff](https://docs.astral.sh/ruff/rules/complex-structure/).

## Pruebas antes del cambio

Se observaron **cinco fallos** antes de implementar: ausencia de cabeceras/correlación en 403, 413 y 429, error inesperado sin respuesta JSON uniforme, y nueve hallazgos de complejidad. Esos cinco casos pasan después. Los tres casos del agregador de métricas se escribieron antes de crear su módulo y fallaron inicialmente al importar. Esto demuestra ciclos concretos de prueba primero; no convierte retrospectivamente toda la historia del proyecto en TDD.

Las regresiones existentes protegen cálculos, importación atómica, restauración, recurrencias, permisos y concurrencia. No se han añadido pruebas que simplemente reproduzcan cada función extraída.

## Observabilidad disponible

Cada petición completada por la política HTTP genera un evento JSON de `fitlife` con `event`, `request_id`, método, plantilla de ruta, estado, duración en milisegundos y marca `slow` a partir de 1.000 ms. La respuesta lleva el mismo `X-Request-ID`. Los 4xx se registran como WARNING; los 5xx como ERROR. Un error inesperado devuelve un JSON genérico y solo registra la clase de excepción.

Los eventos de FitLife excluyen cuerpos, consultas URL, credenciales, cookies, direcciones IP, valores de salud y mensajes de excepción. Las rutas desconocidas se agrupan como `/unmatched`, evitando etiquetas ilimitadas por UUID. Los errores 403/413/429 reciben también CSP, `nosniff` y las cabeceras correspondientes. Las pruebas usan valores centinela para detectar filtraciones. [Guía de logging OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).

Se pueden resumir logs locales propios sin enviar telemetría:

```sh
.venv/bin/python scripts/log_metrics.py ruta/al/log-local.log
```

El resultado contiene número de solicitudes, errores 4xx/5xx, lentas y P95 global y por ruta; no reproduce eventos ni IDs. La evidencia `log-metrics.json` procede de tráfico de QA e incluye rechazos provocados por pruebas; no representa disponibilidad de producción.

**Límites:** duración hasta obtener la respuesta, sin medir toda la transferencia de un stream; cancelaciones y fallos posteriores al envío no están cubiertos. No hay trazas distribuidas, Sentry, alertas, retención automática ni panel de producción. Los logs de acceso de Uvicorn/proxy son una capa independiente: deben desactivarse o sanearse si incluyen consultas sensibles. La herramienta local lee el fichero completo: no sustituye un colector para grandes volúmenes.

## Registro histórico de deuda (revisión inicial)

| ID | Prioridad / estado | Deuda y criterio de cierre |
|---|---|---|
| DT-01 | Cerrada | Nueve funciones C901. Cierre: cero avisos al umbral 10, regresiones y builds compartidos. |
| DT-02 | Cerrada | Apertura/cierre duplicados de Excel y serialización repetida. Cierre: contexto común y conversión compartida con pruebas existentes. |
| DT-03 | Cerrada | Rechazos tempranos sin cabeceras/correlación y 500 inconsistente. Cierre: cuatro escenarios de contrato pasan sin filtrar secretos. |
| DT-04 | Alta / abierta | Claves locales y SQLite sin protección nativa propia. Cierre: diseño de amenazas, Keychain/Keystore, migración y recuperación probados por plataforma. |
| DT-05 | Alta / abierta | Recuperación autónoma sin SMTP y borrado integral. Cierre: flujo local seguro y eliminación de todos los datos con pruebas de recuperación/retención. |
| DT-06 | Media / abierta | Servicios acoplados a SQLAlchemy y JavaScript principal extenso. Cierre: extraer casos de uso/módulos por comportamiento con contratos, sin reescritura masiva. |
| DT-07 | Alta para servidor / abierta | Rate limit por proceso, mapa de IP sin límite y tamaño basado en Content-Length. Cierre: límites de cuerpo en lectura/proxy y almacén acotado o compartido con tests multiworker. |
| DT-08 | Media / abierta | Operación sin retención/alertas ni medición completa de streams. Cierre: política local de rotación, señales de fallo y prueba de recuperación sin exfiltrar datos. |
| DT-09 | Alta para distribución / abierta | Aceptación física, firma Apple, documentos/notificaciones iOS y builds nativos Windows/Linux. Cierre: matriz real de dispositivos y sistemas, sin extrapolar simuladores. |
| DT-10 | Baja / abierta | Aviso de deprecación de TestClient. Cierre: actualizar combinación compatible de dependencias y repetir API/nativos. |

No se declara deuda cero, certificación OWASP ni equivalencia entre un análisis estático y una auditoría completa de seguridad. Cada deuda necesita alcance, aceptación y evidencia antes de cerrarse.

## Evidencias y reproducción

[Evidencias actuales](evidencias/refactor/) incluyen inventario, JUnit sin nombre del host, cobertura resumida, complejidad, dependencias, métricas y comprobaciones nativas. Los informes originales locales están en `artifacts/quality/refactor/`; sus hashes permiten identificar la ejecución. El árbol de trabajo tiene cambios sin commit y **GitHub Actions remoto no está verificado**.

```sh
.venv/bin/ruff check app tests scripts
.venv/bin/ruff check --select C901,B006,B012,B018,B904,C4 app
.venv/bin/pytest --run-e2e --cov=app --cov-fail-under=80
.venv/bin/bandit -r app -q
.venv/bin/pip-audit
```

Los cambios de esquema no fueron necesarios. Se reconstruyeron los anfitriones compartidos como versión móvil 1.0.6. macOS e iOS simulador validaron persistencia tras reiniciar y la suite de integración también se ejecutó en PostgreSQL. Android debug supera importación SAF, descargas, copia cifrada, aviso nativo en segundo plano, modo avión y persistencia. La release firmada se instala como actualización 1.0.5 → 1.0.6, conserva la cuenta sintética y arranca sin ser depurable. Se mantiene el certificado existente y la alineación ZIP de 16 KB pasa. Ninguna prueba de emulador constituye aceptación en teléfono físico. El paquete iOS de simulador y el build de dispositivo sin firma no son instalables en un iPhone.

## Revisión histórica de 1.2.0 del 06/12/2026

La tabla anterior es histórica. DT-04/05 tienen implementación y pruebas de vault/llaveros, recuperación y borrado en los alcances de [la revisión 1.1.0](../DEUDA_TECNICA_1.1.0.md), sin acreditar Windows/Linux o físico. DT-07 dispone de límite de cuerpo en lectura y almacén compartido por workers del mismo host; no es un limitador distribuido entre máquinas. DT-08 incorpora rotación privada y señales de transmisión; los umbrales CLI no envían notificaciones externas. DT-10 se resolvió con la combinación actual de TestClient. DT-06 y DT-09 mantienen el acoplamiento y la aceptación nativa pendientes.

La ampliación externa usa servicios pequeños con tiempo/tamaño limitados y logs sanitizados. No adjunta prompts ni respuestas a los logs. Las pruebas de cuota y concurrencia no demuestran todos los entrelazados. La nueva revisión de escritorio pasa Ruff/C901 y reglas adicionales, Bandit y auditoría de dependencias, más 236 casos y 107 repetidos en PostgreSQL. No declara deuda cero ni certificación OWASP. [Evidencias del 06/12](evidencias/escritorio-20261206/).

Los [resultados de 1.8.5](CALIDAD.md) actualizan la cobertura, los casos de prueba y la revisión de calidad. La [arquitectura de la SPA](../FRONTEND.md) explica la distribución actual de los controladores y los estilos.
