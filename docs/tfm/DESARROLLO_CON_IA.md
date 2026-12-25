# Desarrollo con IA y aportación personal

## Qué se puede afirmar

La aplicación se ha construido mediante un proceso asistido por IA con dirección del promotor. La conversación recoge necesidades, restricciones, cambios de alcance y revisión de resultados. Los agentes generaron y modificaron código, pruebas, documentación y empaquetado. El alumno debe explicar qué entiende y qué decisiones asume antes de presentar el trabajo como propio.

No se afirma que todo el código se haya escrito manualmente, que toda la historia siga TDD o que las sugerencias de la IA sean correctas por provenir de un modelo. Tampoco se aportan porcentajes de autoría, ahorro de tiempo o costes sin mediciones.

## Responsabilidades y evidencias

| Actividad | Dirección documentada del promotor | Trabajo asistido y verificación |
|---|---|---|
| Producto | Definió entrenamiento, nutrición, tareas, agenda y compra | Implementación incremental y revisión de flujos |
| Privacidad | Solicitó autonomía local y retirada de OpenAI/Google | Núcleo local y eliminación de integraciones |
| Simplificación | Solicitó retirar entrenadores/admin y unificar navegación | Ajustes de API/interfaz y pruebas de aislamiento |
| UX | Corrigió diseños móviles mediante capturas y necesidades de uso | Ejercicio a ejercicio, descansos y barra inferior |
| Calidad | Solicitó actuar como tester y revisar fallos GitHub | PyTest, navegador, escáneres y evidencias nativas |
| Arquitectura | Exigió servidor Python y conservar escritorio al adaptar móviles | Adaptadores, builds y documentación de costes |

El alumno debe revisar esta atribución y añadir exclusivamente decisiones que pueda defender. La reflexión personal sobre aprendizaje, dificultad y criterio propio no se inventa en su nombre.

## Flujo de trabajo documentable

1. Convertir una necesidad en comportamiento y criterios de aceptación.
2. Explorar los módulos afectados y las restricciones de `agents.md`.
3. Añadir una regresión cuando se reproduce un fallo.
4. Implementar el cambio, comprobar el caso y ampliar la validación.
5. Contrastar navegador y adaptadores nativos, conservar resultados y límites.
6. Actualizar documentación y controlar qué versión llega al paquete.

`agents.md` es contexto para el agente y contiene invariantes de seguridad y entrega. `prompt.md` recoge especificaciones. Ninguno sustituye las pruebas ni constituye por sí solo evidencia de cumplimiento.

## Tres casos para defender

### Caso 1. Plan de entrenamiento convertido en actividad real

**Necesidad:** importar una rutina y registrar series sin presentar todo el entrenamiento a la vez.

**Decisión:** separar rutina, sesión en curso y entrenamiento finalizado. Guardar antes de cambiar de ejercicio y sumar solo resultados realizados.

**Evidencia:** `tests/test_guided.py`, `tests/test_training_sets.py`, `scripts/browser_smoke.py` y el adaptador Android. Mostrar en la defensa qué evita `If-Match` y por qué finalizar es idempotente. Esta es evidencia funcional, no una reconstrucción ficticia del orden histórico de todos los commits.

### Caso 2. Rutina usada que no debe perder su histórico

**Fallo:** eliminar una rutina asociada a registros o borradores podía producir un error poco útil o comprometer el flujo.

**Corrección:** rechazar la eliminación con un conflicto explícito y conservar histórico/borrador.

**Evidencia:** `tests/test_qa_regressions.py` y la revisión QA. El informe recoge el comportamiento previo y posterior. Para este caso, una repetición Red/Green independiente requeriría conservar la revisión anterior y ambas salidas. No ejecutar código antiguo sobre la base personal.

### Caso 3. Linux rechazado por el empaquetador

**Fallo reproducido:** el constructor solo admitía macOS/Windows.

**Secuencia observada:** se añadieron cuatro casos de contrato. Linux y el mensaje de plataforma no admitida fallaron; tras el cambio pasaron los cuatro. El registro de la sesión de trabajo y el diff conservan esa secuencia.

**Evidencia persistente:** `tests/test_desktop_build_tools.py`, `scripts/build_desktop.py`, `docs/QA_2026-11-15.md`. Se reprodujeron además la versión base y la corregida en una carpeta temporal: dos fallos frente a cuatro casos satisfactorios, conservados en `evidencias/red-green-linux.json`. Esta reproducción posterior confirma la regresión, sin atribuirle por sí misma una cronología TDD histórica. Esos tests simulan el contrato de invocación. No demuestran que se haya compilado o abierto un ejecutable Linux.

### Caso adicional actual. Demo que no toca datos personales

La prueba `tests/test_tfm_demo.py` se ejecutó antes de crear el lanzador y falló porque no existía. Después verifica arranque real, login y datos sintéticos, limpieza de la carpeta temporal y conservación de una base centinela. Así se puede publicar una contraseña de evaluación sin habilitar una cuenta pública en instalaciones personales.

## Guion para explicar tu criterio

Antes de grabar, responde con tus palabras: por qué elegiste Python, qué parte genera IA, cómo detectas una respuesta incorrecta, qué fallos se reprodujeron, qué valida una prueba y qué no, y qué cambiarías en una siguiente iteración.

No memorices métricas sin comprenderlas: 86,08 % es cobertura de líneas Python en la revisión actual, no probabilidad de que la app funcione ni cobertura de todos los motores móviles. Completa [la reflexión personal](REFLEXION_PERSONAL.md) con hechos que puedas defender.

## Caso actual: TLS del correo y recuperación

La revisión detectó que el contexto predeterminado de SMTP no garantizaba la validación exigida. Dos pruebas simuladas fallaron antes del cambio; se añadió `ssl.create_default_context()` antes de autenticar y logs que solo conservan el tipo de fallo. Se comprobó certificado inválido sin enviar credenciales ni correos reales. `tests/components/test_smtp_security.py` conserva la regresión.

La revisión de navegador detectó además un campo de correo oculto pero obligatorio en el enlace de reset. Se corrigió la obligación según el modo del formulario y se comprobó el envío y rechazo de un token inválido. Estos ejemplos acreditan revisión de resultados de IA y validación concreta; no convierten toda la historia del repositorio en TDD.

## Ampliación solicitada por el promotor: APIs y escenarios (06/12/2026)

El promotor pidió integrar meteorología y cinco preguntas gratuitas a la IA de Google. Al revisar las condiciones del EEE, eligió otra alternativa para conservar coste cero. Se implementaron Open-Meteo y Groq opcionales, con privacidad, validación, cuota e idempotencia; las pruebas primero reprodujeron la ausencia de los módulos. Esto es IA como función de producto y se distingue de la IA usada para desarrollar.

Después pidió repetir la aplicación con los cinco perfiles publicados, empezando por escritorio. Se añadieron pruebas reproducibles contra archivos reales y el ejecutable macOS, con datos temporales e informes diferenciados de la UI en navegador. No se atribuye esta dirección técnica a experiencias personales no aportadas por el alumno. [Resultados y límites](../PRUEBAS_ESCRITORIO_20261206.md).

## Evolución hasta 1.8.5

La configuración actual usa AEMET y, con permiso, IGN. FitLife limita las consultas a Groq a tres respuestas por cuenta e instalación. El [contrato actual](../INTEGRACIONES_EXTERNAS.md) y las pruebas de aislamiento, cuota y reintentos permiten contrastar las decisiones posteriores con la primera implementación. Los resultados de la [validación](VALIDACION.md) indican qué se probó con proveedores simulados.
