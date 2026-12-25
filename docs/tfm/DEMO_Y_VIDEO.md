# Guion de 20 minutos para la defensa de FitLife 1.8.5

## Aplicación y perfil para grabar en Mac

Graba la ventana de **FitLife.app 1.8.5**, la aplicación de escritorio compilada para macOS. El perfil de la grabación es **Alex TFM**. Sus datos ficticios están en una carpeta local separada del perfil habitual. Incluye una rutina, una dieta, tres entrenamientos, dos mediciones de peso, una comida, tareas, un recordatorio y un evento.

Este perfil solo existe en el Mac preparado para grabar. Su contraseña se conserva fuera del repositorio. Al clonar el código en otro equipo, usa el [acceso reproducible para la evaluación](../../README.md#2-probar-con-datos-ficticios) o [crea tu cuenta de escritorio](../../README.md#4-aplicación-autónoma-de-escritorio).

Si FitLife ya está abierta con el perfil de grabación, usa esa ventana. Para volver a abrirlo con la aplicación ya compilada, ejecuta lo siguiente en Terminal. Después puedes cerrar Terminal.

```sh
cd ~/planificador_fit
open -n "dist/FitLife.app" --args --data-dir "$PWD/.cache/tfm-grabacion"
```

Las acciones de ensayo se conservan al cerrar y volver a abrir FitLife. Para ver los datos precargados, consulta el **24/12/2026** en **Organización → Mi día → Desde el día** y en los filtros del diario si grabas en otra fecha. Para el formulario académico, el acceso reproducible desde el repositorio sigue descrito en la [ficha de entrega](ENTREGA.md).

### Antes de iniciar la captura

- Entra como **Alex TFM** y deja **Hoy** visible. Antes de registrar cambios hay **dos artículos** pendientes de compra. El 24/12/2026 empiezas con **300 kcal** ya registradas. Si grabas otro día, enseña la cifra que muestre Hoy y comprueba el aumento tras guardar tu comida.
- Amplía la ventana de FitLife para mostrar las pestañas de Plan. Si aparece **Sección del plan**, elige ahí **Evolución**, **Rutinas**, **Historial**, **Registro** o **Plan semanal** según el tramo.
- Si vas a enseñar Groq, configura tu clave del plan gratuito en **Hoy → Abrir asistente → Conectar o gestionar Groq → Guardar clave** antes de grabar. Confirma la conexión con una pregunta de ensayo, deja esa misma instancia abierta y reserva otra respuesta para la toma. El límite es de tres respuestas totales por cuenta e instalación. Mantén fuera de la captura la clave, la consola del proveedor y `.env`. [Configuración y consentimiento](../INTEGRACIONES_EXTERNAS.md#tres-respuestas-de-ia-por-cuenta).
- Para conservar los resultados iniciales, ensaya la navegación y reserva las confirmaciones de entrenamiento, comida, tarea y compra para la toma. Si ya guardaste alguno de esos cambios, comprueba los valores de partida antes de grabar y ajusta la narración.
- Si vas a mostrar código, deja preparada la prueba `test_guided_session_resume_finish_and_privacy` y abre el [informe de validación](VALIDACION.md) en otra pestaña. Ten el guion en otra pantalla u hoja. Prueba el micrófono y el descanso de la sesión antes de grabar. La convocatoria pide explicación propia y captura de pantalla. La cámara es opcional.

## Escaleta de grabación

| Minuto | Pantalla | Acción que debe quedar visible |
|---|---|---|
| 00:00–01:20 | Hoy | Presentar el problema y la cuenta ficticia |
| 01:20–03:00 | Hoy | Señalar rutina prevista, registro nutricional y compra |
| 03:00–07:20 | Entrenamiento → Historial → Evolución | Guardar dos series reales y ver **320 kg** de volumen en la sesión |
| 07:20–10:10 | Plan → Nutrición | Registrar **200 g → 400 kcal** desde la dieta y comprobar el aumento en Hoy |
| 10:10–12:45 | Organización → Mi día → Tareas | Explicar los tres tipos y mover una tarea a **En curso** |
| 12:45–14:00 | Organización → Compra → Hoy | Marcar la avena y comprobar que el contador baja de **2 a 1** |
| 14:00–15:40 | Hoy → Asistente, o Excel | Mostrar consentimiento y una respuesta real si hay conexión, o previsualizar una rutina Excel |
| 15:40–17:00 | Ajustes → Mis datos | Enseñar la copia portable y el resumen sin conexión |
| 17:00–19:00 | Arquitectura, una prueba y GitHub Actions | Explicar el uso de IA y mostrar la validación y la compatibilidad por sistema |
| 19:00–20:00 | Hoy | Cerrar con el aprendizaje personal y el siguiente paso |

Los bloques incluyen pausas para hacer clic y dejar leer los resultados. El texto entre comillas es una base para explicar el proyecto con tus propias palabras.

## Texto y acciones en pantalla

### 00:00–01:20 · Presentación

Empieza en **Hoy** con el saludo de Alex visible. Si usas portada, cambia a la app antes de que transcurran veinte segundos.

> «Soy Manuel y presento FitLife, mi trabajo final del máster. La idea nace de un problema cotidiano. Es fácil tener una rutina en una hoja, las comidas en otra y lo que queda por hacer en un calendario. Al final cuesta saber qué estaba previsto y qué se hizo realmente. FitLife reúne esa información en un espacio personal.
>
> Esta es la aplicación de escritorio de FitLife abierta en mi Mac. Voy a usar la cuenta ficticia de Alex TFM para entrenar, registrar una comida y organizar el día. Todo lo que guarde en pantalla queda registrado en ese perfil. Empiezo por un entrenamiento porque ahí se ve bien la diferencia entre tener un plan y tener un registro de lo que pasó».

### 01:20–03:00 · Qué aporta Hoy

Señala la zona **Tu entrenamiento**, la rueda de nutrición y el aviso ámbar **Te queda compra pendiente**. Deja el cursor brevemente sobre **Rutina para entrenar** y **Día de la rutina**.

> «Hoy es la pantalla que abriría antes de entrenar. Puedo elegir una rutina que ya tengo guardada y el día que quiero seguir. Aquí aparecen dos ejercicios previstos, sentadilla y remo. Las series y la carga que veo son los objetivos del plan. Cuando empiece la sesión, introduciré las series que haya hecho.
>
> En nutrición puedo ver las kilocalorías registradas hoy y los macros. El objetivo precargado del perfil es de 2.200 kilocalorías. También tengo un aviso con los artículos pendientes. Sale de los registros de esta cuenta y me lleva a la compra.
>
> El menú de la izquierda organiza el resto del recorrido. En Plan están entrenamiento y nutrición. En Organización están las tareas, la agenda y la compra. En Ajustes se gestionan los datos y la cuenta».

### 03:00–07:20 · De la rutina a una sesión finalizada

1. En **Hoy → Tu entrenamiento**, confirma **Rutina TFM** y pulsa **Iniciar entrenamiento → Empezar ejercicio**.
2. En la primera serie de **Sentadilla demo**, escribe **25 kg** y **8 repeticiones**. Deja las otras series vacías. Pulsa **Iniciar descanso**. Con los 10 segundos de esta rutina, comenta el aviso mientras ves la cuenta atrás. Al terminar, pulsa **Detener alarma y continuar**.
3. Pulsa **Guardar y siguiente ejercicio → Empezar ejercicio**. En la primera serie de **Remo demo**, escribe **12 kg** y **10 repeticiones**. Pulsa **Guardar y revisar entrenamiento → Finalizar entrenamiento**.
4. Abre **Plan → Historial**. En **Rutina TFM**, despliega **Ver ejercicios y series** y señala **320 kg**. Pulsa **Evolución** y enseña brevemente los gráficos de peso y actividad.

Mientras escribes las dos series:

> «Ahora la rutina se convierte en una sesión en curso. El objetivo estaba en el plan y estos campos se rellenan con el resultado. Para la sentadilla escribo 25 kilos y ocho repeticiones. Dejo las demás series pendientes. Así la aplicación puede distinguir una serie que falta de una que realmente he realizado.
>
> El descanso se puede iniciar dentro de la sesión. En este ejemplo está programado a diez segundos para que podamos verlo. El aviso aparece en pantalla al terminar y aquí puedo detener la alarma. El temporizador de este recorrido funciona con la aplicación abierta.
>
> Cuando guardo y avanzo, se conserva lo que he introducido. En el siguiente ejercicio registro una serie de remo con 12 kilos y diez repeticiones. Antes de finalizar puedo revisar los datos. El guardado del avance permite conservar un borrador y la finalización crea el entrenamiento que aparece en el historial».

Cuando se vea el resultado:

> «Aquí está la sesión que acabo de finalizar. Los 320 kilos son una medida de volumen. Son 25 por ocho de la sentadilla, más 12 por diez del remo. Las series pendientes se quedan fuera del cálculo. Al desplegar el registro puedo volver a consultar qué series originaron ese total.
>
> En Evolución se ven por separado las mediciones de peso, las sesiones finalizadas y el volumen. Las gráficas de actividad agrupan los últimos 28 días en cuatro periodos de siete. Cada gráfica tiene ejes y permite ver los datos, de modo que puedo pasar de la tendencia a un valor concreto».

### 07:20–10:10 · De la dieta al registro de consumo

1. Abre **Plan → Nutrición → Plan semanal**. Localiza **Dieta TFM** y pulsa **Registrar esta comida: Comida demo**.
2. En el formulario **Registrar comida del plan**, cambia **Cantidad (g)** de **150** a **200**. Conserva el valor de **200 kcal por 100 g** y guarda.
3. Ve a **Registro** y señala **Comida demo · 400 kcal**. Vuelve a **Hoy** para comprobar el aumento. Si partías de **300 kcal**, el total pasa a **700 kcal**.

> «La nutrición sigue una regla parecida. Este plan semanal conserva lo que está previsto comer, con sus ingredientes y cantidades. Abro esta comida del plan y obtengo un formulario editable. La dieta proponía 150 gramos y hoy quiero representar que tomé 200.
>
> El alimento aporta 200 kilocalorías por cada 100 gramos. Al registrar 200 gramos, la operación es 200 por 200 dividido entre 100. Eso da 400 kilocalorías. Con la misma cantidad se calculan las proteínas, los carbohidratos y las grasas. El dato de origen por 100 gramos se mantiene y lo que cambia es la cantidad de esta comida.
>
> Cuando confirmo, FitLife guarda una entrada del diario con esos gramos. La dieta sigue disponible para otro día con sus cantidades originales. En Registro puedo consultar esta entrada y en Hoy veo las 400 kilocalorías que acaba de sumar. La lógica de cálculo está en el servidor Python y los números de este perfil sirven para probarla».

### 10:10–12:45 · Organizar el día y cambiar una tarea

1. Abre **Organización → Mi día**. Pulsa **¿Qué elijo?** y señala la diferencia entre tarea, recordatorio y evento. Busca **Preparar la semana**, **Preparar la compra demo** y **Sesión de prueba TFM**. Si grabas en otra fecha, consulta el **24/12/2026** con **Desde el día**.
2. Despliega **Gestionar por tipo → Tareas · lista y tablero**. Si estás en **Lista sencilla**, pasa a **Tablero**. En **Preparar la semana**, abre **Estado** y selecciona **En curso**. Comprueba que se mueve a esa columna y conserva **Prioridad alta**. Si vas bien de tiempo, cambia de sección y vuelve al tablero para demostrar que el cambio se conserva.

> «Mi día reúne lo que tengo pendiente, los avisos y los eventos próximos por fecha. Sus funciones siguen siendo distintas. Una tarea como preparar la semana se puede completar. Un recordatorio tiene una hora de aviso. Un evento como la sesión de prueba tiene un inicio y un final y ocupa tiempo en la agenda. Los puedo ver juntos para organizarme y luego gestionarlos en su sección.
>
> Aquí paso al tablero y cambio la tarea Preparar la semana a En curso con el selector. También se puede mover con arrastre. La prioridad permanece alta porque solo estoy cambiando el estado. El cliente envía la versión que estaba viendo y espera la confirmación antes de mover la tarjeta. Esto evita que una edición desactualizada sobrescriba silenciosamente otra. La actualización se conserva al volver a abrir la pantalla. Los avisos de este recorrido requieren tener la aplicación abierta».

### 12:45–14:00 · De pendiente a comprado

Abre **Compra**. Señala **Mercado demo** y **Tienda demo**. En **Avena de ejemplo** pulsa **✓ Comprado**. Abre **Historial de compras** y comprueba que la avena figura allí. Regresa a **Hoy** y señala que queda **un artículo**.

> «La compra se agrupa por tienda para que pueda usar la lista cuando voy a comprar. Marco la avena como comprada. Desaparece de los pendientes y queda en el histórico de compras. Al volver a Hoy, el aviso pasa de dos artículos a uno. Estoy viendo el mismo cambio en dos pantallas de la aplicación.
>
> Esto completa el recorrido del día. Desde el resumen he pasado al entrenamiento y la comida, he actualizado una tarea y he vuelto a Hoy con los datos ya reflejados».

### 14:00–15:40 · Asistente Groq o importación Excel

Si guardaste una clave y comprobaste la conexión, desde **Hoy** pulsa **Abrir asistente → Organizar mi semana**. La sugerencia rellena «¿Cómo puedo organizar mejor mi semana?». Marca **Acepto enviar esta pregunta a Groq** y pulsa **Enviar pregunta** una vez. Muestra la respuesta y el contador restante cuando aparezcan.

> «Este asistente es una función opcional. FitLife se conecta a Groq y el modelo configurado es GPT-OSS 20B. Puedo preparar una pregunta con una sugerencia y decidir si la envío. Solo al dar el consentimiento se envía el texto de la pregunta junto con una instrucción general. Mis rutinas, mis comidas y mis tareas permanecen en la aplicación.
>
> La respuesta aparece aquí como orientación general. Yo decido qué hacer con ella. El asistente carece de permisos para cambiar mis registros. El contador tiene un máximo inicial de tres respuestas por cuenta en esta instalación. El plan, el registro y la organización se pueden usar aunque el servicio externo esté desactivado».

Si no configuraste la clave, usa este minuto y medio para Excel. Ve a **Plan → Rutinas → Importar o descargar Excel → Subir Excel**. Selecciona la [rutina ficticia de Lucía](../../outputs/pruebas-fitlife-20261125/01_lucia_martin/01_RUTINA_SEMANAL.xlsx), pulsa **Revisar archivo**, muestra las **12 filas válidas y los 3 días** y pulsa **Cancelar**. Si falla Groq durante la toma, explica que la solicitud no está disponible y pasa a Excel o a Ajustes según el tiempo.

> «La rutina que he usado se puede crear a mano o a partir de un Excel. Con esta muestra, primero reviso los días y los ejercicios que ha leído FitLife. El servidor valida el archivo antes de permitir que se guarde. En el histórico por series vuelve a calcular el volumen con los pesos y las repeticiones registrados. Cierro esta previsualización para continuar con los datos que ya tengo en la app».

Si ya elegiste un municipio y te sobran unos segundos, puedes desplegar la previsión de **AEMET** en la cabecera de Hoy. Explica que elegir un municipio permite consultar la previsión y que la ubicación mediante IGN es opcional. La consulta meteorológica y Groq dependen de Internet. [Integraciones de la versión](../INTEGRACIONES_EXTERNAS.md).

### 15:40–17:00 · Control de los datos

Abre **Ajustes → Mis datos**. Señala **Crear copia cifrada**, **Restaurar datos** y el resumen sin conexión. Si quieres mostrar la descarga, introduce una contraseña ficticia para la copia y pulsa **Descargar copia cifrada**. Quedará un archivo `.fitlife`. Puedes enseñar las opciones dentro de la app sin abrir el gestor de descargas.

> «Aquí está la opción de llevarme mis datos. La copia portable contiene los registros necesarios para trasladarlos a otra instalación. Se protege con una contraseña específica y excluye credenciales y sesiones. La restauración comprueba el archivo y conserva las relaciones entre registros. Sirve para trasladar datos manualmente.
>
> Las aplicaciones autónomas tienen su propio almacenamiento. Hay además una instantánea opcional del resumen para consultarlo sin conexión en modo de solo lectura. En esta grabación solo necesito una copia de demostración. En Mi cuenta quedan las acciones sobre la contraseña y el acceso».

### 17:00–19:00 · Arquitectura, uso de IA y pruebas

Antes de grabar, deja abiertas las dos ejecuciones de **GitHub Actions** con tu sesión de GitHub iniciada. Evita mostrar el acceso, la configuración de la cuenta y las variables de entorno.

1. **17:00–17:40.** Muestra la página 4 del PowerPoint o el [stack del README](../../README.md#stack-tecnológico).
2. **17:40–18:20.** Abre [`test_guided_session_resume_finish_and_privacy`](../../tests/test_guided.py) y señala la comprobación que evita duplicar el entrenamiento.
3. **18:20–19:00.** En [FitLife validation](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652393), enseña el commit `aefeb6d` y el resumen **FitLife**. Cambia a [Desktop compatibility](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652383) para enseñar las tres filas por sistema. Vuelve a la app antes del cierre.

> «FitLife usa una SPA en HTML, CSS y JavaScript, con FastAPI en Python 3.14. Los contratos HTTP validan las entradas. Los servicios aplican reglas como cerrar una sesión o calcular los totales y SQLAlchemy gestiona la persistencia. Esta aplicación de escritorio usa SQLite y Alembic aplica las migraciones al abrir el perfil. Elegí este núcleo compartido para reutilizar las mismas reglas en macOS, Android e iOS. Los adaptadores nativos cubren servicios del sistema, como documentos y notificaciones, y requieren pruebas específicas.
>
> En el desarrollo usé asistencia de IA para avanzar sobre requisitos que tenía que poder comprobar. Un ejemplo es la finalización del entrenamiento. La regla es que un borrador conserva el avance y que un reintento de la misma finalización devuelve el mismo resultado. Aquí se comprueba que aparece un solo entrenamiento y que otra cuenta queda aislada. Para mí, poder explicar y verificar esta regla es tan importante como tener una interfaz que funcione.
>
> Esta es la ejecución de GitHub Actions de la versión que estoy enseñando. Pasaron 406 pruebas. De ellas, 130 se repitieron en PostgreSQL para comprobar que las mismas reglas funcionan con otra base de datos. Aquí se ve el segundo flujo, que ejecuta las pruebas de Python y SQLite en Ubuntu, Windows y macOS. La ventana que acabamos de usar es la de mi Mac. Para Android e iOS tengo pruebas en emulador y simulador, y queda pendiente la validación en teléfonos físicos».

### 19:00–20:00 · Cierre

Vuelve a **Hoy** y deja unos segundos a la vista el resumen actualizado. Adapta la última parte a lo que realmente aprendiste.

> «Hemos visto cómo un día previsto se convierte en registros consultables. La sesión acabó en el historial con las series que realicé, la comida sumó lo que anoté en gramos y pude actualizar mis pendientes. Ese recorrido resume el propósito de FitLife.
>
> Con este proyecto he aprendido a montar una aplicación por dentro usando IA y a guiar el desarrollo con principios de diseño y pruebas. Mi siguiente paso sería completar los recorridos en teléfonos físicos, especialmente los avisos y la gestión de documentos. El repositorio incluye las instrucciones de evaluación y las evidencias de la versión. Gracias por ver la demostración».

## Comprobaciones antes de grabar y entregar

- **Guion corto si vas tarde.** Reduce la primera visita a Hoy a dos indicadores, omite la recarga del tablero y enseña la pantalla de copias sin descargar. Mantén el entrenamiento finalizado, la comida guardada y el cierre. Si terminas pronto, abre la tabla de un gráfico en Evolución o previsualiza el Excel.
- **Diapositivas de apoyo.** En el [PowerPoint de 1.8.5](presentacion/FitLife_TFM_Defensa_2026.pptx) usa las páginas 4 y 6 para arquitectura y proveedores, la 13 para las pruebas y la 18 para explicar el alcance por plataforma. [Validación académica](VALIDACION.md) y [paquetes de 1.8.5](../VALIDACION_1.8.5.md).
- **Aprendizaje y preguntas.** Ten preparada una decisión que puedas defender con tus palabras, por ejemplo, compartir Python y la interfaz entre plataformas o separar plan, borrador y registro. Explica qué verificaste y qué prueba lo demuestra. [Reflexión personal](REFLEXION_PERSONAL.md) · [Uso de IA](DESARROLLO_CON_IA.md).
- **Publicación.** Comprueba voz, legibilidad y captura de pantalla. Verifica el enlace con una ventana sin sesión e incorpóralo al README y al formulario. Para el acceso del evaluador, usa las credenciales del lanzador reproducible que figuran en la ficha. [Ficha de entrega](ENTREGA.md).

**Comprobaciones.** El 24/12/2026, en el paquete macOS 1.8.5, se verificaron el acceso de Alex TFM y la persistencia de rutina, dieta, entrenamientos y lista de compra al volver a abrir la aplicación. El 22/12/2026 en Chromium se comprobó el recorrido y pasaron 56 pruebas relacionadas. Para mostrar una respuesta real de Groq, configura y ensaya tu clave desde la ventana de FitLife antes de grabar.
