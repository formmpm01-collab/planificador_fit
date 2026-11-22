# Revisión de entrega del 22/11/2026

Esta revisión documental alinea FitLife 1.1.1 con la convocatoria aportada. [Estado y límites](../../VALIDACION.md).

- `review.json`: commit de código examinado, repetición de 199 pruebas, cobertura Python y estado de la entrega.
- `all.xml`: JUnit de la ejecución completa del 22/11, sin atributo de host. No se suman los 92 casos PostgreSQL repetidos el 21/11.
- `bandit.json` y `dependency-summary.json`: análisis del entorno Python de esta fecha; sin hallazgos en el alcance comprobado, no auditoría de SDK nativos ni certificación OWASP.
- La presentación vigente está en [el PowerPoint adjunto](../../presentacion/FitLife_TFM_Defensa_2026.pptx). Su SHA-256 y alcance de comprobación se registran en `review.json`.
- [Las evidencias 1.1.1](../cierre-1.1.1/) mantienen los hashes y pruebas de los paquetes macOS, Android e iOS. No se cambió código de aplicación ni se reconstruyeron binarios por editar documentos.

El conector GitHub devuelve 404. No se acredita visibilidad, permisos del evaluador, push ni Actions remoto. El vídeo propio y el formulario del campus siguen pendientes. La reflexión procede del alumno; no se inventa una defensa personal.

## Revisión académica de la presentación

El archivo vigente reúne el contenido en 16 diapositivas, con fondo blanco, Arial, títulos azul oscuro y jerarquía uniforme. Contiene diez tablas y diagramas editables. Se eliminan todas las transiciones, animaciones y avances automáticos. La información aparece completa en cada diapositiva.

`presentation-manifest.json` registra el formato estático y el hash. `review.json` conserva el SHA-256 del archivo vigente y el de la versión anterior. Se valida estructura, geometría e importación, se revisan las 16 diapositivas renderizadas y una exportación PDF de LibreOffice. No se ha abierto en PowerPoint. No se vuelve a ejecutar la suite de la aplicación por este cambio exclusivamente documental.
