# Evidencias FitLife 1.2.0 — 06/12/2026

[Manifest](manifest.json): hashes de artefactos generados localmente, pruebas y pendientes. [Validación y alcance](../../../VALIDACION_1.2.0.md).

Los XML contienen resultados de 224 casos de la suite completa y 102 casos de integración repetidos en PostgreSQL. No sumar ambos totales. Los JSON nativos identifican simulador/emulador y backend o UI según el recorrido. La prueba debug Android no acredita por sí sola el APK release: su actualización y firma se verificaron por separado. Los informes iOS y escritorio de servicios externos prueban HTTP contra el backend empaquetado, no una respuesta real de Groq.

No se incluyen claves, prompts personales ni bases de datos. Los binarios están en `dist/`, fuera de Git. No hay IPA firmado instalable. La documentación y presentación previas mantienen su fecha histórica.
