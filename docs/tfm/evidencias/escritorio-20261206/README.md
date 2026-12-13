# Evidencias de escritorio — 06/12/2026

[Informe funcional](../../../PRUEBAS_ESCRITORIO_20261206.md) y [manifest](manifest.json). Suite completa: 236 casos sin fallos ni omisiones, 87,07 % Python. Los 107 casos repetidos en PostgreSQL no se suman de nuevo. Los XML omiten el hostname del equipo.

`desktop-five.json` identifica por SHA-256 el ejecutable macOS y los cinco perfiles sintéticos, con reinicio, 20 accesos cruzados rechazados y la SPA en Chromium. No automatiza los controles de la ventana pywebview ni acredita otros SO/móviles. Las capturas locales están en `artifacts/quality/desktop-five-20261206/`.

La regresión Windows reproduce el error CRLF antes de `.gitattributes` y verifica después un checkout con `core.autocrlf=true`, bytes, hashes y descifrado. La nueva ejecución real de Actions queda pendiente de publicar los cambios.

La presentación tiene 21 diapositivas estáticas y diagrama de servicios externos. La validación estructural y visual no equivale a apertura interactiva en PowerPoint. Groq real requiere credenciales y no está acreditado. Android/iOS se probarán después. No hay bases ni secretos en estas evidencias.

El ZIP de muestras identificado por este manifest es un artefacto histórico. En la
[limpieza del 13/12](../../../LIMPIEZA_REPOSITORIO_20261213.md) se retiró su copia
duplicada del árbol actual; se conservan las muestras originales y el artefacto
anterior en el historial Git. `scripts/package_samples.py` genera un ZIP nuevo en
`artifacts/` con su propio checksum; no debe confundirse con el hash histórico.
