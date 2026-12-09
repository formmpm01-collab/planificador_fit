# FitLife 1.5.0 — resumen diario y entrenamiento real

08/12/2026. Android código 16. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.5.0/manifest.json).

Hoy permite elegir una rutina guardada/importada y uno de sus días. Muestra los ejercicios previstos y comienza el diario guiado con sus series, cargas, repeticiones y descansos. Si existe un borrador de esa rutina/día, continúa sin duplicarlo. Los resultados de las series empiezan vacíos: los objetivos no se convierten en actividad realizada. Se conservan las validaciones, permisos y snapshot del servicio existente. Sin rutinas se ofrece crearlas/importarlas; un fallo de carga permite reintentar.

Las tareas ocupan el bloque principal: Hoy, Mañana, Pasado mañana y Sin fecha, con vencidas y acceso a la gestión completa. Los recordatorios mantienen sus acciones. El bot aparece a la derecha en escritorio y como panel flotante cerrable en móvil, con devolución del foco y Escape. Mantiene clave cifrada, consentimiento explícito y límite de cinco respuestas por cuenta; no envía datos del perfil.

Desde 1180×650 px el resumen distribuye sus bloques en la ventana y desplaza internamente los detalles largos. Se comprueba ausencia de desplazamiento de página a 1280×720, 1366×768 y 1440×900. En tamaños menores, orientación móvil o ampliación del navegador se conserva el desplazamiento natural para no ocultar controles. El lateral permanece en escritorio; móvil usa la barra inferior. El tiempo sigue arriba y compacto.

## Pruebas

Se añadieron primero pruebas que fallaron antes de implementar el cambio. La suite final pasa **272 pruebas** con **87,21 %** de cobertura Python. Se comprueba que la sesión contiene los ejercicios y prescripciones elegidos, que las series realizadas están vacías y que continuar no crea otro borrador. Casos de escritorio, móvil, tareas sin fecha y bot con teclado. Proveedores externos simulados: no se enviaron preguntas reales ni se añadieron credenciales.

Pasan el browser smoke completo, Ruff, C901 sobre `app`, Bandit y pip-audit (sin vulnerabilidades conocidas en la revisión). Alembic no detecta cambios de esquema. No se repite integración PostgreSQL al no haber modificaciones del backend ni esquema; no se atribuye una ejecución remota de GitHub Actions. C901 adicional sobre todos los scripts/tests detecta siete funciones de herramientas ya complejas; no es una verificación de complejidad global aprobada.

| Plataforma | Comprobado | Pendiente |
|---|---|---|
| Escritorio | macOS reconstruido, backend empaquetado con vault temporal y resumen en Chromium, ambos temas, 320/390/1440 px; servidor local 1.5.0 | Aceptación nativa completa de pywebview y Windows/Linux |
| Android | APK/AAB firmado conservando firma/identificador, actualización 1.4.1→1.5.0 sin pérdida de cuenta/tarea; WebView debug real con rutina/inicio/continuación, bot, lista/tablero, nutrición, agenda y compra | Dispositivo físico y publicación en tienda |
| iOS | App ARM64 de simulador reconstruida, backend CRUD, importaciones, cifrado, persistencia tras reinicio y recuperación; 107 fuentes iguales a Android | El controlador no expone Simulator para validar toda la interacción nativa. Firma válida e iPhone físico pendientes; no hay IPA instalable |

Archivos locales excluidos de Git:

- `dist/FitLife-Android-1.5.0.apk`: APK ARM64 firmado. Actualizar con firma compatible sin desinstalar.
- `dist/FitLife-Android-1.5.0.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA, firma distinta de release.
- `dist/ios-simulator/FitLife-iOS-1.5.0-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

No se han modificado los registros personales del perfil local; todas las pruebas usan cuentas ficticias aisladas. Los recursos y service worker cambian de versión para evitar mezclas de estilos anteriores. No hay migración nueva. Las comprobaciones reducen riesgos, no certifican seguridad absoluta.
