# FitLife 1.6.0 — portada bento

08/12/2026. Android código 17. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.6.0/manifest.json).

## Diseño y comportamiento

Portada inspirada en la referencia aportada: fondo obsidiana, superficies neutras, bordes sutiles, acentos índigo/cian/ámbar/violeta y tipografía local. Dos tarjetas superiores y tres inferiores (tareas, hábitos y agenda), con asistente lateral en escritorio. Ancho máximo 1800 px y altura máxima 850 px evitan estirar tarjetas vacías en monitores grandes. Se conserva el lateral de escritorio, el tema claro y la barra inferior de móvil.

Entrenamiento muestra los ejercicios previstos de la rutina/día elegidos y siete segmentos de sesiones reales de la semana. Los ejercicios previstos no se marcan como realizados. El anillo de calorías y las barras de macros usan los consumos y objetivos reales; sin objetivo aparece «—». Los atajos Desayuno/Almuerzo/Cena abren formularios editables y no escriben hasta confirmar. Compra pendiente pasa a aviso compacto, cerrable y aislado por cuenta. Tareas mantiene los filtros Hoy/Mañana/Pasado mañana/Sin fecha, vencidas, recordatorios y gestión completa.

El asistente conserva consentimiento, cifrado y cinco respuestas totales por cuenta e instalación, sin renovación diaria. No adjunta datos de FitLife. No se inventan Comunidad, Premium, adjuntos, voz, modelo concreto ni automatizaciones del chat. El bot se abre flotante en móvil, se cierra con Escape y devuelve el foco.

## Verificación

Las pruebas comprueban objetivos reales de calorías/macros, disposición de las tarjetas, límites de altura, acceso rápido a tareas, formulario de desayuno sin guardado automático, rutina/inicio/continuación, bot y contraste de textos en tema claro. La prueba de contraste falló antes de corregir los textos blancos de lateral/tiempo; el atajo de desayuno también falló antes de implementarlo. Se conservaron los escenarios de seguridad y aislamiento existentes.

La suite final pasa 276 pruebas con 87,21 % de cobertura Python. Ruff, C901 sobre app, Bandit, pip-audit y browser smoke constan en el manifest. La auditoría no encuentra vulnerabilidades conocidas en esta revisión; no equivale a certificación de seguridad. Alembic no detecta cambios de esquema. No hay migración nueva ni se atribuye una ejecución nueva de PostgreSQL o GitHub Actions remoto.

| Plataforma | Implementación y comprobación | Límites |
|---|---|---|
| Escritorio | macOS recompilado; backend empaquetado con vault temporal y resumen probado en Chromium en ambos temas, 320/390/1440 px. Pruebas de disposición a 1280/1366/1440/1920 px y servidor local 1.6.0 | No acredita toda la interacción pywebview ni aceptación nativa Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.5.0→1.6.0 preservando cuenta/tarea. WebView debug real: rutina, sesión, continuación, bot, desayuno, nutrición, tareas, agenda y compra | Dispositivo físico y publicación pendientes |
| iOS | Simulador ARM64 reconstruido; backend CRUD, importaciones, cifrado, recuperación y persistencia tras reinicio. Sus 108 fuentes coinciden con Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes. No hay IPA instalable |

Binarios locales excluidos de Git:

- `dist/FitLife-Android-1.6.0.apk`: APK ARM64 firmado, actualizar sin desinstalar con firma compatible.
- `dist/FitLife-Android-1.6.0.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.6.0-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las evidencias se vinculan por SHA-256 al binario probado. No se modificaron los registros del perfil personal. Todas las pruebas usan datos ficticios aislados; los proveedores están simulados y no se añadieron credenciales. Los recursos y service worker cambian de versión para evitar CSS antiguo. En escritorio se mantiene el ajuste sin scroll de página en las resoluciones verificadas; los paneles largos desplazan internamente. En móvil, ventanas menores o zoom se permite desplazamiento natural para no ocultar controles.
