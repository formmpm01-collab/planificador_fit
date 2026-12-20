# Revisión local de FitLife 1.8.2

Versión Git `47a6c4f` en macOS, con Python 3.14.7, SQLite y Chromium. Se abrió la web en la interfaz local y se usaron datos ficticios aislados para las pruebas. No se modificó el código de aplicación. El reloj del host marca el 20 de diciembre frente al 13 de diciembre de 2026 de la sesión. Las marcas temporales del informe JUnit corresponden al host.

## Resultado

La suite funciona. Quedan problemas de contraste, un problema de reproducibilidad del paquete de fuentes de iOS y deuda de mantenimiento. No se acredita un nivel ASVS ni conformidad WCAG AA.

- `.venv/bin/pytest -q --run-e2e` dio 389 aprobadas, incluidas 117 de la carpeta e2e, sin omisiones ni errores, en 246,25 s. Se repitió con permisos de puertos y navegador tras el bloqueo del entorno aislado.
- `.venv/bin/python scripts/browser_smoke.py` pasó en base temporal, incluidos teclado, temas, copias, recuperación, Excel, agenda y compra.
- Ruff pasó en app, tests y scripts con las reglas del proyecto. También pasó en app con C901, B006, B012, B018, B904 y C4. Bandit sobre Python de app registró cero incidencias y cero errores de análisis. pip-audit no detectó vulnerabilidades conocidas en el entorno Python instalado. Esto no evalúa los componentes nativos, Bootstrap ni todos los paquetes de otras plataformas.

## 1. Accesibilidad

axe-core 4.10.3, etiquetas wcag2a, wcag2aa, wcag21a, wcag21aa y wcag22aa. Se probaron 12 vistas en 320, 390 y 1440 px, altura 900 px, en claro y oscuro. De 72 combinaciones, 24 dieron errores de contraste, con 69 apariciones de elementos contando repeticiones. Ninguna mostró desbordamiento horizontal de página.

| Vistas | Tema con errores en los tres anchos |
| --- | --- |
| Hoy, Evolución, Rutinas, Historial, Nutrición, Mi día y Recordatorios | Claro |
| Tareas | Oscuro |
| Acceso, Calendario, Compra y Ajustes | Sin errores automáticos en los estados examinados |

Priorizar el selector activo Lista sencilla/Tablero en [18-daily-tools.css](../app/static/css/components/18-daily-tools.css#L145). Texto blanco sobre #ab9cff da 2,35:1. Verificado también sin axe, con cambio de vista por Tab y Enter. En Ajustes, Fin llevó el foco a Aplicación. En claro, revisar los usos de [los colores compartidos](../app/static/css/components/01-tokens.css#L10) sobre sus fondos reales. La meta de peso da 3,97:1, el enlace móvil de compra 4,05:1 y la navegación de Plan 4,46:1. Para estos textos se requieren [4,5:1 según WCAG 2.2, criterio 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).

Quedan resultados indeterminados en contraste, atributos ARIA y enlaces en texto. Durante el análisis se observaron peticiones a /components/ con 404. En la comprobación sin axe se cargaron correctamente los 26 módulos de /static/css/components/. Revisar manualmente estados de foco, diálogos, errores, zoom, lectura con VoiceOver y TalkBack y dispositivos táctiles. [Límites de las herramientas automáticas según W3C](https://www.w3.org/WAI/test-evaluate/tools/selecting/).

## 2. Seguridad e integridad

Se contrastaron [SECURITY.md](../SECURITY.md), la política HTTP, autenticación, configuración, límites de peticiones y acceso a recursos con las pruebas del repositorio. La portada y /health/ready respondieron 200. Se observaron CSP con scripts del propio origen, bloqueo de marcos y nosniff. La suite cubre aislamiento entre cuentas, CSRF, revocación y recuperación, límites de entrada, copias cifradas, validación de importaciones y registros sin cuerpos sensibles. La cookie de renovación usa HttpOnly y SameSite Strict. Secure y HSTS dependen de la configuración segura. El servidor local HTTP no verifica TLS de producción.

Como mejora de privacidad, [el servicio de recursos](../app/services/resources.py#L68) distingue un registro inexistente (404) de uno ajeno (403). Valorar una respuesta externa uniforme si se quiere ocultar la existencia del registro. La comprobación de propiedad impide leer el contenido. El limitador SQLite se comparte en un solo host. Revisar la estrategia si cambia la arquitectura.

[OWASP Top 10:2025](https://owasp.org/Top10/2025/) orienta la revisión de riesgos. Para declarar un nivel [ASVS](https://asvs.owasp.org/) falta una matriz de requisitos aplicables con evidencia individual. No se probaron PostgreSQL, infraestructura de producción ni integraciones externas reales.

## 3. Pruebas y paquetes

Los SHA-256 de los 19 archivos fuente enumerados y del ejecutable macOS, APK, AAB y ZIP de simulador coinciden con el [manifiesto](tfm/evidencias/release-1.8.2/manifest.json). No se recompilaron ni se ejecutaron esos binarios en esta revisión. Android e iOS quedan pendientes de validación nativa, lectores de pantalla y dispositivos físicos. El ZIP de simulador no es un IPA para iPhone.

[La prueba de preparación de iOS](../tests/test_ios_build_tools.py#L35) escribe en dist/ios-source mediante [prepare_sources](../scripts/build_ios_offline.py#L35). Al repetir la suite cambió el SHA-256 del ZIP de fuentes. El último fue `423f5d196b267cb1051f286bc68e8474f698243c655988ac471ee801ad501949`. Coincide con preparation.json, pero difiere del fichero .sha256 y del manifiesto histórico. El backend interior mantiene el hash del simulador. Aislar el destino de las pruebas en tmp_path, normalizar fechas y permisos del ZIP y generar la suma junto al archivo antes de distribuirlo. Conservar las evidencias históricas.

## 4. Mantenimiento

La revisión adicional de Ruff PLR0911, PLR0912, PLR0913 y PLR0915 solo señaló PLR0913. Hay 14 firmas con más de cinco argumentos. Cinco están en rutas HTTP y nueve en servicios o repositorios. Empezar por [ResourceService.list](../app/services/resources.py#L76) y [ResourceRepository.list](../app/repositories/resources.py#L44), que reenvían ocho opciones por posición. Agrupar filtros y paginación en un objeto validado manteniendo la API. Evitar cambios mecánicos en las firmas de FastAPI. En la SPA conviene separar el marcado largo de [Mi día](../app/static/js/organization-page.js#L15) de la coordinación de eventos y peticiones.

Los resultados locales de esta ejecución están en `artifacts/quality/review-local/`. Usar full.xml, smoke.log, bandit.json, dependencies.log y verified.json. Los archivos de intentos previos no representan la ejecución final.
