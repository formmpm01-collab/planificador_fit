# Validación de la preparación del TFM

## Revisión del README del 21/12/2026

Se cotejaron las dos páginas de la convocatoria identificada en el [registro del PDF](evidencias/convocatoria.json) con el [README de FitLife 1.8.5](../../README.md).

| Punto de la convocatoria | Comprobación |
|---|---|
| 1.a–1.b Descripción y stack | El README explica el propósito, el alcance personal, las plataformas y las tecnologías por capa. |
| 1.c Instalación y ejecución | Se ejecutaron `uv sync --frozen` desde una copia limpia, las migraciones SQLite y el arranque de la demo. También se completaron el escenario ficticio de dos meses y el recorrido general en Chromium. |
| 1.d–1.e Estructura y funcionalidades | El árbol coincide con las carpetas del repositorio. La tabla describe Hoy, Plan, Organización y Ajustes, con enlaces a arquitectura y alcance funcional. |
| 1.f Usuario y contraseña de prueba | La demo creó la cuenta ficticia, aceptó las credenciales del README y eliminó su directorio temporal al cerrar. |
| 2 Código fuente en GitHub | El README enlaza el repositorio. La consulta del conector devolvió 404 y queda por confirmar el acceso del evaluador al commit de entrega. |
| 3 Despliegue o publicación | El acceso local está verificado. El README enlaza la guía de despliegue. La URL pública queda pendiente de verificación. |
| 4 Presentación | El PowerPoint adjunto contiene 21 diapositivas. La 6 cita Open-Meteo, las 13 y 19 recogen las cifras de pruebas del 06/12 y la 18 identifica los paquetes 1.2.0. Queda pendiente alinear ese contenido con la versión de defensa. |
| 5 Vídeo | Pendiente la explicación propia con captura de pantalla, su publicación y el enlace público en el README. |
| Formulario del campus | Pendiente de envío. [Ficha de entrega](ENTREGA.md). |

La suite completa local con SQLite, navegador y pruebas de sistema pasó **406 pruebas**, con **87,97 %** de cobertura de líneas Python. La ejecución separada de integración en PostgreSQL desechable pasó **130 pruebas**. Pasaron las migraciones y su comprobación de esquema en ambas bases, Ruff y Bandit. pip-audit no notificó vulnerabilidades conocidas en el entorno inspeccionado.

Se verificaron los seis archivos del [manifiesto SHA-256 de 1.8.5](evidencias/release-1.8.5/manifest.json). El [informe de la versión](../VALIDACION_1.8.5.md) recoge por separado macOS, emulador Android y simulador iOS, con sus límites de aceptación. Esta revisión documental reutiliza esos paquetes.

## Revisión histórica del 06/12/2026

FitLife 1.2.0. [Informe detallado de escritorio](../PRUEBAS_ESCRITORIO_20261206.md) y [evidencias de aquella revisión](evidencias/escritorio-20261206/).

| Comprobación | Estado y procedencia |
|---|---|
| Suite completa local | 236 casos pasan, sin omisiones; 87,07 % de líneas Python |
| PostgreSQL desechable | 107 casos de integración pasan; no se suman al total |
| Calidad | Ruff, C901 al umbral 10, B006/B012/B018/B904/C4, Bandit y pip-audit pasan |
| Migraciones y vault | Cubiertos por suite; binario macOS 1.2.0 conserva su hash y fuentes |
| Cinco perfiles | 20 Excel, cinco copias, 43 sesiones originales, cálculos, registros nuevos, hábitos, favoritos, copia semanal y fechas actuales |
| Escritorio macOS | Backend empaquetado con vault temporal, reinicio de cinco cuentas y 20 accesos cruzados rechazados. SPA automatizada en Chromium, no controles pywebview |
| Android e iOS | Evidencias previas de 1.2.0; nueva aceptación pendiente por decisión del usuario |
| Windows/Linux | Sin aceptación nativa. Se reproduce y corrige localmente la conversión CRLF de muestras del log Windows |
| Proveedores | Open-Meteo real en la primera validación 1.2.0. Groq real pendiente de clave gratuita; contratos y errores simulados |
| Presentación | 21 diapositivas estáticas, secuencias editables y diagrama de servicios externos; informe y SHA en evidencias |
| GitHub Actions | Log Windows aportado: seis fallos de archivos de muestra por CRLF. Corrección local y regresión pasan; nueva ejecución remota no verificada |
| Vídeo, acceso y campus | Pendientes de publicación y envío personal |

Esta revisión cambia pruebas, atributos Git y documentos. No cambia el código/recursos de la aplicación ni necesita nuevos instaladores. La presentación no acredita aceptación física, certificación OWASP o seguridad absoluta. [Ficha de entrega](ENTREGA.md).
