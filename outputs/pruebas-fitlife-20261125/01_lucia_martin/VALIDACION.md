# Validación del material: Lucía Martín

Ejecutada el **25/11/2026** en una base SQLite temporal independiente, con migraciones Alembic desde cero. No se abrió la base personal ni se crearon estas cuentas en tu instalación.

- Libros 01, 02 y 03 aceptados por los parsers y endpoints reales de previsualización y confirmación.
- 9 sesiones importadas y una advertencia intencionada. Sesiones vacías descartadas.
- Importación por series repetida con la misma clave: mismo resultado, sin duplicados. Cambiar el título con la misma clave: 409.
- Volúmenes contrastados con sumas de series completas; nutrientes contrastados con cálculo decimal independiente desde gramos.
- Registro de comida repetido con la misma clave: mismo id, sin duplicado.
- Copia generada por el exportador de FitLife, restaurada en otra cuenta nueva y contrastada para los 14 tipos de recursos.
- Repetición de la restauración: 0 nuevos. Contraseña equivocada: 422, sin escribir.
- Compra: ocho pendientes y dos registros históricos preservados al restaurar.
- Acceso directo a una tarea de otra cuenta: 403. Se comprueban también las veinte combinaciones entre los cinco perfiles originales.
- Excel sin fórmulas ni macros y por debajo de 2 MB. Las hojas se renderizan para revisar su presentación.

Esta validación usa API/TestClient y SQLite. No vuelve a ejecutar toda la suite del producto ni acredita nuevos recorridos de navegador, APK, simulador o dispositivo físico. No cambia código de aplicación ni reconstruye binarios. Las pruebas nativas siguen teniendo el alcance documentado en el proyecto.

## Repetición con FitLife 1.2.0 — 06/12/2026

Este perfil pasa de nuevo con sus archivos originales: restauración e idempotencia, tres Excel importables, rechazo del Excel de referencia, cálculos, entrenamiento/comida, tareas y compra, hábitos, favoritos, copia semanal y ventana de hoy más dos días en su zona. El ejecutable macOS conserva identidad y actividad al reiniciar. La SPA se recorre en Chromium conectado a ese backend, en claro/oscuro. No es automatización de la ventana pywebview.

La revisión conjunta prueba las 20 lecturas cruzadas entre los cinco perfiles, rechazadas. Se conserva el histórico de noviembre y se añaden datos temporales actuales solo durante la prueba. No se modifican los Excel ni la copia original, ni tus cuentas personales. Android/iOS se probarán después. El envío real Groq requiere clave gratuita y no está acreditado. Informe: `docs/PRUEBAS_ESCRITORIO_20261206.md`.

El paquete incorpora `.gitattributes` en el repositorio para impedir conversión CRLF de las copias cifradas y estabilizar hashes de textos en Windows. Se ha probado un checkout temporal con `core.autocrlf=true`.
