# FitLife 1.7.5 — validación de correcciones

**Seguimiento:** la deuda CSS/SPA que permanecía en esta revisión histórica se ha abordado en [1.7.6](VALIDACION_1.7.6.md).

12/12/2026. Android código 24. Cambios locales, sin push ni publicación. [Correcciones y deuda restante](CORRECCIONES_SEGURIDAD_1.7.5.md), [hashes y evidencias](tfm/evidencias/release-1.7.5/manifest.json).

## Seguridad y pruebas

Se corrigen los cinco hallazgos S01–S05 de la revisión del 09/12: recurrencias bloqueantes, enlaces válidos tras cambiar contraseña, doble consumo concurrente en SQLite, configuración insegura y normalización de contraseñas. Las reglas de credenciales se han separado de HTTP, la política de recurrencia se comparte entre validación/lectura y la agenda filtra candidatos en SQL.

Primero fallaron 16 regresiones sobre la implementación anterior. Se añadieron después tres casos de reglas antiguas, presupuesto y COUNT/EXDATE/RDATE, y una regresión del versionado del paquete macOS, que también falló antes de corregirlo. Las contraseñas conservan espacios en todos los flujos. No se intenta reconstruir espacios descartados en hashes antiguos; las cuentas existentes conservan sus credenciales guardadas y pueden cambiarlas o recuperarlas.

- **321 pruebas pasan**, incluidos E2E y sistema. Cobertura Python **87,63 %**.
- **121 pruebas de integración pasan en PostgreSQL desechable**; son una segunda ejecución de casos incluidos en la suite, no 121 comportamientos nuevos.
- `browser_smoke.py` pasa: CRUD, importaciones, compras, calendario, hábitos, copias, contraseña/recuperación, temas, móvil y teclado.
- Ruff, gate C901/B006/B012/B018/B904/C4, Bandit y pip-audit pasan; sin hallazgos Bandit ni vulnerabilidades conocidas en las dependencias Python instaladas comprobadas.
- Alembic comprueba SQLite y PostgreSQL sin diferencias de esquema; PostgreSQL se migra desde vacío. No hay migración nueva.
- El contrato del empaquetador macOS se volvió a probar: 6 casos pasan tras aislar también sus archivos en directorios temporales para no editar el paquete real durante las pruebas.

Las pruebas destructivas se limitan a cuentas y bases sintéticas. El perfil personal no se modifica. Los proveedores no se han usado para consumir cuota de IA. Se ha reiniciado el mismo servidor local en `127.0.0.1:8000` y verificado `/health/ready` y OpenAPI 1.7.5, conservando configuración/base.

## Plataformas

| Plataforma | Implementado, compilado y probado | Pendiente |
|---|---|---|
| Escritorio | macOS recompilado; versión 1.7.5 en metadatos antes de firma ad hoc, verificada con codesign. Vault temporal real; contraseñas literales, OAuth, calendario, revocación y recuperación probados. SPA en Chromium en ambos temas a 320/390/1440 px, resumen/compra sin desbordamiento | Recorrido completo de la ventana pywebview; compilación y aceptación nativas Windows/Linux |
| Android | APK/AAB release 1.7.5 código 24 con certificado conservado y release no depurable. Actualización 1.7.4→1.7.5 en AVD nuevo conserva cuenta/tarea. Backend de release verifica controles corregidos. APK debug 1.7.5 actualizado sobre el anterior sin desinstalar; WebView real prueba navegación y registro/cambio/relogin con espacios en contraseña | Dispositivo físico y publicación. Debug tiene firma distinta de release; no sustituir uno por otro como actualización |
| iOS | Simulador ARM64 reconstruido. Actualización 1.7.4→1.7.5 conserva cuenta/tarea. Backend real verifica controles corregidos, 14 recursos, cálculo nutricional/volumen, Excel, copias cifradas, reinicio, recuperación y borrado en QA | No se ha automatizado el recorrido completo de la interfaz UIKit/WKWebView; documentos/avisos nativos, firma válida y iPhone físico pendientes. No hay IPA instalable |

El flujo de correo no devuelve enlaces en las apps autónomas: su prueba nativa de seguridad comprueba el código local de un uso. La revocación y concurrencia de enlaces de correo se prueban en la suite de servicios/API; no se atribuye esa comprobación a un enlace emitido por el contenedor nativo.

Los 113 archivos de los bundles Python/SPA Android e iOS son idénticos y coinciden con las fuentes actuales, incluidos los tres módulos nuevos de seguridad. Las evidencias de ejecución se asocian al ejecutable, APK o backend ZIP mediante SHA-256. El ZIP de fuentes iOS incorpora la documentación actualizada; los cambios finales exclusivamente documentales no alteran el backend compilado.

## Archivos resultantes

- `dist/FitLife-Android-1.7.5.apk`: release ARM64 firmada para actualizar una instalación compatible, conservando datos.
- `dist/FitLife-Android-1.7.5.aab`: publicación, no instalación directa.
- `dist/FitLife-autonoma-experimental-debug.apk`: QA 1.7.5, firma debug.
- `dist/FitLife.app`: ejecutable macOS.
- `dist/ios-simulator/FitLife-iOS-1.7.5-simulador.zip`: aplicación de simulador, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes para Xcode, no instalador.

Los binarios están excluidos de Git. No se suben claves de firma, cuentas ni bases de datos. Se ha conservado la firma Android existente; la validación release usó un AVD separado porque la instalación debug anterior tiene otra firma. Ninguna de ellas se desinstaló para fingir una actualización. La prueba iOS instala sobre la app anterior y comprueba la conservación de sus datos de QA.

## Límites y trabajo restante

Las correcciones no acreditan conformidad integral ASVS ni seguridad absoluta. Siguen pendientes la matriz ASVS completa, pruebas operativas de alertas/cadena de suministro y aceptación física. La consolidación de CSS y separación del módulo principal SPA siguen siendo deuda de mantenibilidad; no se presentan como resueltas en esta entrega. No hay nueva ejecución acreditada de GitHub Actions remoto.
