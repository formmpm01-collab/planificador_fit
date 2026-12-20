# FitLife 1.8.3 · Correcciones de la revisión local

La revisión de [1.8.2](REVISION_LOCAL_1.8.2.md) conserva los resultados anteriores. La versión 1.8.3 usa los recursos `20261213-release183c`, caché pública v48 y Android 32. No requiere cambios de esquema ni migración de datos.

## Correcciones verificadas

| Área | Cambio y verificación |
| --- | --- |
| Privacidad | Los recursos ajenos y ausentes responden con el mismo 404. Pruebas de lectura, edición, borrado, historial, compra, favoritos, sesiones y acciones del tablero. Los rechazos CSRF mantienen el 403. |
| Mantenimiento | Se eliminaron las 14 advertencias PLR0913. Los filtros y formularios tienen modelos explícitos, el servicio de importación recibe opciones agrupadas y el controlador de Mi día delega el marcado en la vista. Ruff comprueba complejidad, parámetros, ramas, retornos y sentencias sin exclusiones nuevas. |
| Integridad | Los ZIP compartidos y el de fuentes de iOS usan nombres ordenados, fechas y permisos fijos. La prueba prepara dos paquetes idénticos en un destino temporal. La preparación normal escribe el archivo .sha256 y preparation.json junto al ZIP. |
| Accesibilidad | Contraste en ambos temas, enlace de hábitos subrayado, navegación de Plan con rol identificable, fechas completas y contadores de tareas con texto para lectores. Los textos ocultos se posicionan dentro de sus contenedores para evitar desplazamiento vertical de la página en escritorio. |

## Accesibilidad web

Chromium y axe-core 4.10.3, etiquetas wcag2a, wcag2aa, wcag21a, wcag21aa y wcag22aa. Las [72 comprobaciones](tfm/evidencias/release-1.8.3/accessibility.json) cubren 12 vistas, 320, 390 y 1440 px, ambos temas. Las 24 combinaciones con errores detectados bajaron a cero. No se detectó desbordamiento horizontal de página. En 60 combinaciones algún elemento requiere inspección manual de contraste, incluidos textos SVG y fondos complejos. El resultado no certifica WCAG. Véanse [contraste mínimo](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) y [límites de la automatización](https://www.w3.org/WAI/test-evaluate/tools/selecting/).

| Par de colores | Antes | Ahora |
| --- | ---: | ---: |
| Selector de tareas activo en oscuro | 2,35 | 6,81 |
| Texto de meta de peso en claro sobre #e2e6f2 | 3,97 | 4,98 |
| Enlace de compra en claro sobre blanco | 4,05 | 5,41 |
| Azul de Plan sobre el fondo de referencia #ebeffd | 4,46 | 5,61 |

Las cifras comparan los colores indicados con el umbral 4,5:1. Se comprobó la navegación por teclado en Tareas y Ajustes. En Chromium con entrada táctil simulada se alternaron Lista y Tablero, se abrió el detalle del historial y se activaron las cuatro categorías de Ajustes a 390×844 y 844×390 en ambos temas. Sin axe se cargaron los 26 módulos CSS correctamente. El analizador solicitó además rutas relativas /components/ que devolvieron 404. No se reprodujeron en la navegación normal.

## Pruebas y seguridad

La suite completa pasó con 393 pruebas en 287,74 segundos, sin fallos ni omisiones, con SQLite y navegador. Por separado pasaron 130 pruebas de integración sobre PostgreSQL 17 temporal con un socket privado. Los resultados JUnit están en `artifacts/quality/r183/final.xml` y `pg.xml`. El reloj del host marca el 20 de diciembre frente al 13 de diciembre de 2026 de la sesión. Se conservan las fechas originales del host en las evidencias.

Pasaron `scripts/browser_smoke.py`, Ruff del proyecto y las reglas C901, B006, B012, B018, B904, C4 y PLR0911/12/13/15. Bandit no registró incidencias en Python de app. pip-audit no detectó vulnerabilidades conocidas en el entorno Python analizado. Las pruebas usan datos ficticios. El control de frecuencia está diseñado para un único host. No se ha desplegado ningún servicio público.

La [matriz ASVS 5.0.0](ASVS_5.0.0.csv) recoge 345 requisitos. Hay 54 con evidencias parciales, 18 fuera de alcance por protocolo y 273 pendientes de revisión o cobertura. Estos estados no representan 273 vulnerabilidades. Consultar [criterios y límites](../SECURITY.md).

## Paquetes y alcance

[Manifiesto y SHA-256](tfm/evidencias/release-1.8.3/manifest.json). Se compararon los 161 archivos del backend empaquetado con el repositorio en APK, AAB, ZIP del simulador y fuentes iOS. También se compararon 80 recursos públicos de macOS. Los binarios están en dist local y quedan fuera de Git.

| Plataforma | Evidencia y límites |
| --- | --- |
| Web y macOS | Servidor local listo y API 1.8.3. Se compiló `dist/FitLife.app`. La prueba nativa en directorio aislado comprobó alta, reinicio, recuperación y borrado. Windows y Linux sin compilar en esta revisión. |
| Android | `dist/FitLife-Android-1.8.3.apk` y `dist/android-release/FitLife.aab`. APK firmado con el certificado previo comprobado por apksigner. Actualización 1.8.2 a 1.8.3 sin desinstalar en el emulador de QA. Persistieron cuenta y tarea sintéticas. Se verificaron filtros y Mi día por API y se borró solo la cuenta creada para la prueba. |
| iOS | `dist/ios-simulator/FitLife-iOS-1.8.3-simulador.zip` para simulador y `dist/ios-source/FitLife-iOS-source.zip` con las fuentes. Se instaló la actualización sin desinstalar y se comprobaron por API los recursos, Mi día, Excel, copias, reinicio y recuperación. Sin IPA de iPhone. |

La prueba nativa de API no acredita navegación visual asistida. Queda probar VoiceOver y TalkBack con los controles de navegación, fechas, estados y foco en dispositivos reales. Se necesitan dispositivos accesibles y firma de desarrollo y perfil Apple para iPhone. No se ha publicado ningún paquete.
