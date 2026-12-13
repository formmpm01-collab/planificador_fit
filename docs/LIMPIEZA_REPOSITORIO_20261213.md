# Limpieza del repositorio — 13/12/2026

## Cambios realizados

- Retirado `android/`: prototipo que solo cargaba una URL del ordenador, junto con `scripts/run_private_mobile.py`, sus salidas de compilación locales y las entradas de ignore específicas. El proyecto vigente sigue siendo `android-offline/`.
- Retirada la presentación anterior `FitLife_TFM.pptx`. Se conserva `docs/tfm/presentacion/FitLife_TFM_Defensa_2026.pptx`, referenciada por la documentación de entrega.
- Retirados el ZIP duplicado de los cinco perfiles y su checksum de `outputs/`. Se conserva íntegra la carpeta original de muestras, incluyendo sus copias cifradas y manifiesto, usada por las pruebas.
- Añadido `scripts/package_samples.py` para generar el ZIP y SHA-256 en `artifacts/`, ignorada por Git. Verifica los hashes antes de escribir, incluye únicamente lo declarado en el manifiesto y produce resultados reproducibles con la misma versión de Python/zlib. Un archivo alterado no reemplaza un ZIP anterior.
- Retiradas de `pyproject.toml` las herramientas sin uso `jsbeautifier` y `cssbeautifier`. El lockfile elimina también su dependencia exclusiva `editorconfig`. No cambia ninguna versión de las dependencias restantes ni las de ejecución de los paquetes móviles.
- Separadas las instrucciones móviles actuales de su historial: [guía](../mobile-release/README.md) e [historial](../mobile-release/HISTORIAL.md).
- Actualizadas las referencias del README y la prueba de empaquetado Android para comprobar el proyecto autónomo vigente y conservar el código de escritorio.

## Material conservado

Las migraciones Alembic se necesitan para actualizar instalaciones existentes, aunque algunas mencionen funciones ya retiradas. Se conservan las pruebas, las muestras utilizadas por ellas, los recursos locales de la SPA, las dependencias bloqueadas, los proyectos autónomos de Android/iOS y los scripts de compilación/aceptación.

Las evidencias históricas del TFM identifican versiones y binarios concretos; no son archivos de ejecución, pero sí documentación utilizada por la entrega académica. No se han borrado ni cambiado sus hashes. El manifest histórico que identifica el ZIP original mantiene su valor: ese artefacto corresponde a una versión anterior recuperable desde Git. El ZIP generado ahora tiene su propio checksum.

No se han tocado bases personales, claves de firma, certificados, credenciales ni datos del escenario local. No se han eliminado cachés de las plataformas vigentes ni binarios de entrega actuales.

## Validación

- TDD del generador: tres pruebas fallaron con el generador aún sin implementar; después aprobaron reproducibilidad/contenido, rechazo de corrupción y prevención de rutas fuera de las muestras.
- Generación real del ZIP desde las cinco carpetas originales: correcta; archivo y checksum en `artifacts/`.
- Pruebas específicas de muestras, runtime Android, paquetes móviles y estructura SPA: aprobadas.
- Ruff y Bandit: correctos. pip-audit: sin vulnerabilidades conocidas en el entorno restante.
- `uv sync --frozen --offline --extra desktop --group desktop-build`: correcto; solo se desinstalaron las tres herramientas obsoletas. Dependencias restantes sin cambios de versión.
- Suite completa SQLite con navegador y sistema (`--run-e2e`): **346 aprobadas, sin fallos ni omisiones, en 176,19 s**. JUnit: `artifacts/quality/cleanup-20261213.xml`. Los enlaces locales de las guías modificadas se han comprobado sin destinos ausentes.

Esta limpieza no cambia la aplicación ni sus recursos compartidos. Escritorio, Android autónomo e iOS conservan su código de producto y sus binarios previos; no se han reconstruido ni ampliado sus evidencias de aceptación nativa. El prototipo Android retirado no es la app autónoma actual.

Los cambios están preparados localmente. No se ha hecho commit ni push y no se han alterado archivos remotos a través de Chrome. Los archivos retirados que estaban versionados siguen disponibles en el historial Git; la limpieza no reescribe ese historial ni reduce automáticamente el tamaño de clones antiguos.
