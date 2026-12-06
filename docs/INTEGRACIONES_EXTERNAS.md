# Servicios externos opcionales — FitLife 1.2.0

Revisión: 06/12/2026. La gestión personal funciona sin proveedores. Las nuevas consultas requieren Internet y se realizan desde Python, también en las apps autónomas. No se envían automáticamente datos al abrir Hoy.

## Tiempo y predicción

En Hoy, abrir «Tiempo para tu actividad al aire libre», elegir Madrid, Barcelona, Valencia, Sevilla, Bilbao o Las Palmas y pulsar «Consultar previsión». Se obtienen temperatura/viento actuales y tres días de temperaturas mínima/máxima y probabilidad de lluvia. Las fechas corresponden a la zona de la ciudad, no a una conversión de medianoche a UTC.

`GET /api/weather?city=madrid` requiere autenticación. La ciudad es una enumeración, no una URL ni coordenadas libres. El backend usa exclusivamente `https://api.open-meteo.com/v1/forecast`. Valida unidades, fechas, límites y números finitos; timeout de cinco segundos, respuesta máxima de 64 KiB, sin proxies de entorno ni redirecciones. Libera la transacción de lectura antes de la llamada externa.

La caché de diez minutos es por proceso y por ciudad, conserva las fechas de observación y consulta y no almacena datos de cuentas. Un fallo devuelve un error 503 controlado, no se cachea ni bloquea el resumen. No hay petición GPS. El proveedor ve la IP de salida y las coordenadas públicas de la ciudad. `EXTERNAL_WEATHER_ENABLED=false` impide las llamadas.

[Open-Meteo](https://open-meteo.com/en/docs) ofrece uso gratuito no comercial sujeto a [sus condiciones y límites](https://open-meteo.com/en/terms). La interfaz atribuye los datos a Open-Meteo bajo CC BY 4.0. No hay garantía meteorológica; una publicación comercial necesita revisar licencia y plan.

## Cinco respuestas de IA por cuenta

El usuario eligió mantener coste cero con una alternativa a Google. Las [condiciones de Google](https://aistudio.google.com/docs/terms) exigen servicios de pago para clientes de su API ofrecidos a usuarios en el EEE. Se integra **Groq**, utilizando un proyecto del plan gratuito y el modelo `qwen/qwen3.8-27b`, disponible en sus [límites documentados](https://console.groq.com/docs/rate-limits) en la fecha de revisión. Disponibilidad y condiciones pueden cambiar.

Configuración personal, válida en escritorio, Android e iOS:

1. Crear una clave en [Groq Console](https://console.groq.com/keys), manteniendo el proyecto gratuito y sin activar facturación.
2. En Hoy → Asistente opcional → Configurar o retirar mi clave de Groq, introducir clave, contraseña actual de FitLife y confirmación de plan gratuito.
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

Migración nueva: `a120e6d9c401`, posterior a `fb832107a941`. En servidor: copia de seguridad primero, `uv run alembic upgrade head` y reinicio; las apps autónomas migran al arrancar. No usar `create_all` para actualizar instalaciones.

Pruebas automatizadas con proveedores simulados en `tests/test_weather_api.py`, `tests/test_assistant.py` y `tests/e2e/test_external_services.py`: cifrado, exclusión de backup, aislamiento, cuota, carrera por la última plaza, idempotencia, desconexión, respuesta externa inválida, validación, consentimiento y UI móvil/escritorio en ambos temas. Ninguna clave es necesaria en CI.

La consulta real de Open-Meteo se comprobó desde Python y desde los backend empaquetados de macOS e iOS simulador. Android verificó la UI real del WebView y admite error controlado con red no disponible. **La respuesta real de Groq queda pendiente de una clave gratuita configurada**; las pruebas simuladas no acreditan credenciales ni disponibilidad del modelo para una cuenta concreta. [Resultados por plataforma y hashes](VALIDACION_1.2.0.md).
