# Seguridad y desarrollo guiado por pruebas

La importación de libros de sesiones admite `.xlsm` únicamente si no contiene VBA. Solo lee valores literales de nombre, objetivo, fecha, peso y repeticiones. Rechaza fórmulas en esas entradas; ignora las columnas de resumen calculadas y recalcula el volumen en Python. La rutina y su histórico se guardan en una transacción con clave de idempotencia por usuario; cualquier error impide guardar el conjunto. Los pendientes no se convierten en ceros ni en actividad fechada. Las series y sesiones sin fecha se conservan en copias cifradas y auditoría.

FitLife aplica controles verificables inspirados en OWASP ASVS y OWASP Top 10. No es una certificación ni sustituye una revisión independiente antes de un despliegue con datos reales.

| Riesgo OWASP Top 10 (numeración 2021) | Control aplicado | Verificación |
|---|---|---|
| A01: control de acceso | Propiedad estricta por usuario, sin roles de administración ni suplantación | pruebas de aislamiento, favoritos, hábitos, copias y compras |
| A02: fallos criptográficos | Argon2, JWT firmados, cookies HttpOnly/SameSite y tokens de recuperación hasheados | pruebas de sesión, recuperación y revocación |
| A03: inyección | Esquemas Pydantic con campos extra prohibidos y SQLAlchemy parametrizado | pruebas de validación |
| A05: configuración insegura | Validación de producción, secretos por entorno, CSP, HSTS bajo HTTPS | pruebas de cabeceras y configuración |
| A07: autenticación | Rotación y revocación de refresco, CSRF y límite de intentos | pruebas de autenticación, CSRF y origen |
| A09: registro insuficiente | Logs estructurados sin cuerpos, tokens ni cadenas de consulta; auditoría de cambios | revisión de middleware y pruebas funcionales |
| Datos locales | Copias autenticadas Fernet/scrypt, instantánea offline opcional AES-GCM/PBKDF2 y ausencia de credenciales en exportaciones | restauración íntegra, contraseña incorrecta, archivo manipulado, desbloqueo offline y exclusión de API de caché |

La restauración de copias verifica el formato y todos los esquemas antes de escribir; conserva las relaciones, fusiona sin sobrescribir y reasigna la propiedad a la cuenta autenticada. Los límites son 2 MB y 5.000 registros. Los secretos de cifrado de copias e instantáneas nunca se guardan. Los recordatorios son locales y requieren la aplicación abierta; la caché PWA contiene recursos públicos, no respuestas de la API.

Cada corrección empieza con una prueba que falla, continúa con la implementación mínima y termina con la suite completa. La integración continua ejecuta Ruff, PyTest sobre SQLite y PostgreSQL, migraciones, análisis Bandit, auditoría de dependencias con pip-audit y la prueba de navegador. Ejecuta localmente `uv run ruff check app tests scripts`, `uv run bandit -q -r app -x app/static`, `uv run pip-audit` y `uv run pytest -q` antes de integrar cambios.

Las comprobaciones automatizadas reducen riesgos, pero no eliminan la necesidad de mantener dependencias actualizadas, configurar TLS, almacenar secretos en un gestor seguro y realizar pruebas de penetración proporcionales al despliegue.

## Revisión multiplataforma de noviembre de 2026

La revisión usa ASVS y MASVS como referencias, sin atribuir conformidad completa. La versión 1.1.0 incorpora almacenamiento local autenticado AES-GCM y llaveros del SO, recuperación con código de un solo uso, borrado operativo de cuenta, límites de cuerpo reales y logs privados rotados. Ver [soluciones, modelo de protección y límites](docs/DEUDA_TECNICA_1.1.0.md). Las bases de desarrollo siguen reservadas a datos ficticios. Las pruebas físicas, la aceptación DPAPI/Secret Service, el borrado de archivos históricos y la firma Apple permanecen pendientes. Ninguna prueba garantiza seguridad absoluta.

## Servicios externos opcionales (1.2.0)

Las consultas usan destinos HTTPS fijos, certificados verificados, sin proxies de entorno ni redirecciones, límites de respuesta y tiempo. AEMET solo recibe el código de un municipio elegido. IGN recibe coordenadas redondeadas a dos decimales únicamente tras pulsación y permiso del SO; no se conservan coordenadas ni direcciones. El catálogo se busca localmente. XML acotado y defusedxml rechazan DTD y entidades. El municipio se guarda por cuenta con If-Match y auditoría. Groq recibe únicamente una pregunta voluntaria y una instrucción general; no recibe registros ni ejecuta herramientas. Sus respuestas se escapan al mostrarlas. Claves y respuestas se cifran y se excluyen de copias portables. Cuota transaccional de tres respuestas por cuenta e instalación, idempotencia y límites de frecuencia; no es una identidad global contra altas repetidas. La clave personal requiere reautenticación; no se registran secretos, preguntas ni respuestas en logs. Los proveedores externos requieren Internet y tienen condiciones propias. No se promete confidencialidad local de las preguntas enviadas. Véase [integraciones](docs/INTEGRACIONES_EXTERNAS.md).

## Integridad de los archivos distribuidos

Las copias cifradas son binarias aunque su cabecera contenga LF. `.gitattributes` impide conversiones CRLF al clonar en Windows y estabiliza los textos cubiertos por SHA-256. La regresión reproduce un checkout con `core.autocrlf=true` y verifica bytes, hashes y descifrado de los cinco escenarios. El importador mantiene su rechazo estricto de copias alteradas; no se normaliza contenido cifrado para ocultar fallos de distribución.


## Correcciones de seguridad 1.7.5 (12/12/2026)

La revisión independiente de lógica detectó cinco defectos no cubiertos por la suite anterior. Se han añadido regresiones y corregido el consumo atómico de recuperación, la revocación de enlaces tras cambiar la contraseña, la normalización indebida de secretos, la validación de configuración y las recurrencias capaces de bloquear la agenda. Los casos de uso de credenciales se separan de HTTP. Véanse [cambios y límites](docs/CORRECCIONES_SEGURIDAD_1.7.5.md) y [validación por plataforma](docs/VALIDACION_1.7.5.md).

El mapeo histórico de esta página usa OWASP Top 10:2021. Para las nuevas evidencias se referencia [Top 10:2025](https://top10.owasp.org/) y [ASVS 5.0.0](https://asvs.owasp.org/). No existe todavía una declaración de nivel ASVS: siguen pendientes la matriz completa de requisitos y las verificaciones operativas y físicas aplicables. La ejecución satisfactoria de analizadores no basta para demostrar ausencia de defectos de lógica.

## Revisión 1.8.3

La [matriz de seguimiento ASVS](docs/ASVS_5.0.0.csv) incluye los 345 identificadores, niveles y secciones de [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv). Los identificadores y las secciones proceden del proyecto OWASP ASVS, bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). La matriz adaptada se distribuye con esa misma licencia. Para consultar el texto íntegro de un requisito, buscar su identificador en el CSV original.

- **Parcial** indica una prueba o implementación identificada que cubre parte del requisito. La referencia orienta la revisión y no acredita un nivel.
- **Pendiente** indica que falta revisar aplicabilidad, completar evidencia o cubrir el control señalado.
- **No aplica** identifica protocolos ausentes de esta arquitectura. Revisar esta decisión si cambia el producto.

### Reglas comprobables

Las operaciones privadas exigen una sesión vigente. La identidad procede del servidor y no se admite seleccionar la cuenta en los filtros. En recursos personales, leer, modificar, borrar o consultar el historial de un identificador ajeno devuelve el mismo 404 que un identificador inexistente. Esto también se aplica a la compra y restauración de artículos. Se conservan las respuestas 401 para autenticación, 403 para controles de origen, CSRF o funciones exclusivas del modo local y 409 para conflictos de versión en registros propios.

Los [filtros](app/schemas/filters.py) limitan las páginas a 200 elementos y rechazan campos desconocidos. Las importaciones usan modelos de formulario cerrados. Los errores de validación rechazan el conjunto antes de aplicar cambios. Las [pruebas de recursos](tests/test_resource_journeys.py) comparan también el contenido de las respuestas de error de tareas y compra.

El límite local admite 20 intentos por dirección en una ventana de 60 segundos en los puntos sujetos a control de [la política HTTP](app/core/http_policy.py). El [almacén](app/core/rate_limit.py) comparte el contador entre procesos de una máquina, conserva claves derivadas y rechaza solicitudes si no puede aplicar el límite. La prueba local no demuestra límites globales en un despliegue distribuido. Si se replica el servicio, se necesita una política compartida y verificar cómo se obtiene la dirección detrás del proxy.

La revisión local no incluye servicios públicos TLS ni permite declarar un nivel ASVS. Entre las cuestiones aún abiertas están V6.2.4 (contraste de contraseñas nuevas con una lista de contraseñas frecuentes) y V15.1.1 (acordar los plazos de mantenimiento por riesgo). Véase [validación 1.8.3](docs/VALIDACION_1.8.3.md).
