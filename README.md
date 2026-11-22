# FitLife

## Proyecto Final de Máster: acceso del evaluador

FitLife es una aplicación personal de planificación y registro de salud, entrenamiento, nutrición y organización, desarrollada con asistencia de IA. La [documentación del TFM](docs/tfm/README.md) incluye memoria, alcance, decisiones, proceso con IA y evidencias. La [presentación PowerPoint](docs/tfm/presentacion/FitLife_TFM_Defensa_2026.pptx) se adjunta al código.

**Vídeo con explicación propia y captura de pantalla: pendiente de grabación/publicación.** No hay enlace disponible todavía. El [guion y la demo](docs/tfm/DEMO_Y_VIDEO.md) están preparados. No existe un despliegue cloud público; se ofrece ejecución local reproducible. El [checklist de entrega](docs/tfm/ENTREGA.md) conserva los campos pendientes y la justificación propuesta de acceso privado. La revisión del 22/11/2026 unifica memoria, presentación y pruebas; [la validación académica](docs/tfm/VALIDACION.md) distingue los resultados actuales de las líneas base. La [reflexión personal](docs/tfm/REFLEXION_PERSONAL.md) debe completarse antes de grabar.

### Stack tecnológico

Backend Python 3.14, FastAPI, Uvicorn, Pydantic/Settings, SQLAlchemy 2 y Alembic. SQLite local y PostgreSQL opcional. Frontend HTML/CSS/JavaScript nativo y Bootstrap local. OpenPyXL para Excel, Argon2/JWT para autenticación y Cryptography para copias. PyTest/Playwright, Ruff, Bandit y pip-audit para calidad. pywebview/PyInstaller en escritorio, WebView/Chaquopy en Android y Toga/Briefcase/WKWebView en iOS. El servidor no usa Node.js y el producto actual no llama a OpenAI ni Google Calendar.

### Demo con cuenta de prueba

Con Python 3.14 y `uv` instalados, desde la raíz del repositorio:

```sh
uv sync --frozen
uv run python scripts/run_tfm_demo.py
```

Abrir la URL loopback que imprime el terminal en una **ventana privada**, para no mezclar cookies con una instalación personal. Usuario: **`demo.tfm@example.com`**. Contraseña ficticia: **`FitLife-TFM-2026!`**. El lanzador crea una base temporal independiente con rutina, dieta, histórico y organización; no abre la base personal. Ctrl+C cierra y elimina los datos en un cierre normal. Esta cuenta no existe en las instalaciones personales ni en los paquetes móviles. No introducir datos reales en la demo ni reutilizar su contraseña.

Para usar la aplicación con datos persistentes, seguir «Ejecutar en local» o los lanzadores nativos; no utilizar la demo temporal. Escritorio macOS y Android tienen pruebas de alcance definido. iOS es experimental; Windows/Linux y aceptación física siguen pendientes.

### Estructura del proyecto

```text
app/
  api/          # HTTP y autenticación
  schemas/      # Validación de entradas
  services/     # Reglas y casos de uso
  domain/       # Errores y utilidades del dominio
  repositories/ # Acceso a datos
  database/     # Modelos SQLAlchemy y sesiones
  core/         # Configuración y seguridad
  static/       # SPA y recursos locales
  templates/    # HTML servido por FastAPI
alembic/        # Migraciones de esquema
android-offline/# Anfitrión Android autónomo
ios-offline/    # Anfitrión iOS experimental
scripts/        # Compilación, demo y comprobaciones
tests/          # Pruebas automatizadas
docs/tfm/       # Memoria, slides y entrega académica
```


FitLife es una aplicación de salud personal para registrar entrenamiento, nutrición y organización diaria. El servidor es exclusivamente Python y el frontend es una SPA estática servida por FastAPI.

La navegación reúne la aplicación en cuatro espacios: **Hoy**, **Plan**, **Organización** y **Ajustes**. Plan integra entrenamiento, nutrición y agenda; las limitaciones, alimentos y preferencias se encuentran en «Más opciones». Las rutas antiguas siguen abriendo su sección correspondiente.

**Hoy** muestra metas con barras, actividad diaria de la semana, hábitos, evolución hacia el peso objetivo y estado nutricional. Los colores se acompañan de cifras y etiquetas: azul para entrenamiento, violeta para hábitos, coral para peso y cian/azul/ámbar para el consumo respecto al objetivo. La interfaz utiliza una base índigo y azul noche y recursos locales.

En escritorio, la navegación principal es lateral. En móvil hay una barra inferior con Hoy, Plan, Organización y Ajustes; Apariencia está en Ajustes → Aplicación y cerrar sesión en Ajustes → Mi cuenta. El lateral se conserva solo en escritorio. **Ajustes** separa Metas y hábitos, Mi cuenta, Mis datos y Aplicación para mostrar solo los formularios de la categoría elegida. Los diálogos se adaptan como paneles inferiores en móvil; el calendario mensual permite pulsar un día para abrir una agenda legible. La revisión automatizada comprueba siete tamaños de 320 a 1920 píxeles y ambos temas, incluyendo categorías, formularios y navegación por teclado.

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

La app autónoma privada Android 1.0.5 se entrega como APK firmado ARM64 (Android 8 o posterior) en `dist/FitLife-Android-1.0.5.apk`. Incluye Python, FastAPI, la SPA y SQLite local: su uso no necesita una URL ni un ordenador. Cada dispositivo guarda sus propios datos y no los sincroniza. La firma se conserva entre actualizaciones. Las pruebas actuales se realizaron en emulador; la aceptación física sigue pendiente. Consulta `android-offline/README.md`.

iOS 1.0.5 compila y funciona en simulador. El IPA sin firma/perfil Apple no puede instalarse en un iPhone. Consulta `ios-offline/README.md` para sus límites y herramientas. La alternativa PWA usa un servidor propio y HTTPS y no equivale a las apps autónomas.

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

### Entrenar y comer desde tus planes

- **Hábitos:** desde Hoy, «Añadir o editar hábitos» abre Ajustes → Metas y hábitos. Son acciones repetidas (caminar, estirar, etc.); elige sus días, guarda y marca su cumplimiento en Hoy.
- **Entrenamiento:** en Plan → Entrenamiento → Rutinas, importa tu Excel o crea la rutina y pulsa «Iniciar entrenamiento» en el día elegido. Registra pesos, repeticiones o segundos por serie. «Medir serie» usa un cronómetro; «Descansar» y el temporizador superior permiten controlar descansos. «Guardar serie» o «Guardar avance» persisten los datos en el servidor local. Puedes continuar desde Rutinas o Historial tras recargar. Cambiar de sección dentro de la SPA también intenta guardar; si falla, conserva la pantalla para reintentar.
- **Finalizar:** guarda una única sesión en el historial con sus series, notas y esfuerzo. Las series vacías quedan pendientes. La duración se calcula desde el inicio si no indicas los minutos reales; corrígela si dejaste la sesión abierta. «Ver evolución» compara el ejercicio por su nombre en los últimos 200 entrenamientos registrados. Las sesiones sin fecha aparecen diferenciadas.
- **Dieta:** importa el Excel en Plan → Nutrición → Plan semanal. «Registrar esta comida» permite modificar ingredientes, cantidades y fecha antes de guardar en el diario. Los nutrientes se recalculan desde los valores por 100 g. La planificación nunca cuenta como comida consumida automáticamente. El diario muestra los ingredientes y macros reales; «Mi alimentación esta semana» compara las kcal registradas y los objetivos diarios.
- Los temporizadores necesitan la vista abierta y recalculan el tiempo al volver de segundo plano. No prometen notificaciones con la aplicación cerrada. Los cambios sin guardar se avisan al cerrar/recargar; utiliza Guardar avance para persistirlos. No se guardan datos sanitarios nuevos en localStorage.
- Las sesiones en curso residen en `training_sessions`; la migración `c8e40b6d92f3` debe aplicarse antes de iniciar esta versión. Las copias portables incluyen los entrenamientos finalizados, no los borradores en curso; una copia completa de la base sí incluye los borradores.

El entrenamiento se realiza **ejercicio a ejercicio**: una tarjeta presenta el nombre y el objetivo; «Empezar ejercicio» muestra únicamente sus series. «Guardar y siguiente ejercicio» guarda el avance y presenta el siguiente. Puedes volver al anterior o saltarlo por ahora; al terminar se muestra una revisión con las series registradas y pendientes.

El descanso abre un temporizador que ocupa toda la pantalla, con controles para añadir 15 segundos, silenciar o saltar. Al llegar a cero aparece un aviso y suena una alarma local repetida durante un máximo de unos 25 segundos; «Detener alarma y continuar» la detiene antes. El sonido se activa desde la pulsación del usuario y requiere volumen audible y la aplicación abierta; el navegador o el sistema pueden suspenderlo con la pantalla bloqueada. Si el navegador no permite sonido, se indica y se conserva el aviso visual. Escape cierra el descanso y devuelve el foco al botón de origen.

### Compra por supermercados

Cada artículo permite escribir un supermercado opcional. Los pendientes se agrupan por ese nombre y el historial conserva dónde se compró cada artículo, incluso tras editar la lista. Usa un nombre consistente para agruparlos juntos. «Descargar lista» genera un `.txt` legible con todos los pendientes por supermercado (incluye los que aún no se han cargado en pantalla, sin aplicar los filtros de la vista). «Recordarme la compra» abre un recordatorio editable con fecha/hora y repetición semanal inicial; los avisos requieren FitLife abierto. Las listas favoritas y copias cifradas conservan el supermercado. Aplica la migración `d9f51c7e03a4` al actualizar.

### Experimento Android autónomo, independiente del escritorio

Se prepara en [`android-offline/`](android-offline/README.md). Reutiliza el backend Python 3.14 mediante un lanzador interno y SQLite privada en el móvil, con identificador de aplicación separado. El proyecto `android/` anterior y el escritorio permanecen independientes. Ya se ha generado una compilación autónoma Android privada firmada; consulta la guía del paquete para sus pruebas, compatibilidad y firma. La validación final en el teléfono del usuario sigue siendo necesaria. Consulta el documento para el estado real, comandos y limitaciones antes de probar.

La preparación conjunta de Android/iOS y sus bloqueos de distribución final están documentados en [`mobile-release/README.md`](mobile-release/README.md). iOS tiene un shell independiente en `ios-offline/`; Android admite configuración externa de firma release. Android dispone de APK autónomo firmado para pruebas privadas; iOS dispone de un IPA técnico sin firma de distribución, no instalable en iPhone, y la publicación final en tiendas sigue pendiente. Los comandos y datos de escritorio se mantienen separados.

La revisión funcional local del 14 de noviembre de 2026, sus regresiones y sus límites están documentados en [el informe de pruebas](docs/QA_REPORT.md).

Actualización móvil del 14 de noviembre: APK Android 1.0.5 en `dist/FitLife-Android-1.0.5.apk`; fuentes iOS preparadas en `dist/ios-source/FitLife-iOS-source.zip`. El ZIP de fuentes iOS no es un instalador. Xcode ya está instalado y la app compila y arranca en el simulador; falta la firma Apple y la validación en iPhone físico. Consulta las instrucciones específicas de cada plataforma.

La app iOS para simulador ARM64 está en `dist/ios-simulator/FitLife-iOS-1.0.5-simulador.zip`; no se instala en un iPhone. Proyecto Xcode y pruebas actuales documentados en `ios-offline/README.md`.

## Revisión multiplataforma

La [revisión del 15/11/2026](docs/QA_2026-11-15.md) detalla arquitectura, controles OWASP seleccionados, pruebas ejecutadas y pendientes. Pasan 95 casos en SQLite y PostgreSQL, Chromium, WebKit y recorridos nativos de alcance definido. Windows/Linux y teléfonos físicos requieren aceptación propia; no se afirma compatibilidad universal ni certificación OWASP.

### Estrategia de pruebas del TFM

La [validación 1.1.1](docs/VALIDACION_1.1.1.md) registra **199 casos que pasan** con `--run-e2e`: 48 unitarios, 48 de componentes, 92 de integración, 4 de sistema y 7 E2E. Los 92 de integración pasan también en PostgreSQL. Cobertura Python: **86,08 %**, mínimo del 80 % en CI. Seguridad, accesibilidad, observabilidad y otros aspectos transversales no se suman dos veces.

La [revisión de mantenibilidad y observabilidad](docs/tfm/MANTENIBILIDAD_Y_OBSERVABILIDAD.md) documenta el refactor de nueve funciones complejas, las nuevas regresiones, las señales HTTP y el registro de deuda priorizada.

## Seguridad y recuperación: actualización 1.1.0

Las apps autónomas guardan SQLite cifrada y las claves en el almacén del sistema. En Ajustes → Mi cuenta puedes generar un código de recuperación sin correo y eliminar tus datos operativos. Guarda el código y una copia cifrada fuera del dispositivo. El [informe de implementación y límites](docs/DEUDA_TECNICA_1.1.0.md) explica migración, recuperación, instalación, observabilidad y aceptación pendiente. Para empaquetar escritorio: `uv sync --frozen --extra desktop --group desktop-build`.
