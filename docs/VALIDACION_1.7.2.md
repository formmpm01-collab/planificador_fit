# FitLife 1.7.2 — cabecera integrada y compra destacada

08/12/2026. Android código 21. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.7.2/manifest.json).

## Cambios

El saludo y el resumen semanal comparten una superficie visual con borde y fondo sutil, conservando la paleta azul noche/violeta. Los indicadores pierden sus cajas independientes y se separan con líneas y acentos de color, manteniendo cifras, etiquetas y barras. En escritorio permanecen junto al saludo; en móvil se apilan. Se conservan el tiempo de cabecera, el chat bajo demanda y la evolución en diálogo.

La compra pendiente destaca en ámbar con contador grande, texto legible, icono SVG coherente y botón «Ver mi compra». El aviso sigue siendo no modal y cerrable. Cuenta solo pendientes de la cuenta actual; sin pendientes no aparece. Cerrarlo no modifica la cesta ni vuelve a mostrarlo al navegar durante esa apertura. El cierre se conserva únicamente en memoria y se limpia al salir. No solicita permisos ni promete notificaciones con la aplicación cerrada.

## Verificación

Se añadieron primero seis casos que fallaron antes del cambio. Las pruebas comprueban cabecera integrada, ausencia de cajas separadas, contador de 17 artículos destacado, etiqueta visible, acción de compra accesible, cierre y ausencia de desbordamiento en 320/390/1440/2560 px y ambos temas. Se conservan los escenarios de vacío/singular/plural, aislamiento, navegación y datos del resto de la aplicación. Las 18 comprobaciones específicas de distribución y comportamiento pasan; la suite completa pasa 291 pruebas con 87,21 % de cobertura Python; el browser smoke también pasa. Resultados en el manifest.

Ruff, C901 sobre app, Bandit y pip-audit constan en las evidencias. La auditoría no encuentra vulnerabilidades conocidas en esta revisión; no equivale a certificación de seguridad. Alembic no detecta cambios de esquema. No hay migración nueva; no se atribuye ejecución nueva de PostgreSQL ni GitHub Actions remoto. Proveedores externos simulados en pruebas automatizadas.

| Plataforma | Comprobado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado; backend empaquetado con vault temporal y resumen probado en Chromium en ambos temas a 320/390/1440 px. Pruebas a 1280/1366/1440/1920/2560 px; servidor local 1.7.2 | Aceptación nativa completa de pywebview y Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.7.1→1.7.2 preservando cuenta/tarea y WebView debug real con contador de compra, cabecera, progreso, chat, rutina y formularios | Dispositivo físico y publicación en tienda |
| iOS | Simulador ARM64 reconstruido, backend CRUD, importaciones, cifrado, recuperación y persistencia. Sus 109 fuentes coinciden con Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes. No hay IPA instalable |

Binarios locales excluidos de Git:

- `dist/FitLife-Android-1.7.2.apk`: APK ARM64 firmado, actualizar sin desinstalar con firma compatible.
- `dist/FitLife-Android-1.7.2.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.7.2-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las evidencias se vinculan por SHA-256 al binario probado. No se modificaron los registros del perfil personal. Todas las pruebas usan datos ficticios aislados y no se añadieron credenciales. Los recursos y service worker cambian de versión para evitar CSS antiguo. En móvil se conserva desplazamiento natural para no ocultar controles.
