# Estrategia de pruebas y resultados de la defensa

Estado vigente de FitLife 1.2.0, revisado el **06/12/2026**. Las líneas base se conservan en [evidencias/calidad](evidencias/calidad/), [refactor](evidencias/refactor/) y los informes fechados; no son el resultado actual.

## Correspondencia con el máster

El [temario público](https://thebigschool.com/master-desarrollo-con-ia/) incluye unitarias, integración, E2E, TDD, cobertura, complejidad, usabilidad, observabilidad y seguridad. El PDF específico exige recursos de entrega y no impone un listado exhaustivo de herramientas. Se usan PyTest y Playwright, con Ruff, Bandit y pip-audit. No se afirma haber cubierto todas las clases privadas. La observabilidad local se adapta al producto autónomo; Sentry y Core Web Vitals en producción no están implementados.

## Niveles exclusivos

| Nivel | Casos | Límite y ejemplos |
|---|---:|---|
| Unitarias | 48 | Reglas puras sin HTTP ni BD: volumen, nutrientes, fechas e informe |
| Componentes | 61 | Archivos, vault, llaveros simulados, SMTP simulado y empaquetado |
| Integración | 107 | HTTP/autenticación, servicios y BD real: aislamiento, auditoría y transacciones |
| Sistema | 4 | Procesos/runtime, demo aislada, carrera entre escrituras y latencia |
| E2E | 16 | Navegador/SPA contra servidor migrado: entrenamiento, tareas, XSS, teclado y recuperación |
| **Total** | **236** | **Pasan sin fallos ni omisiones con `--run-e2e`** |

Ejecución completa el 06/12 sobre el árbol de trabajo 1.2.0, sin atribuirla a un commit publicado. Cobertura de líneas Python **87,07 %**, 2.780 de 3.193; puerta CI **80 %**. No es cobertura JavaScript ni de todos los adaptadores nativos. Los **107 casos de integración pasan también en PostgreSQL 17** desechable; no se suman otra vez. Nunca apuntar `TEST_DATABASE_URL` a datos reales: las fixtures borran tablas.

La clasificación se aplica en `tests/conftest.py`; cada ID tiene un nivel exclusivo. Un test HTTP con SQLite no se presenta como unitario. Omitir `--run-e2e` no acredita la suite completa.

## Aspectos que se solapan

| Aspecto | Evidencia | Límite |
|---|---|---|
| Seguridad | 83 casos etiquetados en el inventario actual: JWT, CSRF, XSS, Excel, aislamiento, recuperación, vault y borrado | No certificación ASVS/MASVS ni auditoría independiente |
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

La medición de referencia del 21/11 usa `/api/summary/today`, SQLite temporal, dataset ficticio pequeño, 40 peticiones, cuatro trabajadores y cinco lecturas de calentamiento: P50 **10,70 ms**, P95 **12,15 ms**, máximo **13,13 ms**, cero errores. Son resultados locales variables, no capacidad de producción. El presupuesto elegido es P95 inferior a 1.500 ms; faltan carga sostenida y dataset representativo para hablar de capacidad.

Las apps autónomas conservan logs privados rotados de metadatos, correlación y señales de transmisión completa/fallida/cancelada. `scripts/log_metrics.py` aplica umbrales y devuelve salida de error para un supervisor. No envía notificaciones por sí solo ni recoge datos de salud. Sentry se sustituye por esta solución local en el alcance declarado; no se afirma equivalencia con todas sus capacidades.

## Reproducción

```sh
uv sync --frozen
uv run playwright install --with-deps chromium
uv run ruff check app tests scripts
uv run ruff check --select C901,B006,B012,B018,B904,C4 app
uv run bandit -q -r app
uv run pip-audit
uv run pytest -q --run-e2e --cov=app --cov-fail-under=80 --cov-report=json:artifacts/quality/coverage.json --junitxml=artifacts/quality/all.xml --test-inventory=artifacts/quality/inventory.json
uv run python scripts/mutation_training.py
uv run python scripts/browser_smoke.py
# Solo con TEST_DATABASE_URL apuntando a una BD desechable:
uv run pytest -q -m integration --junitxml=artifacts/quality/postgres.xml
uv run python scripts/quality_report.py --junit artifacts/quality/all.xml --postgres artifacts/quality/postgres.xml
```

El informe une resultados por ID y rechaza duplicados ejecutados. Un caso omitido o sin resultado impide afirmar cierre completo. Las salidas de Bandit/pip-audit auditan el entorno indicado, no toda la cadena de SDK y herramientas nativas.

## Cinco escenarios completos y APIs externas

Los nuevos casos prueban los archivos publicados, sin generarlos de nuevo: cinco copias cifradas y 20 Excel, 43 sesiones originales, nutrientes y 14 tipos de recursos. Cada perfil registra entrenamiento/comida, cambia tareas/compra, usa favoritos/copia semanal/hábitos y verifica hoy más dos días en su zona. El runner macOS comprueba reinicio y 20 lecturas cruzadas rechazadas. La UI usa Chromium con el backend del ejecutable, no automatiza la ventana pywebview. [Alcance y reproducción](../PRUEBAS_ESCRITORIO_20261206.md).

El tiempo y el asistente tienen pruebas simuladas de datos inválidos, caída del proveedor, consentimiento, cifrado, cuota e idempotencia/concurrencia. Se probó Open-Meteo real en la primera validación 1.2.0. Groq real requiere una clave gratuita y sigue pendiente. Los móviles se probarán después y Windows/Linux no se acreditan desde macOS.

## Evidencias y CI

- [Escritorio 06/12](evidencias/escritorio-20261206/): ejecución actual, cinco perfiles y hashes.
- [Base 1.2.0](evidencias/release-1.2.0/): primera compilación y evidencias móviles previas.
- [Cierre 1.1.1](evidencias/cierre-1.1.1/): inventario, JUnit, cobertura, mutación, rendimiento, escáneres y SHA de binarios probados el 21/11.
- [Revisión académica del 22/11](evidencias/entrega-20261122/): repetición local de 199 casos, versión de código revisada y presentación final.
- [Validación por plataforma](../VALIDACION_1.1.1.md): distingue release/debug, navegador, emulador, simulador y físico.

El workflow prepara SQLite/PostgreSQL, migraciones, cobertura, E2E, mutación, smoke y artefactos. Actions del commit final **no está verificado**: el conector devuelve 404. Se conserva como pendiente externo, no se transforma la suite local en éxito remoto.
