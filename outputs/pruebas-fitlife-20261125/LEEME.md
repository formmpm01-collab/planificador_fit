# FitLife: cinco usuarios ficticios para pruebas

Paquete creado el **25/11/2026** para FitLife 1.1.1. Datos sintéticos de aspecto realista, sin personas reales ni cambios en tus cuentas actuales. Son usuarios finales independientes, no una función de clientes/entrenadores.

| Carpeta | Perfil | Escenario | Sesiones históricas |
|---|---|---|---|
| 01_lucia_martin | Lucía Martín | Inicio en fuerza y organización de oficina | 9 |
| 02_diego_ruiz | Diego Ruiz | Hipertrofia de cuatro días con progresión de cargas | 12 |
| 03_sara_vega | Sara Vega | Entrenamiento general y alimentación vegetariana | 9 |
| 04_pablo_soto | Pablo Soto | Dos días de fuerza y agenda con turnos | 6 |
| 05_elena_torres | Elena Torres | Actividad regular, zona Canarias e histórico sin fecha | 7 |

## Empezar

1. Abre FitLife como lo haces habitualmente. Para conservar el escenario, usa una instalación persistente. No uses la demo TFM temporal si necesitas continuar otro día.
2. Abre **00_EMPEZAR.md** de una carpeta y registra su cuenta ficticia. No se han creado cuentas en tu aplicación.
3. Elige **carga completa mediante .fitlife** o **importación manual de Excel**. No mezcles ambos métodos en la misma cuenta.
4. Sigue CASOS_PRUEBA.md y contrasta RESULTADOS_ESPERADOS.md. Cierra sesión para cambiar de usuario.

Cada carpeta contiene **cuatro Excel**: rutina, histórico por series, dieta y organización de referencia. Los tres primeros tienen importador; organización se introduce manualmente o mediante la copia completa. Hay además una copia .fitlife cifrada y cinco documentos de uso/validación, más el JSON de resultados esperados.

Las credenciales y contraseñas de copia son públicas y ficticias; aparecen dentro de cada guía. Solo deben utilizarse en estos escenarios con datos inventados. Las copias excluyen credenciales, sesiones y códigos de recuperación. No hay una contraseña para abrir el ZIP.

## Fechas y límites

Semana de planificación: **23–29/11/2026**. Referencia para «Hoy»: **25/11/2026**. Histórico fechado: **2–22/11/2026**. Si pruebas después, filtra por esas fechas o mueve tareas/recordatorios al día de la prueba. No cambies el reloj del dispositivo. Elena usa Atlantic/Canary; las demás cuentas, Europe/Madrid.

Importar una dieta no suma consumo. El libro por series sí crea sesiones históricas. Las series incompletas no aportan volumen y los bloques vacíos no crean actividad. Elena tiene además un entrenamiento sin fecha, excluido de resúmenes temporales.

Los valores nutricionales son aproximados sintéticos, marcados como estimados. Los planes no son recomendaciones personalizadas. No hay automatismo médico, cálculo de necesidades personales ni sustitución automática por intolerancias.

La restauración conserva relaciones y no duplica al reintentar, pero no revierte cambios ni sobrescribe registros existentes. Para repetir desde cero, crea otra cuenta de prueba. No borres datos de uso personal para probar.

## Comprobación ejecutada

20 Excel generados. Las 15 importaciones de rutina, series y dieta pasan por los endpoints reales. Se crean **43 entrenamientos históricos** en total, 5 dietas, 60 comidas registradas y el resto de organización. Cada copia se restaura en una segunda cuenta temporal, se verifica, se repite con 0 nuevos y se rechaza una contraseña errónea. Se prueban las veinte lecturas cruzadas entre los cinco usuarios, todas rechazadas con 403. La base temporal se elimina al terminar.

No se modifican la app ni sus paquetes. Esta entrega prueba datos/importación mediante API/SQLite y revisión visual de los Excel, no certifica nuevos recorridos en Android/iOS o dispositivos físicos. Usa el guion para esas pruebas.

## Integridad

MANIFIESTO_SHA256.json contiene los hashes de los archivos del paquete, excepto el propio manifiesto. El ZIP incluye las cinco carpetas y esta guía, sin bases de datos, logs privados, tokens ni material de firma.

## Revisión 1.2.0 del 06/12/2026

Los cinco escenarios se han repetido con el ejecutable macOS y la suite ampliada. Ver `docs/PRUEBAS_ESCRITORIO_20261206.md` en el repositorio. Los datos de los 20 Excel y cinco copias cifradas permanecen idénticos; se actualizan documentación y manifest, conservando las fechas de referencia. Se añaden instrucciones de tiempo/IA, sin incluir claves ni prometer respuestas reales sin configurarlas. iOS y Android se validarán después.

El repositorio define las copias cifradas como binarias y los textos como LF en `.gitattributes`. Usar un checkout limpio actualizado si Windows alteró previamente las muestras mediante `core.autocrlf`. No modificar ni normalizar manualmente los bytes de una copia cifrada.
