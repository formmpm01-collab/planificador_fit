# Mantenimiento de CSS y SPA

La SPA es JavaScript ES6 nativo y se sirve localmente con FastAPI, también dentro de Android/iOS. No necesita Node.js ni compilador de frontend. Los mismos archivos se empaquetan en las tres plataformas.

## Responsabilidades

| Módulo | Responsabilidad |
|---|---|
| `app.js` | Entrada: service worker y arranque de la aplicación |
| `application.js` | Composición de dependencias, rutas y ciclo de renderizado/sesión |
| `navigation.js` | Rutas compatibles, categorías, pestañas y filtros |
| `shell.js` | Cabecera/lateral, apariencia, identidad visual y avisos breves |
| `page-bindings.js` | Conecta las acciones de cada sección con sus controladores |
| `summary-page.js` | Resumen, selector de rutina, semana y utilidades superiores |
| `resource-page.js` | Consulta y paginación de registros |
| `resource-cards.js` / `ui.js` | Presentación y formatos compartidos; escape de texto de usuario |
| `resource-editor.js` | Formularios/confirmación y guardado versionado |
| `resource-actions.js` | Edición, borrado y acciones sobre registros |
| `shopping-page.js` | Compra por supermercado e histórico, descarga y paginación |
| `calendar-page.js` | Mes/día, navegación de fechas y eventos |

Entrenamiento guiado, tablero, nutrición, Excel, hábitos, asistente y ajustes mantienen sus componentes especializados existentes. No se ha añadido un segundo estado global ni un framework.

El estado de cada aplicación pertenece a su instancia. Los controladores reciben sus dependencias y comparten únicamente el estado necesario. Las páginas capturan una generación antes de consultar: un resultado tardío no puede insertar registros o emitir errores en una vista distinta. El editor usa su propia generación y un contenedor de campos nuevo para cada apertura: respuestas de formularios anteriores no escriben en el actual, y un guardado antiguo no cierra un formulario nuevo. Una escritura que el servidor ya confirmó no se revierte al abandonar la vista.

Al volver a autenticación se invalidan consultas de vistas, cierran diálogos y limpian registros y estado de resumen/compra. `destroy()` permite liberar listeners globales mediante AbortController y cancelar temporizadores. La sesión de acceso permanece en memoria, sin añadir almacenamiento de datos privados.

## Organización de estilos

`css/app.css` declara el orden de los componentes mediante imports locales versionados. `css/components/` contiene tokens, base, shell, tarjetas, tareas, formularios, ajustes, adaptaciones de pantalla, progreso, entrenamiento, servicios, tiempo, resumen y cabecera. Los archivos numerados conservan el orden explícito de cascada; las partes de un mismo componente continúan cuando alcanzan el presupuesto de tamaño. `summary-week.css` sigue siendo el componente específico de la semana de Hoy y se carga después de la base.

Cada declaración debe editarse en el componente propietario y en la condición responsive correspondiente. No añadir bloques de correcciones al final de `app.css`. Se conservan las condiciones responsivas necesarias y los usos justificados de `!important` (por ejemplo, `[hidden]` y reducción de movimiento); no se elimina importancia indiscriminadamente.

La consolidación elimina declaraciones anteriores únicamente si pierde la misma propiedad en idéntico selector y contexto condicional frente a otra posterior de igual o mayor importancia. Los fallbacks sensibles y shorthands pendientes con variables se conservan literalmente. No se usa un generador CSS en producción. La mayor cantidad de líneas respecto a las reglas antiguas compactadas refleja formato legible; la reducción se mide en declaraciones redundantes, no en líneas minificadas.

## Cómo hacer un cambio

1. Añadir una regresión del comportamiento y reproducir el fallo antes de corregirlo.
2. Editar el controlador o componente propietario, manteniendo escape de contenido y contratos de versión/idempotencia.
3. Si se crea un módulo, añadir su ruta pública a `SHELL` en `service-worker.js`. Incrementar versión de caché y de recursos en `index.html` al modificar recursos. No cachear la API.
4. Ejecutar `pytest` y `scripts/browser_smoke.py`, comprobar ambos temas, teclado y pantallas táctiles de 320 px a escritorio amplio. Los tests de estructura comprueban presupuesto de módulos y cobertura de caché pública.
5. Reconstruir y validar escritorio, Android e iOS con la misma fuente, conservar firma/datos y registrar hashes y pendientes según `AGENTS.md`.

Para una refactorización visual se comparan capturas y medidas contra una referencia anterior con datos, fecha, dimensiones y puntero controlados. La evidencia 1.7.6 contiene 180 combinaciones (15 vistas, dos temas y seis tamaños). Las métricas son exactas; el criterio de rasterizado admite como máximo un nivel por canal en hasta 100 píxeles por imagen, registrando cada excepción. No se usa ese margen para aceptar cambios de geometría o estilos.

## Marco de escritorio

Desde 1180×650 px con puntero fino, Plan, Organización y Ajustes aprovechan el
marco disponible: cabecera compacta, márgenes comunes, historial desplazable,
columnas de tareas independientes y formularios de Ajustes alcanzables mediante
teclado. `resource-page.js` agrupa las herramientas secundarias en
`.resource-tools`; los estilos permanecen en sus componentes propietarios.
En móvil y ventanas pequeñas se conserva el desplazamiento natural.

La regresión `tests/e2e/test_workspace_fit.py` comprueba contenido largo, tarjeta
inicial completa, último registro y foco de Guardar a 1440×900/2560×1440 en ambos
temas. [Validación y límites de plataforma](VALIDACION_1.7.9.md).

## Historial de entrenamiento

`training-history.js` presenta el resumen de 28 días y las filas del historial;
`resource-cards.js` conserva el detalle de series y delega su presentación. Los
estilos pertenecen a `24-training-history.css`. Las fechas usan la zona del perfil,
se conservan los estados sin fecha/duración y las notas se escapan. Las métricas
proceden de `/api/progress/stats`; si falla, el diario manual sigue disponible.
El contador indica registros cargados, no un total histórico que no se ha leído.
La paginación conserva el mismo diseño y actualiza el contador.

## Gráficos de evolución

`progress-charts.js` compone los tres gráficos y sus tablas/selector accesibles;
`chart-geometry.js` calcula ejes, escalas y geometría SVG. Los estilos pertenecen
a `25-progress-charts.css`. El ancho real del contenedor determina el viewBox;
las etiquetas mantienen 12 px. `resource-page.js` verifica la generación de vista
antes de componerlos y `application.js` desconecta ResizeObserver/listeners al
navegar, cerrar sesión o destruir la aplicación.

`progress_insights.py` entrega datos de la cuenta actual: últimas 365 mediciones
no futuras y series de 28 días locales. `domain/progress.py` agrupa cuatro bloques
de siete días, sin llamarlos semanas naturales. Las fechas del gráfico de peso
son fechas de calendario: su espaciado no depende del cambio de hora. El objetivo
se muestra únicamente si el usuario lo ha configurado. No hay librerías externas,
peticiones a terceros ni almacenamiento nuevo en el navegador.

## Organización diaria

Plan inicia en Evolución y ordena sus accesos como Evolución, Rutinas e Historial.
Organización inicia en `organization-page.js`: una consulta autenticada a
`/planning/overview` reúne tres días de tareas, recordatorios expandidos y eventos.
`organization-view.js` presenta los tipos y horas sin convertirlos entre sí;
`26-organization.css` adapta las columnas a móvil. Los atrasos y registros sin
fecha se consultan en grupos desplegables. Los límites de lectura se anuncian y
«Gestionar por tipo» conserva lista/tablero, calendario mensual y recordatorios.
Compra permanece independiente. Las rutas `#tasks`, `#calendar` y `#reminders`
se mantienen. Las tareas se completan mediante PATCH/If-Match y solo desaparecen
tras confirmación; los errores/conflictos conservan la fila. El controlador
verifica la generación de vista y limpia listeners/datos al salir de la sesión.

## Accesibilidad y organización en 1.8.3

El controlador de Mi día coordina navegación, peticiones y eventos. El marcado pertenece a `organization-view.js`. Los controles del selector de tareas usan el color de superficie sobre el primario para adaptarse al tema. Las fechas conservan el valor ISO y una fecha completa para lectores de pantalla. Los textos visualmente ocultos deben quedar posicionados dentro de su contenedor para no ampliar el documento cuando se desplazan las listas.

Al cambiar los colores de texto comprobar también los fondos teñidos en Hoy, Plan y Organización. Ejecutar `tests/test_frontend_structure.py`, `tests/e2e/test_review_accessibility.py`, `tests/e2e/test_training_visual_history.py` y `tests/e2e/test_workspace_fit.py`. Los casos de navegador requieren `--run-e2e`.
