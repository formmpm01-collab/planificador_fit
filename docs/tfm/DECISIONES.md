# Decisiones de arquitectura

## ADR-01: monolito modular con backend Python

**Decisión:** FastAPI/Uvicorn Python 3.14, Pydantic, servicios, SQLAlchemy y Alembic, con módulos por responsabilidad. La SPA usa recursos locales.

**Motivo:** reutilizar reglas y contratos en todos los anfitriones sin mantener varios servidores. La validación y las pruebas de servicios/API ayudan a controlar el código producido con IA.

**Alternativas:** microservicios añadirían comunicaciones y despliegues sin una necesidad demostrada para una aplicación personal. Backends nativos independientes duplicarían las reglas. No se hizo un benchmark que pruebe superioridad de rendimiento.

**Coste:** algunos servicios dependen directamente de SQLAlchemy. La solución no cumple una independencia estricta de persistencia como la de una Clean Architecture completa. Separar puertos de repositorio sería una evolución si el coste del acoplamiento lo justifica.

## ADR-02: SPA compartida y adaptadores nativos

**Decisión:** HTML/CSS/JavaScript nativo y Bootstrap local. pywebview en escritorio, WebView/Chaquopy en Android y Toga/Briefcase/WKWebView en iOS.

**Motivo:** conservar los flujos y concentrar las correcciones visuales. El backend permanece Python; Java en Android adapta el sistema y no sustituye los servicios de negocio.

**Alternativa:** interfaces completamente nativas o Flutter. Mejorarían la integración específica, a cambio de otro conjunto de pantallas y herramientas que mantener. No se afirma que la solución actual alcance el rendimiento o accesibilidad de toda interfaz nativa.

**Coste:** selectores, descargas y notificaciones precisan implementaciones y pruebas particulares. El núcleo compartido no garantiza paridad de producto. iOS presenta precisamente ese límite.

## ADR-03: almacenamiento local y datos independientes

**Decisión:** SQLite por instalación, datos en el perfil/sandbox y servidor en 127.0.0.1. PostgreSQL queda disponible para una instalación de servidor opcional.

**Motivo:** probar y usar la app sin alojamiento ni disponibilidad de Internet. Los datos no se sincronizan entre dispositivos.

**Alternativa:** servidor central con sincronización. Requeriría operación, conectividad, resolución de conflictos y revisión adicional de seguridad. La copia portable cifrada permite traslado manual, no sincronización.

**Coste:** protección frente a acceso al dispositivo y recuperación de cuenta son responsabilidades específicas. La versión 1.1.0 cifra el archivo local con snapshots autenticados y usa el llavero del SO; tiene un límite de 128 MiB y un proceso. La base de desarrollo y el PostgreSQL opcional requieren su propia protección. No basta con decir «local» para asegurar privacidad frente a un host comprometido.

## ADR-04: validación, concurrencia y trazabilidad

**Decisión:** Pydantic rechaza extras, las consultas usan SQLAlchemy, las actualizaciones sensibles exigen versión y ciertas acciones usan idempotencia. El Excel se valida antes de una operación atómica.

**Motivo:** impedir asignaciones de propietario, sobreescrituras silenciosas, cálculos inconsistentes y duplicados de operaciones con reintentos.

**Coste:** el cliente debe tratar conflictos y estados de error. La idempotencia se aplica según contrato, no se atribuye universalmente a todos los endpoints.

## ADR-05: IA como herramienta de desarrollo

**Decisión:** usar asistencia de agentes con especificaciones, restricciones y validación. Se retiraron las llamadas a OpenAI del producto a petición del promotor.

**Motivo:** el objetivo actual exige uso local y funcionalidades deterministas. No hay una necesidad validada que justifique reintroducir generación de planes con exposición de datos, coste y dependencia externa.

**Coste:** la evaluación del TFM debe mostrar cómo se dirigió y verificó la IA. No se atribuirán capacidades RAG, modelos locales o agentes internos que la app no tiene.

## ADR-06: alcance de entrega frente a hoja de ruta

**Decisión:** defensa principal con demo de escritorio y adaptación Android. iOS experimental y compatibilidad Windows/Linux pendientes de aceptación propia.

**Motivo:** presentar un alcance demostrable y conservar las limitaciones. Esto no abandona las plataformas ni exime de propagar futuros cambios compartidos conforme a `agents.md`.

## ADR-07: observabilidad local y límites de distribución

**Decisión:** logs privados rotados con metadatos saneados, correlación HTTP y CLI de umbrales. No se integra Sentry ni se exportan datos por defecto.

**Motivo:** la aplicación autónoma debe poder diagnosticarse sin enviar datos personales a un tercero. Los umbrales pueden ser consumidos por un supervisor local.

**Coste:** no hay panel remoto, alertas externas automáticas ni toda la telemetría de Sentry. La selección se documenta como adaptación del concepto de observabilidad, no como cumplimiento de todas las herramientas del temario.

## ADR-08. Servicios externos opcionales en 1.8.5

AEMET ofrece la previsión que se consulta al escoger municipio. La búsqueda manual funciona con el catálogo local. IGN recibe coordenadas aproximadas únicamente si el usuario lo autoriza. El asistente usa Groq con confirmación del plan gratuito y tres respuestas totales por cuenta e instalación. Python limita los destinos HTTPS, el tiempo y el tamaño de respuesta. El servicio cierra la transacción antes de contactar con el proveedor.

**Motivo:** demostrar integración HTTP externa manteniendo la gestión manual sin conexión. No se envían automáticamente registros de salud, no se usan herramientas del modelo y las respuestas se representan como texto.

**Coste y límites:** proveedor externo y consentimiento, condiciones gratuitas cambiantes, cuota compartida del proyecto, clave cifrada y cuotas locales no globales. La app no puede comprobar la facturación de Groq. Una reserva interrumpida puede permanecer pendiente. Las pruebas reales de IA requieren una clave gratuita. [Contratos y tratamiento de datos](../INTEGRACIONES_EXTERNAS.md).
