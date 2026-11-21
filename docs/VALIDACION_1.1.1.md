# Cierre de deuda técnica: FitLife 1.1.1

Validación local del **21 de noviembre de 2026**. Versión Android 1.1.1, código 9; iOS 1.1.1. Se conservan los identificadores y la firma Android anteriores. No se ha publicado ni desplegado nada.

La implementación y sus decisiones están en [DEUDA_TECNICA_1.1.0.md](DEUDA_TECNICA_1.1.0.md). Esta revisión cierra la validación que quedó interrumpida: corrige el campo de correo obligatorio oculto en enlaces de recuperación y entrega paquetes nuevos con las mismas fuentes. Los informes anteriores conservan su fecha y alcance.

## Resultado de pruebas

| Nivel exclusivo | Casos que pasan |
|---|---:|
| Unitarias sin I/O | 48 |
| Componentes: archivos, almacenamiento, esquemas y empaquetado | 48 |
| Integración con base real | 92 |
| Sistema/procesos | 4 |
| E2E de navegador | 7 |
| **Total** | **199, sin fallos ni omisiones** |

Los **92 de integración también pasan en PostgreSQL 17 desechable**, sin sumarlos de nuevo al total. Cobertura de líneas Python: **86,08 %** (umbral CI 80 %); no es cobertura de JavaScript o del código nativo. Ruff pasa, incluidas C901/B006/B012/B018/B904/C4; Bandit pasa; pip-audit no encuentra vulnerabilidades conocidas en el entorno consultado el 21/11/2026. El smoke amplio de navegador pasa en móvil/escritorio, ambos temas y teclado.

La regresión del enlace de recuperación falló antes de corregir: el navegador impedía enviar el formulario porque exigía un correo oculto. Ahora el enlace puede enviarse y el backend rechaza correctamente un token inválido. La suite conserva además la recuperación local con caducidad y un solo uso, revocación al cambiar la contraseña, borrado de cuenta e históricos, migración WAL, fallo de disco, permisos y aislamiento.

## Qué se implementó

- Vault SQLite autenticado y llaveros del SO para las apps autónomas; migración conservando claves y datos, sin fallback plaintext.
- Recuperación local con código mostrado una vez, hash en almacenamiento y caducidad de 365 días. Producción ofrece correo cuando está configurado y no devuelve esos códigos locales.
- Eliminación operativa de cuenta y limpieza por cuenta de los históricos internos cifrados; reintentos persistentes ante fallos sin borrar datos de otras cuentas.
- Cuerpo HTTP limitado por bytes reales; intentos de autenticación y reautenticación acotados, también al eliminar cuenta.
- Logs privados rotados, correlación y señales de transmisión/fallo; saneamiento de configuración y logs de Uvicorn; métricas y umbrales locales.
- Refactor de Excel, copias y agenda; separación de autenticación/Ajustes en ES6, cálculos nutricionales puros y consultas de listado en repositorio.
- SMTP valida certificado y nombre del servidor con el almacén de confianza del sistema antes de autenticar. Las pruebas simulan entrega y rechazo de certificados, sin enviar correos; los fallos solo registran su clase.
- Preflight de dependencias del ejecutable, versiones móviles coherentes y workflows preparados para las tres familias de escritorio.

## Estado de las plataformas

| Plataforma | Compilado | Comprobación | Aceptación pendiente |
|---|---|---|---|
| macOS | `dist/FitLife.app` | Ejecutable real con datos temporales: registro, reinicio, vault, recuperación y borrado de copia interna | Notarización y matriz adicional de versiones de macOS |
| Android | `dist/FitLife-Android-1.1.1.apk` y `.aab` | Emulador QA: actualización release e inspección de firma separadas del recorrido debug de UI/SAF/avisos | Teléfono físico y restricciones de instalación/batería del fabricante |
| iOS | App/ZIP de simulador y build ARM64 de dispositivo sin firma Apple | Instalación previa conservada, 14 recursos, cálculos, Excel, copia, reinicio, recuperación y borrado | Team/certificado/perfil Apple, iPhone real e interacción completa con Document Picker y avisos |
| Windows/Linux | Código y workflow nativo preparados | Contratos de empaquetado en la suite local | Build remoto y ejecución real de ventanas, DPAPI/Secret Service y accesibilidad |

Las evidencias de cada binario, SHA-256 y alcance se conservan en [tfm/evidencias/cierre-1.1.1](tfm/evidencias/cierre-1.1.1/). Un ZIP de simulador, código fuente o build sin firma Apple **no es instalable en un iPhone**. No se promete compatibilidad con cualquier SO ni cumplimiento OWASP completo.

Smoke nativo de macOS reproducible con una carpeta de datos temporal:

```sh
.venv/bin/python scripts/desktop_native_smoke.py
```

Para reconstruir escritorio hacen falta los extras: `uv sync --frozen --extra desktop --group desktop-build`. Los scripts Android/iOS existentes requieren SDK/simulador explícitos de QA; no restablecer un teléfono ni una instalación personal para probar una actualización.

## Límites que permanecen abiertos

- Algunos servicios transaccionales siguen acoplados a SQLAlchemy. La separación implementada mejora pruebas y mantenimiento; no se ha hecho una reescritura completa hacia Clean Architecture estricta.
- Las pruebas físicas, firma Apple y ejecución nativa Windows/Linux no pueden deducirse de una suite local. La interacción completa del bridge iOS aún necesita aceptación.
- El conector GitHub sigue devolviendo 404 al consultar el commit del repositorio. La suite local pasa; **GitHub Actions remoto no está verificado**. No se ha hecho push en esta revisión.
- Debe verificarse la revocación del token que estuvo en la URL del remoto: retirarlo de la configuración no equivale a revocarlo. No se conserva ni reproduce aquí su valor.
- Las copias exportadas, snapshots del sistema y otras instalaciones son responsabilidad de su propietario. No hay promesa de borrado forense ni seguridad absoluta.
