# Pruebas funcionales locales — 13 de diciembre de 2026

## Objetivo y límites

Comprobar el arranque y los recorridos de FitLife con una cuenta ficticia que acumula dos meses de actividad. No se utiliza la base personal, no se despliega infraestructura y no se llama a proveedores reales con credenciales personales. Los datos no son registros de una persona ni recomendaciones de salud.

Esta ejecución añade herramientas de QA y documentación; no cambia el código ni los recursos de la aplicación. Android e iOS comparten esas fuentes, pero **esta ejecución no constituye aceptación de sus contenedores nativos ni de dispositivos físicos**. No requiere reconstruir binarios sin cambios de producto.

## Repetir el escenario

Desde la raíz, después de instalar las dependencias bloqueadas:

```sh
uv sync --frozen
uv run playwright install chromium
uv run python scripts/run_functional_qa.py
```

El script migra una SQLite nueva en `.cache/functional-qa/FECHA-HORA`, sirve únicamente en `127.0.0.1` e imprime su URL. Utiliza el modo de desarrollo, reservado a datos ficticios; no es el vault de una instalación personal. Cada ejecución crea un escenario nuevo. Ctrl+C detiene el servidor; la base de pruebas se conserva como evidencia. Los secretos del runtime permanecen en memoria; no se guarda un archivo de configuración para reabrir esa instancia.

Credenciales públicas **exclusivas de este escenario ficticio**:

- Correo: `pruebas.fitlife@example.com`.
- Contraseña: `FitLife-Pruebas-2026!`.
- Segunda cuenta: `aislamiento.fitlife@example.com`, con la misma contraseña ficticia.

Abrir la URL en una ventana privada para no mezclar sesiones. La cuenta secundaria contiene importaciones independientes; nunca recibe los registros de la principal. Las pruebas destructivas de cuenta utilizan otros runtimes desechables.

Para verificar y cerrar automáticamente, utilizar `--check`. Los informes y capturas se escriben en `artifacts/quality/functional-FECHA-HORA/` y no se versionan por defecto.

## Datos y resultados esperados

| Datos de la cuenta principal | Cantidad o comportamiento |
|---|---|
| Periodo histórico | 13/10/2026–12/12/2026, 61 días |
| Entrenamientos finalizados | 27, martes/jueves/sábado a las 18:30 locales |
| Ejercicios por sesión | Tres de fuerza y una plancha por tiempo; tres series individuales cada uno |
| Volumen acumulado | 86.751 kg; no incluye series temporizadas sin peso/repeticiones |
| Rutinas / planes de alimentación | 9 / 9, uno por semana |
| Comidas históricas | 183; tres al día con gramos y valores por 100 g |
| Comidas adicionales del 13/12 | 3, identificadas como estimaciones ficticias |
| Objetivos nutricionales | 61 históricos y el objetivo actual del asistente de configuración |
| Mediciones | 9, evolución ficticia de 80 a 78,8 kg |
| Hábitos | 2 con 122 registros históricos de realizado/no realizado |
| Tareas | 18 con prioridades, distintos estados, fechas y elementos sin fecha |
| Compra | 12 artículos, tres supermercados; ocho pendientes y cuatro compras realizadas durante la prueba |
| Agenda / recordatorios | Tres eventos y tres recordatorios, hoy y los dos días siguientes |
| Otras herramientas | Un alimento, una limitación declarada ficticia, una preferencia y un favorito |

Los historiales de compra se registran con el instante real de la prueba; no se falsean fechas mediante SQL. Los planes no contabilizan automáticamente consumo ni entrenamiento. En el test de integración, el reloj se fija en el 13/12/2026: la estadística de 28 días debe mostrar **12 sesiones y 43.416 kg**, no las 27 sesiones de todo el histórico. El conjunto cruza el cambio de hora del 25 de octubre conservando las 18:30 locales.

## Listado de casos

API = petición a los contratos públicos con persistencia. Navegador = interacción real con Chromium. Simulado = proveedor externo sustituido; no demuestra disponibilidad real de Internet ni del proveedor.

| ID | Recorrido y resultado esperado | Evidencia automatizada |
|---|---|---|
| CU-01 | Registrar cuenta válida; rechazar correo repetido, contraseña inválida y campos de privilegios | `test_api.py`, `test_security_remediation.py`; alta por API y formulario real, sesión conservada tras recargar |
| CU-02 | Entrar, renovar y cerrar sesión; no dejar vistas privadas al salir | `test_api.py`; `sample_browser.py` |
| CU-03 | Cambiar contraseña; rechazar la anterior y revocar sesiones | `test_account_lifecycle.py`, `browser_smoke.py` |
| CU-04 | Generar recuperación, usarla una vez y rechazar reutilización/caducidad | `test_account_lifecycle.py`, `browser_smoke.py` |
| CU-05 | Eliminar una cuenta de prueba sin borrar otra | `test_account_lifecycle.py`, `e2e/test_user_journeys.py` |
| EN-01 | Crear, consultar, modificar y borrar entrenamiento; auditoría y conflictos | `test_resource_journeys.py`, recurso `workouts` |
| EN-02 | Iniciar desde rutina, guardar borrador, reanudar, completar una vez | `test_guided.py`, `e2e/test_user_journeys.py` |
| EN-03 | Conservar pesos/repeticiones/segundos por serie; excluir series pendientes | `test_training_sets.py`, `test_guided.py` |
| EN-04 | Acumular dos meses, paginar sin saltos y preservar hora local al cambiar a horario de invierno | **Nuevo:** `test_qa_history.py`; cuenta QA con 27 sesiones |
| EN-05 | No poder consultar ni modificar el diario de otra cuenta | `test_guided.py`, `test_qa_history.py` |
| EN-06 | Elegir rutina/día real desde Hoy; conservar acciones y datos al navegar | `e2e/test_summary_workspace.py`, `e2e/test_workspace_lifecycle.py` |
| EN-07 | Temporizador y ejercicio guiado; navegación sin pérdida de series | `test_guided.py`, `browser_smoke.py`; revisar además alarma en dispositivo físico |
| EX-01 | Descargar plantilla y previsualizar/importar rutina, dieta e histórico de series | `test_excel_templates.py`, `test_sample_scenarios.py`; tres Excel importados en la cuenta secundaria |
| EX-02 | Rechazar fórmulas de entrada, VBA, filas inválidas y tamaño excesivo sin guardado parcial | `test_excel_templates.py`, `test_training_sets.py`, `test_api.py` |
| NU-01 | Crear/editar/borrar alimentos, objetivos, comidas, preferencias y dieta | `test_resource_journeys.py` |
| NU-02 | Registrar desde plan, editar gramos y comprobar totales; un reintento no duplica | `test_guided.py`, `test_sample_scenarios.py`, `test_qa_history.py` |
| NU-03 | Consultar hoy e histórico; ordenar y paginar de forma estable | `test_history_order.py`, `test_personal_tools.py`; 183 comidas históricas |
| TA-01 | CRUD de tarea, prioridad, estado, vencimiento y listado | `test_resource_journeys.py`, `test_task_board.py` |
| TA-02 | Mover tarjeta, alternativa de selector, conflicto y fallo de red sin falso guardado | `test_task_board.py`, `browser_smoke.py`; selector y recarga en la cuenta QA |
| TA-03 | Mostrar hoy/próximos dos días/sin fecha y tareas vencidas | `test_upcoming_summary.py`, `e2e/test_summary_cockpit.py` |
| CO-01 | Agrupar productos por supermercado, registrar compra y consultar histórico | `test_shopping_stores.py`; cuenta QA con tres supermercados |
| CO-02 | Descargar lista y gestionar recordatorio de compra | `browser_smoke.py`; descarga real desde la cuenta QA |
| CO-03 | Mostrar contador exacto; cerrar aviso sin repetirlo durante la apertura | `e2e/test_shopping_notice.py`, `test_personal_tools.py` |
| AG-01 | Agenda diaria/mensual, recurrencia, día completo y zona horaria | `test_api.py`, `test_personal_tools.py`, `browser_smoke.py` |
| AG-02 | Crear/modificar/desactivar recordatorios; limitar promesas a app abierta | `test_resource_journeys.py`, `test_personal_tools.py` |
| HA-01 | Configurar metas y hábitos; marcar/desmarcar sin duplicados | `test_personal_tools.py`, `browser_smoke.py`; 122 check-ins históricos |
| PL-01 | Favoritos y copiar semana con reintento idempotente | `test_personal_tools.py`, `test_sample_scenarios.py`, `browser_smoke.py` |
| DA-01 | Exportación cifrada/restauración; contraseña incorrecta, aislamiento y reimportación | `test_personal_tools.py`, `test_sample_scenarios.py`, `browser_smoke.py` |
| DA-02 | Resumen opcional sin conexión, bloqueo y desbloqueo sin cachear respuestas API | `browser_smoke.py`, `test_security_remediation.py` |
| UI-01 | Acceder a las 15 secciones, cuatro categorías de Ajustes, dos temas y cierre de sesión | `sample_browser.py` sobre la cuenta QA poblada |
| UI-02 | Revisar siete vistas a 320/390/430/1440/2560 px, ambos temas, sin desbordamiento horizontal | **Nuevo:** `qa_browser.py`, 70 comprobaciones y diez capturas |
| UI-03 | Teclado, etiquetas, foco de diálogos y navegación móvil | `e2e/test_user_journeys.py`, `browser_smoke.py` |
| SE-01 | Autorización, CSRF, XSS, entradas desconocidas, idempotencia y límites de petición | `test_security_remediation.py`, `contracts/`, `test_assistant.py` |
| SE-02 | Revisar estilo y análisis estático; consultar vulnerabilidades conocidas | Ruff, Bandit y pip-audit; no equivale a certificación OWASP |
| PR-01 | Cinco perfiles publicados: restaurar copia e importar sus Excel; comprobar totales y aislamiento | `test_sample_scenarios.py`, `e2e/test_desktop_samples.py` |
| API-01 | Tiempo opcional, ubicación con consentimiento, caché, indisponibilidad y no duplicar consultas | `test_aemet_location.py`, `test_weather_api.py`, `e2e/test_external_services.py`, `e2e/test_browser_readiness.py`; proveedores simulados |
| API-02 | IA opcional, consentimiento, tres respuestas, concurrencia, cifrado y respuestas como texto | `test_assistant.py`, `e2e/test_external_services.py`; proveedor simulado; sin clave no permite enviar |

## Ejecución y resultados

- El test nuevo se ejecutó primero sin implementación y falló por ausencia de entrenamientos; después pasó con los 27 registros esperados.
- Alta adicional desde el formulario real: correcta, municipio opcional omitido, contraseña limpiada y sesión conservada tras recargar.
- Arranque real desde base vacía con Alembic: correcto. Cuenta y datos sembrados a través de HTTP, sin modificar tablas directamente.
- Recorrido de las 15 secciones y dos temas: correcto, sin errores JavaScript capturados. Cambio de estado de tarea conservado tras recargar, descarga de compra y salida de cuenta comprobados.
- Comprobación responsive adicional: 70 vistas correctas, sin desbordamiento horizontal. Capturas revisadas de escritorio oscuro y móvil claro.
- `scripts/browser_smoke.py`: correcto; incluye metas, hábitos, favoritos, copiar semana, filtros, recordatorios, copias cifradas, resumen offline, contraseñas, Excel, compra, CRUD, calendario, temas, móvil y teclado.
- Ruff: correcto. Bandit: salida 0, sin hallazgos; emite advertencias informativas sobre comentarios de supresión existentes. pip-audit: sin vulnerabilidades conocidas en las dependencias instaladas.
- Suite completa SQLite con `--run-e2e`: **343 aprobadas, sin fallos ni omisiones, en 179,95 s**. Clasificación: 48 unitarias, 124 de integración, 80 end-to-end, 4 de sistema y 87 de componente. Incluye los cinco perfiles publicados y los recorridos de navegador/sistema. JUnit generado correctamente.

Evidencias locales de esta ejecución: `artifacts/quality/functional-20261213-103327/report.json`, capturas en esa carpeta y JUnit `artifacts/quality/qa-20261213.xml`. La repetición final del comando completo, incluyendo alta por formulario y cierre automático, pasó también: `artifacts/quality/functional-20261213-103944/report.json`. La instancia inicial queda abierta para exploración. Estos archivos están ignorados por Git. Los informes pueden archivarse desde el equipo, sin publicar la base personal.

## Pendientes que no deben confundirse con aprobado

1. Aceptación nativa actual en Android e iOS y en teléfonos físicos: no realizada en esta ronda. La simulación de tamaños en Chromium no la sustituye.
2. Escritorio empaquetado en Windows y Linux: no ejecutado aquí. Esta ronda prueba la web de escritorio en macOS/Chromium, no todos los SO ni navegadores.
3. Audio/avisos del sistema en cada dispositivo y ejecución en segundo plano: pendiente de prueba nativa; no se promete funcionamiento con la app cerrada.
4. IA real y correo SMTP real: requieren configuración; los contratos, fallos y límites se comprueban con proveedores simulados. No se han consumido consultas reales.
5. AEMET/IGN reales: esta ronda no concede geolocalización ni depende de conectividad del proveedor. Los escenarios meteorológicos automatizados utilizan respuestas controladas.
6. PostgreSQL: esta nueva ronda utiliza SQLite. No atribuirle los resultados PostgreSQL de ejecuciones históricas o de GitHub.
7. No se ha ejecutado un pentest independiente ni se puede afirmar cumplimiento absoluto de OWASP por pasar la suite.
