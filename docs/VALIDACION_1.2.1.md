# FitLife 1.2.1 — rediseño de servicios opcionales

06/12/2026. Se reemplaza la presentación plana de Tiempo y Asistente por dos tarjetas plegables: dos columnas en escritorio y una en móvil. Se conservan las rutas y reglas de los proveedores; no cambia el esquema ni se requiere una migración nueva.

## Interfaz

- Cabeceras con iconos locales, título breve, descripción y estado de apertura. Los dos paneles cerrados ocupan menos de 240 px en los tamaños probados.
- Tiempo: temperatura y viento actuales, tres tarjetas de máximas/mínimas y lluvia, fechas legibles y hora de consulta. No se consulta hasta pulsar el botón. Estados vacío, carga y error.
- Asistente: cuota visible, conexión Groq plegada, dos sugerencias que rellenan sin enviar, caja de escritura con contador, consentimiento separado y respuestas previas plegables con la última abierta.
- Clave y contraseña siguen como campos protegidos; no se guardan en el navegador. Privacidad y límites accesibles mediante desplegables. Respuestas escapadas, sin ejecutar HTML.
- Conserva navegación lateral en escritorio y barra inferior en móvil. Sin nuevos recursos remotos ni cambios en CSP.

## Pruebas

**240 casos pasan**, ninguno omitido. Cobertura de líneas Python **87,07 %**. Los ocho E2E de servicios comprueban anchos 320, 390, 1280, 1440 y 1920 en sus combinaciones de tema, ambos temas, teclado, configuración separada, consentimiento, sugerencias sin envío, cuota, fallos y texto malicioso literal. El smoke general de navegador pasa, incluidas las demás funciones y tamaños responsive. Ruff, reglas adicionales, Bandit y pip-audit pasan.

La prueba visual comienza fallando por ausencia de la nueva estructura y pasa tras implementarla. No acredita TDD histórico de la aplicación ni accesibilidad integral. No se repiten aquí los casos PostgreSQL porque los contratos y la persistencia no cambian; sus evidencias anteriores conservan la fecha.

## Plataformas

| Plataforma | Construido y probado | Pendiente |
|---|---|---|
| Escritorio macOS | Ejecutable reconstruido, smoke de cuenta/vault/reinicio/recuperación/borrado. Nueva SPA revisada en Chromium contra el backend empaquetado, con tiempo real y temas en 390/1440 | Automatización de controles dentro de pywebview, Windows/Linux y más SO |
| Android | Release 1.2.1 código 11 firmada con la misma clave. Actualización 1.2.0 → 1.2.1 conserva cuenta y tarea en QA. WebView debug real: nuevos paneles, registro, Excel/SAF, copias, avisos, persistencia, recuperación y borrado | Teléfono físico y aceptación física integral |
| iOS | Simulador ARM64 reconstruido, instalado sin desinstalar. Backend real prueba 14 recursos, cálculos, Excel, copias, reinicio, recuperación y borrado. Paquete compartido idéntico al extraído del APK | Recorrido visual completo dentro de WKWebView, documentos/avisos integrales, dispositivo/firmas Apple e iPhone físico |

La descarga del índice remoto iOS se interrumpió por tiempos de espera. Como las dependencias no cambian, se actualizan recursos y se compila el simulador con sus paquetes existentes verificados. No se presenta como un nuevo build de dispositivo. El ZIP de fuentes permite continuar el proceso completo con dependencias y firma preparadas. No hay IPA instalable.

Las pruebas con respuestas de IA siguen siendo simuladas; una respuesta real necesita una clave gratuita configurada. La meteorología real sí se comprobó contra el backend macOS empaquetado. No se modifican datos personales: los perfiles nativos QA y los directorios de prueba son temporales.

## Archivos

- macOS: `dist/FitLife.app`.
- Android: `dist/FitLife-Android-1.2.1.apk` y `.aab`; debug separado en `dist/FitLife-autonoma-experimental-debug.apk`.
- iOS simulador: `dist/ios-simulator/FitLife-iOS-1.2.1-simulador.zip`; fuentes en `dist/ios-source/FitLife-iOS-source.zip`.

[Manifest y hashes de cada binario probado](tfm/evidencias/release-1.2.1/manifest.json). El backend Android/iOS y los recursos macOS coinciden con las fuentes actuales. El servidor local se reinicia conservando la base y las sesiones. Para cargar los recursos nuevos en una pestaña abierta, recargar la página. GitHub Actions y dispositivos físicos no se acreditan con la suite local.
