# Servicios externos opcionales — FitLife 1.3.1

Revisión: 07/12/2026. La gestión personal funciona sin proveedores. Las nuevas consultas requieren Internet y se realizan desde Python, también en las apps autónomas. Después de elegir municipio, abrir Hoy consulta su previsión; la IA siempre necesita consentimiento de envío.

## Tiempo AEMET y ubicación opcional (1.3.0)

Al registrarse se ofrece elegir municipio, mediante búsqueda manual o un botón que pide permiso de ubicación al SO. Rechazar el permiso permite continuar con la búsqueda manual o sin municipio. La tarjeta permanece arriba de Hoy: si no hay selección invita a elegirla; si hay, consulta automáticamente la previsión. Permite cambiar o quitar el municipio. No requiere clave AEMET ni facturación.

El catálogo local contiene 8.124 municipios y 52 provincias, obtenido del selector público de AEMET. El navegador no envía búsquedas a terceros. `GET /api/weather/municipalities?q=...` es público, limitado a 20 resultados. `POST /api/weather/locate` admite únicamente coordenadas finitas y consulta el destino fijo HTTPS de IGN CartoCiudad. Redondea a dos decimales antes de enviar (~1 km); descarta dirección y coordenadas devueltas. Nunca se persiste ni registra GPS. Este uso es voluntario y requiere Internet; la búsqueda manual evita compartir coordenadas.

`GET /api/weather/location` y `PUT /api/weather/location` están aislados por cuenta. El PUT exige `If-Match` y conserva auditoría; códigos desconocidos se rechazan. El alta acepta un código conocido opcional. `GET /api/weather` usa el municipio propio guardado. Se conserva compatibilidad con los seis alias antiguos `?city=madrid` etc. Sin elección devuelve 409; no inventa una ubicación.

Python obtiene XML públicos de destinos fijos AEMET: `https://www.aemet.es/xml/municipios/localidad_{codigo}.xml` y `https://www.aemet.es/xml/municipios_h/localidad_h_{codigo}.xml`. TLS validado, sin proxies de entorno ni redirecciones, timeout cinco segundos y máximo 512 KiB por XML. IGN usa `https://www.cartociudad.es/geocoder/api/geocoder/reverseGeocode`, máximo 64 KiB, TLS con certifi. Los XML se analizan con defusedxml, rechazando DTD/entidades, IDs ajenos, fechas y valores inválidos. Las llamadas no mantienen abierta la transacción SQL.

La respuesta contiene municipio, zona, `issued_at` de AEMET, `retrieved_at` UTC, `forecast_at` opcional y hasta siete días y doce horas. La tarjeta compacta ocupa menos de 190 px cerrada en los tamaños probados; «Ver previsión» despliega cinco días. La temperatura horaria es **predicción**, nunca observación actual; sin horario válido se muestra máxima prevista. El día se calcula en la zona del municipio (Canarias: Atlantic/Canary). La probabilidad diaria usa el máximo de los periodos disponibles y no se presenta como lluvia instantánea. Si el horario no está disponible se conserva la previsión diaria. Un fallo completo devuelve 503 sanitizado sin bloquear Hoy.

Caché por proceso, máximo 64 municipios y 30 minutos, invalidada al cambiar el día local; conserva fecha de elaboración. No cachear la API en el navegador ni incluirla en snapshots offline. `EXTERNAL_WEATHER_ENABLED=false` evita consultar AEMET. Solo se transmite el código público del municipio a AEMET; el proveedor ve la IP de salida. No se transmiten registros de salud.

Fuentes oficiales: [predicción municipal y XML AEMET](https://www.aemet.es/es/eltiempo/prediccion/municipios?p=28), [condiciones de reutilización](https://www.aemet.es/es/nota_legal), [servicios IGN CartoCiudad](https://www.cartociudad.es/web/portal/directorio-de-servicios/geoprocesamiento). La interfaz muestra «Fuente: AEMET», fecha de elaboración y enlace. No implica aval de AEMET ni garantía meteorológica. Catálogo y stickers se empaquetan localmente para escritorio, Android e iOS.

## Cinco respuestas de IA por cuenta

El usuario eligió mantener coste cero con una alternativa a Google. Las [condiciones de Google](https://aistudio.google.com/docs/terms) exigen servicios de pago para clientes de su API ofrecidos a usuarios en el EEE. Se integra **Groq**, utilizando un proyecto del plan gratuito y el modelo `qwen/qwen3.8-27b`, disponible en sus [límites documentados](https://console.groq.com/docs/rate-limits) en la fecha de revisión. Disponibilidad y condiciones pueden cambiar.

Configuración personal, válida en escritorio, Android e iOS:

1. Crear una clave en [Groq Console](https://console.groq.com/keys), manteniendo el proyecto gratuito y sin activar facturación.
2. En Hoy → Asistente FitLife → Conectar o gestionar Groq, introducir clave, contraseña actual de FitLife y confirmación de plan gratuito.
3. Escribir una pregunta general de 3 a 1.000 caracteres y aceptar expresamente su envío. La interfaz muestra respuestas guardadas y cuota restante.

Una instalación de servidor puede usar `GROQ_API_KEY` junto con `GROQ_FREE_PLAN_CONFIRMED=true`. Una clave personal tiene preferencia. Retirarla permite volver a una clave del servidor si existe. Dejar ambas opciones vacías mantiene el asistente desactivado. No empaquetar `.env` ni claves en instaladores ni pegarlas en chats.

FitLife no habilita pagos, pero tampoco puede comprobar si el propietario ha cambiado su proyecto a un plan de pago. La cuota gratuita externa es independiente y compartida entre usuarios de una misma clave. No se garantiza gratuidad perpetua ni disponibilidad ilimitada.

### Contratos y datos enviados

| Ruta | Función |
|---|---|
| `GET /api/assistant/status` | Disponibilidad, proveedor, modelo, límite, restantes y respuestas propias |
| `PUT /api/assistant/key` | Guardar clave cifrada; contraseña actual y confirmación de plan gratuito obligatorias |
| `DELETE /api/assistant/key` | Retirar clave personal con contraseña actual |
| `POST /api/assistant/questions` | Pregunta y consentimiento; cabecera UUID `Idempotency-Key` obligatoria |

Se llama a `https://api.groq.com/openai/v1/chat/completions`: es el protocolo compatible de **Groq**, no una llamada al servicio OpenAI. Usa HTTPS validado, sin redirecciones ni proxies de entorno, timeout de 20 segundos, respuesta máxima 64 KiB y salida máxima 1.024 tokens. No necesita instalar un SDK de IA ni cambiar la CSP del navegador.

El cuerpo contiene únicamente una instrucción general y la pregunta escrita. No adjunta perfil, rutinas, dieta, agenda o registros. No ofrece herramientas para escribir en FitLife. No diagnostica ni sustituye atención profesional. La respuesta se representa como texto escapado, sin ejecutar HTML o código generado.

No introducir datos personales o de salud. La pregunta sale del dispositivo hacia un tercero. Revisar [tratamiento de datos de Groq](https://console.groq.com/docs/your-data): existen excepciones de conservación para seguridad y fiabilidad; no equivale a procesamiento exclusivamente local.

### Cuota, reintentos y límites conocidos

Cinco respuestas totales por cuenta **en esta instalación**, no por día. La reserva se realiza mediante un UPDATE condicional y un registro único por usuario y UUID, en una transacción confirmada antes de llamar al proveedor. Dos peticiones concurrentes no superan cinco. Una repetición completada con el mismo UUID y texto devuelve la respuesta existente sin otra llamada. Cambiar el texto o repetir mientras está pendiente devuelve 409.

Los fallos conocidos del proveedor liberan la reserva; no se reintenta automáticamente. Si el proceso termina después de reservar y antes de confirmar el resultado, la consulta puede permanecer pendiente consumiendo una plaza: no se libera automáticamente una operación de resultado incierto. No reenviar indiscriminadamente una pregunta pendiente. La cuota local no evita que se creen otras cuentas ni es un sistema global contra abuso.

Las claves y respuestas se cifran con la clave de la instalación; la pregunta no se persiste en claro, solo su huella. No se registran secretos ni cuerpos en logs. Los registros están aislados por cuenta y se eliminan al borrar la cuenta. Las copias portables excluyen claves, respuestas y cuota: cambiar de instalación implica un contador independiente. Retirar/cambiar la clave en una misma cuenta no restablece el contador. Una copia completa del vault cifrado sí conserva estas tablas.

```mermaid
sequenceDiagram
    participant U as Usuario / SPA
    participant F as FastAPI local
    participant D as SQLite / PostgreSQL
    participant P as Proveedor HTTPS
    U->>F: POST pregunta + consentimiento + UUID + sesión
    F->>D: Verificar propiedad e idempotencia
    F->>D: Reservar si usadas < 5; COMMIT
    F->>P: Instrucción general + pregunta (sin datos FitLife)
    P-->>F: Respuesta o fallo limitado en tiempo
    alt Respuesta válida
        F->>D: Cifrar respuesta y confirmar
        F-->>U: Texto escapado + restantes
    else Fallo conocido
        F->>D: Liberar reserva
        F-->>U: Error 503 sanitizado
    end
```

## Comprobaciones y operación

Migración meteorológica 1.3.0: `b130f6e8d502`, posterior a `a120e6d9c401` (cuota IA). En servidor: copia de seguridad primero, `uv run alembic upgrade head` y reinicio; las apps autónomas migran al arrancar. No usar `create_all` para actualizar instalaciones.

Pruebas automatizadas con proveedores simulados en `tests/test_weather_api.py`, `tests/test_assistant.py` y `tests/e2e/test_external_services.py`: cifrado, exclusión de backup, aislamiento, cuota, carrera por la última plaza, idempotencia, desconexión, respuesta externa inválida, validación, consentimiento y UI móvil/escritorio en ambos temas. Ninguna clave es necesaria en CI.

La consulta real de AEMET se comprobó desde Python y desde los backend empaquetados de macOS e iOS simulador. Android verificó la UI real del WebView y admite error controlado con red no disponible. **La respuesta real de Groq queda pendiente de una clave gratuita configurada**; las pruebas simuladas no acreditan credenciales ni disponibilidad del modelo para una cuenta concreta. [Resultados por plataforma y hashes](VALIDACION_1.3.1.md).

Histórico visual 1.2.1: tarjetas compactas, previsión diaria visual y asistente con conexión plegada, sugerencias sin envío y compositor. Se conservan contratos, consentimiento, privacidad y cuota. [Validación histórica](VALIDACION_1.2.1.md).
