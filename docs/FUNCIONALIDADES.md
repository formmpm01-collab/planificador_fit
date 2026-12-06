# Guía funcional de FitLife 1.2.0

Revisión: 06/12/2026. Aplicación personal, sin entrenadores, administración ni datos compartidos. Cada instalación conserva sus propios datos. El [README](../README.md) explica instalación y arranque; [la aceptación de escritorio](PRUEBAS_ESCRITORIO_20261206.md) distingue lo probado de lo pendiente.

## Hoy

- Objetivos y progreso semanal de entrenamiento, hábitos y peso, con cifras y etiquetas además del color.
- Consumos nutricionales registrados y objetivos diarios. Un plan previsto no suma consumo.
- Tareas pendientes/en curso y recordatorios activos de hoy y dos días más, según la zona del perfil. Completadas y avisos desactivados no aparecen como pendientes.
- Acceso a editar hábitos, registrar medidas y continuar con los planes.
- Consulta meteorológica voluntaria de Open-Meteo: seis ciudades, temperatura/viento actuales y tres días de previsión. No solicita GPS. Caché de diez minutos, atribución y error controlado si el proveedor no responde.
- Asistente general Groq: clave gratuita opcional, consentimiento por pregunta y cinco respuestas totales por cuenta en esa instalación. No accede a tus registros ni realiza acciones. No equivale a IA local. [Configuración y privacidad](INTEGRACIONES_EXTERNAS.md).

## Plan

| Sección | Qué permite hacer | Regla que conviene conocer |
|---|---|---|
| Entrenamiento, historial | Crear/editar sesiones y consultar ejercicios, series, volumen y evolución | El volumen suma solo pares completos de peso y repeticiones; los segundos se conservan |
| Rutinas | Crear planificación semanal o importar Excel, revisar y activar | Importar una rutina no registra actividad realizada |
| Iniciar entrenamiento | Elegir un día, avanzar ejercicio a ejercicio y guardar series con pesos, repeticiones o segundos | El borrador persiste, pero solo Finalizar crea actividad |
| Descanso y cronómetro | Medir una serie y abrir descanso a pantalla completa con silencio y aviso visual/sonoro | El temporizador web requiere la app activa; no garantiza alarma con la pantalla bloqueada |
| Evolución | Registrar medidas y consultar progreso corporal y de ejercicios | Las sesiones sin fecha no entran en resúmenes temporales |
| Nutrición, diario | Registrar alimentos y gramos; consultar energía y macros | Los valores base son por 100 g y los totales se recalculan |
| Plan semanal de alimentación | Crear/importar dieta y registrar una de sus comidas con cantidades editadas | El consumo conserva una instantánea independiente del plan |
| Agenda | Eventos puntuales, recurrentes y de día completo; vistas mensual y diaria | Respeta la zona del evento; no sincroniza Google Calendar |
| Más opciones | Alimentos propios, objetivos diarios, preferencias/intolerancias, limitaciones, favoritos y copia semanal | Las restricciones son declaradas; no se prescribe una dieta o tratamiento |

Los libros de rutina/dieta se descargan desde sus importadores, se rellenan y se previsualizan antes de confirmar. El histórico por series admite `.xlsx` y `.xlsm` sin VBA, conserva pendientes e ignora fórmulas de resumen sin ejecutarlas. Se rechazan fórmulas en las entradas, macros, archivos grandes y filas inválidas. Hasta 500 filas y 2 MB. La rutina y sesiones del libro por series se guardan atómicamente y con idempotencia. [Formatos e instrucciones](../README.md#importar-dietas-y-rutinas-desde-excel).

## Organización

- **Tareas:** tablero Pendientes, En curso y Completadas; prioridad alta/media/baja, vencimiento, filtros y paginación por columna. Arrastre con ratón, asa táctil y selector accesible. Los cambios usan PATCH e If-Match; un conflicto o fallo de red no confirma un movimiento inexistente.
- **Compra:** artículos, cantidades, categorías y supermercado escrito por el usuario; agrupación de pendientes, listas favoritas, descarga TXT y acceso directo a crear un recordatorio. Marcar comprado conserva un histórico con la tienda del momento.
- **Recordatorios:** crear, editar, activar/desactivar y repetir avisos. En navegador requieren FitLife abierto. Los avisos nativos tienen su propia aceptación por plataforma; no se confunden con el temporizador web.

## Ajustes y cuenta

| Categoría | Funciones |
|---|---|
| Metas y hábitos | Días/sesiones de entrenamiento, peso objetivo opcional, hábitos, metas de nutrición y configuración inicial |
| Mi cuenta | Nombre, zona horaria, cambio de contraseña con la actual, código de recuperación, borrado confirmado y cierre de sesión |
| Mis datos | Copia portable cifrada, restauración validada e idempotente y resumen opcional cifrado de solo lectura sin conexión |
| Aplicación | Tema claro/oscuro persistente y opciones locales disponibles |

Las contraseñas se conservan como hashes; ningún usuario puede verlas. Cambiar o recuperar contraseña revoca sesiones. El código local se muestra una vez, caduca y se consume una sola vez. La recuperación por correo necesita SMTP en producción. Borrar cuenta no borra exportaciones ni copias de otros dispositivos.

Las copias portables excluyen credenciales, sesiones, códigos y configuración/histórico del asistente. Incluyen actividad finalizada, no borradores de entrenamiento en curso. Restaurar combina sin sobrescribir datos; repetir no duplica ni deshace cambios. Las apps autónomas cifran SQLite y usan el llavero del SO. La base SQLite de desarrollo se reserva a datos ficticios.

## Interfaces y límites

Escritorio conserva navegación lateral. Android/iOS y navegador móvil utilizan barra inferior sin panel lateral ni hamburguesa. La lógica Python y la SPA se comparten; los selectores de archivo, llaveros y avisos precisan pruebas nativas independientes.

No hay sincronización entre instalaciones, pagos, catálogo alimentario externo, generación automática de planes por IA, integración Google ni aplicación de entrenadores. No se garantiza compatibilidad universal, certificación OWASP o accesibilidad WCAG integral. La consulta real de Groq necesita una clave propia y sigue pendiente de aceptación. [Seguridad y límites](../SECURITY.md).
