# Estrategia de pruebas y resultados de la defensa

FitLife **1.8.5**, revisión local del **24/12/2026** en macOS ARM64, Python 3.14.7. El [informe de pruebas](evidencias/validacion-1.8.5.json) recoge el resultado de la suite y la integración en PostgreSQL. Las [líneas base de calidad](evidencias/calidad/) y [refactorización](evidencias/refactor/) corresponden a revisiones anteriores.

## Correspondencia con el máster

El [temario público](https://thebigschool.com/master-desarrollo-con-ia/) incluye unitarias, integración, E2E, TDD, cobertura, complejidad, usabilidad, observabilidad y seguridad. El PDF específico exige recursos de entrega y no impone un listado exhaustivo de herramientas. Se usan PyTest y Playwright, con Ruff, Bandit y pip-audit. No se afirma haber cubierto todas las clases privadas. La observabilidad local se adapta al producto autónomo; Sentry y Core Web Vitals en producción no están implementados.

## Niveles de prueba

| Nivel | Casos | Límite y ejemplos |
|---|---:|---|
| Unitarias | 49 | Reglas puras sin HTTP ni BD: volumen, nutrientes, fechas e informe |
| Componentes | 92 | Archivos, vault, llaveros simulados, SMTP simulado y empaquetado |
| Integración | 130 | HTTP/autenticación, servicios y BD real: aislamiento, auditoría y transacciones |
| Sistema | 4 | Procesos/runtime, demo aislada, carrera entre escrituras y latencia |
| E2E | 131 | Navegador/SPA contra servidor migrado: entrenamiento, tareas, XSS, teclado y recuperación |
| **Total** | **406** | **Pasan sin fallos ni omisiones con `--run-e2e`** |

La suite cubrió **3.137 de 3.566 líneas Python (87,97 %)** en `app`, por encima del umbral del 80 %. El cálculo excluye JavaScript y los adaptadores nativos. Los mismos 130 casos de integración pasaron en PostgreSQL 17 desechable y se cuentan una sola vez. Las migraciones desde una base vacía y `alembic check` pasaron en ambos motores.

La clasificación se aplica en `tests/conftest.py`; cada ID tiene un nivel exclusivo. Un test HTTP con SQLite no se presenta como unitario. Omitir `--run-e2e` no acredita la suite completa.

## Aspectos que se solapan

| Aspecto | Evidencia | Límite |
|---|---|---|
| Seguridad | 104 casos etiquetados en el inventario actual: JWT, CSRF, XSS, Excel, aislamiento, recuperación, vault y borrado | No certificación ASVS/MASVS ni auditoría independiente |
| Observabilidad | 16 casos etiquetados: saneamiento, rotación, transferencias y umbrales | Sin Sentry ni alarmas externas automáticas |
| Contratos | OpenAPI, errores, versiones | No compatibilidad indefinida |
| Accesibilidad | Teclado, etiquetas, áreas táctiles y ambos temas | Sin auditoría WCAG completa o aceptación física de lectores |
| Concurrencia | Dos PATCH paralelos, una ganadora, un conflicto y una auditoría; bloqueo del vault | No todos los entrelazados ni carga masiva |
| Propiedades | Invariantes acotadas de volumen y macros | Sin prueba universal ni Hypothesis |
| Mutación | Cinco mutantes de `exercise_volume`, cinco detectados | No score global de mutación |
| Migración/recuperación | WAL, reinicio, rollback/fallo de disco, códigos de un uso y copias cifradas | No recuperación si se pierden todas las credenciales y copias |
| Compatibilidad | Navegador, smokes nativos y fuentes compartidas verificadas | No sustituye dispositivos físicos o ejecución Windows/Linux |

Un caso puede tener varias etiquetas: no sumarlas para inflar el total. Las cinco mutaciones y las 40 peticiones del ensayo tampoco son casos E2E adicionales.

## TDD y refactorización

Existen ciclos Red/Green documentados y regresiones reproducidas, sin afirmar TDD histórico completo. El caso Linux conserva una reproducción retrospectiva: dos fallos en la base frente a cuatro casos satisfactorios tras corregir. En el ajuste SMTP, dos pruebas fallaron antes de exigir un contexto TLS que valide certificado y nombre; después pasan. No se enviaron correos reales. La regresión del enlace de recuperación detectó un campo oculto obligatorio y conservó la corrección.

Ruff C901 pasa al umbral 10: los **nueve avisos anteriores se redujeron a cero**, sin subir el umbral ni suprimirlos. B006/B012/B018/B904/C4 también pasan. Esto no elimina toda la deuda: algunos servicios siguen acoplados a SQLAlchemy. Las decisiones están en [DECISIONES.md](DECISIONES.md).

## Rendimiento y observabilidad

El 24/12/2026 se ejecutaron cinco peticiones de calentamiento y otras 40 con cuatro trabajadores sobre `/api/summary/today`. Con datos ficticios en SQLite temporal, la mediana fue de **8,58 ms**, el percentil 95 de **9,11 ms** y el máximo de **9,99 ms**. No hubo errores. El presupuesto de pruebas exige un P95 inferior a 1.500 ms. Para estimar capacidad de producción harían falta una carga sostenida y datos representativos.

Las apps autónomas conservan logs privados rotados de metadatos, correlación y señales de transmisión completa/fallida/cancelada. `scripts/log_metrics.py` aplica umbrales y devuelve salida de error para un supervisor. No envía notificaciones por sí solo ni recoge datos de salud. Sentry se sustituye por esta solución local en el alcance declarado; no se afirma equivalencia con todas sus capacidades.

## Reproducción

```sh
uv sync --frozen
uv run --frozen playwright install chromium
uv run --frozen ruff check app tests scripts
uv run --frozen ruff check --select C901,B006,B012,B018,B904,C4 app
uv run --frozen bandit -q -r app -x app/static
uv run --frozen pip-audit
uv run --frozen pytest -q --run-e2e --cov=app --cov-fail-under=80 --cov-report=json:artifacts/quality/coverage.json --junitxml=artifacts/quality/all.xml --test-inventory=artifacts/quality/inventory.json
uv run --frozen python scripts/mutation_training.py
uv run --frozen python scripts/browser_smoke.py
```

Para contrastar el resultado con PostgreSQL, configura `TEST_DATABASE_URL` en el mismo terminal con una **base desechable**. Las pruebas borran y recrean sus tablas. Ejecuta los dos comandos siguientes.

```sh
uv run --frozen pytest -q -m integration --junitxml=artifacts/quality/postgres.xml
uv run --frozen python scripts/quality_report.py --junit artifacts/quality/all.xml --postgres artifacts/quality/postgres.xml
```

El informe une resultados por ID y rechaza duplicados ejecutados. Un caso omitido o sin resultado impide afirmar cierre completo. Las salidas de Bandit/pip-audit auditan el entorno indicado, no toda la cadena de SDK y herramientas nativas.

## Cinco escenarios completos y APIs externas

Los casos de prueba verifican los archivos publicados, sin generarlos de nuevo: cinco copias cifradas y 20 Excel, 43 sesiones originales, nutrientes y 14 tipos de recursos. Cada perfil registra entrenamiento/comida, cambia tareas/compra, usa favoritos/copia semanal/hábitos y verifica hoy más dos días en su zona. En la prueba de escritorio de 1.2.0 se verificaron el reinicio y el rechazo de 20 lecturas entre cuentas. En esa prueba Chromium se conecta al backend del ejecutable. La ventana pywebview queda fuera de la automatización. [Alcance y reproducción](../PRUEBAS_ESCRITORIO_20261206.md).

El tiempo y el asistente tienen pruebas simuladas de datos inválidos, caída del proveedor, consentimiento, cifrado, cuota e idempotencia/concurrencia. El proveedor actual es AEMET. La [guía de integraciones](../INTEGRACIONES_EXTERNAS.md) separa las pruebas reales históricas de las simuladas. La respuesta de Groq con una clave real queda pendiente de verificación. La [validación de 1.8.5](../VALIDACION_1.8.5.md) distingue entre las pruebas de navegador y los paquetes probados en emulador y simulador.

## Evidencias y CI

- [Escritorio 06/12](evidencias/escritorio-20261206/): cinco perfiles y hashes de 1.2.0.
- [Base 1.2.0](evidencias/release-1.2.0/): primera compilación y evidencias móviles previas.
- [Cierre 1.1.1](evidencias/cierre-1.1.1/): inventario, JUnit, cobertura, mutación, rendimiento, escáneres y SHA de binarios probados el 21/11.
- [Revisión académica del 22/11](evidencias/entrega-20261122/): repetición local de 199 casos, versión de código revisada y presentación de aquella revisión.
- [Validación por plataforma de 1.8.5](../VALIDACION_1.8.5.md): distingue release/debug, navegador, emulador, simulador y físico.

Los flujos de GitHub Actions comprueban SQLite, PostgreSQL, las migraciones, la cobertura y los recorridos de navegador. [Validación y enlaces de GitHub](VALIDACION.md) identifica la revisión de cada ejecución.
