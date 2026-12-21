# FitLife 1.8.5 · Plan y Mi día

En escritorio, Plan agrupa Entrenamiento y Nutrición junto a las vistas del área activa en una sola barra. El separador distingue los dos grupos. Debajo se muestran las herramientas del contenido. En pantallas de hasta 900 px, «Sección del plan» reúne las seis vistas por área. Las rutas directas se mantienen. En Mi día, «¿Qué elijo?» explica la diferencia entre tarea, recordatorio y evento junto al selector de fecha.

[Captura de escritorio](tfm/evidencias/release-1.8.5/plan185-1440.png) y [captura móvil](tfm/evidencias/release-1.8.5/plan185-390.png) de Chromium con un perfil de prueba.

## Verificación local

La ejecución completa dio 404 pruebas correctas y dos fallos en móvil. El selector de la prueba de Excel buscaba el texto de escritorio oculto. Tras corregir solo la prueba para comprobar el nombre accesible, la etiqueta visible y la apertura, pasaron los cinco casos de `tests/e2e/test_simple_navigation.py`, incluidos ambos fallos. Se cubrieron los 406 casos entre ambas ejecuciones.

- Las 13 pruebas de `tests/e2e/test_compact_tools.py` comprueban la posición de las vistas, la navegación por las seis rutas, las herramientas, la ayuda y los desbordamientos. Se probaron ambos temas, teclado y entrada táctil simulada en vertical y horizontal. El recorrido de Compra en `scripts/browser_smoke.py` espera a que el historial incluya el artículo guardado antes de desplegarlo.
- Pasaron el recorrido general del navegador, Ruff, Bandit y pip-audit del entorno Python local.
- La caché pública es v50 y los recursos usan la revisión `20261221-release185`. No hay cambios en permisos, base de datos, cuentas ni migraciones.

## Paquetes y alcance

El [manifiesto SHA-256](tfm/evidencias/release-1.8.5/manifest.json) identifica los binarios y los recursos comparados con las fuentes. Los paquetes se generan en local y se excluyen de Git.

| Plataforma | Evidencia |
| --- | --- |
| macOS | Se compiló `dist/FitLife.app`. En un directorio aislado se verificaron el alta, la persistencia tras reiniciar, la recuperación y el borrado de la cuenta de prueba. |
| Android | Se generaron `dist/android-release/FitLife.apk` y `FitLife.aab` con código 34. El APK firmado se instaló sobre 1.8.4 en el emulador FitLife_QA_175. La copia `dist/FitLife-Android-1.8.5.apk` es idéntica. |
| iOS | Se actualizó 1.8.4 en el simulador FitLife QA. El paquete `dist/ios-simulator/FitLife-iOS-1.8.5-simulador.zip` es exclusivo del simulador. Las fuentes están en `dist/ios-source/FitLife-iOS-source.zip`. |

En Android e iOS se conservaron la cuenta y la tarea sintéticas al actualizar sin desinstalar. Se comprobaron los filtros y Mi día por API y los recursos servidos por el proceso nativo. Falta la revisión visual dentro de los contenedores y la aceptación en teléfonos físicos. Para iPhone se necesita una compilación con certificado y perfil de Apple. No se publicó ningún paquete.
