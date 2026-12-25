# Defensa de FitLife 1.8.5

El [PowerPoint de la defensa](FitLife_TFM_Defensa_2026.pptx) incluye 21 diapositivas estáticas con notas del presentador. Avanza manualmente. Para el vídeo de 20 minutos, sigue el [guion en la aplicación de macOS](../DEMO_Y_VIDEO.md). Las diapositivas sirven de apoyo durante la explicación y como material de consulta para el evaluador.

## Qué mostrar durante la grabación

| Minuto | Página del PowerPoint | Qué explicar en pantalla |
|---|---|---|
| 00:00 | 1, opcional | Presenta el problema y pasa a la ventana de FitLife con Alex TFM. |
| 03:00–10:10 | 5 y 8–10, si necesitas detallar el flujo | Diferencia entre el plan, el borrador y la actividad guardada. Enseña las series y el registro de gramos en la app. |
| 14:00–15:40 | 6 | AEMET ofrece cinco días de previsión. IGN solo recibe ubicación aproximada con permiso. FitLife limita Groq a tres respuestas totales por cuenta e instalación. |
| 17:00–19:00 | 4, 13 y 18 | Explica el núcleo compartido, enseña la [prueba del diario](../../../tests/test_guided.py) y distingue las pruebas de navegador de las nativas. |
| 19:00–20:00 | 19, opcional | Vuelve a Hoy, resume lo registrado y explica con tus palabras una decisión y un aprendizaje. |

La página es el número del pie de cada diapositiva. La portada ocupa la página 1. La captura de la página 15 corresponde a Alex Pruebas en Chromium. El vídeo usa el perfil persistente Alex TFM en FitLife.app y la cuenta de evaluación del [README](../../../README.md#2-probar-con-datos-ficticios) se crea al iniciar el servidor temporal.

## Índice de las diapositivas

| Páginas | Contenido |
|---|---|
| 1–3 | Propósito, alcance y metodología de desarrollo asistido por IA |
| 4–6 | Arquitectura, consistencia de los datos y servicios opcionales |
| 7–10 | Secuencias de creación de tareas, registro de comidas e inicio, guardado y finalización de entrenamientos |
| 11–12 | Validación de Excel, copias portables, aislamiento y recuperación |
| 13–17 | Estrategia de pruebas, ejemplos, interfaz, deuda y observabilidad |
| 18–21 | Evidencias por plataforma, límites, reflexión, ejecución desde fuentes y referencias |

## Cómo explicar las peticiones

- La creación de una tarea con `POST /api/tasks` devuelve 201. Para cambiar el estado se envía `PATCH` con `If-Match`. Un conflicto conserva los datos y devuelve 409.
- `POST /api/diet` guarda el plan. Solo al confirmar `POST /api/diary/meals` se registra consumo. Una repetición con la misma clave y los mismos datos devuelve el resultado previo.
- `POST /api/training-sessions/{uuid}` inicia un borrador y `PUT` con `If-Match` guarda el avance. El cierre en `.../{uuid}/finish` registra el entrenamiento y su auditoría en una sola transacción. La consulta `GET /api/workouts?limit=200` permite comparar ejercicios.
- El tiempo se consulta automáticamente tras elegir municipio. Antes de enviar una pregunta a Groq, FitLife pide consentimiento y reserva cuota. Las pruebas automatizadas simulan al proveedor. [Contratos de integración](../../INTEGRACIONES_EXTERNAS.md).

El ejemplo de volumen de la página 14 suma 300 kg con dos series de prueba. En el recorrido del vídeo se emplean otras cargas y se obtienen 320 kg. Cada cálculo usa únicamente los pares completos de peso y repeticiones.

## Alcance de las cifras y de la revisión

Las [406 pruebas locales](../evidencias/validacion-1.8.5.json) incluyen 49 unitarias, 92 de componentes, 130 de integración, cuatro de sistema y 131 de extremo a extremo. Las 130 repetidas en PostgreSQL ya están incluidas. La cobertura de líneas Python es del 87,97 %. La medición de latencia de la página 17 corresponde al ensayo local del 24/12/2026 con datos ficticios. [Método de reproducción](../CALIDAD.md).

El [informe de 1.8.5](../../VALIDACION_1.8.5.md) identifica la aplicación macOS, el APK de Android probado en emulador y el paquete de iOS para simulador. Faltan la aceptación física, el recorrido visual móvil completo, la firma para iPhone y la prueba interactiva de la ventana y el llavero en Windows y Linux.

La revisión del archivo incluyó la apertura y el renderizado con Artifact Tool, la lectura de las notas y el guardado y reapertura de una copia de prueba con cambios en las diez tablas editables. Antes de exponer, comprueba la proyección en el equipo que usarás para grabar.
