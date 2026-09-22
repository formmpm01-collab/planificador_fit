# FitLife

Aplicación web para salud, nutrición, entrenamiento, tareas y agenda personal, con colaboración entre profesionales y clientes. API y procesos de servidor **exclusivamente en Python 3.14**; SPA en JavaScript ES6, CSS y Bootstrap servido localmente. No hay servidor Node.js ni proceso de compilación del frontend.

## Arranque local

Requisitos: Python 3.14 y [uv](https://docs.astral.sh/uv/), o Python 3.14 con pip. Los comandos se ejecutan desde la raíz del repositorio.

```sh
uv sync --frozen
cp .env.example .env
uv run python scripts/configure_local.py
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --no-access-log
```

Abre [FitLife](http://localhost:8000) y crea una cuenta. La base empieza vacía: no contiene cuentas ni contraseñas de demostración. La documentación Swagger está en [API](http://localhost:8000/docs). La SPA, Bootstrap y Swagger funcionan sin CDN.

En otra terminal, para sincronización periódica:

```sh
uv run python -m app.scheduler.main
```

Sin uv: `python3.14 -m venv .venv`, activar el entorno y ejecutar `pip install --require-hashes -r requirements.txt`; después utilizar `python`, `alembic` y `uvicorn` desde ese entorno. `uv.lock` fija las dependencias de desarrollo y producción; `requirements.txt` es su exportación de producción con hashes.

## Funcionalidades

- Resumen del día, macros calculados según gramos y objetivos efectivos desde una fecha.
- Sesiones con ejercicios, volumen, esfuerzo, medidas corporales y adherencia de los últimos 28 días a rutinas activas. Las rutinas se asocian a una semana; no se repiten automáticamente en semanas posteriores.
- Alimentos propios, comidas, intolerancias, limitaciones, rutinas y dietas semanales editables. Los macros de ingredientes son **por 100 g**; las comidas guardan una copia para conservar el histórico.
- Tareas con prioridad y estado; agenda mensual y lista diaria por fecha, eventos recurrentes, eventos de día completo con fin exclusivo y citas compartidas.
- Invitaciones de 7 días, aceptación de permisos de entrenamiento/nutrición y revocación inmediata. Los profesionales consultan registros autorizados y crean planes u objetivos; no alteran los registros personales de comidas y sesiones. Tareas, chat y agenda privada no se comparten.
- Importación de rutinas `.xlsx` con plantilla, previsualización y confirmación. Máximo 2 MB, 20 MB descomprimidos y 500 filas. Fórmulas y macros rechazadas.
- Importación de dietas `.xlsx` con día, comida, alimento, gramos y macros por 100 g, mediante plantilla, revisión por fila y confirmación atómica.
- Panel de administración para consultar cifras de cuentas y activar o desactivar el acceso. El administrador no obtiene acceso a registros privados de salud.
- Lista de la compra con cantidades, categorías, marcado de compra e historial inmutable por fecha. El resumen muestra los artículos pendientes.
- Chat OpenAI con acciones de comidas, tareas, lista de la compra y planes; contexto personal limitado, historial privado, cuota diaria, respuestas y acciones idempotentes. Los errores del proveedor no se presentan como acciones exitosas.
- Google Calendar bidireccional con cola persistente, lectura incremental, control ETag, reintentos y resolución explícita de conflictos.
- Notificaciones dentro de la aplicación, historial de cambios, diseño responsive, modo oscuro y navegación por teclado.

## Configuración

`app/core/config.py` valida variables con Pydantic Settings. `.env` está excluido de Git. `scripts/configure_local.py` genera secretos si están vacíos o contienen los valores de ejemplo; conserva credenciales existentes y no muestra secretos.

| Variable | Uso |
|---|---|
| `DATABASE_URL` | `sqlite:///./fitlife.db` o `postgresql+psycopg://usuario:clave@host/base` |
| `SECRET_KEY` | Firma de JWT; aleatoria y de al menos 32 caracteres en producción |
| `ENCRYPTION_KEY` | Clave Fernet para tokens OAuth; respaldar separadamente de la base |
| `PUBLIC_URL` | Origen exacto de la SPA, sin ruta; se comprueba en renovación de sesión |
| `COOKIE_SECURE` | `true` detrás de HTTPS en producción |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | Clave y modelo con Responses API y function calling habilitados |
| `AI_DAILY_REQUESTS` | Límite de peticiones IA por usuario y día UTC, por defecto 30 |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Cliente OAuth de aplicación web |
| `GOOGLE_REDIRECT_URI` | Callback exacto registrado en Google |
| `APP_ENV` | `development` o `production`; producción exige HTTPS, secretos y PostgreSQL |

### OpenAI

1. Crea una clave de API en el panel de OpenAI y mantenla solo en el servidor. Consulta la [guía oficial de OpenAI](https://platform.openai.com/docs/quickstart/make-your-first-api-request).
2. En `.env`, configura `OPENAI_API_KEY=...` y `OPENAI_MODEL=...` con un modelo disponible en tu proyecto que admita Responses y herramientas.
3. Reinicia la API y el scheduler. Al entrar en **Asistente IA**, FitLife indicará si falta la configuración.

No copies la clave en el navegador, el repositorio ni conversaciones. No hay llamadas facturables durante las pruebas. Cada petición admite hasta 5 rondas de respuesta, 3.500 tokens de salida por ronda y un máximo de 4 acciones. El historial enviado se limita a los últimos 12 mensajes; los datos se envían con `store=false`. Las políticas del proveedor siguen aplicándose.

El chat pregunta si faltan datos y ejecuta peticiones explícitas. Las herramientas están enumeradas y validadas en el servidor; nunca ejecutan SQL o código del modelo. La cuota limita peticiones, no constituye un límite monetario exacto: configura también los límites del proyecto en OpenAI. Las recomendaciones del resumen se generan bajo demanda mediante `POST /api/summary/recommendation` para evitar gasto automático inesperado.

### Google Calendar

1. Habilita Calendar API en Google Cloud y configura la pantalla de consentimiento.
2. Crea un cliente OAuth de tipo aplicación web. Registra exactamente `http://localhost:8000/api/google/callback` para local o su equivalente HTTPS en producción.
3. Configura las tres variables de Google y `ENCRYPTION_KEY`. Conecta la cuenta desde **Ajustes**, carga los calendarios y selecciona los que quieres sincronizar.
4. Ejecuta el scheduler o utiliza **Sincronizar** en la agenda.

Se solicitan permisos de eventos y lectura de la lista de calendarios. OAuth usa estado de un solo uso y PKCE. Los calendarios de lectura no admiten escrituras. Se consulta cada cinco minutos y se conservan cambios pendientes ante fallos. `410` provoca reconciliación completa; `409`/`412` generan un conflicto si los contenidos difieren. Un ID remoto determinista evita duplicar inserciones tras una respuesta perdida.

La interfaz crea recurrencias diarias o semanales y edita la serie completa; las recurrencias más complejas recibidas de Google se conservan. Las excepciones remotas se muestran y pueden editarse individualmente. No se gestionan asistentes ni invitaciones a reuniones; las escrituras no envían correos. Desconectar elimina los tokens locales y detiene futuras sincronizaciones; no elimina eventos ni revoca automáticamente el consentimiento en la cuenta Google. Puedes retirarlo también desde tu cuenta Google.

La verificación pública de consentimiento y las credenciales reales son responsabilidad de la cuenta de despliegue. Las pruebas incluidas usan proveedores simulados.

### Administración

Tras crear una cuenta, concede el rol desde una terminal con acceso a la base de datos:

```sh
uv run python -m scripts.admin correo@ejemplo.com
```

Vuelve a iniciar sesión para ver **Administración** en el menú. El panel permite consultar cuentas y desactivar o reactivar el acceso. Desactivar una cuenta revoca inmediatamente todas sus sesiones; al reactivarla debe iniciar sesión de nuevo. El rol no se puede solicitar mediante el registro ni editar desde el perfil.

## Arquitectura y API

- `app/api`: contratos HTTP, identidad, colaboración e integraciones.
- `app/schemas`: validación Pydantic; campos desconocidos rechazados.
- `app/domain`: errores y reglas de tiempo independientes del framework web.
- `app/services`: casos de uso compartidos por API, chat y sincronización; autorización centralizada.
- `app/repositories` y `app/database`: persistencia SQLAlchemy y selección por propietario.
- `app/integrations`: acceso a proveedores; llamadas externas fuera de transacciones de base de datos.
- `app/scheduler`: proceso único de planificación; las operaciones por cuenta usan leases persistentes.
- `app/static` y `app/templates`: SPA sin bundler ni servidor frontend.

Recursos CRUD: `/api/workouts`, `/api/progress`, `/api/nutrition`, `/api/nutrition/goals`, `/api/foods`, `/api/tasks`, `/api/shopping`, `/api/routine`, `/api/diet`, `/api/limitations`, `/api/food-preferences`, `/api/calendar`. La lista ofrece además `POST /api/shopping/{id}/purchase`, `POST /api/shopping/{id}/restore` y `GET /api/shopping/history`. También hay resumen nutricional, estadísticas, agenda expandida, chat, colaboración y conexiones. Consultar Swagger para esquemas completos.

`/api/imports/routine` y `/api/imports/diet` ofrecen `template`, `preview` y `confirm`. `/api/admin/overview` y `/api/admin/users` exigen el rol administrador. La documentación interactiva está en `/docs`.

Los listados admiten `offset`, `limit` (máximo 200), `start`, `end` y `owner_id` cuando hay permiso profesional. `/api/calendar/agenda?start=YYYY-MM-DD&end=YYYY-MM-DD` expande las recurrencias en intervalos de hasta 366 días, con un máximo de 1.000 resultados. `/api/calendar` enumera registros de evento y series sin expansión.

`PUT` y `DELETE` requieren `If-Match: <version>`. Versiones obsoletas producen `409`. El chat requiere `Idempotency-Key` de 8–120 caracteres; no reutilices una clave con otra petición. JWT de acceso de 15 minutos en memoria, renovación de 30 días mediante cookie HttpOnly, rotación y comprobación de revocación en cada petición. Renovación/cierre usan `X-CSRF-Token`, con el valor de la cookie `fitlife_csrf`. Flutter podrá usar los mismos contratos; el almacenamiento seguro y ciclo de sesión del cliente móvil se implementarán en ese proyecto.

## Docker

SQLite con volumen persistente:

```sh
docker compose -f compose.local.yaml up --build
```

PostgreSQL, API y scheduler separados:

```sh
# POSTGRES_PASSWORD debe estar configurada en .env
# APP_ENV=production requiere URL HTTPS, COOKIE_SECURE=true y secretos válidos.
docker compose up --build
```

El servicio `migrate` termina antes de iniciar API y scheduler. No ejecutes migraciones simultáneamente desde cada worker. El contenedor se ejecuta sin root. `/health/live` verifica proceso; `/health/ready` verifica acceso al esquema migrado. El scheduler no debe escalar a varias réplicas.

Para Azure, AWS o GCP, utiliza la misma imagen con PostgreSQL gestionado, secretos del proveedor, un servicio web y otro servicio de scheduler con una única réplica siempre activa. Termina TLS en el balanceador del proveedor y restringe el acceso directo al contenedor. No se incluye infraestructura aprovisionada. La protección de login incluida es por worker; añade limitación de tráfico en el punto de entrada para despliegues con varios workers.

## Migraciones, copias y restauración

```sh
uv run alembic upgrade head
uv run alembic check
uv run alembic revision --autogenerate -m "Descripción"
```

Revisa cada migración generada. Antes de un cambio de esquema, toma una copia y valida el despliegue en una base de ensayo. No ejecutes `downgrade` de la migración inicial sobre datos que quieras conservar: elimina tablas.

Copia SQLite consistente, incluso con WAL:

```sh
uv run python scripts/backup_sqlite.py fitlife.db /ruta/segura/fitlife-backup.db
```

Para restaurar SQLite, detén API y scheduler y restaura la copia en un directorio de datos nuevo, sin archivos WAL/SHM antiguos. Apunta `DATABASE_URL` a la copia restaurada y ejecuta `alembic upgrade head` antes de iniciar servicios.

PostgreSQL: usa `pg_dump -Fc` para una copia y `pg_restore --no-owner` para restaurarla en **una base vacía distinta**. Verifica los registros antes de cambiar la conexión. Conserva `ENCRYPTION_KEY` en el gestor de secretos; perderla impide recuperar los tokens OAuth. No subas copias ni archivos `.env` a Git.

## Pruebas

```sh
uv run ruff check app tests scripts
uv run pytest -q
# ATENCIÓN: esta URL debe apuntar a una base de pruebas desechable; PyTest recrea sus tablas.
TEST_DATABASE_URL=postgresql+psycopg://usuario:clave@localhost/fitlife_test uv run pytest -q
uv run playwright install chromium
uv run python scripts/browser_smoke.py
```

PyTest comprueba aislamiento, permisos y revocación, versiones, macros, DST, Excel, herramientas IA, idempotencia y sincronización con dobles de proveedores. El script de navegador arranca una API temporal con SQLite aislado y comprueba registro, formularios, sesiones, rutinas, dietas, agenda, restauración de sesión, escritorio, móvil, temas y teclado. Guarda capturas en `artifacts/` (excluido de Git). Playwright es una herramienta de pruebas; su controlador empaquetado no forma parte del servidor ni de la imagen de producción.

Las instrucciones para cambios futuros están en [agents.md](agents.md).

Consulta [SECURITY.md](SECURITY.md) para los controles, el mapa OWASP y los comandos de auditoría que aplica la integración continua.

La integración continua repite las pruebas sobre SQLite y PostgreSQL y verifica migraciones y navegador. No publica ni despliega la aplicación.
