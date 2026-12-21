# FitLife

## Idea general del proyecto

FitLife es una aplicación personal en español para organizar entrenamiento,
alimentación y tareas cotidianas desde un mismo lugar. Permite planificar rutinas
y dietas, registrar lo que realmente se ha realizado y consultar la evolución.
La navegación se concentra en **Hoy, Plan, Organización y Ajustes**.

La aplicación comparte una SPA y un backend Python entre navegador, escritorio,
Android e iOS. Las versiones autónomas ejecutan el servidor en el propio
dispositivo y conservan sus datos localmente. **Para instalarla y probarla no
necesitas desplegar nada, contratar alojamiento ni configurar servicios cloud.**

Versión de las fuentes: **[1.8.5](docs/VALIDACION_1.8.5.md)**. Los proveedores de tiempo e IA son opcionales;
las funciones manuales siguen disponibles sin ellos. FitLife es para usuarios
finales: no tiene entrenadores, roles ni panel de administración.

## Stack tecnológico

| Capa | Tecnologías utilizadas |
|---|---|
| Backend | Python **3.14.x**, FastAPI y Uvicorn |
| Validación y configuración | Pydantic 2 y Pydantic Settings |
| Persistencia | SQLAlchemy 2, SQLite local y Alembic para migraciones; compatibilidad con PostgreSQL |
| Frontend SPA | HTML5, CSS3, JavaScript ES6 nativo y Bootstrap servido localmente |
| Seguridad y datos | Argon2, JWT, Cryptography, vault SQLite cifrado y llavero del SO en las apps autónomas |
| Excel | OpenPyXL, validación de libros y cálculos de series/nutrientes en Python |
| Escritorio | pywebview y PyInstaller |
| Android | WebView, Chaquopy e integraciones nativas de documentos y avisos |
| iOS | Toga, Briefcase y WKWebView |
| APIs opcionales | AEMET, IGN CartoCiudad y Groq mediante HTTPS desde Python |
| Pruebas y calidad | PyTest, Playwright, cobertura, Ruff, Bandit, pip-audit y GitHub Actions |

**No requiere Node.js.** Las dependencias se fijan en `uv.lock`; la variante Docker
usa `requirements.txt` con hashes. No hay integración con OpenAI ni Google
Calendar, ni un scheduler APScheduler operativo.

## Cómo instalar y ejecutar el código

### Requisitos

- Git para obtener el repositorio.
- [uv](https://docs.astral.sh/uv/getting-started/installation/) para gestionar
  Python y las dependencias.
- Python **3.14.x**: el proyecto admite `>=3.14,<3.15`. Si falta, instalarlo con
  `uv python install 3.14`.

Comprobar `git --version` y `uv --version`. Los comandos siguientes se ejecutan
desde la raíz del proyecto y no requieren activar manualmente el entorno virtual.

### 1. Obtener e instalar el proyecto

```sh
git clone https://github.com/formmpm01-collab/planificador_fit.git
cd planificador_fit
uv sync --frozen
```

Si el repositorio es privado, necesitas una cuenta con acceso. Si ya lo tienes,
actualiza tu copia conservando tus cambios locales y ejecuta `uv sync --frozen`.
El comando crea `.venv` y utiliza las versiones bloqueadas.

### 2. Probar con datos ficticios: opción recomendada para evaluar

```sh
uv run --frozen python scripts/run_tfm_demo.py
```

Abrir en una **ventana privada** la dirección `http://127.0.0.1:PUERTO` que imprime
el terminal. El puerto se elige automáticamente; no tiene por qué ser 8000.

- Correo ficticio: `demo.tfm@example.com`.
- Contraseña ficticia: `FitLife-TFM-2026!`.

La demo prepara migraciones, una cuenta, rutinas, dieta, entrenamientos, tareas,
compra y agenda en una base temporal independiente. **Ctrl+C** detiene el servidor
y elimina esa demo en un cierre normal. No abre tu base personal. No introducir
datos reales ni reutilizar esa contraseña.

Para comprobar automáticamente su arranque, datos y cierre:

```sh
uv run --frozen python scripts/run_tfm_demo.py --check
```

### Escenario de pruebas con dos meses de actividad

Para evaluar un perfil poblado y generar evidencias en navegador:

```sh
uv run playwright install chromium
uv run python scripts/run_functional_qa.py
```

Crea una base ficticia independiente, 27 entrenamientos, 183 comidas históricas,
rutinas, dietas, tareas, compra y agenda. Imprime la URL y credenciales de prueba;
no abre tu perfil personal. Consulta el [listado de pruebas y sus límites](docs/PRUEBAS_FUNCIONALES_20261213.md).
Esta prueba automatizada necesita Chromium; no requiere Node.js.

### 3. Desarrollo local con persistencia

```sh
uv run --frozen python scripts/configure_local.py
uv run --frozen alembic upgrade head
uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --no-access-log
```

Abrir <http://127.0.0.1:8000>. Crear una cuenta desde la pantalla de acceso.
Swagger está en `/docs` y la comprobación de disponibilidad en `/health/ready`.
Detener con **Ctrl+C**; los registros permanecen para el siguiente arranque.

`configure_local.py` crea `.env` si falta, genera los secretos de ejemplo y
conserva los existentes sin mostrarlos. No sobrescribir ni publicar un `.env`
personal. Este modo usa SQLite de desarrollo **sin vault**: reservarlo para datos
ficticios. Las migraciones siempre se aplican con Alembic.

Si 8000 está ocupado, utiliza `--port 8001` y ajusta `PUBLIC_URL` en tu `.env` a
`http://127.0.0.1:8001`. No es necesario exponer el servidor a Internet para probar.

### 4. Aplicación autónoma de escritorio

```sh
uv sync --frozen --extra desktop --group desktop-build
uv run --frozen python -m app.desktop
```

Abre una ventana nativa, inicia FastAPI en un puerto loopback y conserva los datos
en un vault cifrado fuera del ejecutable. No necesitas escribir una URL. Para
probar sin tocar tu perfil, indicar una **carpeta nueva**:

```sh
uv run --frozen python -m app.desktop --data-dir RUTA_A_CARPETA_DE_PRUEBA
```

| SO | Datos predeterminados | Custodia de claves |
|---|---|---|
| macOS | `~/Library/Application Support/FitLife` | Keychain |
| Windows | `%APPDATA%/FitLife` | DPAPI del usuario |
| Linux | `$XDG_DATA_HOME/FitLife` o `~/.local/share/FitLife` | Secret Service |

Linux necesita un llavero activo, `secret-tool` y las dependencias gráficas de
pywebview de su distribución. No hay alternativa de guardar claves en texto
plano si falla el llavero. La ejecución nativa de Windows/Linux sigue pendiente
de aceptación: el diseño portable no equivale a haber probado todos los SO.

Para construir un ejecutable en el SO de destino:

```sh
uv run --frozen python scripts/build_desktop.py
```

Genera `dist/FitLife.app` en macOS y `dist/FitLife/` en Windows/Linux. Cada SO
requiere su propia compilación; no existe un único ejecutable universal.

## Estructuración del código

El proyecto es un **monolito modular**: separa contratos HTTP, servicios, reglas
de dominio y persistencia. Algunos servicios conocen SQLAlchemy, por lo que no
se presenta como una Clean Architecture estricta.

```text
app/
  api/           # Rutas HTTP, autenticación y dependencias
  schemas/       # Esquemas Pydantic y validación de entradas
  services/      # Casos de uso y reglas de aplicación
  domain/        # Cálculos y reglas independientes de HTTP
  repositories/  # Acceso a datos
  database/      # Modelos, sesiones y vault local
  core/          # Configuración, seguridad y observabilidad
  static/        # JavaScript, CSS, imágenes y Bootstrap local
  templates/     # HTML que sirve FastAPI
  desktop.py     # Lanzador autónomo de escritorio
alembic/         # Migraciones de base de datos
tests/           # Pruebas unitarias, integración, contratos, sistema y E2E
scripts/         # Configuración, demo, pruebas y construcción
android-offline/ # Proyecto nativo Android e integración Python
ios-offline/     # Proyecto nativo iOS e integración Python
mobile-release/  # Herramientas, firma y criterios de aceptación móvil
docs/            # Guías funcionales, seguridad, validaciones y TFM
```

La SPA usa controladores especializados; `app.js` solo la inicia. Los estilos
se organizan por componentes. [Arquitectura frontend](docs/FRONTEND.md).

## Funcionalidades del proyecto

| Área | Qué permite hacer |
|---|---|
| **Hoy** | Ver entrenamiento previsto, alimentación, tareas próximas, hábitos, agenda, progreso semanal y aviso de compra pendiente |
| **Entrenamiento** | Crear/importar rutinas, iniciar una sesión guiada ejercicio a ejercicio, registrar pesos, repeticiones y tiempos por serie, usar descansos con alarma y revisar histórico, peso con ejes/objetivo y gráficos de sesiones y volumen de los últimos 28 días |
| **Nutrición** | Crear/importar dietas semanales, gestionar alimentos y objetivos, registrar comidas con cantidades reales y consultar calorías, macros e histórico |
| **Organización diaria** | Vista conjunta por fechas de tareas, recordatorios y eventos; acceso a vencidas/sin fecha, calendario mensual y lista/tablero |
| **Tareas** | Crear, editar, priorizar y completar tareas en lista o tablero Kanban, con arrastre y alternativa mediante selector |
| **Compra** | Organizar artículos por supermercado, marcar compras, consultar histórico, descargar la lista y crear recordatorios |
| **Agenda y recordatorios** | Gestionar eventos puntuales, recurrentes y de día completo, vista mensual y próximos pendientes según la zona horaria |
| **Hábitos y metas** | Definir hábitos, días de práctica, objetivos de entrenamiento, alimentación y peso; consultar cifras y gráficos |
| **Reutilización** | Guardar favoritos, repetir comidas con confirmación y copiar planificación semanal |
| **Cuenta y datos** | Cambiar contraseña, gestionar recuperación local, exportar/restaurar copias cifradas, consultar una instantánea offline opcional y borrar la cuenta |
| **Tiempo opcional** | Elegir municipio español, consultar AEMET desde la cabecera y desplegar cinco días; ubicación mediante IGN solo con permiso explícito |
| **IA opcional** | Formular preguntas generales a Groq con consentimiento, respuestas cifradas y límite de **tres respuestas totales por cuenta e instalación**, sin renovación diaria |

En móvil se utiliza barra inferior; en escritorio se conserva el lateral. Hay
modo claro/oscuro, formularios adaptables y alternativas por teclado. Los colores
siempre se acompañan de cifras o etiquetas.

Los planes no cuentan como actividad realizada: el entrenamiento se registra al
finalizar y las comidas de una dieta se confirman con sus cantidades reales.
Los recordatorios y el audio requieren la app abierta; no se promete ejecución
con el navegador cerrado. Cada instalación autónoma conserva datos independientes:
no existe sincronización automática entre dispositivos.

### Excel y escenarios de prueba

Desde Plan se pueden descargar plantillas, rellenarlas y previsualizar su
importación antes de confirmar. Se validan los libros completos; se rechazan
macros VBA y fórmulas en las entradas. Los libros de sesiones conservan las
series individuales y sus valores pendientes; el volumen se calcula en Python.

El [paquete de cinco perfiles ficticios](outputs/pruebas-fitlife-20261125/LEEME.md)
incluye rutinas, dietas, Excel, copias cifradas y guiones con resultados esperados.
El ZIP de distribución se genera desde esas muestras, sin mantener una segunda
copia en Git:

```sh
uv run python scripts/package_samples.py
```

Se guarda en `artifacts/FitLife-Pruebas-5-Usuarios-20261125.zip`, junto a su SHA-256.
No crea cuentas en tu instalación automáticamente. El Excel de organización es una referencia
manual, no un formato importable. Las fechas son fijas y los nutrientes estimados.

### Configurar la IA opcional

En **Hoy → Abrir asistente → Conectar o gestionar Groq**, introducir una clave de
un proyecto Groq Free, la contraseña actual de FitLife y confirmar el plan.
No compartir la clave ni incluir datos personales o de salud en las preguntas.
Groq es el proveedor; no es Grok de xAI. Modelo integrado: `openai/gpt-oss-20b`
a través de Groq, cuya disponibilidad y cuotas externas pueden cambiar.

Una clave de servidor puede configurarse con `GROQ_API_KEY` y
`GROQ_FREE_PLAN_CONFIRMED=true`. En ese caso se usa la conexión compartida sin
pedir claves a cada usuario. **Nunca empaquetar esa clave en Android/iOS.** El
contador se guarda en la base, no en el navegador; cambiar la clave o reiniciar
no lo restablece. La cuota gratuita del proveedor es adicional y compartida.
FitLife no verifica automáticamente facturación ni garantiza disponibilidad.

Sin credenciales o Internet, los módulos manuales siguen funcionando.
[Integraciones, privacidad y límites](docs/INTEGRACIONES_EXTERNAS.md).

## Seguridad, pruebas y validación

Las cuentas están aisladas, las contraseñas se guardan como hashes Argon2 y las
sesiones usan JWT con renovación revocable. Cambiar la contraseña revoca sesiones.
En modo autónomo puede generarse un código de recuperación de un solo uso, que
debe conservarse fuera del dispositivo. La recuperación por email requiere un
servidor de correo configurado; no se anuncia disponible si falta.

Las copias `.fitlife` están cifradas y excluyen credenciales y sesiones. No guardar
secretos, datos sanitarios ni volcados de base en logs o Git. Los controles se
inspiran en OWASP ASVS/MASVS; no constituyen una certificación. [SECURITY.md](SECURITY.md).

Con las dependencias instaladas:

```sh
uv run --frozen playwright install --with-deps chromium
uv run --frozen ruff check app tests scripts
uv run --frozen ruff check --select C901,B006,B012,B018,B904,C4 app
uv run --frozen bandit -q -r app -x app/static
uv run --frozen pip-audit
uv run --frozen pytest -q --run-e2e --cov=app --cov-fail-under=80
uv run --frozen python scripts/browser_smoke.py
uv run --frozen python scripts/mutation_training.py
```

Sin `--run-e2e` se omiten los casos de navegador/sistema. La mutación solo cubre
cinco variantes de una regla de volumen, no toda la aplicación. PostgreSQL se
prueba mediante `TEST_DATABASE_URL` en una base **desechable**: las fixtures borran
sus tablas. Los resultados locales no demuestran que GitHub Actions haya pasado.

[Instalación limpia y comprobaciones de 1.7.7](docs/VALIDACION_1.7.7.md).
Los informes históricos conservan su versión y fecha; no identifican los
binarios actuales ni acreditan dispositivos físicos.

## Documentación del proyecto y TFM

- [Guía funcional](docs/FUNCIONALIDADES.md).
- [Reglas para contribuir](agents.md) y [especificación reproducible](prompt.md).
- [Documentación del TFM](docs/tfm/README.md): memoria, arquitectura, decisiones,
  uso de IA y evidencias.
- [Presentación académica](docs/tfm/presentacion/FitLife_TFM_Defensa_2026.pptx) y
  [guía de defensa](docs/tfm/presentacion/GUIA_PRESENTACION.md).
- [Entrega académica pendiente](docs/tfm/ENTREGA.md): vídeo propio, acceso del
  evaluador y formulario del campus; no confundir preparación con entrega.

## Proyectos para iOS y Android

**También hemos desarrollado proyectos nativos para iOS y Android**, que
reutilizan el backend Python y la interfaz de FitLife y funcionan con datos
locales sin necesitar un despliegue web.

- **Android:** proyecto en `android-offline/`, WebView con Python integrado y APK
  privado firmado. [Instalación, compilación y límites](android-offline/README.md).
  Las actualizaciones deben conservar firma e identificador y hacerse sin borrar
  los datos. La aceptación en teléfono físico sigue pendiente.
- **iOS:** proyecto en `ios-offline/`, construido con Toga/Briefcase y WKWebView.
  [Compilación y estado](ios-offline/README.md). Hay compilación para simulador;
  un iPhone requiere certificados, perfil y firma válidos. **No se entrega un
  IPA instalable sin esa firma ni se presenta el simulador como un dispositivo físico.**

Los paquetes se construyen desde las mismas fuentes; no incluyen claves de
proveedores ni datos de usuarios. [Criterios de entrega móvil](mobile-release/README.md).
