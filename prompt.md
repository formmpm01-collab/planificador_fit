# Prompt para reconstruir FitLife

Construye una aplicación web full-stack profesional llamada **FitLife**, en español, para gestionar salud, nutrición, entrenamiento y organización personal. Todo el backend debe ser Python 3.14+: no usar Node.js, Java, .NET ni PHP en el servidor. Debe poder ejecutarse, probarse y empaquetarse sin Node.js.

Usa FastAPI y Uvicorn; Pydantic 2 y Pydantic Settings; SQLAlchemy 2 y Alembic; SQLite local y PostgreSQL en producción; PyTest; Argon2, JWT y OAuth2 password flow para la autenticación. Sirve desde FastAPI una SPA hecha con HTML5, CSS3, JavaScript ES6 nativo y Bootstrap 5 local. Ofrece OpenAPI y Swagger en `/docs`.

Organiza el código en `app/api`, `app/services`, `app/domain`, `app/repositories`, `app/database`, `app/schemas`, `app/static` y `app/templates`. Mantén las reglas de negocio independientes de FastAPI y de la persistencia. Usa UUID, UTC para instantes, zona horaria de usuario editable (por defecto `Europe/Madrid`), paginación, validación estricta y respuestas de error consistentes.

Implementa registro e inicio de sesión con contraseña Argon2, JWT de acceso corto en memoria y refresh token revocable en cookie HttpOnly. Protege las rutas mutables con CSRF y validación de origen. Añade perfiles cliente/profesional, invitaciones mediante enlace que el cliente acepta, ámbitos de entrenamiento y nutrición, y revocación inmediata. Un profesional solo puede consultar o asignar datos que el cliente haya autorizado; tareas, compras y agenda privada no se comparten. Las citas se comparten individualmente. El panel de administración debe estar autorizado en el servidor exclusivamente para `form.mpm.01@gmail.com`.

La SPA debe tener modo oscuro persistente, navegación móvil accesible y solo estas áreas principales:

1. **Resumen**: objetivos y consumo nutricional del día, sesiones, tareas pendientes, lista de compra pendiente y agenda diaria.
2. **Entrenamiento**: pestañas internas para sesiones, rutinas, evolución corporal y limitaciones. Registra ejercicios, series, repeticiones, carga, descanso, duración, esfuerzo e histórico. Calcula volumen y adherencia. Las rutinas son semanales, versionadas y pueden ser manuales o asignadas por un profesional.
3. **Nutrición**: pestañas internas para comidas, plan de alimentación semanal, objetivos diarios, alimentos propios y preferencias/intolerancias. Guarda macros por 100 gramos y calcula los totales de comidas y planes desde ingredientes.
4. **Organización**: pestañas internas para tareas, lista de la compra y calendario. Las tareas tienen prioridad, estado y vencimiento. La lista permite marcar compras e incluye un historial inmutable. El calendario es local, con eventos puntuales, de día completo, recurrentes y citas compartidas.
5. **Profesionales y clientes**, **Ajustes** y **Administración** cuando corresponda.

Incluye importación de Excel de rutinas y dietas con plantillas `.xlsx`, límites de tamaño y filas, previsualización y errores por fila. No evalúes fórmulas ni macros; solo persiste después de validar todo el archivo.

No implementes llamadas a OpenAI, chat de IA, claves de OpenAI, ni ninguna integración, OAuth o sincronización de Google Calendar. No incluyas paquetes, rutas, modelos de datos, tablas, tareas programadas ni elementos de interfaz de esas integraciones. El calendario es únicamente local.

Usa transacciones cortas, control de versión `If-Match` para actualizar y borrar, auditoría de cambios y aislamiento de usuarios. Añade cabeceras de seguridad, limitación de intentos de autenticación, límites de carga y Content Security Policy. Define un `Dockerfile`, `compose.yaml` con API, migración y PostgreSQL, health checks y configuración por variables de entorno. Prepara una envoltura de escritorio opcional que arranque FastAPI localmente y guarde SQLite y secretos fuera del paquete; deja la API preparada para un futuro cliente Flutter y Android, pero no dependas de un servidor externo para el uso local.

Desarrolla con TDD: antes de cada comportamiento nuevo escribe pruebas PyTest de servicio y API. Cubre autorización y revocación, aislamiento de usuarios, cálculo de macros, zonas horarias y cambio horario, concurrencia de versiones, importaciones Excel inválidas, compras e historial, recurrencias, acceso de administrador y ausencia de rutas externas. Ejecuta pruebas con SQLite y migraciones desde una base vacía; verifica PostgreSQL en integración cuando esté disponible. Incluye README con instalación, migraciones, copias de seguridad, restauración, ejecución, Docker y seguridad.
