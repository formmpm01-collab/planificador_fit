# Guion manual: Elena Torres

Punto de partida: opción A completada y una cuenta vacía. Ejecuta primero los casos de lectura y luego los que modifican datos. Los contadores de referencia dejan de ser exactos cuando cambias el escenario.

| Caso | Función | Acción | Resultado esperado |
|---|---|---|---|
| 01 | Registro e identidad | Crear la cuenta y configurar su zona. | Se muestra Elena Torres y solo datos de esta cuenta. |
| 02 | Restauración completa | Restaurar 04 con su contraseña. | Se crean 63 registros en cuenta vacía. |
| 03 | Repetición y error | Repetir restauración. Probar después una contraseña incorrecta. | 0 nuevos; contraseña errónea rechazada sin cambios. |
| 04 | Resumen temporal | Consultar Hoy el 25/11 o adaptar las fechas al día real. | Tres tareas en la ventana; completadas/desactivados no aparecen como pendientes. |
| 05 | Tablero | Mover una tarea con asa/ratón, editar prioridad y recargar. | Estado y prioridad persisten, título y fecha se conservan. |
| 06 | Compra | Agrupar por tienda, descargar lista y marcar un pendiente como comprado. | Pendientes bajan de 8 a 7 e histórico sube de 2 a 3. |
| 07 | Agenda | Abrir evento puntual, recurrente y jornada libre. | Horas de la zona correcta y día completo sin desplazar fecha. |
| 08 | Excel | En otra cuenta vacía, previsualizar 01 o 02 y 03. | Archivos aceptados; 02 avisa de una serie pendiente. |
| 09 | Entrenamiento | Iniciar un día de rutina, registrar dos series y guardar. Cambiar de ejercicio y volver. | Los valores persisten; aún no hay nuevo entrenamiento finalizado. |
| 10 | Descanso | Iniciar un descanso corto, silenciar y volver a activar sonido. | Temporizador completo, aviso visual y sonido si el sistema lo permite. App abierta. |
| 11 | Finalización | Finalizar el borrador y recargar histórico. | Un entrenamiento nuevo con series y volumen calculado. |
| 12 | Comida | Registrar un desayuno del plan con 50 g más de avena. | La nueva comida suma 190 kcal, 6,5 g proteínas, 31 g carbohidratos y 3,5 g grasas respecto al desayuno base. |
| 13 | Hábitos y medidas | Marcar un hábito y añadir una medida. | La vista y el histórico muestran el cambio solo en esta cuenta. |
| 14 | Aislamiento | Cerrar sesión y entrar en otro de los cinco perfiles. | No aparecen tareas P05 ni registros privados del anterior. |
| 15 | Persistencia | Cerrar y abrir FitLife sin borrar almacenamiento. | Cuenta, planes y cambios permanecen. |
| 16 | Cuenta | Conservar una copia; probar cambio de contraseña y generar código de recuperación local. | Se revocan sesiones al cambiar contraseña; guardar el código nuevo fuera de la app. |

## Registro de la prueba

Completa una fila por caso y plataforma. No marques un caso como probado en iOS/Android por haberlo visto solo en navegador móvil.

| Caso | Escritorio / Android / iOS | Versión y dispositivo | Fecha | Resultado observado | Evidencia |
|---|---|---|---|---|---|
| | | | | | |

Para un estado inicial limpio, crea otra cuenta de prueba. Repetir la copia no deshace modificaciones ni sobrescribe datos existentes. El borrado de cuenta es opcional al terminar y requiere contraseña actual y confirmación.

## Casos añadidos para 1.2.0

| Caso | Acción | Resultado esperado y límite |
|---|---|---|
| 17 | Abrir Hoy → Tiempo y consultar ciudad | No consulta hasta pulsar; previsión de tres días o error controlado |
| 18 | Abrir el asistente sin clave | Cinco respuestas restantes y envío desactivado; no solicita datos de tu perfil |
| 19 | Configurar clave Groq gratuita con contraseña y consentimiento | Clave cifrada; respuesta real pendiente de credenciales para la aceptación |
| 20 | Repetir favorito, copia semanal y marca de hábito | Sin duplicados de la misma operación |
| 21 | Crear tareas/avisos para hoy y los tres próximos días | Hoy y dos días más aparecen; el cuarto queda fuera según la zona |

La suite simula proveedores, fallos y agotamiento de cuota. No confundir esos resultados con una llamada real de IA o con aceptación nativa de móviles.
