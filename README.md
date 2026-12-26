# FitLife

FitLife permite planificar entrenamientos y comidas, registrar lo que haces y organizar tareas, hábitos y citas.
En **Hoy** tienes el resumen diario. Desde **Plan** puedes entrenar y consultar tu evolución. **Organización**
reúne la agenda y la compra. En **Ajustes** gestionas la cuenta y tus datos.

## Abrir FitLife

**1. Abre la carpeta del proyecto.** Descarga el ZIP desde **Code → Download ZIP** en GitHub y descomprímelo.
Si ya tienes el repositorio, usa tu copia. Abre Terminal en macOS o Linux, o PowerShell en Windows,
en la carpeta donde están `iniciar.py`, `pyproject.toml` y `uv.lock`.

**2. Instala [uv](https://docs.astral.sh/uv/getting-started/installation/) si aún no lo tienes.**
Si `uv --version` devuelve una versión, pasa directamente al paso 3.

| Sistema | Instalación de uv |
|---|---|
| macOS con Homebrew | `brew install uv` |
| macOS sin Homebrew o Linux | Usa el instalador oficial que aparece a continuación. |
| Windows con PowerShell | `winget install --id=astral-sh.uv -e` |

En **macOS sin Homebrew o Linux** ejecuta este comando una sola vez.

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Tras instalarlo, cierra y vuelve a abrir la terminal en la misma carpeta.
Si macOS muestra `zsh: command not found: uv` tras usar el instalador oficial,
ejecuta `source "$HOME/.local/bin/env"` en esa ventana y vuelve a comprobar `uv --version`.

**3. Ejecuta el mismo comando en los tres sistemas.**

```sh
uv run --frozen --no-dev python iniciar.py
```

El primer arranque requiere Internet para descargar Python 3.14 y las dependencias que falten.
Cuando aparezca **FitLife** seguido de una dirección, la aplicación ya está en marcha.
**Deja la terminal abierta y entra desde el navegador.** Si la pestaña no se abre sola, copia
la dirección completa que empieza por `http://127.0.0.1:` en la barra del navegador.
El número del final puede cambiar cada vez que arrancas.

**4. Elige cómo entrar.**

| Para qué | Qué hacer en la pantalla de acceso |
|---|---|
| Explorar **Alex TFM** | Introduce `alex.tfm@example.com` y la contraseña que te habrá facilitado el autor en privado. Pulsa **Entrar en FitLife**. |
| Empezar con una cuenta vacía | Pulsa **Crear una cuenta**, indica nombre, correo y una contraseña de 12 caracteres o más y pulsa **Crear mi cuenta**. |
| Cambiar de perfil | Pulsa **Cerrar sesión** y entra en otra cuenta o crea una con un correo distinto. En móvil está en **Ajustes → Mi cuenta**. |

La primera entrada de Alex prepara un historial ficticio de casi diez semanas y adapta las fechas al día de acceso.
En **Plan → Rutinas** puedes elegir el día y comenzar una sesión. En **Plan → Historial** verás los registros y
el resumen de los últimos 28 días. Cada cuenta conserva sus propios datos.

**Para cerrar**, pulsa **Ctrl+C** en la terminal. **Para volver a entrar**, repite el paso 3 en la misma carpeta.
Los cambios se conservan en `.cache/fitlife-local/` de esa copia, aunque cambie el puerto.
La web local utiliza SQLite de desarrollo para datos ficticios. El perfil de Alex se incluye únicamente en este arranque.
Las aplicaciones autónomas tienen almacenamiento propio. Groq y el tiempo son opcionales.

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

Las dependencias se fijan en `uv.lock`. Docker usa `requirements.txt` con hashes. La interfaz se sirve sin Node.js.

## Estructuración del código

El proyecto es un **monolito modular** que separa contratos HTTP, servicios, reglas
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
iniciar.py       # Arranque local de FitLife en el navegador
scripts/         # Perfil ficticio, configuración y construcción
android-offline/ # Proyecto nativo Android e integración Python
ios-offline/     # Proyecto nativo iOS e integración Python
mobile-release/  # Herramientas, firma y criterios de aceptación móvil
docs/            # Guías funcionales, seguridad, validaciones y TFM
```

La SPA usa controladores especializados. `app.js` solo la inicia. Los estilos
se organizan por componentes. [Arquitectura frontend](docs/FRONTEND.md).

## Funcionalidades del proyecto

| Área | Qué permite hacer |
|---|---|
| **Hoy** | Ver entrenamiento previsto, alimentación, tareas próximas, hábitos, agenda, progreso semanal y aviso de compra pendiente |
| **Entrenamiento** | Abrir Plan en Evolución, consultar el peso y los gráficos de sesiones y volumen de los últimos 28 días, crear o importar rutinas, seguir sesiones guiadas con descansos y registrar pesos, repeticiones y tiempos por serie |
| **Nutrición** | Crear/importar dietas semanales, gestionar alimentos y objetivos, registrar comidas con cantidades reales y consultar calorías, macros e histórico |
| **Organización diaria** | Abrir Mi día para ver tareas, recordatorios y eventos por fecha, consultar pendientes vencidos o sin fecha y acceder al calendario mensual o a la lista y el tablero de tareas |
| **Tareas** | Crear, editar, priorizar y completar tareas en lista o tablero Kanban, con arrastre y alternativa mediante selector |
| **Compra** | Organizar artículos por supermercado, marcar compras, consultar histórico, descargar la lista y crear recordatorios |
| **Agenda y recordatorios** | Gestionar eventos puntuales, recurrentes y de día completo, vista mensual y próximos pendientes según la zona horaria |
| **Hábitos y metas** | Definir hábitos, días de práctica, objetivos de entrenamiento, alimentación y peso; consultar cifras y gráficos |
| **Reutilización** | Guardar favoritos, repetir comidas con confirmación y copiar planificación semanal |
| **Cuenta y datos** | Cambiar contraseña, gestionar recuperación local, exportar/restaurar copias cifradas, consultar una instantánea offline opcional y borrar la cuenta |
| **Tiempo opcional** | Elegir municipio español, consultar AEMET desde la cabecera y desplegar cinco días; ubicación mediante IGN solo con permiso explícito |
| **IA opcional** | Formular preguntas generales a Groq con consentimiento, respuestas cifradas y límite de **tres respuestas totales por cuenta e instalación**, sin renovación diaria |

La navegación se sitúa abajo en móvil y en el lateral en escritorio. Hay
temas claro y oscuro, formularios adaptables y alternativas por teclado. Los colores
siempre se acompañan de cifras o etiquetas.

Los planes no cuentan como actividad realizada: el entrenamiento se registra al
finalizar y las comidas de una dieta se confirman con sus cantidades reales.
Los avisos web y el audio de descansos requieren la app abierta. Android puede
entregar avisos del sistema para recordatorios ya programados si el usuario
concede el permiso correspondiente. Cada instalación autónoma conserva sus
propios datos. Para trasladarlos se puede usar una copia portable cifrada.


### Plantillas de Excel

Abre **Plan → Entrenamiento → Rutinas** o **Plan → Nutrición → Plan semanal**. Despliega
**Importar o descargar Excel** y pulsa **Descargar plantilla**. Guarda el archivo `.xlsx`,
rellénalo y elige **Subir Excel** para revisarlo antes de confirmar. En entrenamiento también
puedes descargar la plantilla de series desde el cuadro de importación.

Los libros se validan completos. FitLife rechaza macros VBA y fórmulas en las entradas.
Conserva las series pendientes y calcula el volumen con los pesos y repeticiones realizados.

### Por qué usamos Groq para el asistente opcional

El asistente ayuda a resolver dudas generales como «¿Cómo puedo organizar mejor mi semana?».
Elegimos **Groq** porque su API permite consultar el modelo `openai/gpt-oss-20b` desde Python
sin descargar el modelo en cada ordenador o móvil. Así, la misma integración sirve para las
tres plataformas y la clave se gestiona en el servidor de FitLife. El resto de la aplicación
funciona sin configurar el asistente, incluso si el proveedor deja de estar disponible.

Antes de enviar cada pregunta, FitLife pide tu consentimiento. Envía a Groq el texto que escribes
y una instrucción general en español. Tu perfil, agenda, comidas y entrenamientos quedan fuera de
la petición. El asistente tampoco puede modificar tus registros. Evita incluir datos personales
o de salud en el mensaje.

Para activarlo, crea una clave en [Groq Console](https://console.groq.com/keys) y abre
**Hoy → Abrir asistente → Conectar o gestionar Groq**. Introduce la clave y tu contraseña actual
de FitLife. Confirma el plan gratuito solo si corresponde y pulsa **Guardar clave**.
FitLife limita el uso a **tres respuestas en total por cuenta e instalación**. Los límites de
Groq son independientes. [Configuración y privacidad](docs/INTEGRACIONES_EXTERNAS.md).

## Seguridad y almacenamiento

Las instalaciones autónomas cifran la base local y protegen las claves con el almacén del sistema.
Las copias `.fitlife` excluyen credenciales y sesiones. El perfil de evaluación contiene únicamente
datos ficticios cifrados. La contraseña se facilita por separado. [Política de seguridad](SECURITY.md).

### GitHub Actions

Los resultados de [FitLife validation](https://github.com/formmpm01-collab/planificador_fit/actions/workflows/test.yml)
y [Desktop compatibility](https://github.com/formmpm01-collab/planificador_fit/actions/workflows/desktop-compatibility.yml)
están disponibles para quienes tengan acceso al repositorio. La segunda comprobación cubre Python y SQLite en
Ubuntu, Windows y macOS. El uso de FitLife es independiente de estas ejecuciones.

## Documentación del proyecto y TFM

- [Memoria, requisitos técnicos y decisiones del proyecto](docs/tfm/README.md)
- [Guía funcional](docs/FUNCIONALIDADES.md) y [arquitectura del frontend](docs/FRONTEND.md)
- [Desarrollo local, compilación y mantenimiento](docs/DESARROLLO_LOCAL.md)
- [Reglas para contribuir](agents.md) y [especificación](prompt.md)

## Paquetes de escritorio, Android e iOS

La [versión 1.8.6](docs/VALIDACION_1.8.6.md) comparte la interfaz y el servidor de FitLife.

| Plataforma | Paquete y alcance |
|---|---|
| macOS | `dist/FitLife.app`. Ejecutable generado localmente. [Compilación](docs/DESARROLLO_LOCAL.md#aplicación-autónoma-de-escritorio). |
| Android | APK y AAB firmados, código 35. [Instalación](android-offline/README.md). |
| iOS | Aplicación para simulador. Instalar en un iPhone requiere perfil de aprovisionamiento y firma válidos. [Guía de iOS](ios-offline/README.md). |

Los binarios se generan fuera de Git. La [guía de entrega móvil](mobile-release/README.md)
distingue las comprobaciones en emulador y simulador de la aceptación en dispositivos físicos.
