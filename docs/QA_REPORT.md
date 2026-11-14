# Revisión funcional de FitLife — 14 de noviembre de 2026

## Resultado

Validación local del código de trabajo. La suite ampliada pasa con **84 casos en SQLite y 84 en PostgreSQL 17**, con **87 % de cobertura de líneas Python**. El recorrido de Chromium pasa en escritorio, móvil, ambos temas y teclado. Ruff y Bandit pasan; pip-audit no detecta vulnerabilidades conocidas en las dependencias instaladas.

Estos resultados no certifican ausencia de errores, cobertura de todas las combinaciones ni conformidad OWASP completa. No se ha consultado ni ejecutado un nuevo workflow remoto en GitHub. Se han ejecutado localmente las comprobaciones equivalentes y pruebas adicionales.

## Entorno y protección de datos

- Python 3.14 y las dependencias de `.venv`.
- SQLite temporal por prueba, con claves foráneas activadas como en la aplicación real.
- PostgreSQL 17 temporal en loopback, con bases exclusivas de pruebas.
- Navegador contra `127.0.0.1:8766` y una base separada. La aplicación personal de `127.0.0.1:8000` permanece disponible.
- Cuentas y registros sintéticos; no se han modificado las cuentas ni registros personales.

## Matriz de comprobaciones

| Funcionalidad | Escenarios comprobados | Resultado |
|---|---|---|
| Identidad | Registro, acceso, renovación, CSRF, cambio de contraseña, recuperación local, caducidad/reutilización y revocación de sesiones | Pasa |
| Perfil y Ajustes | Edición, metas, hábitos, navegación entre categorías, preferencias y zonas horarias | Pasa |
| Aislamiento | Consultar, editar, eliminar e historial con otra cuenta; rechazo de campos de propiedad en las entradas | Pasa |
| Entrenamientos | CRUD, series completas/incompletas, volumen, segundos, histórico y evolución por ejercicio | Pasa |
| Diario guiado | Inicio, borrador, reanudación, guardado por ejercicio, fallo de red, conflictos y finalización idempotente | Pasa |
| Descansos | Pantalla completa, ajuste de tiempo, audio programado, silencio, Escape y devolución del foco | Pasa en Chromium; no certifica volumen ni salida de audio de un móvil |
| Rutinas y limitaciones | CRUD, versiones, días, histórico asociado y protección de borradores al eliminar | Pasa |
| Nutrición | Alimentos por 100 g, cantidades reales, macros, objetivos, fechas y conflictos | Pasa |
| Dietas | CRUD, totales, comidas desde el plan, instantáneas editables e idempotencia | Pasa |
| Excel | Descargar, rellenar, previsualizar e importar rutinas/dietas/series; fórmulas, VBA, límites, filas inválidas, atomicidad y reintentos | Pasa |
| Tareas | CRUD, prioridades, estados, arrastre con ratón y asa táctil, selector, paginación, If-Match y error de red | Pasa |
| Compra | Supermercados, descarga, favoritos, recordatorios, compras/restauración, historial, filtros y paginación | Pasa |
| Agenda | Eventos puntuales, día completo, recurrencias, cambios de hora, edición, eliminación y privacidad | Pasa |
| Hoy | Totales, progreso semanal, hábitos, tareas y recordatorios de hoy y dos días posteriores | Pasa |
| Herramientas personales | Favoritos y copiar semana con aislamiento e idempotencia | Pasa |
| Copias cifradas | Exportación/restauración, relaciones, datos manipulados, contraseña incorrecta y restauración repetida | Pasa |
| Resumen sin conexión | Instantánea cifrada, contraseña incorrecta, desbloqueo y ausencia de API en caché | Pasa |
| Interfaz | Rutas, móvil/escritorio de 320 a 1920 px, horizontal, temas, diálogos, formularios y teclado | Pasa |
| Entrada maliciosa | Título y notas con HTML/script en tareas: visualización literal, edición y eliminación sin ejecución | Pasa en Chromium |
| Persistencia local | Directorio privado, copia de SQLite, arranque y reinicio del runtime integrado | Pasa en pruebas Python |
| Migraciones | SQLite y PostgreSQL: instalación vacía, actualización con datos previos y downgrade/upgrade del tramo probado | Pasa |

## Fallos reproducidos y corregidos

1. **Recurrencias de día completo en otra zona de perfil.** El intervalo se convertía a la zona del evento y podía añadir un día ajeno al solicitado. Ahora se filtra por fechas de calendario sin convertirlas en horas. Regresiones con Nueva York y Auckland.
2. **Edición de eventos desde otra zona.** El formulario sustituía la zona original por la del perfil. Se conserva la zona del evento existente, junto con su regla e instante inicial. Regresión de navegador.
3. **Eliminar rutinas utilizadas.** El histórico provocaba un conflicto genérico; los borradores podían quedarse sin rutina. Se devuelve un conflicto explícito y se conserva la rutina, el histórico y los borradores; el mensaje indica que puede desactivarse editándola. Las rutinas sin dependencias siguen pudiendo eliminarse.
4. **Objetivos nutricionales duplicados.** Tras un fallo de unicidad al crear o editar, la sesión podía quedar pendiente de rollback o abortada en PostgreSQL. Se revierte la operación y se devuelve un mensaje que dirige a editar el objetivo existente, sin alterar sus datos.
5. **Fiabilidad de las pruebas.** SQLite ahora comprueba las referencias igual que la aplicación; las conexiones SQLite de las pruebas de escritorio y migraciones se cierran explícitamente. Las advertencias de conexiones sin cerrar desaparecen de la ejecución final.

Las regresiones se añadieron y ejecutaron antes de corregir su comportamiento. El caso adicional de edición de objetivo duplicado pasó inicialmente en SQLite y falló en PostgreSQL; la corrección se verificó en ambos.

## Reproducción

```sh
.venv/bin/ruff check app tests scripts
.venv/bin/bandit -q -r app -x app/static
.venv/bin/pip-audit
.venv/bin/pytest -q --cov=app --cov-report=html:artifacts/qa/coverage
.venv/bin/python scripts/browser_smoke.py
```

Para PostgreSQL, definir `TEST_DATABASE_URL` con una base **desechable y exclusiva de pruebas** antes de ejecutar PyTest. La fixture borra y recrea sus tablas. Nunca apuntarla a datos personales o de producción.

Pruebas nuevas: `tests/test_resource_journeys.py`, `tests/test_qa_regressions.py` y `adversarial_journey_review` en `scripts/browser_smoke.py`. La matriz CRUD recorre los 14 tipos de registros con lectura, edición, versión obsoleta, auditoría, permisos y eliminación.

Evidencias locales: `artifacts/qa/coverage/index.html`, `artifacts/qa/coverage.json`, `artifacts/qa/results.json` y capturas de `artifacts/`. No contienen cuentas personales y están ignoradas por Git.

## Límites y seguimiento

- La suite no alcanza el 100 % de cobertura. El porcentaje corresponde al backend Python, no al JavaScript ni a todas las ramas de seguridad.
- Queda una advertencia de deprecación del adaptador FastAPI/Starlette TestClient con HTTPX; no produce fallos. No se han cambiado dependencias como parte de esta revisión.
- Recuperación: se comprueba el flujo local y la lógica de tokens; no se ha enviado correo SMTP real.
- Las notificaciones del navegador dependen de permisos del sistema y de tener la app abierta. No se promete ejecución con el navegador cerrado.
- No se han repetido los recorridos nativos SAF/notificaciones en Android ni ejecutado esta revisión en un teléfono físico. El adaptador web de Android se comprueba en navegador, y el runtime se prueba desde Python.
- iOS, firma/distribución en tiendas y dispositivos físicos quedan fuera de esta ejecución. No se ha regenerado una APK: los cambios están en el código local, no en la APK 1.0.2 entregada anteriormente.
- Las comprobaciones de seguridad son automatizadas; no equivalen a una auditoría independiente ni a una certificación OWASP.
