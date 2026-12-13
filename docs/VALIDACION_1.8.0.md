# FitLife 1.8.0 — historial de entrenamiento visual y accesible

13/12/2026. Android código 29. Sin migraciones ni cambios de datos o contratos HTTP.

## Organización de Entrenamiento → Historial

La cuadrícula de tarjetas repetidas se sustituye por una lista de sesiones. Cada fila tiene una fecha destacada en la zona del usuario y muestra título, hora, duración, ejercicios, volumen y esfuerzo sin abrirla. Los registros sin fecha o duración lo indican expresamente; las series pendientes no se convierten en resultados.

La parte superior reúne el inicio/continuación del diario y una tarjeta de actividad con sesiones, minutos y volumen de **los últimos 28 días**. Las cifras proceden de `/api/progress/stats`, no del subconjunto paginado. Se mantiene el acceso a evolución. Si ese resumen falla, los registros y el alta manual siguen funcionando.

Series, notas y acciones de favorito/borrado aparecen al desplegar la sesión. Editar permanece visible. La navegación por Rutinas/Evolución, importación de Excel, filtros, favoritos y copiar semana se conserva. El contador indica registros cargados y se actualiza al paginar; no pretende ser el total de la cuenta.

En móvil, la fecha y el título preceden a una cuadrícula de métricas legibles; el contenido se desplaza de forma natural. Se mantienen los temas azul noche/violeta y claro. No se utilizan colores como único indicador.

## Accesibilidad y seguridad

- Fechas semánticas `<time>`, títulos que identifican cada artículo y descripciones de contexto para Editar y los desplegables.
- Datos estructurados con listas de definición, cifras y etiquetas; objetivos no configurados y valores ausentes no se inventan.
- Detalles nativos operables con Enter/teclado y controles táctiles de al menos 44 px en móvil.
- Texto de usuario escapado en títulos, notas, ejercicios y atributos. La regresión incluye un título con HTML y comprueba que no se ejecuta.
- Sin dependencias nuevas, almacenamiento de registros en navegador ni llamadas a proveedores externos.

Esto comprueba casos seleccionados de accesibilidad; no equivale a certificar WCAG ni a una auditoría con todos los lectores de pantalla.

## Implementación

`training-history.js` contiene la presentación específica; `resource-page.js` compone la vista, conserva la generación asíncrona y actualiza la paginación. `resource-cards.js` mantiene los detalles de series y delega su presentación. Los estilos pertenecen a `24-training-history.css`. Ambos recursos están en la caché pública del service worker; la versión de recursos y la caché se han renovado.

## Validación

- TDD: los ocho recorridos visuales fallaron antes de implementar el cambio.
- Diez recorridos nuevos: 320/390/1440/2560 px en claro/oscuro, fecha local del cambio de hora, datos ausentes, métricas/series reales, notas, XSS, teclado, edición, fallo del resumen y paginación de más de 50 sesiones.
- Pruebas dirigidas del diseño y estructura: 17 aprobadas; revisión con paginación/fallo del resumen: 15 aprobadas.
- Suite SQLite completa con navegador/sistema: **366 aprobadas, sin fallos ni omisiones, en 217,32 s**. JUnit: `artifacts/quality/training-180.xml`.
- `scripts/browser_smoke.py`: correcto; entrenamiento guiado, importación por series, evolución de ejercicios, móvil, teclado, temas y demás recorridos de la aplicación.
- Ruff, Bandit y pip-audit: correctos, sin vulnerabilidades conocidas en dependencias instaladas.
- Capturas con el perfil ficticio de dos meses: `artifacts/quality/release-180/`.

## Plataformas y entregas

| Plataforma | Construcción | Alcance comprobado | Pendiente |
|---|---|---|---|
| Escritorio | macOS `dist/FitLife.app`, 1.8.0 | Arranque nativo con carpeta ficticia, cuenta, reinicio, vault, recuperación y borrado. Diseño y recorridos en Chromium con la SPA actual | Recorrido visual del historial en pywebview; binarios y aceptación nativa Windows/Linux |
| Android | APK/AAB firmados 1.8.0, código 29. APK en `dist/FitLife-Android-1.8.0.apk` | Actualización sobre 1.7.9 sin desinstalar; 14 recursos por API de la release, cálculos, recursos actuales y persistencia tras reiniciar. Cuenta ficticia propia eliminada al terminar | Recorrido visual autenticado del contenedor y teléfono físico |
| iOS | App para simulador 1.8.0; ZIP en `dist/ios-simulator/FitLife-iOS-1.8.0-simulador.zip`; fuentes en `dist/ios-source/` | Actualización del simulador QA sin desinstalar; 14 recursos por API embebida, cálculos, Excel, copias, reinicio, vault, recuperación y borrado | Recorrido visual autenticado en WKWebView, firma válida para iPhone y dispositivo físico; no hay IPA instalable |

El [manifest](tfm/evidencias/release-1.8.0/manifest.json) identifica los binarios y sus fuentes. La comprobación de recursos compara el código compartido con los backends empaquetados. La API nativa, el navegador móvil y una captura de arranque no sustituyen una aceptación visual completa del contenedor.

El acceso al simulador desde el controlador de interfaz nativa no está disponible en esta sesión (`Invalid app`, documentado en 1.7.8); los recorridos de backend se realizan con herramientas de Xcode. Se mantienen los pendientes nativos y físicos, sin afirmar certificación de tiendas.

No se ha hecho commit, push ni despliegue. Recargar la aplicación local para obtener el nuevo diseño.
