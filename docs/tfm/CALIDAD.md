# Estrategia de pruebas y resultados de la defensa

**Actualización 1.1.0:** ver [implementación de deuda técnica](../DEUDA_TECNICA_1.1.0.md). Los resultados inferiores conservan la línea base anterior; esta revisión incorpora cifrado local, llaveros, recuperación y otras correcciones.

**Actualización posterior:** la revisión de [mantenibilidad y observabilidad](MANTENIBILIDAD_Y_OBSERVABILIDAD.md) eleva el resultado a 160 casos, 80 de integración PostgreSQL y 88,21 % de cobertura. Resuelve los nueve avisos C901 con umbral 10 y reconstruye los anfitriones compartidos 1.0.6. Las cifras inferiores y la presentación inicial conservan la línea base anterior.

Revisión ampliada del 15/11/2026. Esta versión sustituye la explicación anterior basada solo en un recuento global. El alcance de cada prueba determina su nivel; una prueba de API con SQLite no es una prueba unitaria.

## Correspondencia con el temario

El [temario público de BigSchool](https://thebigschool.com/master-desarrollo-con-ia/) menciona expresamente unitarias, integración, E2E, TDD, cobertura mínima del 80 %, complejidad, usabilidad, accesibilidad, observabilidad y seguridad. La guía PDF de entrega no enumera tipos de tests. No se afirma haber verificado el contenido de todas las clases privadas.

Se usan PyTest y Playwright, coherentes con el backend Python y la SPA nativa. No es necesario introducir un framework JavaScript de servidor ni sustituir el stack para demostrar esos conceptos. La observabilidad local se comprueba con logs estructurados; no se incorpora Sentry ni telemetría externa a una aplicación privada sin una necesidad y configuración aprobadas.

## Niveles exclusivos: 152 casos ejecutados

| Nivel | Casos | Límite observado | Ejemplos |
|---|---:|---|---|
| Unitaria | 40 | Reglas puras y generación del informe, sin operaciones HTTP/BD | Volumen, gramos, DST, límites Pydantic, recuentos sin duplicados |
| Componente | 27 | Ficheros, configuración, empaquetado o componentes acotados | Copia SQLite, preparación móvil y contratos de build |
| Integración | 76 | HTTP/autenticación, servicios y una base real | Aislamiento, auditoría, transacciones, contratos y JWT |
| Sistema | 4 | Runtime o proceso real | Backend móvil embebido, demo, carrera entre escrituras y latencias HTTP |
| E2E | 5 | Navegador, SPA y servidor con esquema migrado | Entrenar, tareas, XSS literal y teclado en ambos temas |
| **Total** | **152** | **152 pasan, 0 fallan, 0 omitidos en la ejecución completa** | Parametrizaciones incluidas |

Los 76 de integración se repitieron en PostgreSQL: **76 pasan**. Esa repetición por motor se informa separadamente y no crea 76 casos distintos adicionales. La demo y el ensayo E2E usan SQLite temporal. La cobertura es **87,10 % de líneas Python** y `--cov-fail-under=80` bloquea una ejecución que no alcance el mínimo. No es cobertura JavaScript, Java o de todos los anfitriones nativos.

Las etiquetas se asignan en `tests/conftest.py` según límites explícitos: carpeta de unitarias/E2E/sistema, uso de fixtures HTTP/BD o componentes restantes. Cada ID tiene un solo nivel. Los casos puros antiguos no movidos se clasifican conservadoramente como componentes; no se infla el número de unitarias por el nombre del fichero.

## Aspectos transversales: no sumarlos al total

| Aspecto | Evidencia | Qué no demuestra |
|---|---|---|
| Seguridad | 43 casos etiquetados, JWT inválidos, cuenta ajena, CSRF, Excel malicioso y XSS | Conformidad completa ASVS/MASVS o ausencia de riesgos |
| Contrato | 2 casos explícitos de OpenAPI y errores/versiones | Compatibilidad eterna de la API |
| Regresión | 6 casos parametrizados en `test_qa_regressions.py` | Que todo el desarrollo siguiera TDD |
| Accesibilidad | 2 recorridos, teclado/etiquetas/áreas táctiles, claro/oscuro | Auditoría WCAG integral o lector de pantalla físico |
| Concurrencia | Dos PATCH reales simultáneos: 200 y 409, versión 2 y una auditoría | Todos los entrelazados posibles o alta concurrencia |
| Rendimiento | 40 lecturas, 4 trabajadores, 5 de calentamiento, dataset ficticio pequeño | Carga de producción, resistencia prolongada o capacidad máxima |
| Propiedades | Invariantes acotadas de volumen y macros | Prueba matemática universal o uso de Hypothesis |
| Observabilidad | Logs con ruta/estado/tiempo/ID sin payload sensible, contraseña o token | Monitorización de producción ni instalación de Sentry |
| Mutación | 5 variantes semánticas de `exercise_volume`, 5 detectadas por aserción | Score de mutación de toda la aplicación |
| Recuperación/migración | Copia manipulada, contraseña errónea, relaciones, reintentos y esquema vacío/existente | Recuperación autónoma completa de cuenta sin SMTP |
| Compatibilidad visual | Smoke amplio y revisión WebKit anterior, 320–1920 px y temas | Compatibilidad universal ni prueba de todos los móviles |

Los números de etiquetas corresponden al inventario recolectado. Un caso de integración puede tener etiqueta de seguridad y contrato: se cuenta una vez en el total. Las aserciones internas, las 40 peticiones del ensayo y las cinco mutaciones tampoco se presentan como cinco o cuarenta E2E adicionales.

## Evidencias reproducibles

En [evidencias/calidad](evidencias/calidad/) se conservan resumen, inventario de IDs, JUnit sin nombre del host, latencias, mutaciones y diagnóstico de complejidad. El resumen incluye la procedencia y los hashes de los ficheros originales locales. Los JUnit versionados eliminan únicamente atributos de host; sus hashes pueden diferir de los originales ignorados de `artifacts/quality`. No se publican trazas con sesiones o logs de cuentas reales. Las capturas/trazas del nuevo recorrido solo utilizan la demo ficticia y quedan en `artifacts/quality/e2e/`.

```sh
# Toda la suite, incluyendo los casos de navegador y runtime optativos.
uv run playwright install --with-deps chromium
uv run pytest -q --run-e2e --cov=app --cov-fail-under=80 --cov-report=json:artifacts/quality/coverage.json --junitxml=artifacts/quality/all.xml --test-inventory=artifacts/quality/inventory.json

# Seleccionar un nivel.
uv run pytest -q -m unit
uv run pytest -q -m integration
uv run pytest -q -m e2e --run-e2e

# Regla mutada e informe de evidencia.
uv run python scripts/mutation_training.py
uv run python scripts/quality_report.py --junit artifacts/quality/all.xml --postgres artifacts/quality/postgres.xml

# Smoke amplio con errores de red, temporizadores y arrastre táctil.
uv run python scripts/browser_smoke.py
```

El comando sin `--run-e2e` omite intencionalmente 7 casos que necesitan navegador/runtime adicional. No afirmar que se probaron al ver únicamente `pytest -q`. Los 2 procesos históricos de runtime siguen en la suite normal. Para PostgreSQL establecer `TEST_DATABASE_URL` en una base **desechable** y ejecutar `-m integration`; la fixture borra/recrea tablas.

El informe une resultados por ID. Puede sustituir un caso omitido por su ejecución E2E posterior, pero rechaza duplicados de casos ejecutados para evitar inflar totales. Hay cuatro pruebas unitarias de estas reglas. Los casos sin resultados quedan como `not_run` y provocan salida de error; no se convierten en éxitos.

## Rendimiento: alcance y presupuesto

El fichero `performance.json` conserva P50, P95, máximo, tamaño y concurrencia. La ejecución utilizada en la defensa observó P50 **8,07 ms**, P95 **9,70 ms** y máximo **10,12 ms**, sin errores. Son datos de una ejecución local de `/api/summary/today` sobre la demo pequeña; varían al repetir y no son un compromiso comercial. El presupuesto QA elegido es P95 inferior a 1.500 ms y no una medida de capacidad de producción. Para una publicación real faltan dataset representativo, concurrencia creciente, agotamiento, larga duración y dispositivos de menor rendimiento.

## TDD y mutación

Las regresiones documentadas y el nuevo generador de informes muestran pruebas antes de implementar correcciones/herramientas. La reproducción aislada del empaquetador conserva dos fallos en la base y cuatro casos satisfactorios tras corregir. El estado final de la suite no prueba una cronología TDD completa. Las pruebas nuevas contra reglas ya implementadas pasaron directamente y se presentan como ampliación de cobertura, no como un ciclo Red/Green inexistente.

Las cinco mutaciones controladas introducen suma en lugar de producto, doble volumen, cero constante, truncamiento de decimales y omisión de la última serie. Se ejecutan las aserciones de la prueba real contra cada variante en memoria. La fuente original conserva su hash. Es un ensayo acotado de sensibilidad de la regla, no una ejecución de una herramienta de mutación de todo el repositorio.

## Deuda y límites encontrados

El diagnóstico adicional Ruff C901 con umbral 10 señala **9 funciones**. Ejemplos: `restore_data` 23, `diet_preview` 19 y `preview` 16. No está habilitado como una puerta que se afirme superada. Debe priorizarse un refactor pequeño protegido por regresiones y validación nativa, sin cambiar reglas por conseguir una cifra.

La primera ejecución de los E2E nuevos falló por selectores ambiguos y por preparar el tema solo en el DOM, sin sincronizar el estado de arranque. Se corrigió el test: selector de estado por etiqueta, nueva contraseña acotada al panel y tema inicial persistido antes de recargar. **No se atribuyen esos fallos del harness a defectos corregidos de la aplicación.**

Los controles de seguridad pasan en su alcance; siguen pendientes protección nativa de claves/BD, recuperación autónoma, borrado completo y paridad iOS. Firefox quedó bloqueado por su perfil temporal en la revisión previa. No se repitió aceptación física ni se ha verificado CI remota. El código de aplicación y sus recursos no cambiaron en esta ampliación de pruebas, por lo que las evidencias nativas 1.0.5 permanecen históricas y no se anuncian como nuevas pruebas físicas.

## Estado de integración continua

El workflow principal ejecuta linter/análisis/auditoría, suite con cobertura, integración PostgreSQL y migraciones, Chromium, E2E/sistema, mutaciones, smoke e informe. Conserva artefactos al fallar. La matriz Windows/macOS/Linux conserva pruebas de fuentes/API y omite los optativos de navegador mientras no se instalen sus herramientas.

La ejecución del commit final en GitHub sigue pendiente de acceso y publicación. La configuración de un workflow no acredita que haya pasado. No se añadió Node.js al servidor ni un proveedor de telemetría al producto.
