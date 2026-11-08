# FitLife

FitLife es una aplicación de salud personal para registrar entrenamiento, nutrición y organización diaria. El servidor es exclusivamente Python y el frontend es una SPA estática servida por FastAPI.

La navegación reúne la aplicación en cuatro espacios: **Hoy**, **Plan**, **Organización** y **Ajustes**. Plan integra entrenamiento, nutrición y agenda; las limitaciones, alimentos y preferencias se encuentran en «Más opciones». Las rutas antiguas siguen abriendo su sección correspondiente.

**Hoy** muestra metas con barras, actividad diaria de la semana, hábitos, evolución hacia el peso objetivo y estado nutricional. Los colores se acompañan de cifras y etiquetas: azul para entrenamiento, violeta para hábitos, coral para peso y cian/azul/ámbar para el consumo respecto al objetivo. La interfaz utiliza una base índigo y azul noche y recursos locales.

En escritorio, la navegación principal es lateral. En móvil hay una barra inferior con Hoy, Plan, Organización y Ajustes; el menú adicional conserva apariencia y cierre de sesión. **Ajustes** separa Metas y hábitos, Mi cuenta, Mis datos y Aplicación para mostrar solo los formularios de la categoría elegida. Los diálogos se adaptan como paneles inferiores en móvil; el calendario mensual permite pulsar un día para abrir una agenda legible. La revisión automatizada comprueba siete tamaños de 320 a 1920 píxeles y ambos temas, incluyendo categorías, formularios y navegación por teclado.

La configuración inicial permite definir zona horaria, sesiones y días preferidos de entrenamiento, peso objetivo opcional, hábitos y objetivos de calorías y macros. Los favoritos reutilizan comidas, entrenamientos, artículos y listas de compra completas. «Copiar semana» duplica rutinas, dietas, tareas y eventos puntuales con una clave de idempotencia; conserva la hora local al cambiar el horario y no vuelve a copiar series recurrentes. Los listados admiten búsqueda, fechas y filtros de estado, prioridad o categoría según su tipo.

No utiliza OpenAI ni sincroniza con Google Calendar. El calendario es local y privado para cada cuenta.

La portada incluye **Hoy y próximos 2 días**, con tareas pendientes/en curso que vencen en esos tres días y recordatorios activos, agrupados según la zona horaria del perfil. Expande las repeticiones diarias y semanales, conserva la hora local al cambiar el horario y no muestra tareas completadas ni recordatorios desactivados. Permite completar tareas y editar recordatorios desde el resumen. Las tareas sin vencimiento o de otras fechas se consultan en Organización. Si se superan 500 tareas o recordatorios en la ventana, se indica el límite y se enlazan los listados completos.

## Tablero de tareas

En **Organización → Tareas** hay un tablero Kanban con **Pendientes**, **En curso** y **Completadas**. Arrastra una tarjeta a otra columna para cambiar su estado. En móvil, arrastra desde el asa de puntos; al acercarte a los bordes, la página se desplaza. Fuera del asa puedes desplazarte normalmente. También puedes cambiar el estado con su selector mediante teclado o pantalla táctil.

Cada tarjeta permite asignar prioridad **Alta**, **Media** o **Baja**, identificadas con texto, flechas y color. Se ordenan primero por prioridad y después por creación reciente. Conserva búsqueda y filtros por fechas, estado y prioridad. Cada columna carga 50 tarjetas y ofrece **Cargar más**; `50+` indica que hay más resultados. Desde el botón `＋` de cada columna se puede crear una tarea en ese estado.

Los cambios se guardan en el servidor y quedan auditados. El tablero usa `PATCH /api/tasks/{id}` con `If-Match` para actualizar exclusivamente estado/prioridad y conservar título, notas y vencimiento. Un conflicto de versión actualiza la vista sin sobrescribir la otra edición; un fallo de red mantiene la tarjeta y pide recargar para confirmar el estado.

## Importar dietas y rutinas desde Excel

En **Plan → Entrenamiento** o **Plan → Nutrición** encontrarás la tarjeta «Tu rutina/dieta, desde Excel», tanto en el registro como en los planes semanales:

1. Pulsa **Descargar plantilla**. El archivo `.xlsx` contiene ejemplos y una hoja **Instrucciones**.
2. Sustituye los ejemplos por tus datos en **Rutina** o **Dieta**, conservando los encabezados. Una fila por ejercicio o alimento; `dia` va de 1 (lunes) a 7 (domingo). Para la dieta, indica cantidades en gramos y calorías y macros por 100 g.
3. Guarda el archivo y pulsa **Subir Excel**. Elige el nombre y el lunes de la semana, selecciona el archivo y pulsa **Revisar archivo**.
4. Comprueba los días, ejercicios o comidas y los totales de calorías. Pulsa **Guardar importación**. Se abrirá el listado de rutinas o dietas, donde podrás editar y activar el borrador.

Se admiten hasta 500 filas y 2 MB, sin fórmulas ni macros. Si hay errores, se muestran las filas que debes corregir y no se guarda ningún dato. Cambiar el archivo exige revisarlo de nuevo. Puedes usar Excel o cualquier editor que guarde `.xlsx`.

### Libros con sesiones y series individuales

Desde **Subir Excel** de entrenamiento también puedes cargar un libro `.xlsx` o `.xlsm` sin VBA con hojas **Día 1 - Nombre**, **Día 2 - Nombre**, etc. Cada hoja contiene bloques **SESIÓN 1**, **SESIÓN 2**… y encabezados **Ejercicio, Músculo, Objetivo, S1 kg, S1 reps, S2 kg, S2 reps…**. Puedes descargar este formato con **Descargar plantilla por series** dentro del importador. El objetivo admite rangos como `3 × 6-10`; los pesos aceptan coma decimal. Se admiten hasta 20 series por ejercicio y 500 filas de ejercicios en total.

La revisión muestra las sesiones, las series incompletas y una distribución editable de los días de la rutina. Al guardar se crean la rutina en borrador y las sesiones que tengan algún peso o repetición, en una transacción; los reintentos de la misma operación no duplican registros. Las sesiones completamente vacías no se convierten en entrenamientos realizados. Las fórmulas de volumen, e1RM y demás resúmenes del libro se ignoran sin ejecutarlas. Se rechazan fórmulas en los datos de entrada y cualquier contenido VBA.

Si conoces una fecha, escríbela junto a **Fecha**, por ejemplo en E de la fila de **SESIÓN**. Las fechas sin hora se guardan a las 00:00 en la zona del usuario. Las sesiones sin fecha permanecen como **Sin fecha** y no se cuentan en Hoy ni en el progreso semanal hasta que se les asigne una fecha. No se inventan duración ni esfuerzo. El lunes elegido para la rutina no asigna fechas al histórico.

En **Historial → Añadir/Editar**, activa **Registrar peso y repeticiones por serie**. Puedes añadir y quitar series y dejar pendientes los valores desconocidos. El volumen usa la suma de `kg × repeticiones` de cada serie completa; los registros antiguos con series iguales siguen funcionando. Las series se incluyen en las copias cifradas y la auditoría de cambios.

## Ejecutar en local

Requiere Python 3.14 y el gestor `uv` disponible en el equipo.

```bash
cp .env.example .env
uv sync --all-groups
.venv/bin/python scripts/configure_local.py
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --reload
```

Abre `http://127.0.0.1:8000`. La documentación de la API está en `/docs`.

## Instalar en Android para pruebas

FitLife se puede instalar como una aplicación web progresiva (PWA); no se genera un APK ni se copia la base de datos al teléfono. Publica la aplicación en una URL HTTPS, ábrela con Chrome en Android y elige **Instalar aplicación** en el menú del navegador. La aplicación aparecerá como **FitLife** en el lanzador y seguirá usando tu misma cuenta y datos del servidor.

Para pruebas desde una red local, el teléfono y el equipo que ejecuta FitLife deben estar en la misma Wi-Fi y la URL debe usar HTTPS con un certificado que Android reconozca. `127.0.0.1` solo funciona en el propio equipo, no desde el teléfono.

## Datos y despliegue

Desde **Ajustes → Mis datos** puedes descargar una copia `.fitlife` cifrada con una contraseña de al menos 12 caracteres. Usa scrypt para derivar la clave y Fernet para cifrado autenticado. El límite portable es 2 MB y 5.000 registros. Incluye registros personales, objetivos, planes, favoritos, recordatorios y compras; excluye credenciales, sesiones y tokens. Conserva la contraseña fuera de FitLife: no hay recuperación de una copia cifrada.

Para restaurar, inicia sesión, selecciona el archivo y escribe su contraseña. La operación valida el conjunto y combina los registros sin sobrescribir los existentes. Reimportar la misma copia no duplica registros; las relaciones entre sesiones y rutinas se conservan y los datos se asignan a la cuenta que restaura. La configuración existente de esa cuenta se mantiene. Para recuperar una instalación completa también puedes usar la copia consistente de SQLite o `pg_dump`.

El **resumen sin conexión** es una instantánea opcional, cifrada en el navegador con AES-GCM y PBKDF2, protegida por una contraseña independiente. Incluye Hoy y el progreso semanal, es de solo lectura y muestra cuándo se guardó. Debes actualizarla desde Ajustes cuando quieras renovar su contenido. Los registros completos y las escrituras requieren que el servidor local esté en ejecución; no requieren Internet. Las respuestas de la API nunca se almacenan en la caché del service worker. Puedes borrar la instantánea desde Ajustes.

Los **recordatorios** se guardan en Organización, con fecha y repetición diaria o semanal. La aplicación comprueba avisos cada minuto mientras está abierta y conectada al servidor local. Si el navegador admite notificaciones, puedes conceder permiso desde Ajustes; de lo contrario muestra un aviso dentro de FitLife. El navegador puede pausar pestañas y los avisos no se garantizan con la aplicación cerrada. No se usa un proveedor de push externo.

SQLite es la opción local predeterminada. En producción configura `DATABASE_URL` con PostgreSQL, `APP_ENV=production`, una `SECRET_KEY` aleatoria, `ENCRYPTION_KEY` válida, `PUBLIC_URL` HTTPS y `COOKIE_SECURE=true`.

La recuperación de contraseña genera enlaces de un solo uso que caducan en 30 minutos y revoca todas las sesiones al completar el cambio. En local se completa desde el navegador; en producción configura `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` y `SMTP_FROM` para entregar el enlace por correo.

El contenedor se construye con `docker compose up --build`; el servicio `migrate` aplica Alembic antes de iniciar la API. Haz copia de seguridad de SQLite con una copia consistente del archivo cuando la aplicación esté detenida, o usa `pg_dump` para PostgreSQL.

## Seguridad y pruebas

Las contraseñas se almacenan con Argon2. La sesión usa JWT de corta duración y renovación en cookie HttpOnly con CSRF; las operaciones mutables aplican comprobación de origen, tamaño máximo, validación Pydantic, control de versiones y autorización por propietario.

```bash
.venv/bin/pytest
.venv/bin/ruff check app tests scripts
.venv/bin/bandit -q -r app
.venv/bin/pip-audit
.venv/bin/python scripts/browser_smoke.py
```

Cada cuenta es personal y privada. Las contraseñas se almacenan como hashes Argon2 y se pueden cambiar desde **Ajustes → Mi cuenta** tras confirmar la contraseña actual; el cambio cierra todas las sesiones activas.

Consulta [prompt.md](prompt.md) para una especificación completa y reproducible.

La suite verifica SQLite y puede ejecutarse con un PostgreSQL desechable mediante `TEST_DATABASE_URL`; **borra y recrea las tablas de esa base**. Incluye migración desde cero y desde una instalación existente, aislamiento, reintentos, cambios de hora, integridad de copias y cálculos nutricionales. GitHub Actions ejecuta ambos motores, migraciones, herramientas de seguridad y navegador. Los recorridos de navegador usan una base temporal separada y prueban modo claro, oscuro, móvil, teclado y apertura de la instantánea sin red.
