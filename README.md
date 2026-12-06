# FitLife

Aplicación personal en español para planificar y registrar entrenamiento, alimentación y organización diaria. Comparte una SPA y un backend **Python 3.14** entre escritorio, Android e iOS; las instalaciones autónomas ejecutan el servidor en el propio dispositivo y conservan datos locales independientes. No hay entrenadores, administración, llamadas a OpenAI ni sincronización Google Calendar.

**Estado revisado el 06/12/2026: producto 1.2.0.** Añade previsión meteorológica opcional de Open-Meteo y cinco respuestas de IA por cuenta mediante Groq gratuito. macOS, Android e iOS simulador se han reconstruido desde las mismas fuentes. Las pruebas físicas, Windows/Linux y la firma Apple siguen pendientes. [Validación y límites por plataforma](docs/VALIDACION_1.2.0.md).

## Proyecto Final de Máster

La [documentación del TFM](docs/tfm/README.md) incluye [memoria](docs/tfm/MEMORIA.md), [requisitos](docs/tfm/REQUISITOS.md), [decisiones de arquitectura](docs/tfm/DECISIONES.md), [desarrollo asistido por IA](docs/tfm/DESARROLLO_CON_IA.md) y [calidad](docs/tfm/CALIDAD.md).

La [presentación de defensa](docs/tfm/presentacion/FitLife_TFM_Defensa_2026.pptx) contiene **21 diapositivas académicas, con estilo uniforme y sin transiciones ni animaciones**. [Guía de la presentación](docs/tfm/presentacion/GUIA_PRESENTACION.md).

**La entrega académica sigue pendiente:** falta grabar/publicar el vídeo propio con explicación y pantalla, verificar el acceso del evaluador al repositorio y completar el formulario del campus. No hay URL de vídeo ni despliegue cloud público. El [guion y la demo](docs/tfm/DEMO_Y_VIDEO.md), la [reflexión aportada por el alumno](docs/tfm/REFLEXION_PERSONAL.md) y el [checklist de entrega](docs/tfm/ENTREGA.md) preparan esos pasos. [Estado académico y evidencias fechadas](docs/tfm/VALIDACION.md).

## Stack y arquitectura

| Capa | Tecnologías y responsabilidad |
|---|---|
| Backend | Python 3.14, FastAPI, Uvicorn, Pydantic 2 y Pydantic Settings |
| Persistencia | SQLAlchemy 2, Alembic, SQLite local; PostgreSQL opcional en servidor |
| Frontend | HTML, CSS, JavaScript ES6 nativo y Bootstrap servido localmente |
| Datos y seguridad | OpenPyXL, Argon2, JWT y Cryptography para vault y copias |
| Escritorio | pywebview y PyInstaller, compilados para el SO anfitrión |
| Android | WebView, Chaquopy y adaptadores nativos de documentos/avisos |
| iOS | Toga, Briefcase y WKWebView con adaptadores propios |
| APIs externas opcionales | Open-Meteo y Groq mediante HTTPS desde Python; sin SDK adicional |
| Verificación | PyTest, Playwright, Ruff, Bandit y pip-audit |

El backend no requiere Node.js. Las dependencias reproducibles están bloqueadas en `uv.lock`; Docker usa `requirements.txt` con hashes. El producto es un **monolito modular** con API, servicios, dominio y persistencia. Algunos servicios aún conocen SQLAlchemy, por lo que no se presenta como Clean Architecture estricta. No hay scheduler APScheduler operativo ni sincronización automática entre instalaciones. [Alternativas y costes](docs/tfm/DECISIONES.md).

```text
app/
  api/          # HTTP y autenticación
  schemas/      # Validación de entradas
  services/     # Reglas y casos de uso
  domain/       # Cálculos puros y errores de dominio
  repositories/ # Acceso a datos
  database/     # Modelos, sesiones y vault
  core/         # Configuración, seguridad y observabilidad
  static/       # SPA y recursos locales
  templates/    # HTML servido por FastAPI
  desktop.py    # Lanzador autónomo de escritorio
alembic/        # Migraciones de esquema
android-offline/ # Android autónomo
ios-offline/    # iOS experimental
mobile-release/ # Compilación, firma y aceptación móvil
scripts/        # Demo, empaquetado y comprobaciones
tests/          # Pruebas automatizadas
docs/tfm/       # Memoria, presentación y entrega académica
```

## Demo aislada para evaluar el proyecto

Requiere Python 3.14 y `uv`. Desde la raíz del repositorio:

```sh
uv sync --frozen
uv run python scripts/run_tfm_demo.py
```

Abrir la URL loopback que imprime el terminal en una **ventana privada**, para no mezclar cookies con una instalación personal. Cuenta ficticia: **`demo.tfm@example.com`**, contraseña **`FitLife-TFM-2026!`**. El lanzador crea una base temporal independiente con rutina, dieta, histórico y organización. Ctrl+C elimina sus datos en un cierre normal. No abre la base personal ni incorpora esta cuenta a los paquetes móviles. No introducir datos reales ni reutilizar esa contraseña. Para conservar datos, usar los modos siguientes.

## Datos de prueba para cinco usuarios

El [paquete de escenarios del 25/11/2026](outputs/pruebas-fitlife-20261125/LEEME.md) contiene cinco carpetas con perfiles ficticios, 20 Excel, cinco copias portables cifradas, guiones y resultados esperados. [Descargar el ZIP completo](outputs/FitLife-Pruebas-5-Usuarios-20261125.zip). No crea cuentas en tu instalación: cada guía indica cómo registrarlas y elegir entre restaurar el escenario completo o probar los importadores. El Excel de organización es una referencia manual, no un formato importable. Las fechas del escenario son fijas y los valores nutricionales se identifican como estimados.

## Aceptación de escritorio con los cinco escenarios

Se han probado los 20 Excel y cinco copias existentes contra el ejecutable macOS con datos temporales, reinicio e identidad de las cinco cuentas, 20 accesos cruzados rechazados y recorridos de 15 secciones por perfil en ambos temas. La SPA se automatiza en Chromium conectado al backend del ejecutable; no equivale a automatizar su ventana pywebview ni a probar todos los SO. Pasan **235 pruebas**, con **87,07 % de cobertura Python**, y **107 pruebas de integración repetidas en PostgreSQL**. [Informe y comandos](docs/PRUEBAS_ESCRITORIO_20261206.md). Android e iOS no se repiten en esta revisión: se validarán después. Sus binarios conservan los hashes de la entrega 1.2.0 previa.

La [guía funcional completa](docs/FUNCIONALIDADES.md) reúne el uso de cada sección y sus límites.

## Funcionalidades y navegación

La navegación reúne la aplicación en cuatro espacios: **Hoy**, **Plan**, **Organización** y **Ajustes**. Plan integra entrenamiento, nutrición y agenda; las limitaciones, alimentos y preferencias se encuentran en «Más opciones». Las rutas antiguas siguen abriendo su sección correspondiente.

**Hoy** muestra metas con barras, actividad diaria de la semana, hábitos, evolución hacia el peso objetivo y estado nutricional. Los colores se acompañan de cifras y etiquetas: azul para entrenamiento, violeta para hábitos, coral para peso y cian/azul/ámbar para el consumo respecto al objetivo. La interfaz utiliza una base índigo y azul noche y recursos locales.

En escritorio, la navegación principal es lateral. En móvil hay una barra inferior con Hoy, Plan, Organización y Ajustes; Apariencia está en Ajustes → Aplicación y cerrar sesión en Ajustes → Mi cuenta. El lateral se conserva solo en escritorio. **Ajustes** separa Metas y hábitos, Mi cuenta, Mis datos y Aplicación para mostrar solo los formularios de la categoría elegida. Los diálogos se adaptan como paneles inferiores en móvil; el calendario mensual permite pulsar un día para abrir una agenda legible. La revisión automatizada comprueba siete tamaños de 320 a 1920 píxeles y ambos temas, incluyendo categorías, formularios y navegación por teclado.

La configuración inicial permite definir zona horaria, sesiones y días preferidos de entrenamiento, peso objetivo opcional, hábitos y objetivos de calorías y macros. Los favoritos reutilizan comidas, entrenamientos, artículos y listas de compra completas. «Copiar semana» duplica rutinas, dietas, tareas y eventos puntuales con una clave de idempotencia; conserva la hora local al cambiar el horario y no vuelve a copiar series recurrentes. Los listados admiten búsqueda, fechas y filtros de estado, prioridad o categoría según su tipo.

No utiliza OpenAI ni sincroniza con Google Calendar. El calendario es local y privado para cada cuenta.

La portada incluye **Hoy y próximos 2 días**, con tareas pendientes/en curso que vencen en esos tres días y recordatorios activos, agrupados según la zona horaria del perfil. Expande las repeticiones diarias y semanales, conserva la hora local al cambiar el horario y no muestra tareas completadas ni recordatorios desactivados. Permite completar tareas y editar recordatorios desde el resumen. Las tareas sin vencimiento o de otras fechas se consultan en Organización. Si se superan 500 tareas o recordatorios en la ventana, se indica el límite y se enlazan los listados completos.

## Tiempo e IA gratuitos y opcionales

En **Hoy**, despliega «Tiempo para tu actividad al aire libre», elige una de las seis ciudades disponibles y pulsa **Consultar previsión**. Muestra temperatura y viento actuales y tres días de máximas, mínimas y probabilidad de lluvia. No solicita GPS ni envía registros de FitLife. Necesita Internet; utiliza caché de diez minutos y atribución Open-Meteo/CC BY 4.0. El uso gratuito del proveedor es para proyectos no comerciales y tiene límites.

En **Hoy → Asistente opcional → Configurar o retirar mi clave de Groq**:

1. Crea una clave en un proyecto del [plan gratuito de Groq](https://console.groq.com/keys), sin activar pagos.
2. Introduce la clave y tu contraseña actual de FitLife, confirma el plan gratuito y guarda. No compartas la clave en Git, capturas ni conversaciones.
3. Escribe una pregunta general, acepta su envío y pulsa **Enviar pregunta**. Verás la respuesta y las preguntas restantes.

Son **cinco respuestas totales por cuenta en esa instalación**, sin renovación diaria. Cambiar o retirar la clave no reinicia la cuota. La cuota gratuita del proveedor es adicional y compartida entre quienes utilicen una misma clave; FitLife no puede comprobar la facturación de la cuenta externa. No activa pagos ni cambia de plan. Sin clave o sin Internet, el resto de la aplicación funciona localmente.

La alternativa elegida es Groq porque Google exige servicios de pago para clientes de su API en el EEE. Modelo actual: `qwen/qwen3.8-27b`; su disponibilidad y las condiciones gratuitas pueden cambiar. Solo se envían la pregunta y una instrucción general, sin consultar tus datos. Evita información personal o sanitaria. Las respuestas pueden contener errores y no ejecutan acciones. Claves y respuestas se cifran en el backend y se excluyen de copias portables. No equivale a una IA local o totalmente privada.

Un servidor compartido puede configurar `GROQ_API_KEY` y `GROQ_FREE_PLAN_CONFIRMED=true` en su entorno privado, en lugar de claves personales. Nunca incorporar estas variables a un APK ni al ZIP iOS. `EXTERNAL_WEATHER_ENABLED=false` desactiva el tiempo. [Contratos, privacidad y límites](docs/INTEGRACIONES_EXTERNAS.md).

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

Cada artículo permite escribir un supermercado opcional. Los pendientes se agrupan por ese nombre y el historial conserva dónde se compró cada artículo, incluso tras editar la lista. Usa un nombre consistente para agruparlos juntos. «Descargar lista» genera un `.txt` legible con todos los pendientes por supermercado (incluye los que aún no se han cargado en pantalla, sin aplicar los filtros de la vista). «Recordarme la compra» abre un recordatorio editable con fecha/hora y repetición semanal inicial; los avisos web requieren FitLife abierto; el alcance de los avisos nativos se detalla en «Recordatorios y temporizadores». Las listas favoritas y copias cifradas conservan el supermercado. Aplica la migración `d9f51c7e03a4` al actualizar.

## Ejecutar en local para desarrollo

Python compatible: **3.14.x** (`>=3.14,<3.15`). Instalar [uv](https://docs.astral.sh/uv/getting-started/installation/) y comprobar `uv --version`. Después, ejecutar desde la raíz:

```sh
uv sync --frozen
uv run python scripts/configure_local.py
uv run alembic upgrade head
uv run uvicorn app.main:app --host 127.0.0.1 --reload --no-access-log
```

`configure_local.py` crea `.env` desde `.env.example` si no existe, genera los secretos ausentes o de ejemplo y conserva los existentes sin mostrarlos. No sobrescribir un `.env` personal al actualizar.

Abrir `http://127.0.0.1:8000`; API documentada en `/docs`, disponibilidad en `/health/ready`. Este modo usa SQLite de desarrollo **sin vault**: reservarlo para datos ficticios. Para uso personal cifrado, utilizar el lanzador autónomo. Las migraciones se aplican con Alembic; no se sustituye el esquema por `create_all`.

## Escritorio autónomo

Instalar las dependencias de escritorio y empaquetado:

```sh
uv sync --frozen --extra desktop --group desktop-build
uv run python -m app.desktop
```

El lanzador abre una ventana, reserva un puerto loopback, migra el esquema y utiliza el vault cifrado y el llavero del SO. No necesita alojamiento ni una URL introducida por el usuario. Los datos quedan fuera del ejecutable:

| SO | Carpeta de datos predeterminada | Claves |
|---|---|---|
| macOS | `~/Library/Application Support/FitLife` | Keychain |
| Windows | `%APPDATA%/FitLife` | DPAPI del usuario |
| Linux | `$XDG_DATA_HOME/FitLife` o `~/.local/share/FitLife` | Secret Service |

Linux requiere llavero activo, `secret-tool` y las dependencias de interfaz de pywebview correspondientes a la distribución. No existe fallback a claves en texto plano. Windows/Linux están preparados, pero su ejecución nativa aún no está aceptada. Para pruebas aisladas puede indicarse `--data-dir` con una carpeta nueva; no usar la carpeta personal.

Para generar el ejecutable en el SO de destino:

```sh
uv run python scripts/build_desktop.py
```

Se genera `dist/FitLife.app` en macOS y el paquete `dist/FitLife/` en Windows/Linux. No es un único ejecutable universal: cada SO necesita su propia compilación y validación. [Evidencias nativas y límites](docs/VALIDACION_1.2.0.md).

## Android e iOS: paquetes y estado actual

La API, el proyecto Python y los paquetes móviles declaran **1.2.0**; Android utiliza código **10**. Los archivos `dist/` se generan localmente y están excluidos de Git. Los hashes y el alcance de cada prueba constan en [las evidencias 1.2.0](docs/tfm/evidencias/release-1.2.0/manifest.json).

| Plataforma | Archivo local de referencia | Validación y pendiente |
|---|---|---|
| Android 1.2.0, código 10 | `dist/FitLife-Android-1.2.0.apk` | APK ARM64 firmado. WebView debug probado en emulador; aceptación física pendiente |
| Android publicación | `dist/FitLife-Android-1.2.0.aab` | Paquete de publicación, no instalable directamente. Sin publicación en tienda |
| iOS 1.2.0, simulador ARM64 | `dist/ios-simulator/FitLife-iOS-1.2.0-simulador.zip` | Backend y consulta meteorológica real probados. No se instala en iPhone |
| Fuentes iOS | `dist/ios-source/FitLife-iOS-source.zip` | Fuentes preparadas; requieren compilación y firma Apple válida para iPhone |
| macOS | `dist/FitLife.app` | Ejecutable reconstruido y smoke nativo pasado. No acredita Windows/Linux |

El APK incluye Python, FastAPI, la SPA y el almacenamiento local; no requiere servidor en el ordenador ni despliegue. Actualizar sobre la instalación anterior **sin desinstalar ni borrar datos**, conservando identificador y firma. Las claves de firma están en `.private/`, fuera de Git y del APK; deben conservarse para próximas actualizaciones. Si Protección Avanzada impide instalar, usar un emulador sin desactivar la protección del teléfono.

Compilación Android con sus herramientas nativas preparadas:

```sh
uv run python scripts/build_android_offline.py
uv run python scripts/build_android_private_release.py
```

[Guía Android](android-offline/README.md): JDK, SDK, wheels, firma y pruebas. [Guía iOS](ios-offline/README.md): entorno aislado con Briefcase/Xcode y comandos de compilación. iOS necesita Team/certificado/perfil Apple válidos, aceptación completa de documentos/avisos y un iPhone físico antes de declarar una entrega instalable. [Preparación y aceptación móvil](mobile-release/README.md).

Las instalaciones no sincronizan datos. Para trasladarlos, usar una copia portable cifrada; copiar solo el archivo del vault no traslada el llavero.

## Cuenta, recuperación y privacidad

Las contraseñas solo se conservan como hashes Argon2. Cada cuenta tiene sus propios registros y carece de roles de administración. En **Ajustes → Mi cuenta** se puede cambiar la contraseña confirmando la actual; el cambio revoca las sesiones.

- **Recuperación autónoma sin correo:** generar previamente un código en Ajustes → Mi cuenta. Se muestra una sola vez, solo se almacena su hash y caduca en 365 días. Es de un solo uso; regenerarlo o cambiar la contraseña invalida el anterior. En el acceso, elegir «Usar mi código de recuperación». Tras usarlo, generar uno nuevo y guardarlo fuera del dispositivo. Disponible en entornos locales, no en producción.
- **Recuperación por enlace:** un solo uso, caducidad de 30 minutos y revocación de sesiones. En desarrollo se completa en la sesión local del navegador; en producción requiere SMTP configurado y validación TLS de certificado y nombre. No se revela si un correo existe.
- **Eliminar cuenta:** requiere contraseña actual y confirmación `ELIMINAR`. Borra los registros operativos de esa cuenta y encola la limpieza de históricos internos cifrados; los fallos se reintentan sin borrar otras cuentas. No elimina copias exportadas, snapshots del SO ni otras instalaciones.

Las apps autónomas usan **AES-256-GCM** para el archivo SQLite, páginas descifradas en memoria y claves protegidas por el SO. El vault admite hasta **128 MiB y un proceso**. Persistencia atómica y rollback protegen frente a fallos; perder el llavero no se resuelve generando una clave nueva. Conservar código y copia cifrada fuera del dispositivo. Esto no protege frente a un sistema comprometido con acceso al proceso desbloqueado. [Seguridad](SECURITY.md) y [detalles y límites de almacenamiento/cuenta](docs/DEUDA_TECNICA_1.1.0.md).

## Copias, restauración y resumen sin conexión

En **Ajustes → Mis datos**, descargar una copia `.fitlife` cifrada con contraseña independiente de al menos 12 caracteres. Usa scrypt y Fernet; límite de 2 MB y 5.000 registros. Incluye registros personales, objetivos, planes, favoritos, recordatorios y compras. Excluye credenciales, sesiones y códigos de recuperación. Las sesiones de entrenamiento finalizadas se incluyen; los borradores en curso no.

La restauración valida antes de escribir, combina sin sobrescribir registros existentes y conserva relaciones. Reimportar la misma copia no duplica registros. Se asignan los datos a la cuenta que restaura y se mantiene su configuración existente. Sin la contraseña no se recupera el archivo.

El **resumen sin conexión** es una instantánea opcional de solo lectura, cifrada en el navegador con AES-GCM y PBKDF2 y protegida por una contraseña independiente. Incluye Hoy y el progreso semanal y muestra su fecha. Se actualiza o borra desde Ajustes. No cachea respuestas API ni sustituye al servidor local para escribir o consultar todos los registros.

Para la SQLite de desarrollo puede usarse `uv run python scripts/backup_sqlite.py origen.db copia.db`, que emplea la API de backup y rechaza sobrescribir el destino. **No usar este script SQLite sobre el vault cifrado autónomo**; usar la copia portable para trasladar datos. Para PostgreSQL, utilizar `pg_dump` y un procedimiento de restauración probado. El borrado de una cuenta no borra las copias externas.

## Recordatorios y temporizadores

En navegador, los recordatorios se comprueban cada minuto con FitLife abierto y conectado a su servidor local. El permiso de notificación se solicita desde Ajustes; sin soporte, aparece un aviso dentro de la app. El navegador puede suspender pestañas: no se garantiza aviso con la aplicación cerrada o la pantalla bloqueada.

Android tiene un adaptador nativo AlarmManager/NotificationManager, probado en emulador con actividad en segundo plano, con cancelación y reprogramación. Requiere los permisos aplicables y puede sufrir retrasos por batería o una detención forzada. iOS tiene adaptadores preparados, pero la entrega completa de avisos nativos sigue pendiente de aceptación. Estos avisos nativos no equivalen al temporizador web de descanso, que necesita la vista activa. No se usa push de terceros.

## Docker y servidor opcional

Para un servidor PostgreSQL local, preparar primero `.env` con `configure_local.py` y ejecutar:

```sh
docker compose up --build
```

`compose.yaml` levanta PostgreSQL 17, aplica Alembic mediante `migrate` y arranca la API solo en `127.0.0.1:8000` del anfitrión. Los datos residen en el volumen `postgres_data`. No usar `docker compose down -v` si se quieren conservar.

`docker compose -f compose.local.yaml up --build` ofrece SQLite de desarrollo en un volumen, sin scheduler. Reservar esta variante sin vault para datos ficticios. Docker no está instalado en el equipo de esta revisión; la ejecución y validación Compose de esta versión quedan pendientes. No se requiere scheduler para los recordatorios locales.

Para publicar un servidor, configurar `APP_ENV=production`, `DATABASE_URL` PostgreSQL, `SECRET_KEY` aleatoria, `ENCRYPTION_KEY` válida, `PUBLIC_URL` HTTPS y `COOKIE_SECURE=true`, además del proxy/TLS y protección de almacenamiento y secretos. `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` y `SMTP_FROM` habilitan recuperación por correo. No exponer la demo ni el modo de desarrollo. No hay infraestructura desplegada ni control de acceso externo configurado por este repositorio.

## Observabilidad

Las apps autónomas configuran logs privados rotados. En un servidor, definir `LOG_DIRECTORY` con una carpeta privada. Los registros incluyen correlación, estado, duración y resultado de transmisión, sin contraseñas ni datos de salud.

```sh
uv run python scripts/log_metrics.py ruta/requests.log --max-server-errors 0 --max-transfer-failures 0 --max-p95-ms 1000
```

Superar un umbral devuelve código de salida 1 para un supervisor; no envía una alerta por sí solo. Sin Sentry ni telemetría externa. [Mantenibilidad y observabilidad](docs/tfm/MANTENIBILIDAD_Y_OBSERVABILIDAD.md).

## Pruebas y validación

La ejecución completa del **06/12/2026** registra **235 casos sin fallos ni omisiones**, incluidos los E2E: cobertura de líneas Python **87,07 %**, mínimo de CI del 80 %. Se añaden pruebas de proveedores simulados, cuotas, concurrencia, idempotencia, cifrado, errores y pantallas de los servicios externos. La consulta meteorológica real pasó en iOS simulador; las llamadas reales a Groq están pendientes de una clave gratuita. [Evidencias actuales de escritorio](docs/tfm/evidencias/escritorio-20261206/) y [estrategia y límites](docs/tfm/CALIDAD.md).

Desde la raíz, con dependencias instaladas:

```sh
uv run playwright install --with-deps chromium
uv run ruff check app tests scripts
uv run ruff check --select C901,B006,B012,B018,B904,C4 app
uv run bandit -q -r app
uv run pip-audit
uv run pytest -q --run-e2e --cov=app --cov-fail-under=80 --cov-report=json:artifacts/quality/coverage.json --junitxml=artifacts/quality/all.xml --test-inventory=artifacts/quality/inventory.json
uv run python scripts/mutation_training.py
uv run python scripts/browser_smoke.py
```

Sin `--run-e2e`, PyTest omite los E2E: no acredita los 235 casos completos. Chromium debe instalarse antes. El smoke usa base temporal separada y comprueba escritorio/móvil, ambos temas y teclado. La mutación está acotada a cinco variantes de una regla de volumen; no es un score de toda la app. Ruff C901 pasa con umbral 10, sin los nueve avisos anteriores. No se acredita TDD histórico completo, WCAG integral ni certificación OWASP.

Para integración PostgreSQL, configurar `TEST_DATABASE_URL` **solo contra una base desechable**: las fixtures borran y recrean sus tablas. No usar la base personal ni de producción. Después:

```sh
uv run pytest -q -m integration --junitxml=artifacts/quality/postgres.xml
```

El [workflow de validación](.github/workflows/test.yml) prepara SQLite/PostgreSQL, migraciones, cobertura, E2E, mutación, smoke y artefactos. Los workflows de [compatibilidad](.github/workflows/desktop-compatibility.yml) y [empaquetado nativo](.github/workflows/desktop-native-build.yml) preparan las familias de escritorio. **Actions remoto y acceso del evaluador no están verificados**: la consulta del conector devuelve 404; la suite local no demuestra una ejecución remota correcta.

Los resultados y hashes enlazados mantienen la fecha y el alcance de sus ejecuciones; una edición exclusiva de documentación no implica una nueva validación de los binarios.

## Documentación para continuar

- [agents.md](agents.md): reglas de seguridad, pruebas y entrega coherente en escritorio, Android e iOS.
- [prompt.md](prompt.md): especificación reproducible del producto.
- [SECURITY.md](SECURITY.md): políticas, controles y límites.
- [Validación 1.2.0](docs/VALIDACION_1.2.0.md): estado técnico vigente por plataforma.
- [Documentación TFM](docs/tfm/README.md): materiales y cierre académico pendiente.

Los informes anteriores, como [QA inicial](docs/QA_REPORT.md), [revisión del 15/11](docs/QA_2026-11-15.md) y [deuda 1.1.0](docs/DEUDA_TECNICA_1.1.0.md), se conservan como historia. Sus versiones, cifras y pendientes no sustituyen a la validación 1.2.0. La presentación académica mantiene su alcance anterior; consultar esta ampliación al preparar la defensa.
