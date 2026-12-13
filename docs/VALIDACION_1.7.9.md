# FitLife 1.7.9 — espacios de trabajo adaptados al marco

13/12/2026. Android código 28. No hay migraciones ni cambios de datos o contratos HTTP.

## Diseño

Plan, Organización y Ajustes aprovechan el ancho disponible, con márgenes alineados con Hoy. En escritorio amplio con puntero fino (desde 1180 px y 650 px de alto), el encabezado es compacto y el contenido ocupa el marco restante de la ventana. No se fuerzan alturas en móvil ni en ventanas pequeñas: conservan su desplazamiento natural.

- **Plan:** inicio guiado compacto, herramientas secundarias en una fila cuando están cerradas y tarjetas de historial distribuidas según el ancho. La zona de registros se desplaza sin arrastrar toda la página. Excel, filtros, favoritos y copiar semana siguen disponibles; abrir herramientas permite desplazar el contenido para alcanzarlo completo.
- **Organización:** tablero con columnas ajustadas al alto y listas desplazables independientes. La vista Lista conserva su propio recorrido vertical y los mismos contratos de guardado.
- **Ajustes:** categorías a la izquierda y formulario desplazable a la derecha; los hábitos se distribuyen en columnas cuando caben. El botón Guardar sigue siendo alcanzable con teclado.

Se mantienen paleta, lateral uniforme, navegación inferior móvil y todas las operaciones. La entrada de la SPA sigue siendo pequeña; la agrupación de herramientas pertenece a `resource-page.js` y los estilos a sus componentes propietarios. Se renuevan las versiones de recursos y la caché del service worker.

## Validación automatizada

- Las cuatro regresiones de ajuste al marco fallaron antes de implementar el cambio. Después aprueban a 1440×900 y 2560×1440, en ambos temas, con 36 entrenamientos y 12 tareas por estado en bases ficticias separadas.
- Se comprueban ancho útil, ausencia de desbordamiento de la página, primera tarjeta completa, acceso al último registro/tarea y foco de Guardar. Las pruebas no ocultan datos para conseguir que el contenido quepa.
- Pruebas dirigidas de ajuste, lateral, Hoy y estructura: 17 aprobadas. Revisión final de ajuste y ciclo de edición SPA: 12 aprobadas.
- Suite SQLite completa, incluido navegador y sistema: **356 aprobadas, sin fallos ni omisiones, en 202,81 s**. JUnit: `artifacts/quality/fit-179.xml`.
- `scripts/browser_smoke.py`: correcto; móvil, temas, teclado, importación, formularios, tareas, compra, copias, cuenta y persistencia.
- Ruff, Bandit y pip-audit: correctos; sin vulnerabilidades conocidas en el entorno instalado. No constituye certificación OWASP.
- Capturas de las tres pantallas con el perfil ficticio de dos meses: `artifacts/quality/release-179/`, revisadas en escritorio. No se han alterado datos de la cuenta personal.

## Plataformas

| Plataforma | Construcción | Comprobación de esta revisión | Pendiente |
|---|---|---|---|
| Escritorio | macOS `dist/FitLife.app`, versión 1.7.9 | Arranque nativo con carpeta ficticia, alta, reinicio, vault, recuperación y borrado. Recorridos de diseño y edición en Chromium con la SPA actual | Navegación visual dentro de pywebview; binarios y aceptación nativa Windows/Linux |
| Android | APK/AAB release 1.7.9, código 28; misma firma. APK en `dist/FitLife-Android-1.7.9.apk` | Actualización del emulador QA mediante `install -r`, sin desinstalar ni borrar datos; 14 recursos por API de la release, cálculos, recursos actuales y persistencia tras reiniciar. Se borró solo la cuenta ficticia propia de esta prueba | Recorrido visual autenticado del contenedor y teléfono físico |
| iOS | App de simulador y ZIP `dist/ios-simulator/FitLife-iOS-1.7.9-simulador.zip`; fuentes en `dist/ios-source/` | Actualización del simulador QA sin desinstalar; 14 recursos, cálculos, Excel, copias, reinicio, vault, recuperación y borrado en el backend nativo | Recorrido visual autenticado en WKWebView, firma válida para iPhone y aceptación física; no hay IPA instalable |

Los cambios de código y recursos se han incorporado a las tres construcciones. Se compara byte a byte la SPA/plantilla/estilos con los backends empaquetados en Android e iOS y el CSS del ejecutable macOS. El [manifiesto de esta entrega](tfm/evidencias/release-1.7.9/manifest.json) registra sus SHA-256; no se reutilizan hashes ni binarios de 1.7.8.

Las pruebas del navegador móvil no sustituyen las del contenedor. El controlador nativo no pudo acceder a Simulator en la revisión de esta sesión (`Invalid app`), por lo que las pruebas de API embebida no se presentan como una aceptación visual nativa completa. Las pruebas pendientes continúan identificadas como tales.

No se ha hecho commit, push ni despliegue. La web local puede actualizarse recargando la página.
