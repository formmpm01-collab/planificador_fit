# Seguridad y desarrollo guiado por pruebas

FitLife aplica controles verificables inspirados en OWASP ASVS y OWASP Top 10. No es una certificación ni sustituye una revisión independiente antes de un despliegue con datos reales.

| Riesgo OWASP | Control aplicado | Verificación |
|---|---|---|
| A01: control de acceso | Propiedad por usuario, permisos de vínculo y revocación inmediata | pruebas de aislamiento, vínculos y compras |
| A02: fallos criptográficos | Argon2, JWT firmados, cookies HttpOnly/SameSite, tokens Google cifrados | pruebas de sesión y revocación |
| A03: inyección | Esquemas Pydantic con campos extra prohibidos y SQLAlchemy parametrizado | pruebas de validación y herramientas IA |
| A05: configuración insegura | Validación de producción, secretos por entorno, CSP, HSTS bajo HTTPS | pruebas de cabeceras y configuración |
| A07: autenticación | Rotación y revocación de refresco, CSRF y límite de intentos | pruebas de autenticación, CSRF y origen |
| A09: registro insuficiente | Logs estructurados sin cuerpos, tokens ni cadenas de consulta; auditoría de cambios | revisión de middleware y pruebas funcionales |

Cada corrección empieza con una prueba que falla, continúa con la implementación mínima y termina con la suite completa. La integración continua ejecuta Ruff, PyTest sobre SQLite y PostgreSQL, migraciones, análisis Bandit, auditoría de dependencias con pip-audit y la prueba de navegador. Ejecuta localmente `uv run ruff check app tests scripts`, `uv run bandit -q -r app -x app/static`, `uv run pip-audit` y `uv run pytest -q` antes de integrar cambios.

Las comprobaciones automatizadas reducen riesgos, pero no eliminan la necesidad de mantener dependencias actualizadas, configurar TLS, almacenar secretos en un gestor seguro y realizar pruebas de penetración proporcionales al despliegue.
