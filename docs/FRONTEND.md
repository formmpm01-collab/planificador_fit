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
