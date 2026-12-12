# Revisión de code smells y seguridad OWASP — FitLife 1.7.4

**Seguimiento 12/12/2026:** los hallazgos S01–S05 se han corregido en 1.7.5 con regresiones. Este documento conserva los resultados de la revisión original; consultar [correcciones y deuda restante](CORRECCIONES_SEGURIDAD_1.7.5.md) y [validación por plataforma](VALIDACION_1.7.5.md). La reorganización CSS/SPA se cierra en [1.7.6](VALIDACION_1.7.6.md).

**Fecha:** 9 de diciembre de 2026. **Dictamen:** existen controles de seguridad relevantes y pruebas que los respaldan, pero **no se puede declarar conformidad completa con OWASP ASVS**. Se han reproducido defectos que la suite existente no cubre. Esta revisión no corrige código ni modifica los datos del perfil personal.

## Alcance y referencias

Revisión manual de autenticación, permisos de recursos, configuración, límites HTTP, importación Excel, recurrencias, proveedores, almacenamiento, logs, SPA, CI y partes de los puentes nativos Android/iOS. Comprobaciones dinámicas en bases SQLite desechables y procesos limitados. No se ha atacado el servidor personal, llamado a proveedores ni usado sus credenciales. No es un pentest independiente ni una auditoría exhaustiva de todas las rutas o binarios.

Referencias oficiales consultadas: [OWASP Top 10:2025](https://top10.owasp.org/), [ASVS 5.0.0 estable](https://asvs.owasp.org/) y [proyecto ASVS](https://owasp.org/projects/asvs). Top 10 clasifica riesgos; no sustituye una matriz de requisitos ASVS. `SECURITY.md` indica expresamente que usa numeración Top 10:2021: no es una vulnerabilidad, pero necesita un mapeo actualizado para la memoria del TFM.

Las prioridades siguientes son una valoración de esta revisión, no puntuaciones CVSS. La exposición depende de si se usa una app autónoma local o un servidor en red.

## Hallazgos confirmados

### S01 — Alta: una recurrencia aceptada puede bloquear la expansión de agenda

**Código:** `app/schemas/resources.py:198–217`; `app/services/calendar_view.py:19–20`.

El esquema acepta una regla diaria con intervalo cero. `rrulestr()` construye el objeto sin rechazarla. La búsqueda posterior de ocurrencias, usada por agenda y resumen, no avanza cuando el comienzo es anterior a la fecha consultada. El límite `count=1000` limita ocurrencias devueltas, no el trabajo necesario para encontrarlas.

**Evidencia:** regla admitida por `EventIn`; la misma llamada a `xafter()` del servicio no termina durante la ventana de dos segundos y el proceso hijo de prueba se mata por timeout. No se ha insertado esta regla en la base personal. Un timeout de dos segundos demuestra el bloqueo observado; no es una medición de duración infinita. Afecta al motor compartido de escritorio, Android e iOS. En servidor, varias solicitudes autenticadas pueden ocupar recursos; en autónomo puede impedir abrir la agenda/resumen de la cuenta afectada.

**Solución:** validar semánticamente frecuencia, intervalo estrictamente positivo, recuento y combinaciones; limitar el trabajo de expansión y la carga total por consulta. Un simple límite al número de resultados no basta. Añadir regresiones de intervalo cero/negativo, fechas antiguas, reglas imposibles y volumen de eventos, con ejecución acotada. OWASP 2025: A06/A10; consumo de recursos también relacionado con API4:2023.

### S02 — Media: un enlace de recuperación anterior sobrevive a cambiar la contraseña

**Código:** `app/api/auth.py:196–216`.

`change_password()` revoca sesiones y códigos locales, pero no invalida filas pendientes de `PasswordReset`. Se ha creado un enlace en una cuenta desechable, cambiado correctamente la contraseña y usado después ese enlace para cambiarla otra vez.

**Impacto:** alguien que hubiera obtenido el enlace puede recuperar el control hasta su caducidad incluso después del cambio de contraseña. El enlace debe existir y estar en posesión del atacante; no permite recuperar cuentas sin credenciales de recuperación. Afecta al flujo compartido en las tres plataformas donde ese enlace esté disponible.

**Solución:** invalidar todos los tokens de recuperación pendientes al cambiar la contraseña y al completar una recuperación, dentro de la transacción correspondiente. Probar enlace anterior, enlace nuevo, revocación y concurrencia. OWASP A07.

### S03 — Media: token de recuperación usado simultáneamente dos veces con SQLite convencional

**Código:** `app/api/auth.py:170–179`.

`SELECT ... FOR UPDATE` no proporciona bloqueo de fila en SQLite. El consumo se hace asignando `used_at` en el objeto, sin una actualización condicional que verifique que sigue sin usarse.

**Evidencia:** dos sesiones SQLAlchemy independientes leen el mismo token antes de escribir; una barrera de prueba en el hash sincroniza ese intercalado válido. Ambas llamadas a `confirm_password_reset()` finalizan aceptadas. No se ha probado contra el perfil personal ni mediante solicitudes de red.

**Alcance:** confirmado en SQLite convencional de desarrollo. PostgreSQL sí dispone de bloqueo de fila; el vault nativo usa una única conexión serializada, por lo que este resultado **no acredita** doble consumo en PostgreSQL ni en Android/iOS/escritorio autónomo. Aun así conviene un contrato atómico independiente del motor.

**Solución:** consumir mediante `UPDATE ... WHERE used_at IS NULL AND expires_at > ahora`, comprobar una única fila y mantener cambio de contraseña/revocación en la misma transacción. Probar el mismo intercalado con cada motor soportado. OWASP A07/A06.

### S04 — Media: validación de configuración incompleta

**Código:** `app/core/config.py:11–12,45–54`.

`app_env` es un texto libre: un valor mal escrito salta las validaciones de los modos conocidos. En modo `production`, una clave de cifrado no vacía pero inválida también es aceptada, mientras que escritorio sí valida su formato Fernet.

**Evidencia:** `Settings(_env_file=None, app_env='prodution')` es admitido; una configuración de producción con `ENCRYPTION_KEY` inválida también. Se han usado exclusivamente valores sintéticos y no se han impreso secretos.

**Impacto:** riesgo de arrancar sin el endurecimiento esperado o descubrir una mala configuración al utilizar cifrado. Esto **no demuestra** que la IA guarde claves en claro: su cifrado falla cerrado.

**Solución:** enum/Literal para entornos, validar siempre las claves exigidas y analizar la URL de producción estructuralmente. Añadir pruebas que exijan fallar al arrancar ante errores. OWASP A02.

### S05 — Baja: las contraseñas pierden espacios iniciales/finales

**Código:** `app/schemas/resources.py:10–11`; esquemas de identidad en `app/api/auth.py`.

Los esquemas de contraseña heredan `str_strip_whitespace=True`. Se ha comprobado que el valor elegido cambia al validar `Register`. El formulario OAuth usa otra vía y no pasa por la misma normalización, generando semánticas distintas entre entradas.

**Solución:** conservar literalmente los secretos en todos los esquemas de contraseña; normalizar solo correo/nombre cuando corresponda. Aplicar los mismos límites a login JSON y formulario OAuth. Añadir pruebas de contraseñas con espacios en registro, login, cambio y recuperación. OWASP A07.

## Code smells y deuda de mantenibilidad

| Hallazgo | Evidencia | Consecuencia | Refactor recomendado |
|---|---|---|---|
| CSS acumulativo y alta dependencia de cascada | `app/static/css/app.css`: 4.286 líneas, 51 bloques `@media`, 33 usos de `!important`; sucesivas redefiniciones de `.summary-top`, por ejemplo línea 4230 | Cambios locales pueden alterar otras pantallas, temas y plataformas | Consolidar por componente, eliminar reglas sustituidas tras comprobar equivalencia y mantener regresiones visuales |
| Módulo SPA con muchas responsabilidades | `app/static/js/app.js`: 779 líneas; navegación, autenticación, páginas, edición, resumen y utilidades | Acoplamiento de eventos y estado; mayor superficie de regresión | Extraer controladores de sección y ciclo de vida; mantener una única fuente compartida |
| Dependencia transversal desde esquema base | `Input` aplica normalización a todo texto, incluidos secretos | El defecto S05 es una consecuencia concreta de reutilización demasiado amplia | Separar esquemas de credenciales de normalización de campos de presentación |
| Reglas de identidad dentro del adaptador HTTP | `app/api/auth.py` combina modelos, hashing, consultas, transacciones y contratos HTTP | Los casos de uso son más difíciles de aislar y reutilizar; la concurrencia S03 queda oculta en el endpoint | Mover casos de uso de identidad a servicios y dejar rutas como adaptadores |
| Consultas no acotadas para agenda | `app/services/calendar_view.py:52` carga todos los eventos de la cuenta antes de filtrar; la salida se corta al final | Coste creciente con el histórico y con reglas recurrentes | Filtrar en persistencia y definir presupuesto global de expansión, conservando solapamientos y recurrencias |
| Tipado dinámico en recursos | `register_resource()` instala anotaciones de funciones en ejecución y acepta parámetros rechazados `owner_id` heredados | Contrato y mantenimiento menos claros, aunque se rechaza acceso ajeno | Retirar contratos residuales al versionar API y reforzar puertos/tipado sin perder controles de propiedad |

Estas métricas señalan puntos a revisar; por sí solas no prueban vulnerabilidades ni justifican reescribir todo el proyecto. El servidor sí separa dominio, servicios, persistencia y API en buena parte del código. No se ha identificado complejidad ciclomática que supere el umbral actual de Ruff C901.

Las reglas exploratorias adicionales `B,SIM,C4,UP` devuelven 9 avisos: 3 B008, 3 SIM102, 2 SIM117 y 1 SIM115. Los tres B008 son declaraciones `Form(...)` de FastAPI, un patrón habitual del framework: **no se consideran defectos de seguridad confirmados**. Los demás son propuestas de simplificación/gestión de recursos, no fallos equivalentes a los hallazgos S01–S05.

## Contraste con OWASP Top 10:2025

| Categoría | Evidencia favorable | Estado y límites |
|---|---|---|
| A01 Control de acceso | Consultas por cuenta, controles de propiedad, rechazo de datos ajenos y aislamiento probado | Parcialmente verificado; no se ha enumerado y atacado exhaustivamente toda la API |
| A02 Configuración | CSP, cookies, HSTS condicionado, validaciones de producción | S04 pendiente; CSP permite estilos inline y no se ha auditado el proxy/TLS real |
| A03 Cadena de suministro | `uv.lock`, CI con `--frozen`, pip-audit | Sin vulnerabilidades conocidas en esta ejecución; acciones GitHub por etiquetas y sin revisión completa de dependencias nativas/SBOM/procedencia |
| A04 Criptografía | Argon2, vault AES-GCM, llaveros, copias autenticadas y tokens hasheados | Controles presentes; no auditados todos los llaveros/dispositivos ni configuración TLS/almacenamiento de un despliegue real |
| A05 Inyección | SQLAlchemy parametrizado, esquemas estrictos, escape de texto, restricciones Excel/XML | No se ha confirmado inyección en el alcance revisado; presencia de `innerHTML` exige mantener escape y pruebas por contexto |
| A06 Diseño | Versiones, auditoría, idempotencia y límites de cuerpo/Excel | S01/S03 pendientes; límite de autenticación por IP/host, no por cuenta ni distribuido entre máquinas |
| A07 Autenticación | Tokens cortos, renovación, revocación, CSRF, código local y recuperación | S02/S03/S05 pendientes; no hay matriz ASVS completa de credenciales/sesiones |
| A08 Integridad de software/datos | Copias y vault autenticados, validación antes de importar, firmas móviles documentadas | Parcial; no se han revalidado binarios ni procedencia de toda la cadena en esta revisión |
| A09 Logs y alertas | Logs estructurados sin payloads, rotación privada, auditoría y pruebas de privacidad | Registro verificado parcialmente; no se ha acreditado un circuito operativo de alerta, recepción y respuesta |
| A10 Condiciones excepcionales | Errores sanitizados, fallo cerrado del limitador/cifrado, pruebas de rollback | S01 pendiente; los errores genéricos no sustituyen acotar trabajo y probar condiciones patológicas |

No se ha establecido un nivel de conformidad ASVS. Para ello hace falta seleccionar versión/nivel y registrar requisito por requisito: aplicable/no aplicable con justificación, implementación, prueba, resultado y evidencia. Una tabla de diez categorías no acredita ese trabajo.

## Comprobaciones ejecutadas

- Ruff configurado: pasa.
- Gate adicional de CI `C901,B006,B012,B018,B904,C4`: pasa.
- Bandit: 0 resultados sobre 4.269 líneas Python analizadas. No analiza por ello toda la SPA ni los adaptadores Java/ObjC.
- pip-audit: sin vulnerabilidades conocidas en las dependencias Python instaladas comprobadas.
- PyTest `-m security --run-e2e`: **84 pasan, 217 excluidas**, 12,42 s. La marca de seguridad se asigna parcialmente por nombres de casos; esta cifra no representa 84 requisitos ASVS.
- Reproducciones nuevas aisladas: confirman S01–S05. Están separadas de las pruebas de CI; no se han introducido pruebas fallidas en la suite del proyecto.
- La suite completa de 301 casos y PostgreSQL se ejecutaron en la revisión de uso anterior del mismo día, descrita en `PRUEBAS_USO_2026-12-09.md`; no se atribuye aquí otra ejecución completa.

Los analizadores y las pruebas existentes pasan **a pesar de** los defectos reproducidos: hay huecos de cobertura de comportamiento. El 87,21 % de cobertura Python de la ejecución anterior no significa seguridad del 87,21 %.

## Prioridad de remediación y aceptación

1. Corregir S01 y añadir pruebas acotadas que fallen con la implementación actual.
2. Corregir S02/S03, probar tokens y revocación concurrente con SQLite convencional, vault y PostgreSQL.
3. Corregir S04/S05, con arranque seguro y consistencia de contraseñas.
4. Refactorizar CSS/SPA por componentes con pruebas de equivalencia visual, sin mezclarlo con correcciones de autenticación.
5. Completar matriz ASVS y validar operación, alertas y cadena de suministro según el alcance elegido para el TFM/despliegue.

Para cada corrección: prueba roja, cambio mínimo, prueba verde, suite completa y controles de seguridad. Las correcciones del código compartido deberán integrarse y recompilarse en escritorio, Android e iOS según `AGENTS.md`, conservando firmas/datos y registrando hashes y validación de cada plataforma.

**Estado actual de plataformas:** revisión de fuentes compartidas y de partes de los puentes Android/iOS; pruebas dinámicas aisladas en macOS. No se han reconstruido binarios ni ejecutado dispositivos físicos, simuladores o emuladores en esta revisión de código. S03 tiene alcance de motor explícito; no extrapolarlo al vault. No se ha cambiado ninguna funcionalidad ni corregido los hallazgos aquí.

## Evidencias

`artifacts/quality/security-review-20261209/` contiene `reproductions.json`, `security.xml`, informes de herramientas y un manifiesto de hashes de las fuentes revisadas. Los scripts locales de reproducción están en `.cache/security-review/` y usan solo cuentas/bases temporales. No publicar volcados ni credenciales de la instalación personal.
