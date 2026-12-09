# FitLife 1.3.1 — tiempo compacto y actualización de estilos

07/12/2026. Android código 13. Cambios locales, sin push ni publicación. [Hashes y evidencias](tfm/evidencias/release-1.3.1/manifest.json).

## Corrección

El HTML seguía identificando CSS y punto de entrada con la versión de noviembre. La captura del usuario muestra los módulos nuevos sin las reglas CSS de la tarjeta y un SVG que crece con el contenedor. Se han versionado ambos recursos, actualizado el service worker y añadido revalidación HTTP `no-cache` al CSS. Los SVG tienen ancho y alto intrínsecos: conservan un tamaño acotado aunque no cargue la hoja de estilos.

La tarjeta es ahora una franja compacta al principio de Hoy, con municipio, icono pequeño, temperatura prevista, máxima/mínima y fecha AEMET. El bloque cerrado mide **menos de 190 px** en los tamaños probados; «Ver previsión · 5 días» abre el detalle bajo demanda. La selección de municipio y la actualización manual siguen disponibles. No se han cambiado permisos, credenciales, reglas meteorológicas ni esquema.

## Validación

Se reprodujeron primero dos fallos de contrato (versión del CSS y dimensiones intrínsecas) y cuatro de navegador (altura con ubicación sin configurar). Tras corregirlos, pasan los escenarios con y sin municipio en ambos temas y móvil/escritorio; los días siguen disponibles al abrir el detalle.

- **254 pruebas**, sin fallos ni omisiones; cobertura Python **87,14 %**.
- **114 pruebas de integración** repetidas en PostgreSQL desechable.
- Browser smoke completo: CRUD, metas, hábitos, Excel, backups, recuperación, compras, agenda, teclado y ambos temas.
- Ruff, C901 y Bandit pasan. pip-audit no identifica vulnerabilidades conocidas en los requisitos fijados en la fecha de revisión. No equivale a una certificación de seguridad.
- Capturas contra el backend del ejecutable macOS con AEMET real 200 en 320, 390, 430, 768, 1440 y 1920 px, ambos temas, altura cerrada ≤190 px y sin desbordamiento horizontal.
- Backends Android/iOS idénticos y 103 entradas verificadas contra las fuentes; también recursos del ejecutable macOS. El esquema mantiene la revisión `b130f6e8d502`, cuya migración desde vacío y revisión previa se validó en [1.3.0](VALIDACION_1.3.0.md).

## Plataformas

| Plataforma | Implementado, compilado y probado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado, recursos actuales, alta y AEMET real desde backend empaquetado. Interfaz compacta comprobada con Chromium y vault temporal. Servidor local 1.3.1 preparado | Interacción completa de ventana pywebview, Windows/Linux y dispositivos físicos |
| Android | APK/AAB 1.3.1 código 13 con firma conservada. Actualización 1.3.0→1.3.1 en emulador mantiene cuenta/tarea y municipio tras reiniciar. WebView debug: bloque de hasta 190 px comprobado, registro, reinicio, descargas, Excel con SAF, backup cifrado y notificación en segundo plano ([informe](tfm/evidencias/release-1.3.1/android-smoke.json)) | Aceptación en teléfono físico |
| iOS | App de simulador reconstruida e instalada como actualización; backend, persistencia, CRUD, Excel y backups probados. Código y recursos compartidos actuales | Interfaz nativa completa, permisos/avisos/documentos físicos y firma Apple válida. No hay IPA instalable en iPhone |

Archivos generados, fuera de Git:

- `dist/FitLife-Android-1.3.1.apk`: Android ARM64 firmado. Actualizar con la misma firma sin desinstalar ni borrar datos.
- `dist/FitLife-Android-1.3.1.aab`: publicación, no instalación directa.
- `dist/ios-simulator/FitLife-iOS-1.3.1-simulador.zip`: solo simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes, no instalador.
- `dist/FitLife.app`: ejecutable macOS.

Las pruebas de navegador móvil no sustituyen la aceptación nativa. GitHub Actions remoto no se ha ejecutado. Se conservan las evidencias anteriores como históricas; cada binario nuevo tiene su SHA-256 en el manifest.

![Resumen meteorológico compacto móvil](tfm/evidencias/release-1.3.1/services-390-dark.png)
