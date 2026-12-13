# FitLife 1.8.1 — gráficos de evolución con contexto

13/12/2026. Android código 30. Misma fuente Python/SPA para escritorio, Android e iOS. Sin dependencias ni migraciones nuevas.

## Qué aporta la vista

- **Peso:** ejes con fechas y kg, cuadrícula, puntos consultables y objetivo personal discontinuo cuando existe. Las distancias representan días reales; una semana sin medir no se presenta como un intervalo igual a un día. La variación indica el intervalo comparado. La escala vertical ajustada se declara expresamente.
- **Constancia:** sesiones finalizadas por periodo, con escala entera desde cero. Cuatro bloques consecutivos de siete días de los últimos 28 días locales; no se presentan como semanas naturales.
- **Volumen:** carga × repeticiones de las series completas por esos mismos periodos, con eje en kg desde cero. No incluye series solo temporizadas, borradores ni registros sin fecha. Se aclara que más volumen no implica entrenar mejor.

El peso permite seleccionar cada medida con teclado y consultar su fecha/valor en una salida accesible. Los tres gráficos tienen tablas desplegables. Los valores de las barras se sitúan fuera del relleno; el texto conserva 12 px sin reducirse por el viewBox. En móvil se apilan sin desbordamiento horizontal y conservan la navegación inferior y los temas existentes.

Sin registros se muestra un estado vacío. Un punto no produce una tendencia inventada; una serie plana mantiene una escala válida. No se estiman valores en días sin medida. El objetivo es una preferencia personal, no una recomendación médica.

## Datos y mantenimiento

`/api/progress/stats` conserva las métricas existentes y añade `period`, `activity_days`, `activity_periods`, `measurements_truncated` y `weight_goal_kg`. Las mediciones se limitan a las **365 más recientes**, ordenadas cronológicamente para el gráfico y excluyendo fechas futuras; antes se recuperaban las 365 más antiguas. Si hay más, se indica el recorte. Consultas y cálculos conservan el aislamiento de cuenta y la zona del usuario; el periodo de actividad excluye instantes futuros.

`progress_insights.py` prepara los datos autorizados y `domain/progress.py` agrupa los días. `progress-charts.js` compone la presentación accesible; `chart-geometry.js` calcula ejes y posiciones. CSS en `25-progress-charts.css`. ResizeObserver y listeners se liberan al navegar/cerrar sesión. Los recursos públicos están en el service worker con revisión `20261213-release181b`; las respuestas API no se cachean. No se añaden proveedores externos ni almacenamiento de datos privados en el navegador.

## Pruebas

TDD: las nuevas regresiones fallaron antes de implementar los ejes, series y accesibilidad; se reprodujo además el problema de las cifras dentro de las barras antes de corregirlo.

- Unitarias: agregación por día local, cambio de hora, ceros, duración ausente y ausencia de mutación de entradas.
- Integración: coherencia con totales, aislamiento, registros sin fecha/futuros y selección estable de las últimas 365 mediciones.
- Once recorridos E2E nuevos: 320/390/1440/2560 px, ambos temas, ejes/unidades, espaciado temporal real, teclado/tabla, texto legible, vacío/un punto/serie plana y ausencia de NaN/Infinity.
- Regresión dirigida de gráficos, ciclo de vida y estructura: **19 aprobadas**.
- Suite SQLite completa con navegador/sistema: **380 aprobadas, sin fallos ni omisiones, en 300,93 s**; JUnit `artifacts/quality/progress-181.xml`.
- Browser smoke, Ruff, Bandit y pip-audit correctos. No se detectaron vulnerabilidades conocidas en las dependencias instaladas; esto no equivale a una certificación OWASP.
- Revisión opcional ampliada `C901/B006/B012/B018/B904/C4`: el código de aplicación pasa; quedan 11 avisos heredados de complejidad/sintaxis en herramientas y pruebas, fuera del cambio de gráficos. Ruff con la configuración del repositorio pasa.
- Capturas con el perfil ficticio de dos meses en `artifacts/quality/release-181/`. Se conserva su base local y sus borradores; no se ha reinicializado ni sembrado de nuevo.

## Plataformas

| Plataforma | Construcción y alcance | Pendiente |
|---|---|---|
| Escritorio | macOS `dist/FitLife.app` 1.8.1. Arranque real, cuenta aislada, reinicio, vault, recuperación y borrado. Gráficos comprobados en Chromium | Recorrido visual autenticado de los gráficos en pywebview; binarios/aceptación Windows y Linux |
| Android | APK/AAB firmados 1.8.1, código 30, misma firma. Actualización del emulador QA sin desinstalar; API embebida, recursos, series de gráficos, cálculos y persistencia | Recorrido visual autenticado en WebView y teléfono físico |
| iOS | App de simulador 1.8.1 actualizada sin desinstalar. API embebida, recursos, cálculos, Excel, copias, reinicio, vault, recuperación y borrado | Recorrido visual autenticado en WKWebView, firma válida para iPhone y dispositivo físico; no hay IPA instalable |

[Manifest y hashes](tfm/evidencias/release-1.8.1/manifest.json). Los recursos compartidos se comparan con los backends empaquetados; las evidencias nativas se vinculan al binario probado. La API nativa y un navegador móvil no sustituyen la aceptación visual del contenedor. El controlador de interfaz disponible no permite seleccionar Simulator (`Invalid app`); la prueba iOS usa herramientas de Xcode. No se afirma aceptación física ni certificación de accesibilidad/tiendas.

No se ha hecho commit, push ni despliegue. La aplicación local sigue en `http://127.0.0.1:52294`; recargar para ver la revisión actual.
