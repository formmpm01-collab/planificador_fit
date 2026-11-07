# FitLife

FitLife es una aplicación de salud personal para registrar entrenamiento, nutrición y organización diaria. El servidor es exclusivamente Python y el frontend es una SPA estática servida por FastAPI.

La navegación reúne la aplicación en tres espacios: **Entrenamiento** (sesiones, rutinas, evolución y limitaciones), **Nutrición** (comidas, plan semanal, objetivos, alimentos y preferencias) y **Organización** (tareas, lista de la compra e historial, y calendario local).

No utiliza OpenAI ni sincroniza con Google Calendar. El calendario es local y privado para cada cuenta.

## Ejecutar en local

Requiere Python 3.14.

```bash
cp .env.example .env
.venv/bin/python scripts/configure_local.py
.venv/bin/uv sync --all-groups
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --reload
```

Abre `http://127.0.0.1:8000`. La documentación de la API está en `/docs`.

## Instalar en Android para pruebas

FitLife se puede instalar como una aplicación web progresiva (PWA); no se genera un APK ni se copia la base de datos al teléfono. Publica la aplicación en una URL HTTPS, ábrela con Chrome en Android y elige **Instalar aplicación** en el menú del navegador. La aplicación aparecerá como **FitLife** en el lanzador y seguirá usando tu misma cuenta y datos del servidor.

Para pruebas desde una red local, el teléfono y el equipo que ejecuta FitLife deben estar en la misma Wi-Fi y la URL debe usar HTTPS con un certificado que Android reconozca. `127.0.0.1` solo funciona en el propio equipo, no desde el teléfono.

## Datos y despliegue

SQLite es la opción local predeterminada. En producción configura `DATABASE_URL` con PostgreSQL, `APP_ENV=production`, una `SECRET_KEY` aleatoria, `ENCRYPTION_KEY` válida, `PUBLIC_URL` HTTPS y `COOKIE_SECURE=true`.

La recuperación de contraseña genera enlaces de un solo uso que caducan en 30 minutos y revoca todas las sesiones al completar el cambio. En local se completa desde el navegador; en producción configura `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` y `SMTP_FROM` para entregar el enlace por correo.

El contenedor se construye con `docker compose up --build`; el servicio `migrate` aplica Alembic antes de iniciar la API. Haz copia de seguridad de SQLite con una copia consistente del archivo cuando la aplicación esté detenida, o usa `pg_dump` para PostgreSQL.

## Seguridad y pruebas

Las contraseñas se almacenan con Argon2. La sesión usa JWT de corta duración y renovación en cookie HttpOnly con CSRF; las operaciones mutables aplican comprobación de origen, tamaño máximo, validación Pydantic, control de versiones y autorización por propietario.

```bash
.venv/bin/pytest
.venv/bin/ruff check app tests scripts
```

Cada cuenta es personal y privada. Las contraseñas se almacenan como hashes Argon2 y se pueden cambiar desde **Ajustes** tras confirmar la contraseña actual; el cambio cierra todas las sesiones activas.

Consulta [prompt.md](prompt.md) para una especificación completa y reproducible.
