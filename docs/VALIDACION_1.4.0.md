# FitLife 1.4.0 — uso diario sencillo

Revisión: 08/12/2026. Android código 14. Cambios locales, sin commit/push ni publicación. [Manifest y SHA-256](tfm/evidencias/release-1.4.0/manifest.json).

## Cambios de producto

- **Hoy:** acciones para entrenar, registrar comidas, crear tareas y ver la compra. Alimentación y entrenamiento resumidos; hábitos diarios y tareas/recordatorios de hoy y dos días más siguen accesibles. Gráficos y metas semanales bajo «Tu progreso de la semana». Se retiran contadores y listas repetidas, conservando el detalle en su módulo.
- **Plan:** entrenamiento y nutrición. Agenda pasa a Organización; `#calendar` y las demás rutas antiguas continúan abriendo su sección, con la navegación principal correcta. Las subpestañas actualizan la URL y permiten volver con el navegador.
- **Historiales:** entrenamientos y comidas por fecha de actividad descendente, con desempate estable y sesiones sin fecha al final. No cambia la fecha ni se elimina ningún registro.
- **Nutrición:** abre Hoy según la zona del usuario. «Ver historial» permite revisar otras fechas. Favoritos visibles y «Repetir comida» abre una copia editable con fecha actual; cancelar no registra consumo. Se conservan gramos, valores por 100 g y cálculo desde cantidades reales.
- **Herramientas:** Excel se abre en «Importar o descargar Excel»; mantiene plantilla, previsualización, validación e importación. Las series y los nutrientes se despliegan dentro de cada registro. Botones concretos para crear tarea, registrar comida, crear rutina, etc.
- **Tareas:** Lista sencilla por defecto y Tablero disponible. Preferencia visual por dispositivo. Ambos usan el mismo controlador PATCH/If-Match, auditoría y guardado confirmado; se conservan drag con ratón, asa táctil y selectores.
- **Compra:** filas compactas por supermercado, botón de comprado y Opciones para editar/favorito/eliminar. Descarga directa; herramientas secundarias e historial se despliegan.

No cambia el esquema (`b130f6e8d502`), permisos, firmas, credenciales ni datos del perfil. `alembic check` no detecta diferencias. Escritorio conserva lateral y móvil barra inferior, sin hamburguesa. La IA sigue siendo opcional y no recibe datos del perfil automáticamente.

## Validación automatizada

- **261 pruebas pasan**, cobertura Python **87,21 %**. Nuevas regresiones: orden por actividad frente a inserción, aislamiento/paginación/filtro, herramientas plegadas, Agenda en Organización, comidas de Hoy/historial/repetición editable y Lista/Tablero con persistencia.
- **116 pruebas de integración** repetidas en PostgreSQL desechable.
- Browser smoke completo pasa: CRUD, metas, hábitos, Excel, favoritos, copia semanal, compras, backup, recuperación/cambio de contraseña, agenda, ratón, asa táctil, teclado, siete tamaños y ambos temas. Se actualizaron los recorridos para abrir herramientas desde su nuevo lugar; las comprobaciones funcionales se conservan.
- **72 comprobaciones** adicionales contra el ejecutable macOS: seis secciones en seis tamaños (320–1920 px), ambos temas, contenido ficticio y vault temporal cifrado. Sin desbordamiento horizontal.
- Ruff, C901 y Bandit pasan. pip-audit no identifica vulnerabilidades conocidas en los requisitos fijados en la fecha de revisión. No equivalen a una certificación OWASP ni a una auditoría independiente.
- El primer ensayo simultáneo con compilaciones/emuladores superó el presupuesto local de latencia: p95 1.553,81 ms frente a 1.500 ms. Sin relajar el límite, se repitió la suite tras cerrar esas cargas: p95 **10,15 ms**, 40 lecturas y cero errores. Es una medición local con datos sintéticos, no capacidad de producción.

## Estado por plataforma

| Plataforma | Implementado, compilado y probado | Pendiente |
|---|---|---|
| Escritorio | macOS `dist/FitLife.app` reconstruido. SPA/Python empaquetados con vault temporal, 72 comprobaciones en Chromium contra el ejecutable. Servidor local 1.4.0 listo | Aceptación completa de ventana pywebview, builds/aceptación Windows y Linux y validación física |
| Android | APK/AAB 1.4.0 código 14 firmados con clave existente. Actualización 1.3.1→1.4.0 mantiene cuenta, tarea y municipio tras reiniciar. WebView debug pasa registro, entrenamiento, compra/tareas, Excel SAF de rutinas/dietas, backup cifrado, aviso en segundo plano, recuperación y persistencia | Aceptación en teléfono físico |
| iOS | App de simulador ARM64 reconstruida e instalada como actualización. Backend, CRUD, cálculos, Excel, backup, recuperación, borrado y persistencia probados; mismas fuentes y recursos | Revisión completa de interfaz nativa. El controlador CUA disponible rechaza Simulator como app no accesible; no se sustituye esa validación por un navegador móvil. Firma Apple válida, iPhone físico y aceptación de documentos/avisos siguen pendientes |

Los backends empaquetados Android/iOS coinciden y sus **104 entradas** se verifican contra las fuentes actuales. Se verifican también módulos, CSS, HTML y migración del ejecutable macOS. Hashes y alcance por binario en el manifest. La app de simulador y las fuentes no son un IPA instalable en iPhone.

La prueba adicional `scripts/android_navigation_smoke.py` confirmó en el WebView Android real Lista/Tablero con persistencia, Agenda en Organización, comidas de Hoy/historial/repetición sin guardado automático y portada simplificada. Usa un perfil ficticio y lo elimina al terminar; no borra datos de otras cuentas. [Informe](tfm/evidencias/release-1.4.0/android-navigation.json).

## Archivos

- `dist/FitLife-Android-1.4.0.apk`: APK ARM64 firmado; actualizar sin desinstalar y con la misma firma.
- `dist/FitLife-Android-1.4.0.aab`: publicación, no instalación directa.
- `dist/ios-simulator/FitLife-iOS-1.4.0-simulador.zip`: solo simulador.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Binarios excluidos de Git. No se ha ejecutado GitHub Actions remoto ni probado Groq con credenciales reales. Los informes anteriores conservan sus propios hashes y fechas. No se han trasladado los datos del perfil local a los paquetes ni a otras instalaciones.

![Hoy en móvil](tfm/evidencias/release-1.4.0/summary-390-dark.png)
