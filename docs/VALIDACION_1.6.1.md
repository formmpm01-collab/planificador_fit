# FitLife 1.6.1 — colores originales y portada adaptable

08/12/2026. Android código 18. El manifiesto de esta revisión histórica no se incluyó en Git. El [manifiesto de 1.8.5](tfm/evidencias/release-1.8.5/manifest.json) identifica exclusivamente los paquetes de esa versión.

## Cambios

Se recupera la paleta azul noche/violeta anterior a 1.6.0, con acentos cian, coral y ámbar y navegación activa en degradado. Se conserva el tema claro. Hoy ocupa el ancho y alto disponibles en escritorio: se eliminan los límites de 1800×850 px que producían grandes márgenes y una franja vacía inferior en pantallas amplias. La densidad y los tamaños se adaptan a pantallas grandes.

Los ejercicios previstos aparecen directamente en filas compactas con sus series, repeticiones, carga y descanso. Los selectores de rutina/día conservan su funcionamiento. La prueba con cinco ejercicios comprueba que el último y la acción de inicio están visibles en 1440×900 y 2560×1440. Las tres tarjetas semanales de entrenamientos, hábitos y peso están visibles sin abrir un acordeón; «Personalizar metas» enlaza a Ajustes. Se conservan los gráficos detallados mediante «Ver gráficos semanales» y las opciones de configuración/privacidad. No se convierten objetivos en actividad realizada ni se inventan registros.

Los listados largos desplazan internamente cuando no caben. En móvil se conservan desplazamiento natural, barra inferior, bot flotante, dos tarjetas de progreso y fila de peso. Los controles esenciales y las cifras siguen accesibles en ambos temas.

## Validación

Las pruebas nuevas fallaron antes del cambio y comprueban paleta original, ancho/alto efectivo, ausencia de scroll de página en escritorio, ejercicios e indicadores visibles y ausencia del acordeón de ejercicios. Se conservan pruebas de rutina/inicio/continuación, tareas, nutrición, chat, aislamiento y seguridad. La suite, cobertura, Ruff, C901 sobre app, Bandit, pip-audit y browser smoke se revisaron en local. La auditoría no encuentra vulnerabilidades conocidas en esta revisión; no equivale a certificación de seguridad. Alembic no detecta cambios de esquema. No hay migración nueva; no se atribuye ejecución nueva de PostgreSQL ni GitHub Actions remoto.

| Plataforma | Comprobado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado; backend empaquetado con vault temporal y resumen probado en Chromium en ambos temas a 320/390/1440 px. Pruebas de pantalla a 1280/1366/1440/1920/2560 px; servidor local 1.6.1 | Aceptación nativa completa de pywebview y Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.6.0→1.6.1 preservando cuenta/tarea y WebView debug real con progreso visible, rutina/sesión, bot, nutrición, tareas, agenda y compra | Dispositivo físico y publicación en tienda |
| iOS | Simulador ARM64 reconstruido, backend CRUD, importaciones, cifrado, recuperación y persistencia. Sus 108 fuentes coinciden con Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes. No hay IPA instalable |

Binarios locales excluidos de Git:

- `dist/FitLife-Android-1.6.1.apk`: APK ARM64 firmado, actualizar sin desinstalar con firma compatible.
- `dist/FitLife-Android-1.6.1.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.6.1-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las evidencias se vinculan por SHA-256 al binario probado. No se modificaron los registros del perfil personal. Todas las pruebas usan datos ficticios aislados; los proveedores están simulados y no se añadieron credenciales. Los recursos y service worker cambian de versión para evitar CSS antiguo.
