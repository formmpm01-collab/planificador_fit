# Validación de la preparación del TFM

Revisión del **06/12/2026**, FitLife 1.2.0. [Informe detallado de escritorio](../PRUEBAS_ESCRITORIO_20261206.md) y [evidencias actuales](evidencias/escritorio-20261206/). Los informes de noviembre mantienen su fecha histórica.

| Comprobación | Estado y procedencia |
|---|---|
| Suite completa local | 236 casos pasan, sin omisiones; 87,07 % de líneas Python |
| PostgreSQL desechable | 107 casos de integración pasan; no se suman al total |
| Calidad | Ruff, C901 al umbral 10, B006/B012/B018/B904/C4, Bandit y pip-audit pasan |
| Migraciones y vault | Cubiertos por suite; binario macOS 1.2.0 conserva su hash y fuentes |
| Cinco perfiles | 20 Excel, cinco copias, 43 sesiones originales, cálculos, registros nuevos, hábitos, favoritos, copia semanal y fechas actuales |
| Escritorio macOS | Backend empaquetado con vault temporal, reinicio de cinco cuentas y 20 accesos cruzados rechazados. SPA automatizada en Chromium, no controles pywebview |
| Android e iOS | Evidencias previas de 1.2.0; nueva aceptación pendiente por decisión del usuario |
| Windows/Linux | Sin aceptación nativa. Se reproduce y corrige localmente la conversión CRLF de muestras del log Windows |
| Proveedores | Open-Meteo real en la primera validación 1.2.0. Groq real pendiente de clave gratuita; contratos y errores simulados |
| Presentación | 21 diapositivas estáticas, secuencias editables y diagrama de servicios externos; informe y SHA en evidencias |
| GitHub Actions | Log Windows aportado: seis fallos de archivos de muestra por CRLF. Corrección local y regresión pasan; nueva ejecución remota no verificada |
| Vídeo, acceso y campus | Pendientes de publicación y envío personal |

Esta revisión cambia pruebas, atributos Git y documentos. No cambia el código/recursos de la aplicación ni necesita nuevos instaladores. La presentación no acredita aceptación física, certificación OWASP o seguridad absoluta. [Ficha de entrega](ENTREGA.md).
