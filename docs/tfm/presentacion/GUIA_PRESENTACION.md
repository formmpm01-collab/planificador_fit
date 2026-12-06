# Presentación académica de FitLife

La versión vigente es [FitLife_TFM_Defensa_2026.pptx](FitLife_TFM_Defensa_2026.pptx): **20 diapositivas estáticas**: conserva las 16 académicas y añade cuatro diagramas de secuencia de los flujos reales. Todo el documento utiliza fondo blanco, títulos azul oscuro, Arial, márgenes y jerarquía uniformes. No contiene transiciones, animaciones, audio ni avance automático. Cada diapositiva muestra toda su información desde el principio.

## Estructura de la defensa

1. Portada y definición del trabajo.
2. Problema, objetivos y alcance.
3. Metodología y uso de IA, con alcance del TDD documentado.
4. Arquitectura y decisiones tecnológicas.
5. Modelo funcional y consistencia de datos.
6. Secuencia de creación de una tarea.
7. Secuencia de creación de dieta y registro de comida.
8. Secuencia de inicio y guardado de entrenamiento.
9. Secuencia de finalización y consulta del histórico.
10. Importación y portabilidad.
11. Seguridad y privacidad.
12. Estrategia de pruebas y cobertura.
13. Ejemplos de reglas unitarias y concurrencia de API.
14. E2E, usabilidad y accesibilidad.
15. Calidad, refactorización y deuda.
16. Observabilidad y rendimiento.
17. Validación por plataforma.
18. Resultados, límites y aprendizaje personal.
19. Reproducción y materiales de entrega.
20. Referencias y documentación de apoyo.

Los diagramas y diez tablas son editables. Las notas conservan el detalle y la procedencia de los datos. Las cifras de 199 pruebas y 86,08 % de cobertura Python mantienen sus fechas y límites. Los resultados locales no se presentan como éxito de GitHub Actions ni certificación OWASP.

## Diagramas de secuencia

Las diapositivas 6–9 separan SPA/WebView, FastAPI y servicios, y base de datos/auditoría. Las flechas indican orden, dirección, rutas, datos principales, commits y respuestas. El contrato se contrasta con `app/api/resources.py`, `app/api/guided.py`, `app/services/resources.py`, `app/services/guided.py`, `app/static/js/app.js`, `api.js` y `guided.js`.

- Crear una tarea usa `POST /api/tasks` y devuelve 201. Guardar refresca las columnas mediante GET. El alta no exige If-Match ni clave de idempotencia.
- Crear el plan alimentario usa `POST /api/diet` y devuelve 201 con totales previstos. Registrar una comida usa `POST /api/diary/meals`, devuelve 200 y emplea Idempotency-Key. El plan no suma consumo automáticamente.
- Iniciar entrenamiento usa un UUID en `POST /api/training-sessions/{uuid}` y devuelve 200. Guardar avance usa PUT e If-Match, conserva pendientes e incrementa la versión.
- Finalizar usa POST a `.../{uuid}/finish` e If-Match. Persiste sesión cerrada, entrenamiento y auditoría en una transacción; un reintento devuelve el resultado. La evolución lee `/api/workouts?limit=200` y compara ejercicios en la SPA.

Son diagramas explicativos del código, no capturas de tráfico: las consultas auxiliares de autenticación y control se resumen. Las notas detallan errores, reintentos y rutas de importación Excel. Todas las operaciones requieren una sesión válida y se restringen a la cuenta.

## Ensayo

Abrir el archivo en PowerPoint o un lector compatible y revisar en modo Presentación. Avanzar con clic, Espacio o flecha derecha. No requiere soporte Morph ni efectos especiales. Comprobar legibilidad y ritmo en el equipo de defensa. La apertura interactiva en PowerPoint no se ha probado aquí.

Se ha validado la estructura, geometría, fuentes declaradas e importación del archivo, renderizado sus 20 diapositivas y comprobado una exportación estática de LibreOffice. Se verifica directamente que no existan elementos de transición, temporización ni avance automático. El [manifiesto](../evidencias/entrega-20261122/presentation-manifest.json) y [la revisión](../evidencias/entrega-20261122/review.json) identifican el archivo mediante SHA-256.

Esta edición solo cambia documentación y presentación: no modifica código ni recursos de escritorio, Android o iOS, por lo que no reconstruye sus binarios.
