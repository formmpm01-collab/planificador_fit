# Alcance, requisitos y aceptación

> Revisión de [FitLife 1.8.5](../VALIDACION_1.8.5.md) del 24/12/2026. [Catálogo funcional](../FUNCIONALIDADES.md), [servicios opcionales](../INTEGRACIONES_EXTERNAS.md) y [resultados y límites](VALIDACION.md).

## Problema y usuario

Una persona necesita consultar su planificación y registrar lo que ha hecho sin repartir rutinas, dietas, tareas y compra entre hojas y aplicaciones distintas. FitLife reúne esos datos localmente y conserva histórico. No diagnostica ni prescribe tratamientos o dietas médicas. Los ejemplos son ficticios, no recomendaciones personalizadas.

## Alcance cerrado para la entrega

Cada cuenta tiene su propio diario de entrenamiento y alimentación, agenda, tareas y compra. El usuario puede importar Excel, trasladar datos mediante copias cifradas y consultar su evolución. AEMET, la ubicación aproximada con IGN y el asistente de Groq son opcionales.

Quedan fuera del alcance evaluado: generación de planes/acciones por IA, sincronización Google, entrenadores, administración, pagos, publicación en tiendas, sincronización entre dispositivos y certificación de seguridad. iOS, Windows/Linux y dispositivos físicos conservan su estado de desarrollo, sin declararse plenamente aceptados.

## Criterios de aceptación del producto

| ID | Requisito verificable | Aceptación | Evidencia |
|---|---|---|---|
| RF01 | Registro y acceso personal | Otra cuenta no lee ni modifica registros ajenos | `tests/test_api.py`, `tests/test_resource_journeys.py` |
| RF02 | Rutina importable | Descargar Excel, revisar errores y guardar únicamente un conjunto válido | `tests/test_excel_templates.py`, `tests/test_training_sets.py`, smoke navegador/Android |
| RF03 | Entrenamiento guiado | Un ejercicio visible, series conservadas, borrador distinto de actividad finalizada | `tests/test_guided.py`, `scripts/browser_smoke.py` |
| RF04 | Evolución | Volumen de pares completos y conservación de segundos por serie | `tests/test_training_sets.py`, `tests/test_guided.py` y `tests/test_progress_insights.py` |
| RF05 | Dieta y consumo | El plan no suma consumo; los gramos registrados calculan nutrientes | `tests/test_guided.py`, `tests/test_resource_journeys.py` |
| RF06 | Organización | Mi día agrupa tareas, eventos y recordatorios. Lista y Tablero guardan cambios con control de versión. Compra se organiza por tienda | `tests/test_organization_overview.py`, `tests/e2e/test_organization_unified.py`, `tests/test_task_board.py` y `tests/test_shopping_stores.py` |
| RF07 | Resumen diario | Muestra objetivos y avisos de hoy y dos días más según zona | `tests/test_upcoming_summary.py` |
| RF08 | Copias | Cifrado, validación completa, relaciones y ausencia de duplicados | `tests/test_personal_tools.py` |
| RF09 | Previsión municipal de AEMET | Consulta automática tras elegir municipio y cinco días desplegables. IGN requiere permiso y las coordenadas no se guardan | `tests/test_weather_api.py` y `tests/e2e/test_external_services.py` |
| RF10 | Tres respuestas de Groq por cuenta e instalación | Consentimiento en cada envío, cuota atómica, reintentos sin duplicados y clave cifrada. FitLife no adjunta el perfil | `tests/test_assistant.py` y `tests/e2e/test_external_services.py` con proveedor simulado |
| RF11 | Escenarios de usuario | Reproducir cinco copias y 20 Excel, registros y persistencia sin mezclar cuentas | `tests/test_sample_scenarios.py`, `tests/test_sample_pack.py`, E2E y runner macOS |
| RN01 | Uso local | Loopback y persistencia fuera del ejecutable | `tests/test_desktop.py`, QA nativa macOS/móvil |
| RN02 | Interfaz adaptable | Temas, teclado y ausencia de desbordamientos en tamaños probados | `scripts/browser_smoke.py`, `scripts/cross_browser_smoke.py` |
| RN03 | Escrituras seguras | Rechazar versión obsoleta y reintentos inconsistentes | Pruebas CRUD, diario y tablero |
| RN04 | Migraciones | Instalación vacía y actualización conservan datos | `tests/test_migrations.py`, QA PostgreSQL |
| RN05 | Acceso del evaluador | Las credenciales de evaluación abren una base temporal independiente. El perfil de la grabación se conserva solo en el Mac de la defensa | `tests/test_tfm_demo.py` y [guion](DEMO_Y_VIDEO.md) |

La existencia de un test no acredita su ejecución en un commit distinto ni la aceptación de todos los adaptadores nativos. El informe fecha los resultados observados.

## Criterios académicos de entrega

| PDF de la convocatoria | Respuesta | Pendiente |
|---|---|---|
| 1.a Descripción | README y memoria | Revisión del alumno |
| 1.b Stack | README y decisiones | Ninguno de redacción |
| 1.c Instalación/ejecución | Comandos y demo aislada | Ensayo en equipo del evaluador |
| 1.d Estructura | Árbol del README | Ninguno de redacción |
| 1.e Funcionalidades | README, RF01-RF11 y vídeo | Grabar demostración |
| 1.f Usuario y contraseña | Cuenta demo reproducible | Usar únicamente modo TFM |
| 2 Código GitHub | Repositorio privado | Justificar la privacidad, conceder acceso al revisor y confirmar el commit |
| 3 Funcionamiento accesible, recomendado | Arranque local de FitLife desde el README | Añadir URL de despliegue si se publica |
| 4 Slides | [PowerPoint de 1.8.5](presentacion/FitLife_TFM_Defensa_2026.pptx) adjunto al código | Comprobar el enlace con acceso de revisor |
| 5 Vídeo propio y pantalla | Guion y recorrido preparados | Grabar, publicar y añadir URL |
| Formulario del campus | Ficha de `ENTREGA.md` | Completar datos y enviar personalmente |

## Cierre de calidad

Para el commit de entrega: suite SQLite y PostgreSQL, migraciones, Ruff, Bandit, auditoría de dependencias y navegador. Conservar enlaces de Actions y hash de los binarios utilizados. Una build firmada o un porcentaje de cobertura no certifican OWASP. Cualquier fallo o bloqueo se anota, sin convertirlo en un resultado satisfactorio.
