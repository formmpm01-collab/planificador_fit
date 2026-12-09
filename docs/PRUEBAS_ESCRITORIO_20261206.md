# Aceptación de escritorio con cinco perfiles — 06/12/2026

Producto 1.2.0, macOS ARM64, Python 3.14.7. Revisión centrada en escritorio por petición del usuario. **iOS y Android se validarán después**: esta ejecución no sustituye ni amplía sus evidencias previas. No se han cambiado el código ni los recursos de la app; no requiere nuevos instaladores. Las adiciones son pruebas reproducibles y documentación.

## Datos utilizados

Se reutilizan los 20 Excel y cinco copias cifradas publicados en [el paquete de prueba](../outputs/pruebas-fitlife-20261125/LEEME.md), sin regenerar sus datos:

| Perfil ficticio | Histórico original | Particularidad |
|---|---:|---|
| Lucía Martín | 9 sesiones | Inicio en fuerza y organización de oficina |
| Diego Ruiz | 12 sesiones | Hipertrofia de cuatro días y progresión de cargas |
| Sara Vega | 9 sesiones | Alimentación vegetariana |
| Pablo Soto | 6 sesiones | Agenda con turnos y dos días de fuerza |
| Elena Torres | 7 sesiones | Atlantic/Canary y una sesión sin fecha |

El histórico suma **43 sesiones**. La planificación es del 23–29/11 y la referencia nutricional del 25/11. Se contrastan esas fechas; no se cambia el reloj del equipo. Cada perfil registra además un entrenamiento y una comida nuevos y crea tareas/avisos para hoy y los siguientes días. Los contadores originales se verifican antes de modificar el escenario.

## Resultado por recorrido

En los cinco perfiles pasan:

| Área | Comprobación ejecutada |
|---|---|
| Copias | Restaurar en cuenta vacía, repetir con cero nuevos, rechazar contraseña errónea y contrastar los 14 tipos de recursos |
| Excel | Previsualizar/confirmar rutina, histórico por series y dieta; repetir importación de sesiones sin duplicados; rechazar organización como formato importable |
| Cálculos | Comparar volúmenes completos, pendientes, sesión sin fecha y totales diarios/nutricionales con los JSON de referencia |
| Entrenamiento | Rechazar finalizar vacío, guardar avance/segundos, rechazar versión obsoleta, finalizar una vez y repetir sin duplicar |
| Consumo | Registrar comida desde ingredientes del plan con gramos modificados, recalcular y repetir idempotentemente |
| Tareas | PATCH de estado/prioridad preservando título/vencimiento, conflicto obsoleto y persistencia al recargar la SPA |
| Compra | Compra registrada e historial, reducción de pendientes, favorito de lista repetible y descarga TXT desde la UI |
| Agenda y resumen | Consultar recurrencias y progreso; incluir hoy y dos días más y excluir el cuarto, según zona de cada perfil |
| Hábitos y planes | Marcar hábito sin duplicar y copiar semana con reintento sin nuevas copias |
| Aislamiento | Veinte lecturas cruzadas entre las cinco cuentas, todas con 403 |
| Persistencia autónoma | Reiniciar el ejecutable y comprobar identidad, tareas y entrenamientos de las cinco cuentas |
| Interfaz | Quince secciones por perfil, 1440×1000, claro/oscuro, sin errores JavaScript ni desbordamiento horizontal; cuatro categorías de Ajustes y cierre de sesión |
| Proveedores | Cuota inicial de cinco y envío desactivado sin clave. La suite general simula respuestas/fallos y cuota de IA y meteorología |

La restauración/API se ejecutó **contra el backend del ejecutable macOS construido**, con vault y directorio temporal propios. La SPA se automatizó mediante **Playwright Chromium conectado a ese backend**. No es automatización de botones dentro de la ventana pywebview: se distingue del smoke nativo del binario y de una aceptación visual completa de esa ventana.

El smoke general independiente pasa y añade CRUD, filtros, teclado, ambos temas, tamaños responsive, entrenamiento ejercicio a ejercicio, descanso visual/audio programado, recuperación/cambio de contraseña, exportación/restauración y desbloqueo del resumen cifrado. Ver sus scripts para el detalle, sin equiparar audio programado con audición en un teléfono físico.

## Suite y calidad

**236 casos pasan sin fallos ni omisiones**: 48 unitarios, 61 de componentes, 107 de integración, cuatro de sistema y 16 E2E. Cobertura de líneas Python **87,07 %**; no mide todos los lenguajes ni código nativo. Los 107 casos de integración se repiten con éxito en PostgreSQL 17 desechable y no se suman otra vez.

Ruff, C901 al umbral 10, reglas B006/B012/B018/B904/C4, Bandit y pip-audit pasan. Los recorridos funcionales pasan. La ejecución Windows adjuntada por el usuario reveló un fallo de distribución: Git convertía las copias cifradas a CRLF. Se corrige con `.gitattributes`, sin relajar el formato ni el cifrado. Una regresión crea un repositorio temporal con `core.autocrlf=true`, fuerza el checkout y verifica los bytes, hashes y descifrado de los cinco perfiles. Al integrar las pruebas nuevas se corrigieron nombres duplicados de módulos PyTest y selectores/expectativas del propio runner; no se cambiaron controles de seguridad para hacer pasar las pruebas.

## Reproducción

```sh
uv sync --frozen --extra desktop --group desktop-build
uv run playwright install --with-deps chromium
uv run pytest -q tests/test_sample_scenarios.py tests/test_sample_pack.py
uv run pytest -q tests/e2e/test_desktop_samples.py --run-e2e
uv run pytest -q --run-e2e --cov=app --cov-fail-under=80
uv run python scripts/browser_smoke.py
# Tras construir el ejecutable macOS desde las mismas fuentes:
uv run python scripts/build_desktop.py
uv run python scripts/desktop_sample_smoke.py
```

El runner macOS solo acepta binarios en `dist/` y crea datos temporales. No abre la base personal, no incorpora las cuentas a los instaladores y no cambia los Excel/copias. JUnit, capturas e informe nativo local se guardan en `artifacts/quality/desktop-five-20261206/`. [Resumen público, hashes y evidencias](tfm/evidencias/escritorio-20261206/README.md).

## Pendientes que estas pruebas no resuelven

- Respuesta real Groq con clave gratuita configurada, disponibilidad efectiva del modelo y cuota de ese proyecto. Los proveedores simulados no lo acreditan.
- Nueva aceptación Android/iOS, iPhone firmado, documentos/avisos completos iOS y dispositivos físicos.
- Ejecución nativa Windows/Linux y más versiones de macOS; Firefox/WebKit de esta revisión no ejecutados.
- Automatización visual completa dentro de pywebview, lectores de pantalla y auditoría WCAG integral.
- Docker, carga sostenida, auditoría de seguridad independiente, ejecución remota de GitHub Actions y acceso del evaluador.

Las evidencias están fechadas y vinculadas al SHA-256 del ejecutable, no a un commit publicado. No hay promesa de ausencia de errores o seguridad absoluta.
