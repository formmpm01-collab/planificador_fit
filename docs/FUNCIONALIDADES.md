# Guía funcional de FitLife 1.8.5

Revisión del 24/12/2026. Aplicación personal, sin entrenadores, administración ni datos compartidos. Cada instalación conserva sus propios datos. El [README](../README.md) explica instalación y arranque; [la validación por plataforma](VALIDACION_1.8.5.md) distingue lo probado de lo pendiente.

## Hoy

- Objetivos y progreso semanal de entrenamiento, hábitos y peso, con cifras y etiquetas además del color.
- Consumos nutricionales registrados y objetivos diarios. Un plan previsto no suma consumo.
- Tareas pendientes/en curso y recordatorios activos de hoy y dos días más, según la zona del perfil. Completadas y avisos desactivados no aparecen como pendientes.
- Acceso a editar hábitos, registrar medidas y continuar con los planes.
- La cabecera muestra el municipio y la temperatura prevista por AEMET. Al desplegarla se ven cinco días. El municipio se puede elegir en el alta o en Hoy, a mano o con permiso de ubicación. La aplicación guarda solo el municipio y consulta la previsión automáticamente al elegirlo.
- Asistente general Groq: clave gratuita opcional, consentimiento por pregunta y tres respuestas totales por cuenta en esa instalación. No accede a tus registros ni realiza acciones. No equivale a IA local. [Configuración y privacidad](INTEGRACIONES_EXTERNAS.md).

## Plan

Plan abre en **Entrenamiento → Evolución**. Desde la misma barra se puede cambiar de área o pasar a Rutinas e Historial. En móvil se usa **Sección del plan**. Los gráficos muestran hasta 365 mediciones de peso y la actividad de los últimos 28 días locales en cuatro bloques de siete días.

| Sección | Qué permite hacer | Regla que conviene conocer |
|---|---|---|
| Entrenamiento, historial | Crear/editar sesiones y consultar ejercicios, series, volumen y evolución | El volumen suma solo pares completos de peso y repeticiones; los segundos se conservan |
| Rutinas | Crear planificación semanal o importar Excel, revisar y activar | Importar una rutina no registra actividad realizada |
| Iniciar entrenamiento | Elegir un día, avanzar ejercicio a ejercicio y guardar series con pesos, repeticiones o segundos | El borrador persiste, pero solo Finalizar crea actividad |
| Descanso y cronómetro | Medir una serie y abrir descanso a pantalla completa con silencio y aviso visual/sonoro | El temporizador web requiere la app activa; no garantiza alarma con la pantalla bloqueada |
| Evolución | Registrar medidas y consultar progreso corporal y de ejercicios | Las sesiones sin fecha no entran en resúmenes temporales |
| Nutrición, diario | Registrar alimentos y gramos; consultar energía y macros | Los valores base son por 100 g y los totales se recalculan |
| Plan semanal de alimentación | Crear/importar dieta y registrar una de sus comidas con cantidades editadas | El consumo conserva una instantánea independiente del plan |
| Más opciones | Alimentos propios, objetivos diarios, preferencias/intolerancias, limitaciones, favoritos y copia semanal | Las restricciones son declaradas; no se prescribe una dieta o tratamiento |

Los libros de rutina/dieta se descargan desde **Plan → Rutinas** o **Plan → Nutrición → Plan semanal**, en **Importar o descargar Excel**, se rellenan y se previsualizan antes de confirmar. El histórico por series admite `.xlsx` y `.xlsm` sin VBA, conserva pendientes e ignora fórmulas de resumen sin ejecutarlas. Se rechazan fórmulas en las entradas, macros, archivos grandes y filas inválidas. Hasta 500 filas y 2 MB. La rutina y sesiones del libro por series se guardan atómicamente y con idempotencia. [Formatos e instrucciones](../README.md#plantillas-de-excel).

## Organización

**Mi día** agrupa tareas, recordatorios y eventos desde la fecha elegida. También muestra las tareas vencidas y sin fecha. En **Gestionar por tipo** se accede a Tareas, Calendario y Recordatorios. Compra tiene su propia sección.

- **Calendario** con vistas diaria y mensual, eventos puntuales, de día completo y recurrentes en su zona horaria.
- **Tareas** en lista o tablero con las columnas Pendientes, En curso y Completadas; prioridad alta/media/baja, vencimiento, filtros y paginación por columna. Arrastre con ratón, asa táctil y selector accesible. Los cambios usan PATCH e If-Match; un conflicto o fallo de red no confirma un movimiento inexistente.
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

## Historial de cambios de la interfaz

Revisión visual 1.2.1: tarjetas compactas, previsión diaria visual y asistente con conexión plegada, sugerencias sin envío y compositor. Se conservan contratos, consentimiento, privacidad y cuota. [Validación de 1.2.1](VALIDACION_1.2.1.md).


## Navegación diaria simplificada (1.4.0)

Hoy prioriza acciones y pendientes; los gráficos semanales se despliegan, con hábitos diarios visibles. Plan reúne entrenamiento y nutrición. Organización incorpora Agenda manteniendo `#calendar` compatible. Nutrición abre en el día local y permite ver el historial y repetir una comida como copia editable. Entrenamientos y comidas se ordenan por fecha de actividad, no de inserción; las sesiones sin fecha van al final y la paginación es estable. Las series y nutrientes se despliegan sin eliminar su contenido. Excel pasa a un panel plegable. Tareas admite Lista sencilla o Tablero con los mismos permisos, versiones y confirmación de escritura. Compra muestra filas por supermercado, Opciones por producto e historial plegado. No se eliminan registros, contratos ni funciones.


### Aviso de compra pendiente

En Hoy se muestra un aviso no modal con el número de artículos pendientes y enlace a Compra. Se puede cerrar sin tocar la cesta; no se repite al navegar durante la misma apertura. Sin pendientes no se muestra. Se reinicia al recargar o cerrar sesión y no se conserva información de compra en almacenamiento web.

## Hoy: entrenamiento, tareas y asistente (1.5.0)

El resumen permite elegir una rutina guardada y uno de sus días, consultar sus ejercicios e iniciar el diario guiado con sus series, cargas y descansos. Una sesión pendiente de esa rutina/día se continúa sin duplicarla. Las series empiezan sin resultados realizados; solo finalizar registra el entrenamiento. Sin rutinas se ofrece crearlas o importarlas.

Mis tareas distingue Hoy, Mañana, Pasado mañana y Sin fecha, incluye vencidas y permite completar o abrir la gestión completa. El asistente ocupa la derecha en escritorio y se abre desde un botón flotante en móvil. Mantiene consentimiento, clave Groq y tres respuestas totales por cuenta; no adjunta datos de FitLife.

En escritorio desde 1180×650 px se distribuyen los bloques dentro de la ventana, con desplazamiento interno para los detalles largos. Verificado a 1280×720, 1366×768 y 1440×900. En pantallas menores o al ampliar el navegador se conserva el desplazamiento de página para mantener accesibles los controles. Android e iOS comparten la misma SPA; el lateral permanece en escritorio. [Alcance de validación](VALIDACION_1.5.0.md).

## Portada bento (1.6.0)

Hoy adopta superficies oscuras neutras, bordes finos y acentos índigo, cian, ámbar y violeta. Dos tarjetas de entrenamiento/nutrición encima de tareas, hábitos y agenda; asistente lateral en escritorio y flotante en móvil. El contenido tiene un ancho y altura máximos para evitar tarjetas vacías gigantes en monitores grandes. Se conserva el tema claro.

La rutina muestra ejercicios previstos y una barra de siete días con las sesiones realmente registradas; los círculos de ejercicio indican planificación, no resultados realizados. Nutrición muestra un anillo de calorías y barras de macros con los objetivos reales; sin objetivo aparece «—». Los atajos Desayuno/Almuerzo/Cena abren una comida editable sin guardarla hasta confirmar. La compra pendiente se reduce a un aviso compacto cerrable.

La referencia es visual: no se añaden Comunidad, planes Premium, dictado, adjuntos ni acciones automáticas de IA. La cuota permanece en tres respuestas totales por cuenta e instalación, sin renovación diaria, y Groq solo recibe la pregunta escrita con consentimiento. [Validación 1.6.0](VALIDACION_1.6.0.md).

## Portada adaptable y paleta original (1.6.1)

Se recupera la paleta azul noche/violeta y los acentos cian, coral y ámbar anteriores a 1.6.0. Hoy usa todo el ancho y alto disponibles en escritorio, sin el límite de 1800×850 px que dejaba grandes márgenes en pantallas amplias. Los ejercicios previstos se muestran directamente en filas compactas, sin acordeón, y los tres indicadores de progreso semanal permanecen visibles. Los gráficos históricos se conservan en «Ver gráficos semanales»; las metas se editan desde su enlace a Ajustes. Se mantienen los selectores de rutina/día y las opciones de configuración y privacidad.

En móvil se conservan el desplazamiento natural, la barra inferior y el asistente flotante; el progreso sigue en dos tarjetas y una fila de peso. En escritorio los listados largos usan desplazamiento interno. [Validación 1.6.1](VALIDACION_1.6.1.md).

## Tiempo en cabecera, asistente lateral y semana resumida (1.7.0)

El municipio y la temperatura se muestran en la barra superior. Pulsarlos abre la previsión y permite cambiar de municipio; el tiempo no ocupa una tarjeta en Hoy. Sin ubicación aparece «Elegir municipio».

El asistente empieza cerrado y se abre desde «Abrir asistente». En escritorio se acopla al borde derecho y ajusta el ancho del contenido; en móvil abre una ventana adaptada sin sustituir la navegación inferior. Cerrar o pulsar Escape devuelve el foco al botón. Conserva consentimiento, cifrado y tres respuestas totales por cuenta, sin adjuntar datos del perfil.

«Tu semana, de un vistazo» muestra solo sesiones, hábitos y peso/meta. «Ver evolución» abre los gráficos completos en un diálogo; ya no despliega gráficos dentro de la portada ni comprime las otras tarjetas. Los ejercicios previstos siguen visibles, y las listas largas mantienen desplazamiento interno. La paleta azul noche/violeta y la adaptación al ancho/alto se conservan. [Validación 1.7.0](VALIDACION_1.7.0.md).

## Equilibrio de la portada (1.7.1)

En escritorio, «Tu semana, de un vistazo» se sitúa junto al saludo y las acciones diarias, aprovechando la cabecera. En móvil se apila debajo del saludo. El tiempo permanece en la barra superior y el asistente sigue siendo un panel opcional.

La lista de ejercicios distribuye sus filas dentro de la tarjeta y conserva un espacio corto hasta «Iniciar entrenamiento». Los listados que no caben siguen siendo desplazables. Nutrición centra sus indicadores en el espacio disponible y alinea sus acciones al pie. Se mantienen los datos, formularios, colores, sesiones pendientes y gráficos de evolución. [Validación 1.7.1](VALIDACION_1.7.1.md).

## Cabecera integrada y compra destacada (1.7.2)

El saludo y la semana comparten una superficie visual, con indicadores separados por líneas sutiles en lugar de cajas independientes. Se mantiene la paleta azul noche/violeta y la adaptación de escritorio/móvil.

La compra pendiente destaca en ámbar con un contador grande, el texto de pendientes y un botón «Ver mi compra». Continúa siendo un aviso no modal, cerrable y basado solo en pendientes de la cuenta actual. No cambia la cesta al cerrarlo ni reaparece durante esa apertura, no guarda el cierre en almacenamiento web y no solicita permisos. Sin pendientes no aparece. [Validación 1.7.2](VALIDACION_1.7.2.md).

## Resumen semanal minimalista (1.7.3)

El bloque derecho de Hoy tiene un ancho acotado y se centra respecto al saludo. Cada indicador coloca su cifra debajo de la etiqueta, con iconos de línea, unidades próximas y barras cortas. Los estilos viven en `app/static/css/summary-week.css` para evitar que los gráficos detallados alteren su disposición. Se mantiene la compra destacada en ámbar.

Los datos siguen procediendo de los registros reales: sesiones, hábitos y peso/meta. Sin objetivo se indica expresamente; no se muestran porcentajes inventados. «Ver evolución» conserva los gráficos completos y el engranaje permite editar metas. Móvil usa dos indicadores y una fila de peso. [Validación 1.7.3](VALIDACION_1.7.3.md).

## Cabecera con y sin aviso de compra (1.7.4)

Con compra pendiente, Hoy muestra el saludo compacto, las acciones y el aviso ámbar. Al cerrarlo o cuando no hay pendientes, el saludo crece y «Entrenar ahora» recibe más presencia. En escritorio la cabecera conserva su altura y las tres tarjetas semanales permanecen en la misma posición; no hay saltos al cerrar el aviso. En móvil se adapta el tamaño y se recupera el espacio del aviso.

El cambio de presentación depende de si el aviso está presente en la página, también cuando se ha cerrado sin comprar los artículos. No modifica la cesta ni añade almacenamiento: el cierre sigue en memoria, por cuenta y apertura, y se limpia al salir. Los colores y los datos reales se conservan. [Validación 1.7.4](VALIDACION_1.7.4.md).
