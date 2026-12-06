# Elena Torres: guía de prueba

Perfil sintético P05: Actividad regular, zona Canarias e histórico sin fecha. No corresponde a una persona real. Rutinas y cantidades sirven para probar software, no como pauta personal de salud.

## Crear la cuenta

Esta cuenta **no está creada en tu instalación**. Regístrala desde la pantalla de acceso de FitLife:

- Nombre: **Elena Torres**.
- Correo de prueba: **elena_torres@example.com**.
- Contraseña sugerida, ficticia y pública: **FitLife-Prueba-05-2026!**.
- Zona horaria: **Atlantic/Canary**, en Ajustes → Mi cuenta.

No se reciben correos en esta dirección de ejemplo. No uses la contraseña para una cuenta real ni habilites envío de correo para estos perfiles. Usa cada carpeta en una cuenta diferente y cierra sesión antes de cambiar. No existen roles de entrenador o cliente.

## Opción A: probar el escenario completo

1. Crea una cuenta nueva. No añadas registros ni objetivos manuales todavía. Cambia la zona al valor anterior.
2. Abre **Ajustes → Mis datos → Restaurar copia**.
3. Selecciona **04_ESCENARIO_COMPLETO.fitlife**.
4. Escribe la contraseña de la copia: **FitLife-Copia-05-2026!**. Es distinta de la contraseña de acceso.
5. Confirma la restauración. Resultado esperado en una cuenta vacía: **63 registros creados**. Los ajustes personales se restauran aparte del contador.
6. Consulta Hoy, Plan y Organización. Comprueba RESULTADOS_ESPERADOS.md y sigue CASOS_PRUEBA.md.

La copia contiene 1 rutina, 7 entrenamientos, 1 dieta, 12 comidas registradas, 8 tareas, 10 artículos con 2 compras en el histórico, agenda, recordatorios, medidas, objetivos, hábitos y favoritos. No contiene identidad, contraseña, sesiones de acceso ni códigos de recuperación. Debes registrar la cuenta por separado. El nombre y la zona del perfil tampoco cambian al restaurar.

Restaurar la misma copia de nuevo debe mostrar **0 registros creados**. Si ya tenías ajustes o metas en la cuenta, la restauración puede conservarlos: utiliza una cuenta nueva para obtener el escenario exacto.

## Opción B: probar los importadores Excel

Usa otra cuenta vacía si ya has elegido la opción A. No mezcles ambas cargas en la misma cuenta: las importaciones generarían planes adicionales.

1. Para importar solo la planificación, en **Plan → Entrenamiento → Subir Excel**, elige **01_RUTINA_SEMANAL.xlsx**, nombre «P05 Rutina semanal» y lunes **23/11/2026**. Revisa y guarda.
2. Como alternativa al paso 1, elige **02_HISTORICO_SERIES.xlsx**. Nombre «P05 Rutina con histórico», mismo lunes, mapeo de días tal como está. Crea **una rutina y 7 sesiones**. La advertencia de una serie pendiente es intencionada y no impide guardar.
3. **Elige 01 o 02, no ambos**, salvo que quieras comparar dos rutinas independientes. Las notas/cargas de descanso completas están en 01; el formato por series guarda su propia planificación de objetivo y no todas esas columnas.
4. En **Plan → Nutrición → Subir Excel**, elige **03_DIETA_SEMANAL.xlsx**, nombre «P05 Menú semanal», lunes **23/11/2026**. Revisa y guarda.
5. Los planes se importan como borradores. Revisa y activa la rutina y dieta desde sus formularios.
6. Configura metas y hábitos según FICHA_PERFIL.md. Introduce tareas, compra, agenda y medidas utilizando **05_ORGANIZACION_REFERENCIA.xlsx** como referencia.

**05_ORGANIZACION_REFERENCIA.xlsx no tiene importador**. No lo subas como rutina o dieta. La carga automática de esos datos se realiza con la copia de la opción A.

Importar la dieta no registra comidas. Para probar el consumo, pulsa «Registrar esta comida» y confirma los gramos. Importar el libro por series sí añade el histórico realizado; el bloque SESIÓN 5 vacío no crea actividad.

## Fechas y actualización del escenario

Referencia fija: **25/11/2026**, semana **23–29/11/2026**. El histórico fechado abarca **2–22/11/2026**. No se cambia el reloj del equipo. Si pruebas más tarde, consulta esas fechas en filtros y calendario. Para comprobar «Hoy y próximos 2 días», edita las tareas y recordatorios con fechas actuales y compara su comportamiento, no el total temporal fijado en esta documentación.

Las fechas históricas de entrenamiento se importan a 00:00 de la zona del perfil. No se inventan minutos ni esfuerzo. No hay borradores de entrenamiento en la copia: empieza uno desde la rutina para probar el diario guiado.

## Archivos de esta carpeta

- FICHA_PERFIL.md: identidad ficticia, configuración y propósito del caso.
- CASOS_PRUEBA.md: pasos y resultados para la prueba manual.
- RESULTADOS_ESPERADOS.md y .json: cifras de referencia, volúmenes y nutrientes.
- VALIDACION.md: comprobaciones realmente ejecutadas y sus límites.
- Tres Excel importables y un Excel de referencia manual, más una copia cifrada.
