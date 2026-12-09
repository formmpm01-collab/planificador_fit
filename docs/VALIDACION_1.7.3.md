# FitLife 1.7.3 — resumen semanal compacto y minimalista

09/12/2026. Android código 22. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.7.3/manifest.json).

## Cambios

El bloque semanal tiene ancho acotado en escritorio, se centra verticalmente junto al saludo y alinea cada cifra bajo su etiqueta. Usa iconos de línea, unidades próximas, barras cortas y una jerarquía tipográfica común. El acceso a evolución mantiene su texto y editar metas usa un engranaje con etiqueta accesible. La compra destacada en ámbar y la paleta azul noche/violeta se conservan.

El componente deja de reutilizar las tarjetas grandes de evolución. Su presentación vive en `app/static/css/summary-week.css`, con recursos versionados y caché PWA actualizada. Los gráficos detallados siguen en un diálogo independiente; móvil conserva dos indicadores y una fila de peso. Los datos se calculan desde el mismo progreso real y los estados sin meta se expresan directamente. No cambian registros, permisos, proveedores ni cuotas.

## Verificación

Cuatro casos nuevos fallaron antes del cambio. Comprueban ancho acotado, iconos, alineación de etiquetas y valores, acceso a evolución y ausencia de desbordamientos a 1440×900 y 2560×1440 en ambos temas. Las 17 comprobaciones específicas de distribución y comportamiento pasan. Se conservan las pruebas de móvil, compra, rutinas, tareas, nutrición, chat, aislamiento y seguridad. La suite completa pasa 295 pruebas con 87,21 % de cobertura Python; el browser smoke también pasa. Resultados en el manifest.

Ruff, C901 sobre app, Bandit y pip-audit constan en las evidencias. La auditoría no encuentra vulnerabilidades conocidas en esta revisión; no equivale a certificación de seguridad. Alembic no detecta cambios de esquema. No hay migración nueva; no se atribuye ejecución nueva de PostgreSQL ni GitHub Actions remoto. Proveedores externos simulados en pruebas automatizadas.

| Plataforma | Comprobado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado; backend empaquetado con vault temporal y resumen probado en Chromium en ambos temas a 320/390/1440 px. Pruebas a 1280/1366/1440/1920/2560 px; servidor local 1.7.3 | Aceptación nativa completa de pywebview y Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.7.2→1.7.3 preservando cuenta/tarea y WebView debug real con resumen, compra, cabecera, chat, rutina y formularios | Dispositivo físico y publicación en tienda |
| iOS | Simulador ARM64 reconstruido, backend CRUD, importaciones, cifrado, recuperación y persistencia. Sus 110 fuentes coinciden con Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes. No hay IPA instalable |

Binarios locales excluidos de Git:

- `dist/FitLife-Android-1.7.3.apk`: APK ARM64 firmado, actualizar sin desinstalar con firma compatible.
- `dist/FitLife-Android-1.7.3.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.7.3-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las evidencias se vinculan por SHA-256 al binario probado. No se modificaron los registros del perfil personal. Todas las pruebas usan datos ficticios aislados y no se añadieron credenciales. En móvil se conserva desplazamiento natural para no ocultar controles.
