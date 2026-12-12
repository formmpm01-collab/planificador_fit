# FitLife 1.7.6 — cierre de la deuda CSS/SPA

12/12/2026. Android código 25. [Arquitectura y mantenimiento](FRONTEND.md). [Hashes y evidencias](tfm/evidencias/release-1.7.6/manifest.json). Cambios locales, sin push ni publicación.

## Refactorización

La entrada `app.js` pasa de 779 a 7 líneas y se limita a arrancar la SPA. La composición/rutas y el ciclo de sesión están en `application.js`; shell, navegación, resumen, registros, editor, acciones, compra y calendario tienen módulos propios con dependencias explícitas. Los controladores extraídos quedan por debajo de 320 líneas. Los componentes especializados existentes de entrenamiento, tareas, nutrición, ajustes y herramientas se conservan.

`app.css` pasa de 4.286 líneas a un manifiesto de 24 líneas con orden explícito. Se organiza en **23 componentes**, de hasta **550 líneas**, y se eliminan **293 declaraciones normalizadas sobrescritas** en el mismo selector/contexto. La semana conserva su componente específico. Se preservan shorthands con variables, fallbacks y prioridades necesarias. El formato legible aumenta el total de líneas frente a los bloques antiguos compactados; no se presenta esa cifra como reducción de bytes o mejora de rendimiento.

No se añade Node.js, framework ni paso de compilación frontend. La paleta, el diseño, los textos y los recorridos se conservan. Se actualizan recursos/caché y se comprueba que todos los módulos transitivos y CSS estén en la caché pública del service worker; la API continúa fuera de ella.

La extracción permitió reproducir y corregir dos problemas de ciclo de vida: una paginación tardía que mostraba errores tras cambiar de sección y un guardado antiguo que podía cerrar un editor nuevo. Las consultas y formularios comprueban su generación; al volver a autenticación se limpian vistas y se cierran formularios. Las escrituras ya confirmadas no se deshacen al navegar.

## Pruebas y equivalencia

- **329 pruebas pasan**, incluidos E2E y sistema; cobertura **Python 87,63 %**. Esta cifra no mide cobertura JavaScript.
- Primero fallaron los contratos de estructura, la paginación tardía y el guardado sobre otro editor. Se añadió además regresión para campos pendientes al caducar la sesión y una comprobación de declaraciones CSS vacías tras detectar el problema de serialización con variables.
- `browser_smoke.py` pasa: CRUD, importaciones, compras, calendario, hábitos, copias, contraseña/recuperación, temas, móvil y teclado.
- **180 comparaciones visuales**: 15 vistas × 2 temas × 6 tamaños (320×844, 390×844, 844×390, 1440×1000, 1920×1080 y 2560×1440), sobre la misma cuenta/datos sintéticos y fecha controlada. Las medidas/estilos registrados coinciden en las 180. **177 PNG son idénticos**; tres presentan 13, 20 y 38 píxeles de variación, con diferencia máxima de un nivel por canal. Se documenta ese margen de rasterizado, exigiendo geometría/estilos idénticos y máximo 100 píxeles; no se usa para ocultar cambios de distribución.
- WebKit pasa los recorridos responsive, temas, formularios y teclado. Firefox sigue bloqueado antes de cargar FitLife por el perfil temporal del binario Playwright; no es una validación Firefox aprobada.
- Ruff, gate adicional C901/B006/B012/B018/B904/C4, Bandit y pip-audit pasan. No se detectan vulnerabilidades conocidas en las dependencias Python instaladas comprobadas. Alembic no detecta cambios de esquema.

No se ha cambiado lógica de persistencia ni esquema en esta entrega. No se atribuye una nueva ejecución PostgreSQL: la integración de 1.7.5 permanece documentada por separado. Las pruebas destructivas usan cuentas y bases ficticias, sin modificar el perfil del ordenador. El servidor local se reinicia en el mismo puerto con la base y configuración existentes.

## Plataformas

| Plataforma | Implementado, compilado y probado | Pendiente |
|---|---|---|
| Escritorio | macOS 1.7.6 recompilado y firma ad hoc verificada. Backend empaquetado con vault temporal, controles de credenciales/calendario y SPA en Chromium en ambos temas a 320/390/1440 px. Los 77 recursos públicos empaquetados coinciden con la fuente | Recorrido completo de la ventana pywebview; compilación/aceptación nativas Windows/Linux |
| Android | Release APK/AAB y debug 1.7.6 código 25, firma release conservada y release no depurable. Actualización 1.7.5→1.7.6 sin desinstalar conserva cuenta/tarea. Backend de release verifica controles. WebView debug real pasa navegación, formularios de contraseña y **24 comprobaciones de seis secciones × dos temas × rotación real vertical/horizontal**, restaurando ajustes del AVD y eliminando solo sus cuentas sintéticas | Dispositivo físico y publicación. La firma debug es diferente de release |
| iOS | Simulador ARM64 reconstruido. Actualización 1.7.5→1.7.6 conserva cuenta/tarea. Backend real pasa 14 recursos, cálculos, Excel, copias cifradas, reinicio, recuperación y borrado en QA. El resumen claro se inspecciona visualmente mediante captura del SDK, sin modificar la sesión existente | El controlador no expone Simulator para automatizar toda la navegación. Aceptación interactiva completa, ambos temas/orientaciones, documentos/avisos nativos, firma válida e iPhone físico pendientes. No hay IPA instalable |

Los **148 archivos** del bundle Python/SPA Android e iOS son idénticos y coinciden con las fuentes, incluidos todos los componentes nuevos. Las evidencias se vinculan al APK, ejecutable o backend ZIP mediante SHA-256. La captura de la sesión iOS existente se conserva privadamente y no se publica como datos de una cuenta sintética ni se incorpora al repositorio.

## Entregables locales

- `dist/FitLife.app`: ejecutable macOS.
- `dist/FitLife-Android-1.7.6.apk`: release ARM64 firmada; actualizar con firma compatible sin desinstalar.
- `dist/FitLife-Android-1.7.6.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA 1.7.6; firma debug.
- `dist/ios-simulator/FitLife-iOS-1.7.6-simulador.zip`: app de simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes de Xcode, no instalador.

Los binarios y claves privadas no se suben a Git. La reorganización CSS/SPA identificada en la revisión anterior queda implementada y protegida por pruebas de estructura y comportamiento. Esto no declara ausencia de toda deuda futura ni cumplimiento integral ASVS; las aceptaciones nativas/físicas pendientes son explícitas.
