# FitLife 1.7.8 — lateral uniforme

Fecha: 13/12/2026. Android código 27. No cambia el esquema de datos ni los contratos de la API.

## Cambio

El lateral usa una única definición de tamaño, tipografía y espaciado para Hoy, Plan, Organización y Ajustes. Se eliminan las excepciones de los componentes de resumen que reducían el ancho, el logotipo y los enlaces solo en Hoy. Los enlaces tienen una altura de línea explícita para evitar variaciones al cambiar el peso de la opción activa.

Se conservan los tamaños adaptados al ancho de la ventana: 232 px en escritorio amplio, 210 px en el punto intermedio y 190 px en escritorio estrecho. Dentro de cada tamaño, todas las secciones mantienen idéntica geometría. En móvil y horizontal táctil sigue oculta la barra lateral y se mantiene la navegación inferior.

El tema claro tiene colores del lateral definidos en el componente de shell para todas las secciones, con contraste de texto. El tema oscuro conserva azul noche/violeta. Se actualizan las versiones de recursos y la caché del service worker para no mezclar CSS nuevo con recursos anteriores.

## Pruebas

- La regresión nueva falló antes del cambio. Después comprueba, en claro y oscuro, las siete vistas principales a 900×900, 1440×900 y 2560×1440. Compara ancho, alto, posiciones, padding y tipografía del lateral, marca, enlaces, acciones, nota y perfil.
- Pruebas dirigidas de geometría, resumen, contraste y estructura: 16 aprobadas.
- `scripts/browser_smoke.py`: correcto; incluye móvil, teclado, ambos temas, formularios y operaciones persistentes.
- Ruff, Bandit y pip-audit: correctos, sin vulnerabilidades conocidas en dependencias instaladas.
- Suite completa final: **352 aprobadas, sin fallos ni omisiones, en 183,63 s**. JUnit en `artifacts/quality/sidebar-178.xml`.

En la primera ejecución integral se detectó una expectativa de caché fijada en la versión anterior; se actualizó a 1.7.8. Dos preparaciones de navegador excedieron su espera mientras arrancaban simultáneamente los simuladores (Android mostró además un ANR de System UI). Los cuatro casos afectados aprobaron al repetirlos. La ejecución final se realiza con los simuladores cerrados, sin aumentar esperas ni eliminar pruebas.

## Entregas y alcance por plataforma

| Plataforma | Construido | Comprobado | Pendiente |
|---|---|---|---|
| Escritorio | `dist/FitLife.app`, macOS 1.7.8 | Ventana/servidor nativo con carpeta ficticia, alta, reinicio, vault, recuperación y borrado. Geometría/navegación en Chromium sobre la SPA compartida | Navegación del lateral dentro de la ventana pywebview; ejecutables y aceptación nativa Windows/Linux |
| Android | `dist/FitLife-Android-1.7.8.apk`, release firmada, código 27; AAB en `dist/android-release/` | Firma verificada; actualización `adb install -r` desde 1.7.7 con la misma identidad, sin desinstalar ni borrar datos; arranque y captura de la WebView release en el emulador QA | Recorrido autenticado visual de esta revisión en WebView y teléfono físico; no sustituirlo por el navegador móvil |
| iOS | App de simulador y `dist/ios-simulator/FitLife-iOS-1.7.8-simulador.zip`; fuentes en `dist/ios-source/` | Actualización del simulador QA sin desinstalar, 14 recursos por API embebida, cálculos, Excel, copias, reinicio, vault, recuperación y borrado | Recorrido visual autenticado de esta revisión en WKWebView, firma válida para iPhone y dispositivo físico; no hay IPA instalable |

Se intentó acceder a Simulator mediante el controlador de interfaz nativa, tanto por nombre como por su ruta de Xcode; ambos accesos devolvieron `Invalid app`. Las comprobaciones de API embebida y la captura nativa sí se realizaron por las herramientas de Xcode. No se declaran como una prueba visual completa del contenedor. Android tuvo arranque lento y un aviso de System UI del emulador; después se comprobó el arranque de FitLife. No se han borrado datos para evitarlo.

Los CSS y la plantilla incluidos en ambos backends móviles coinciden byte a byte con las fuentes. También se verificó el CSS del ejecutable macOS. El registro [manifest](tfm/evidencias/release-1.7.8/manifest.json) identifica los artefactos por SHA-256. Las pruebas nativas incompletas permanecen pendientes; no hay aprobación de tiendas ni aceptación física.

La aplicación local de pruebas conserva su cuenta e historial. Recargar la página para obtener los recursos nuevos. Los cambios no se han publicado automáticamente en GitHub.
