# FitLife 1.7.4 — dos estados de cabecera según la compra

09/12/2026. Android código 23. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.7.4/manifest.json).

## Cambios

La cabecera sigue las dos referencias aportadas, conservando la paleta azul noche/violeta y la compra ámbar. Con aviso se muestra el saludo compacto y las acciones junto a la compra. Sin aviso, tanto por cierre como por ausencia de pendientes, el saludo y las acciones ganan tamaño y «Entrenar ahora» recibe el estilo principal. Las tres tarjetas semanales mantienen su presentación en ambos estados.

En escritorio el marco conserva su altura y las tarjetas semanales su posición, evitando saltos de la portada al cerrar el aviso. En móvil se amplía el saludo y se recupera el espacio del aviso dentro del flujo natural. La transición se deriva del DOM mediante CSS: no refetch, no cambios en la cesta ni almacenamiento adicional. El cierre sigue en memoria por cuenta/apertura y se limpia al salir.

## Verificación

Se añadieron primero seis casos que fallaron antes del cambio. Comprueban aviso con 17 pendientes, cierre por teclado, saludo ampliado, altura y posición estables de las tarjetas y recarga sin pendientes, en 1440/2560 px, ambos temas y 320/390 px. Las 25 comprobaciones específicas de distribución y comportamiento pasan, junto con los seis casos finales de estados móviles/escritorio. Se conservan las pruebas de aislamiento, vacío, singular/plural y del resto de la aplicación. La suite completa pasa 301 pruebas con 87,21 % de cobertura Python; el browser smoke también pasa. Resultados en el manifest.

Ruff, C901 sobre app, Bandit y pip-audit constan en las evidencias. La auditoría no encuentra vulnerabilidades conocidas en esta revisión; no equivale a certificación de seguridad. Alembic no detecta cambios de esquema. No hay migración nueva; no se atribuye ejecución nueva de PostgreSQL ni GitHub Actions remoto. Proveedores externos simulados en pruebas automatizadas.

| Plataforma | Comprobado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado; backend empaquetado con vault temporal y resumen probado en Chromium en ambos temas a 320/390/1440 px. Pruebas a 1280/1366/1440/1920/2560 px; servidor local 1.7.4 | Aceptación nativa completa de pywebview y Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.7.3→1.7.4 preservando cuenta/tarea y WebView debug real con cierre de aviso, saludo ampliado, compra, resumen y formularios | Dispositivo físico y publicación en tienda |
| iOS | Simulador ARM64 reconstruido, backend CRUD, importaciones, cifrado, recuperación y persistencia. Sus 110 fuentes coinciden con Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes. No hay IPA instalable |

Binarios locales excluidos de Git:

- `dist/FitLife-Android-1.7.4.apk`: APK ARM64 firmado, actualizar sin desinstalar con firma compatible.
- `dist/FitLife-Android-1.7.4.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.7.4-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las evidencias se vinculan por SHA-256 al binario probado. No se modificaron los registros del perfil personal. Todas las pruebas usan datos ficticios aislados y no se añadieron credenciales. En móvil se conserva desplazamiento natural para no ocultar controles.
