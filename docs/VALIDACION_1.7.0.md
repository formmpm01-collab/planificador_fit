# FitLife 1.7.0 — cabecera, asistente acoplable y progreso sencillo

08/12/2026. Android código 19. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.7.0/manifest.json).

## Cambios

Se mantiene la paleta azul noche/violeta y la adaptación al ancho y alto de escritorio. El tiempo deja de ocupar una tarjeta: municipio/temperatura se muestran en la barra superior y abren la previsión y configuración a petición. Sin ubicación aparece «Elegir municipio». La cabecera se limpia al salir o navegar a otras secciones, evitando vistas privadas residuales.

El asistente empieza cerrado. «Abrir asistente» abre un panel acoplado al borde derecho en escritorio y ajusta el espacio de trabajo; en móvil abre una ventana adaptada, conservando la barra inferior. El cierre y Escape devuelven el foco al botón. La disponibilidad se consulta al abrir; las preguntas siguen requiriendo consentimiento y no adjuntan datos de FitLife. No hay integración con Copilot: la referencia es el patrón de panel lateral.

El progreso muestra solo tres indicadores breves: sesiones realizadas/objetivo, hábitos realizados/previstos y peso actual/meta. Se mantienen cifras, etiquetas y barras accesibles, sin las grandes tarjetas de degradados en Hoy. «Ver evolución» abre los gráficos completos en un diálogo que no altera las alturas de las tarjetas principales. Los ejercicios previstos siguen visibles de forma compacta y los listados largos desplazan internamente.

## Verificación

Las pruebas nuevas fallaron antes del cambio. Comprueban tiempo en cabecera, ausencia de tarjeta meteorológica en el contenido, chat cerrado inicialmente, apertura lateral y ajuste de ancho, Escape/foco, progreso breve y gráficos en un diálogo independiente. Se comprueba también que cinco ejercicios y la acción de inicio están visibles en 1440×900 y 2560×1440. La validación detectó y corrigió un recorte y una transición de anchura que dejaba una disposición intermedia.

La suite final pasa 281 pruebas con 87,21 % de cobertura Python. Ruff, C901 sobre app, Bandit, pip-audit y browser smoke constan en el manifest. La auditoría no encuentra vulnerabilidades conocidas en esta revisión; no equivale a certificación de seguridad. Alembic no detecta cambios de esquema. No hay migración nueva; no se atribuye ejecución nueva de PostgreSQL ni GitHub Actions remoto. Los proveedores están simulados en pruebas automatizadas.

| Plataforma | Comprobado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado; backend empaquetado con vault temporal y resumen probado en Chromium en ambos temas a 320/390/1440 px. Pruebas a 1280/1366/1440/1920/2560 px; servidor local 1.7.0 | Aceptación nativa completa de pywebview y Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.6.1→1.7.0 preservando cuenta/tarea y WebView debug real con cabecera, asistente, progreso, diálogo, rutina, nutrición, tareas y compra | Dispositivo físico y publicación en tienda |
| iOS | Simulador ARM64 reconstruido, backend CRUD, importaciones, cifrado, recuperación y persistencia. Sus 109 fuentes coinciden con Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes. No hay IPA instalable |

Binarios locales excluidos de Git:

- `dist/FitLife-Android-1.7.0.apk`: APK ARM64 firmado, actualizar sin desinstalar con firma compatible.
- `dist/FitLife-Android-1.7.0.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.7.0-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las evidencias se vinculan por SHA-256 al binario probado. No se modificaron los registros del perfil personal. Todas las pruebas usan datos ficticios aislados y no se añadieron credenciales. Los recursos y service worker cambian de versión para evitar CSS antiguo. En móvil se conserva desplazamiento natural para no ocultar controles.
