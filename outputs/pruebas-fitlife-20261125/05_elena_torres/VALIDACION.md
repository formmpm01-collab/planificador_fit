# Validación del material: Elena Torres

Ejecutada el **25/11/2026** en una base SQLite temporal independiente, con migraciones Alembic desde cero. No se abrió la base personal ni se crearon estas cuentas en tu instalación.

- Libros 01, 02 y 03 aceptados por los parsers y endpoints reales de previsualización y confirmación.
- 7 sesiones importadas y una advertencia intencionada. Sesiones vacías descartadas.
- Importación por series repetida con la misma clave: mismo resultado, sin duplicados. Cambiar el título con la misma clave: 409.
- Volúmenes contrastados con sumas de series completas; nutrientes contrastados con cálculo decimal independiente desde gramos.
- Registro de comida repetido con la misma clave: mismo id, sin duplicado.
- Copia generada por el exportador de FitLife, restaurada en otra cuenta nueva y contrastada para los 14 tipos de recursos.
- Repetición de la restauración: 0 nuevos. Contraseña equivocada: 422, sin escribir.
- Compra: ocho pendientes y dos registros históricos preservados al restaurar.
- Acceso directo a una tarea de otra cuenta: 403. Se comprueban también las veinte combinaciones entre los cinco perfiles originales.
- Excel sin fórmulas ni macros y por debajo de 2 MB. Las hojas se renderizan para revisar su presentación.

Esta validación usa API/TestClient y SQLite. No vuelve a ejecutar toda la suite del producto ni acredita nuevos recorridos de navegador, APK, simulador o dispositivo físico. No cambia código de aplicación ni reconstruye binarios. Las pruebas nativas siguen teniendo el alcance documentado en el proyecto.
