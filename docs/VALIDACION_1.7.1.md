# FitLife 1.7.1 — equilibrio del saludo, semana y entrenamiento

08/12/2026. Android código 20. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.7.1/manifest.json).

## Cambios

«Tu semana, de un vistazo» se mueve junto al saludo en escritorio y se apila debajo en móvil. Sus datos siguen siendo sesiones, hábitos y peso/meta; la evolución detallada permanece en un diálogo independiente. No ocupa una franja inferior separada. Se mantiene la paleta azul noche/violeta, el tiempo en cabecera, el chat bajo demanda y la navegación propia de cada tamaño.

Las filas del entrenamiento distribuyen el alto disponible con separación visual, preservando nombre, series, repeticiones, carga y descanso. La acción de inicio queda próxima al último ejercicio. Nutrición centra el anillo/macros y alinea sus acciones al pie de la tarjeta. Si una rutina o listado no cabe, conserva desplazamiento interno. No hay cambios en registros ni en los servicios de negocio.

## Verificación

Se añadieron primero cuatro casos que fallaron antes del cambio. Las pruebas comprueban colocación lateral del resumen junto al saludo, alineación vertical y separación breve entre el último ejercicio y el inicio, a 1440×900 y 2560×1440 en ambos temas. Pasan las 15 comprobaciones específicas de distribución y la suite completa pasa 285 pruebas con 87,21 % de cobertura Python; resultados en el manifest. La prueba completa de navegador incluye móvil, teclado, ambos temas, formularios e importaciones.

Ruff, C901 sobre app, Bandit y pip-audit constan en las evidencias. La auditoría no encuentra vulnerabilidades conocidas en esta revisión; no equivale a certificación de seguridad. Alembic no detecta cambios de esquema. No hay migración nueva; no se atribuye ejecución nueva de PostgreSQL ni GitHub Actions remoto. Proveedores externos simulados en pruebas automatizadas.

| Plataforma | Comprobado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado; backend empaquetado con vault temporal y resumen probado en Chromium en ambos temas a 320/390/1440 px. Pruebas a 1280/1366/1440/1920/2560 px; servidor local 1.7.1 | Aceptación nativa completa de pywebview y Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.7.0→1.7.1 preservando cuenta/tarea y WebView debug real con progreso, chat, diálogo, rutina, nutrición, tareas y compra | Dispositivo físico y publicación en tienda |
| iOS | Simulador ARM64 reconstruido, backend CRUD, importaciones, cifrado, recuperación y persistencia. Sus 109 fuentes coinciden con Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes. No hay IPA instalable |

Binarios locales excluidos de Git:

- `dist/FitLife-Android-1.7.1.apk`: APK ARM64 firmado, actualizar sin desinstalar con firma compatible.
- `dist/FitLife-Android-1.7.1.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.7.1-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las evidencias se vinculan por SHA-256 al binario probado. No se modificaron los registros del perfil personal. Todas las pruebas usan datos ficticios aislados y no se añadieron credenciales. Los recursos y service worker cambian de versión para evitar CSS antiguo. En móvil se conserva desplazamiento natural para no ocultar controles.
