# FitLife en Render Free y Supabase Free

Preparación del repositorio: 1.7.7, 12/12/2026. Estos archivos no crean servicios,
no transfieren datos ni prueban credenciales reales. El despliegue cloud sigue
pendiente de configurar las cuentas y verificar la URL publicada.

## Arquitectura y coste

```text
Navegador de escritorio / móvil
              │ HTTPS, mismo origen para SPA y API
              ▼
      Render Free: Docker
      Python 3.14 + FastAPI + Uvicorn
              │ PostgreSQL con TLS
              ▼
      Supabase Free: PostgreSQL

Render ── HTTPS ──► Groq, solo tras consentimiento
```

No se necesita Node.js, Supabase Auth ni un frontend en otro alojamiento. La
aplicación conserva su autenticación y aislamiento por cuenta. GitHub guarda el
código y ejecuta CI; Render lo construye desde el repositorio autorizado.

Usar exclusivamente planes Free y revisar las cuotas en cada panel. No comprar
dominio: utilizar el subdominio `onrender.com`. No activar ampliaciones ni planes
de pago para evitar pausas. Render Free se duerme tras 15 minutos sin tráfico;
el arranque puede tardar aproximadamente un minuto. Supabase Free ofrece 500 MB
de base de datos y puede pausarse tras una semana de inactividad. Son límites
reales: no se garantiza disponibilidad continua ni gratuidad indefinida. Render
no recomienda su plan gratuito para producción comercial.

## 1. Preparar GitHub

1. Revisar los cambios locales, especialmente `.dockerignore`, `render.yaml`,
   `app/deploy.py`, el asistente y las pruebas. No subir `.env`, `.private/`,
   bases locales, claves de firma ni binarios con datos personales.
2. Hacer commit y push a la rama que se quiera publicar.
3. Esperar a que GitHub Actions termine correctamente. La validación local no
   sustituye la ejecución remota.

La imagen utiliza `requirements.txt` con hashes. `.dockerignore` permite solo
los archivos necesarios para construirla. Docker no está instalado en el equipo
de preparación: la construcción Linux de la imagen deberá validarse en Render
o en un equipo con Docker antes de aceptar el despliegue.

## 2. Crear Supabase

1. Crear una cuenta y un proyecto **Free** en una región europea; elegir una
   contraseña de base de datos aleatoria y conservarla en un gestor de claves.
2. Usar conexión PostgreSQL directa desde el backend. Desactivar la **Data API**
   del proyecto si no se necesita; los permisos de FitLife no equivalen a las
   políticas RLS de Supabase Auth. No dejar tablas personales expuestas a roles
   `anon`/`authenticated` mediante APIs que esta aplicación no utiliza.
3. En **Connect → Session pooler**, copiar el URI del puerto `5432`, compatible
   con IPv4. No elegir Transaction pooler `6543` para esta configuración.
4. Cambiar únicamente el prefijo del URI a `postgresql+psycopg://` para SQLAlchemy
   y añadir TLS. Ejemplo esquemático, nunca copiar literalmente:

   ```dotenv
   DATABASE_URL=postgresql+psycopg://postgres.REFERENCIA:CONTRASENA_CODIFICADA@HOST_DEL_PANEL:5432/postgres?sslmode=require
   ```

   Copiar usuario y host exactos del panel. Codificar los caracteres especiales
   de la contraseña como componentes de URL, sin codificar todo el URI. No usar
   la clave pública de Supabase ni `service_role` como contraseña PostgreSQL.
   `sslmode=require` cifra el transporte; para verificación de identidad del
   servidor, configurar `verify-full` y la CA que indique Supabase para esa
   conexión. No desactivar la verificación para resolver errores de certificado.

La base debe ser nueva o estar respaldada y ser exclusiva de FitLife. No ejecutar
las fixtures de tests sobre ella: `TEST_DATABASE_URL` es solo para una base
**desechable** y elimina tablas.

## 3. Crear la clave compartida de Groq

**Groq es el proveedor integrado; no es Grok de xAI.** Solo quien administra el
alojamiento necesita una cuenta Groq; los usuarios de FitLife no necesitan una
cuenta ni una clave del proveedor.

1. Entrar en <https://console.groq.com/keys> y crear una clave de un proyecto del
   **plan Free**, destinado a FitLife. No activar facturación ni cambiar de plan.
2. Revisar los límites vigentes de la organización en la consola. La clave no
   crea una cuota gratuita nueva para cada usuario.
3. Guardar la clave exclusivamente en el secreto `GROQ_API_KEY` de Render.
4. Establecer `GROQ_FREE_PLAN_CONFIRMED=true` solo después de comprobar el plan.
   Es una declaración de configuración, no una consulta automática a facturación.
   FitLife no puede garantizar coste cero si se suministra una clave de pago.

La versión 1.7.7 usa `openai/gpt-oss-20b` a través de Groq, incluido en su tabla
Free en la fecha de revisión. No utiliza una clave ni una llamada a OpenAI.
Comprobar disponibilidad y condiciones en la consola antes del primer uso real.

### Tres respuestas totales por usuario

- La cuota es **tres respuestas totales por cuenta y base de datos**, sin
  renovación diaria. El contador está en PostgreSQL y sobrevive a reinicios o
  despliegues de Render.
- La reserva es atómica; dos peticiones concurrentes no superan el límite. Un
  reintento de una respuesta ya completada con el mismo UUID y texto no consume
  otra respuesta ni llama otra vez al proveedor.
- Los fallos conocidos del proveedor liberan la reserva. Si el proceso cae
  después de reservar y el resultado es incierto, una consulta puede quedar
  pendiente; no se libera automáticamente ni se reenvía a ciegas.
- Las cuentas existentes con más de tres usos conservan su contador y sus
  respuestas anteriores; quedan sin saldo, nunca con saldo negativo.
- Si hay una clave compartida confirmada, tiene prioridad y la interfaz oculta
  la configuración personal. La clave compartida no se copia en las filas de
  los usuarios, no se devuelve al navegador y no se incluye en el APK/IPA.
- Las respuestas están cifradas con `ENCRYPTION_KEY`. El texto de la pregunta no
  se guarda en claro, solo una huella para idempotencia. Se conservan límites de
  1.000 caracteres de pregunta y 10.000 de respuesta; no se envían planes,
  registros ni datos del perfil al proveedor.
- El límite de tres no evita que alguien registre varias cuentas. Para un piloto
  privado, restringir el acceso/registro antes de abrirlo a terceros. La versión
  actual no incorpora una lista de correos autorizados.

## 4. Generar los secretos de FitLife

Desde el proyecto, generar por separado y guardar en un gestor de contraseñas:

```sh
.venv/bin/python -c "import secrets; print(secrets.token_urlsafe(48))"
.venv/bin/python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

El primer resultado es `SECRET_KEY`; el segundo, `ENCRYPTION_KEY`. No enviarlos
por chats ni guardarlos en Git. Conservarlos entre despliegues. Cambiar
`ENCRYPTION_KEY` sin migrar los datos impide descifrar las respuestas y claves
personales existentes. Guardar una copia segura separada de la base de datos.

## 5. Crear Render

Crear una cuenta Render y autorizar únicamente el repositorio necesario.

Opción recomendada: **New → Blueprint**, seleccionar el repositorio y la rama;
Render leerá `render.yaml`. Revisar que crea **un Web Service Free**, no una base
de datos ni un servicio de pago. La región preparada es Frankfurt.

También se puede crear manualmente en **New → Web Service** con:

| Campo | Valor |
|---|---|
| Runtime | Docker |
| Dockerfile | `./Dockerfile` |
| Contexto | raíz del repositorio |
| Plan | Free |
| Docker Command | `python -m app.deploy` |
| Health Check Path | `/health/ready` |
| Despliegue automático | después de pasar CI, o manual inicialmente |

No configurar una tarea pre-deploy de pago. `app.deploy` ejecuta las migraciones
al arrancar y después inicia un único worker Uvicorn. Si falla configuración o
migración, no empieza a servir peticiones ni imprime la excepción con secretos.
No escalar este arranque a varios servicios paralelos sin separar y coordinar
las migraciones. Los cambios futuros de esquema deberán ser compatibles con la
versión anterior durante un despliegue y tener una copia previa.

En **Environment**, configurar:

| Variable | Valor |
|---|---|
| `APP_ENV` | `production` |
| `DATABASE_URL` | URI PostgreSQL de Supabase con TLS |
| `PUBLIC_URL` | URL HTTPS exacta asignada por Render, sin ruta |
| `COOKIE_SECURE` | `true` |
| `SECRET_KEY` | primer secreto generado |
| `ENCRYPTION_KEY` | clave Fernet generada |
| `PORT` | `8000` |
| `EXTERNAL_WEATHER_ENABLED` | `true`, o `false` para desactivar el tiempo |
| `GROQ_API_KEY` | clave privada de Groq Free |
| `GROQ_FREE_PLAN_CONFIRMED` | `true`, solo tras comprobar el plan |

Si Render añade un sufijo al nombre del servicio, copiar la URL real en
`PUBLIC_URL`. Si todavía no se conoce al crear el Blueprint, corregirla en
Environment y volver a desplegar antes de probar cookies y acceso. No usar
`localhost`, una URL de Supabase ni un comodín. El dominio propio es opcional y
su compra no forma parte del plan gratuito.

## 6. Primer despliegue y aceptación

1. Desplegar desde la rama con CI correcto. La configuración de producción exige
   PostgreSQL, HTTPS, cookies seguras y una clave Fernet válida.
2. Revisar el resultado del build y `/health/ready`. Los logs de la aplicación
   no deben incluir secretos, consultas SQL con datos ni cuerpos de peticiones.
3. Crear dos cuentas ficticias; probar acceso, cierre de sesión, aislamiento,
   tareas, rutinas, entrenamiento, dieta, Excel, compra, temas y navegador móvil.
4. Con una pregunta general sin datos personales y consentimiento, verificar que
   el asistente funciona sin solicitar clave al usuario y el saldo pasa de 3 a 2.
   Esta comprobación real usa la cuota gratuita de Groq. Las pruebas CI usan
   proveedores simulados, nunca claves reales.
5. En una cuenta de prueba, completar tres respuestas; la cuarta debe devolver
   429. Verificar que la otra cuenta conserva su propio saldo.
6. Reiniciar/re desplegar el servicio y comprobar datos y cuota. No cambiar
   `ENCRYPTION_KEY` ni recrear la base de datos para resolver un fallo de arranque.
7. Solo después, trasladar datos mediante una copia compatible validada, sin
   sobrescribir cuentas ni subir la SQLite de desarrollo como si fuera PostgreSQL.

## 7. Recuperación, privacidad y copias antes de abrir a terceros

Render Free bloquea SMTP en los puertos 25, 465 y 587. La integración SMTP actual
no resuelve por sí sola el correo en este plan. **La recuperación por email
mediante un proveedor por API HTTPS queda pendiente**; no anunciarla operativa
hasta implementarla y probarla con el remitente real. No devolver tokens de
recuperación en producción ni usar una consola pública para revelarlos.

La web utiliza login y aislamiento por cuenta, pero su URL y el registro no son
privados automáticamente. Para un piloto cerrado, falta restringir el registro
mediante invitación/lista de acceso o un control externo que proteja también la
API. No atribuir esa protección al repositorio privado de GitHub.

Exportar PostgreSQL regularmente fuera de Supabase Free y cifrar las copias antes
de almacenarlas; probar su restauración en otra base desechable. Guardar los
secretos de aplicación por separado. Las copias portables `.fitlife` excluyen
credenciales y cuota del asistente: no sustituyen una copia completa PostgreSQL
para recuperación del servidor. No poner volcados ni contraseñas en artefactos
públicos de GitHub Actions.

## 8. Android, iOS y escritorio

El cambio de cuota y la interfaz comparten fuentes en las tres plataformas; sus
paquetes 1.7.7 deben reconstruirse y validarse por separado. **Nunca empaquetar
`GROQ_API_KEY` en los binarios.** La clave compartida pertenece al servicio web.
Las instalaciones autónomas conservan datos locales y pueden usar una clave
personal; no se conectan automáticamente a Render ni comparten contador con él.
Una app móvil sincronizada con la web requiere otro cambio de arquitectura.
No convertir una app de simulador en un supuesto IPA instalable.

## Referencias oficiales

- Render Free: <https://render.com/docs/free>.
- Docker: <https://render.com/docs/docker>.
- Blueprint: <https://render.com/docs/blueprint-spec>.
- PostgreSQL/Supabase: <https://supabase.com/docs/guides/database/connecting-to-postgres>.
- Planes: <https://supabase.com/pricing>.
- Copias: <https://supabase.com/docs/guides/platform/backups>.
- Groq Free y límites compartidos: <https://console.groq.com/docs/rate-limits>.
- Modelos Groq: <https://console.groq.com/docs/models>.
