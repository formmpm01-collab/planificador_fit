# Presentación académica de FitLife 1.2.0

La versión vigente es [FitLife_TFM_Defensa_2026.pptx](FitLife_TFM_Defensa_2026.pptx): **21 diapositivas estáticas**. Conserva fondo blanco, títulos azul oscuro, Arial y jerarquía uniforme. No contiene transiciones, animaciones, audio ni avance automático. Incluye diagramas y tablas editables, con notas de procedencia.

## Estructura

1. Portada y definición del trabajo.
2. Problema, objetivos y alcance actualizado.
3. Metodología y uso de IA, con límites del TDD documentado.
4. Arquitectura y decisiones tecnológicas.
5. Modelo funcional y consistencia.
6. Servicios externos opcionales: tiempo y cinco respuestas Groq.
7. Secuencia de creación de una tarea.
8. Secuencia de dieta y registro de comida.
9. Secuencia de inicio y guardado de entrenamiento.
10. Secuencia de finalización y consulta del histórico.
11. Importación Excel y copias portables.
12. Seguridad y privacidad.
13. Estrategia: 236 pruebas y 87,07 % Python.
14. Reglas unitarias y concurrencia de API.
15. E2E, cinco perfiles y accesibilidad seleccionada.
16. Calidad, refactorización y deuda.
17. Observabilidad y medición local histórica.
18. Validación por plataforma y pendientes.
19. Resultados, limitaciones y reflexión del alumno.
20. Reproducción y materiales de entrega.
21. Referencias y documentación de apoyo.

## Peticiones y diagramas

Las diapositivas 7–10 separan SPA/WebView, FastAPI/servicios y base de datos/auditoría. Muestran rutas, datos, commits y respuestas:

- Alta de tarea: `POST /api/tasks`, 201 y posterior refresco del tablero. El alta no exige If-Match.
- Dieta: `POST /api/diet`, 201 con totales previstos. Consumo: `POST /api/diary/meals`, 200 e Idempotency-Key. El plan no suma consumo automáticamente.
- Entrenamiento: `POST /api/training-sessions/{uuid}`, después PUT con If-Match. El borrador conserva pendientes sin sumar actividad.
- Finalización: POST a `.../{uuid}/finish`, misma transacción de cierre, entrenamiento y auditoría; repetir devuelve el resultado. La evolución consulta `/api/workouts?limit=200`.

La diapositiva 6 añade la consulta manual `GET /api/weather` y `POST /api/assistant/questions`: ciudad/caché, consentimiento, reserva de cuota y llamada HTTPS sin una transacción abierta. Groq recibe la pregunta, sin adjuntar los datos del perfil. Sin clave, el asistente queda desactivado; la respuesta real está pendiente de credenciales.

Son diagramas explicativos del código, no capturas de tráfico completas. Las notas y [los contratos](../../INTEGRACIONES_EXTERNAS.md) detallan errores, reintentos y límites.

## Alcance de las cifras y ensayo

Las 236 pruebas incluyen 48 unitarias, 61 de componentes, 107 de integración, cuatro de sistema y 16 E2E. Los 107 casos repetidos en PostgreSQL no se suman de nuevo. Los cinco escenarios son sintéticos; no representan una investigación con usuarios reales. La UI de escritorio se automatiza en Chromium conectado al backend del ejecutable macOS, no en los controles de su ventana pywebview.

La medición de rendimiento mantiene su fecha de noviembre; no es una nueva prueba de carga. Las evidencias móviles son anteriores a esta aceptación de escritorio y se validarán después. No se acredita CI remota, certificación OWASP o compatibilidad universal.

Abrir en PowerPoint o lector compatible, revisar en modo Presentación y avanzar manualmente. La revisión local renderiza las 21 diapositivas, valida estructura, geometría, notas, fuentes y ausencia de transiciones/animaciones y comprueba una exportación PDF mediante LibreOffice. No se afirma una apertura interactiva en PowerPoint. [Manifest actual y SHA-256](../evidencias/escritorio-20261206/manifest.json).
