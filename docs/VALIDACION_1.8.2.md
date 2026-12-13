# FitLife 1.8.2 — Plan y Organización diaria

13/12/2026. Android código 31. Fuente compartida para escritorio, Android e iOS.

## Navegación

Plan abre en **Evolución**. Las pestañas y el acceso de Entrenamiento usan el orden Evolución → Rutinas → Historial. Las rutas directas anteriores continúan funcionando. No se modifica la entrada por defecto de Nutrición.

Organización abre en **Mi día**, junto a Compra. Una vista por fechas reúne tareas pendientes, recordatorios habilitados y eventos en los próximos tres días desde la fecha elegida. Los tipos se distinguen con texto, icono y color. Se puede añadir, editar y eliminar cada tipo; completar una tarea conserva notas, prioridad y vencimiento mediante PATCH e If-Match.

Las tareas vencidas y sin fecha quedan en grupos desplegables. Los días largos muestran ocho registros y permiten desplegar el resto. «Gestionar por tipo» conserva lista/tablero de tareas, calendario mensual y gestión completa de recordatorios. Las rutas `#tasks`, `#calendar` y `#reminders` se conservan; Compra sigue separada.

La integración es de presentación: no se copian registros ni se convierten eventos en tareas. Los eventos recurrentes se editan por serie; los recordatorios conservan sus reglas y límites de notificación. La vista web no promete avisos con la aplicación cerrada.

## Contratos y seguridad

- Nueva lectura autenticada `/api/planning/overview?day=AAAA-MM-DD`; por defecto usa el día local del perfil. Sin migraciones ni dependencias nuevas.
- Reutiliza la expansión existente de recordatorios y eventos, incluyendo cambios de hora y eventos que abarcan varios días. Los elementos con hora se ordenan por su instante real, aunque usen distintos offsets UTC. Solo muestra datos de la cuenta autenticada.
- Las lecturas de recordatorios/tareas del periodo mantienen el límite existente de 500 por tipo y anuncian el recorte. Vencidas y sin fecha muestran hasta 50 cada una con aviso y acceso a la gestión paginada. Los límites de recurrencias del calendario se mantienen y devuelven un error explícito si se superan.
- No se retira una tarea antes de confirmar el guardado. Conflictos y fallos de red conservan la fila. Actualizar recarga las versiones.
- Texto escapado, controles nativos, acciones accesibles por teclado/tacto, temas existentes y barra inferior móvil. Tras completar se devuelve el foco al selector de fecha de la nueva vista.
- Las respuestas tardías de lectura, edición y escritura comprueban generación; no insertan contenido ni abren editores en otra pantalla. Las escrituras confirmadas permanecen guardadas. Se limpian listeners y datos al cerrar sesión.
- Los módulos nuevos y CSS están en la caché pública del service worker; la API continúa sin cachearse. Recursos `20261213-release182c`, caché `v45-release-182c`.

## Validación

Pruebas previas reprodujeron el orden antiguo y la ausencia del endpoint/vista común. La regresión nueva cubre orden y entrada de Plan, tipos de registro en una misma fecha, completar, alta de recordatorios, conflicto/versiones, red, XSS, respuesta tardía al editar/navegar, límites, aislamiento, recurrencias, DST y eventos de día completo multidiarios.

Regresión dirigida: **14 pruebas aprobadas**, en 320/390/1440/2560 px y ambos temas, más casos de backend y estructura. Capturas del perfil ficticio en `artifacts/quality/release-182/`. La base local y sus borradores se conservan; no se ha reinicializado ni resembrado el perfil.

Suite SQLite completa con navegador/sistema: **389 aprobadas, sin fallos ni omisiones, en 468,35 s**. JUnit: `artifacts/quality/organization-182.xml`. `scripts/browser_smoke.py` pasa con la navegación nueva. Las evidencias nativas y hashes finales se registran en el manifest de esta versión. Los controles de Ruff/Bandit/pip-audit pasan; esto no certifica por sí solo OWASP o accesibilidad completa.

## Plataformas

| Plataforma | Entrega y comprobación | Pendiente |
|---|---|---|
| Escritorio | macOS `dist/FitLife.app` 1.8.2; arranque real, persistencia, recuperación y borrado en carpeta QA aislada. Interfaz comprobada en Chromium | Recorrido visual autenticado en pywebview; binarios/aceptación Windows y Linux |
| Android | APK/AAB firmados 1.8.2, código 31, misma clave de firma. Actualización sin desinstalar en emulador QA; API embebida de Organización, recursos, cálculos y persistencia | Recorrido visual autenticado en WebView y teléfono físico |
| iOS | App para simulador 1.8.2 actualizada sin desinstalar; API embebida de Organización, cálculos, Excel, copias, reinicio, vault, recuperación y borrado | Recorrido visual autenticado en WKWebView, firma válida para iPhone y dispositivo físico; no hay IPA instalable |

[Manifest con hashes y evidencias](tfm/evidencias/release-1.8.2/manifest.json). La comparación de recursos verifica la fuente compartida empaquetada. Una prueba de API nativa o de navegador móvil no sustituye la aceptación visual del contenedor. Simulator no está disponible en el controlador de interfaz de esta sesión; las pruebas nativas iOS usan Xcode/simctl.

Sin commit, push ni despliegue. Aplicación local: `http://127.0.0.1:52294`; recargar para obtener la nueva revisión.
