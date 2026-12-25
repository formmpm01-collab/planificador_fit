# Validación de la preparación del TFM

## Revisión del README y de la entrega del 24/12/2026

Se cotejaron las dos páginas de la convocatoria identificada en el [registro del PDF](evidencias/convocatoria.json) con el [README de FitLife 1.8.5](../../README.md).

| Punto de la convocatoria | Comprobación |
|---|---|
| 1.a–1.b Descripción y stack | El README explica el propósito, el alcance personal, las plataformas y las tecnologías por capa. |
| 1.c Instalación y ejecución | Se ejecutaron `uv sync --frozen` desde una copia limpia, las migraciones SQLite y el arranque de la demo. También se completaron el escenario ficticio de dos meses y el recorrido general en Chromium. |
| 1.d–1.e Estructura y funcionalidades | El árbol coincide con las carpetas del repositorio. La tabla describe Hoy, Plan, Organización y Ajustes, con enlaces a arquitectura y alcance funcional. |
| 1.f Usuario y contraseña de prueba | La demo creó la cuenta ficticia, aceptó las credenciales del README y eliminó su directorio temporal al cerrar. |
| 2 Código fuente en GitHub | Repositorio privado confirmado con la cuenta propietaria. El 24/12 no figuraban colaboradores adicionales ni invitaciones pendientes. Falta justificar la privacidad y dar acceso al evaluador. |
| 3 Despliegue o publicación | El acceso local está verificado. El README enlaza la guía de despliegue. La URL pública queda pendiente de verificación. |
| 4 Presentación | [PowerPoint de 1.8.5](presentacion/FitLife_TFM_Defensa_2026.pptx) adjunto al código. Incluye 21 diapositivas con notas, AEMET y Groq, cifras de pruebas y estado por plataforma. |
| 5 Vídeo | Pendiente la explicación propia con captura de pantalla, su publicación y el enlace público en el README. |
| Formulario del campus | Pendiente de envío. [Ficha de entrega](ENTREGA.md). |

En una copia limpia de los archivos versionados con los cambios de esta revisión, `uv sync --frozen` preparó el entorno. La [suite completa local](evidencias/validacion-1.8.5.json) con SQLite, Chromium y pruebas de sistema pasó **406 pruebas**, con **87,97 %** de cobertura de líneas Python. La ejecución separada de integración en PostgreSQL desechable pasó **130 pruebas**. Pasaron las migraciones y su comprobación de esquema en ambas bases, Ruff y Bandit. pip-audit no notificó vulnerabilidades conocidas en el entorno inspeccionado.

Se verificaron los seis archivos del [manifiesto SHA-256 de 1.8.5](evidencias/release-1.8.5/manifest.json). El [informe de la versión](../VALIDACION_1.8.5.md) recoge por separado macOS, emulador Android y simulador iOS, con sus límites de aceptación. La documentación y los scripts de QA mantienen las fuentes y los recursos de esos paquetes. En el Mac de la defensa se verificó la reapertura del perfil ficticio de grabación. La cuenta temporal del evaluador se comprobó por separado.

### Presentación y evidencias

La presentación que acompaña al código tiene SHA-256 `d0f0524655a26836521f7b5f1ac5f082f82e379646e049d2482927dd90f4b444`. Se renderizaron las 21 páginas y se comprobaron las notas y las diez tablas editables con Artifact Tool. Microsoft PowerPoint para Mac abrió una copia con el mismo hash y reconoció las 21 diapositivas. En la vista previa de macOS se encontraron las diez tablas y los 358 fragmentos de texto de las diapositivas, normalizados para comparar letras y cifras.

El [informe local](evidencias/validacion-1.8.5.json) identifica la base `a1be92a` y los cambios de trabajo. Los hashes de los ficheros de ejecución corresponden a resultados locales en `artifacts/quality/entrega-tfm-20261224/`, fuera de Git. Para repetir las pruebas, sigue los [comandos de calidad](CALIDAD.md#reproducción).

Al preparar la entrega se sustituyeron las rutas personales de tres informes históricos por rutas relativas. El [manifiesto de 1.7.6](evidencias/release-1.7.6/manifest.json) conserva el hash anterior del registro CSS y el del archivo anonimizado. Los hashes de los binarios no cambiaron.

## Clon del repositorio y GitHub Actions del 25/12/2026

Se clonó `0e31f36` desde el repositorio privado con `core.autocrlf=true`. Los 930 archivos versionados coincidieron byte por byte con los originales. Pasaron 11 pruebas de integridad y restauración de muestras. En macOS se comprobó el inicio de sesión del evaluador con Chromium, el registro en un servidor local persistente y el arranque de escritorio desde las fuentes.

Se construyó una copia temporal de FitLife.app desde ese clon. Con datos aislados se verificaron el alta, la persistencia tras reiniciar, la recuperación sin conexión y el borrado de la cuenta mediante la API del ejecutable. El SHA-256 del ejecutable de prueba fue `706490295464fbe5b85b3b0546dce8414908f88212121987d196d555f58226a9`. El paquete de la defensa se conservó intacto.

Al actualizar el clon a `aefeb6d` se volvieron a comparar los 930 archivos. La suite local pasó 406 casos con el 87,97 % de cobertura de líneas Python, más la repetición de 130 integraciones en PostgreSQL 17. Pasaron las migraciones de PostgreSQL, Ruff, Bandit, pip-audit, cinco mutaciones de la regla de volumen y el recorrido de navegador.

La [validación en GitHub Actions](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652393) y la [compatibilidad en Ubuntu, Windows y macOS](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652383) corresponden a la subida de `aefeb6d`. El [informe de las cuatro ejecuciones](evidencias/actions-aefeb6d.json) reúne también los resultados de la solicitud de cambios. Cada entrada identifica su evento, sus trabajos y los enlaces a GitHub.

En cada sistema, el trabajo de compatibilidad pasó 273 casos, incluida la [prueba del servidor temporal y de las credenciales de evaluación](../../tests/test_tfm_demo.py). Los 133 casos que se omiten en ese trabajo requieren `--run-e2e` y pertenecen a la fase de navegador y sistema del flujo completo en Ubuntu. Repetir el mismo caso en varios sistemas o bases de datos no aumenta el total de pruebas distintas.

### Ensayo del guion fuera del día de preparación

Se abrió el ejecutable de defensa de macOS identificado en el [manifiesto de 1.8.5](evidencias/release-1.8.5/manifest.json) con una carpeta temporal. Se crearon datos ficticios del día 24 y se siguió el guion el día 25 desde WebKit conectado al servidor del ejecutable. Se comprobó el control del descanso, el entrenamiento de 320 kg, el registro de 400 kcal, la agenda por fecha, la prioridad de la tarea, el cambio de dos artículos a uno, la previsualización de Excel y la persistencia tras recargar. Se abrió el asistente sin enviar una consulta a Groq. La automatización manejó WebKit y dejó intacto el perfil de grabación. Queda el ensayo personal del sonido y los controles de la ventana nativa.

### Historial de ejecuciones

| Commit | Ejecución verificada en GitHub | Alcance |
|---|---|---|
| `aefeb6d` | [Validación](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652393) y [compatibilidad](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652383) de la rama correctas | 406 pruebas superadas y 130 repetidas en PostgreSQL. Cobertura del 88,00 % en la fase SQLite. Cinco mutaciones detectadas y recorrido de navegador correcto. |
| `aefeb6d` | [Validación](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765657047) y [compatibilidad](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765656978) de la solicitud de cambios correctas | Mismos recuentos en la segunda ejecución. Los ocho trabajos de ambos eventos terminaron correctamente. |
| `0e31f36` | [Compatibilidad](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51585321772) correcta | Python y SQLite en Ubuntu, Windows y macOS. El recorrido interactivo nativo de Windows y Linux sigue pendiente. |
| `0e31f36` | [Validación de la rama](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51585267634) y [de la solicitud de cambios](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51585321795) fallidas en la subida final | En las dos ejecuciones pasaron 406 pruebas y se repitieron 130 en PostgreSQL. GitHub rechazó la subida de archivos por falta de cuota. |
| `3b2f58c` | [Validación](https://github.com/formmpm01-collab/planificador_fit/actions/runs/50888817436) y [compatibilidad](https://github.com/formmpm01-collab/planificador_fit/actions/runs/50888817733) correctas | Validación en Ubuntu y pruebas de Python y SQLite también en Windows y macOS |
| `eb7062b` | [Construcción nativa](https://github.com/formmpm01-collab/planificador_fit/actions/runs/50887654126) correcta | Paquetes compilados en los tres sistemas. Quedan pendientes los recorridos interactivos de Windows y Linux |

Tras el fallo de cuota, el [flujo de validación](../../.github/workflows/test.yml) mantiene las mismas comprobaciones. Cuando pasan, el resumen de Actions incluye las pruebas, las integraciones repetidas, la cobertura de la fase SQLite y las mutaciones. Las capturas y los informes de diagnóstico se intentan subir solo si hay un fallo y se conservan siete días. La cobertura local incluye también la ejecución de navegador y sistema.

El cambio de documentación `a1be92a` se publicó con `[skip ci]`. Para el commit que se entregue, revisa [las ejecuciones de Actions](https://github.com/formmpm01-collab/planificador_fit/actions) filtrando por su identificador. Los resultados de la tabla pertenecen a los commits indicados.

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
