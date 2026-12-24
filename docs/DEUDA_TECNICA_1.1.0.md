# FitLife 1.1.0: soluciones de deuda técnica

**Cierre de validación:** ver [versión 1.1.1, 21/11/2026](VALIDACION_1.1.1.md), con paquetes reconstruidos y 199 casos ejecutados. Las cifras inferiores conservan la revisión anterior.

Revisión local del 15/11/2026. Este informe sustituye el estado pendiente de implementación de la revisión 1.0.6. Los informes y la presentación anteriores son líneas base históricas. No constituye certificación OWASP ni aprobación de distribución.

## Cambios implementados

| Área | Solución y evidencia | Límites de cierre |
|---|---|---|
| Claves locales | Keychain en macOS/iOS; Android Keystore protege claves y agenda nativa mediante AES-GCM; DPAPI en Windows; Secret Service en Linux. Migración de `settings.json` sin sustituir claves existentes, verificación de escritura antes de retirar valores antiguos, fallo seguro si falta el llavero. | macOS, Android emulado e iOS simulado comprobados. DPAPI/Secret Service requieren aceptación en sus SO reales. No se descifra una base con claves nuevas cuando se pierde el almacén. |
| Base local | Archivo SQLite completo cifrado con AES-256-GCM autenticado; páginas descifradas en memoria, `temp_store=MEMORY`, `secure_delete=ON`, snapshot atómico por commit y rollback si falla persistencia. Pool de una conexión serializa transacciones; bloqueo del SO impide dos escritores/procesos. | Solo apps autónomas (`APP_ENV=desktop`). Máximo 128 MiB y un proceso; no es SQLCipher ni un motor de servidor. No sustituye cifrado del dispositivo ni protege frente a malware con acceso al proceso desbloqueado. |
| Migración | Conserva claves, cuentas y relaciones. Convierte bases anteriores, incluidos snapshots WAL, y cifra las copias automáticas existentes. Pruebas de integridad, clave incorrecta, fallo de disco, reinicio, rollback y concurrencia. | La migración no borra de forma forense bloques antiguos de SSD, copias del SO ni la base original que se haya importado desde otra carpeta. |
| Recuperación autónoma | Solo en los entornos locales (desktop/development), en Ajustes → Mi cuenta se genera un código aleatorio de 384 bits, mostrado una sola vez y descargable. Solo se guarda SHA-256. Un código nuevo invalida el anterior; uso atómico único, asociación a la cuenta, revocación de sesiones y enlaces de reset. Login ofrece «Usar mi código de recuperación». | Debe prepararse y guardarse antes de olvidar la contraseña. No hay puerta trasera si se pierden contraseña, código y copia. El código caduca en 365 días y se invalida al usarlo, regenerarlo o cambiar la contraseña; debe guardarse como una credencial. |
| Borrado | Contraseña actual y texto ELIMINAR; eliminación transaccional de todos los registros operativos con propietario, sesiones, hashes de recuperación y auditoría. Pruebas de aislamiento; limpieza de vista privada, datos FitLife del almacenamiento web y avisos nativos locales. Las copias internas de migración se descifran solo en memoria, se purgan por cuenta, se compactan y se vuelven a cifrar preservando otras cuentas. Una cola transaccional reintenta fallos al inicio y cada minuto mientras la app está abierta. | Las copias exportadas, snapshots del SO y copias de otros dispositivos tienen su propio ciclo de vida; no se promete borrado forense ni su eliminación remota. |
| Límites HTTP | Lee y cuenta el cuerpo real hasta 3 MiB antes de despachar, incluso con `Content-Length` falso o carga fragmentada. Límite de autenticación de 20 intentos/minuto por IP, HMAC de IP, transacción SQLite compartida entre workers del mismo host, expiración, capacidad máxima y fallo cerrado. Incluye confirmaciones de recuperación. | El almacén temporal se comparte por host, no entre máquinas o contenedores con `/tmp` independientes. Despliegues distribuidos necesitan almacenamiento compartido o un limitador en el ingress. No se confía en X-Forwarded-For enviado por el cliente. |
| Observabilidad | Errores de configuración sin volcar valores de entrada (incluidas contraseñas SMTP). Logs privados rotados (2 MiB + 3 copias), correlación de respuesta, señales separadas de transmisión completa/cancelación/fallo, sin payload ni mensajes de excepción. CLI con umbrales de 5xx, P95 y fallos de transmisión, salida 1 para supervisión local. | Sin proveedor externo, Sentry ni envío automático de datos. Las alertas deben ejecutarse/configurarse mediante el supervisor que se elija. Proxies y logs ajenos necesitan su propia política. |
| Mantenibilidad | Autenticación, Ajustes y ciclo de cuenta separados en módulos ES6; `app.js` pasa de 929 a 727 líneas. Cálculo nutricional en dominio puro y consultas/listado/fechas en repositorio, con gateway inyectable y prueba de permisos sin BD. | Se conserva un monolito modular. Otros casos de uso transaccionales aún usan SQLAlchemy; no se afirma Clean Architecture estricta ni independencia completa de persistencia. |
| Tooling | Cliente TestClient con `httpx2==2.13.0`, lockfile actualizado, sin deprecación ni filtro para ocultarla. Build de escritorio comprueba pywebview y PyInstaller antes de compilar. Contrato de versión Android/iOS y workflow nativo Windows/macOS/Linux. | Preparar un workflow no demuestra que GitHub lo haya ejecutado. Los artefactos siguen necesitando aceptación nativa y firma de distribución. |
| iOS nativo | Bridge WKWebView restringido al frame principal y al origen loopback propio. Exportación con Document Picker, validación de nombre/base64/tamaño, temporales protegidos y limpieza; avisos con UserNotifications y zona horaria. Mismo adaptador JS público que Android sin relajar CSP. | Compila y arranca en simulador; UI observada y API/reinicio pasan. La interacción completa con el selector, permisos y entrega de avisos aún no está validada. Cola iOS acotada a los primeros 60 recordatorios ordenados por fecha. |

La revisión original de complejidad permanece superada: **cero avisos C901 al umbral 10**, sin elevarlo, y reglas B006/B012/B018/B904/C4 sin hallazgos en `app/`.

## Uso y recuperación de datos

1. Para uso privado autónomo, abrir el ejecutable, APK o app iOS preparada. El host usa su perfil/sandbox, servidor loopback y llavero. La SQLite de desarrollo usada con `uvicorn app.main:app` permanece sin este vault: reservarla para datos ficticios. PostgreSQL de servidor requiere su propia protección de almacenamiento y secretos.
2. En **Ajustes → Mi cuenta**, generar el código de recuperación confirmando la contraseña. Guardarlo fuera de la app; no se incluye en copias de datos ni se puede volver a consultar.
3. Para recuperar, elegir **Usar mi código de recuperación** en el acceso. Introducir correo, código y nueva contraseña. El código queda consumido; después generar uno nuevo.
4. Usar **Ajustes → Mis datos** para las copias portables cifradas existentes. Copiar solo el archivo SQLite o solo el APK no traslada las claves del dispositivo. Conservar contraseña y copia fuera del equipo permite recuperar datos si se pierde el llavero.
5. Eliminar cuenta borra el contenido operativo de esa cuenta en esa instalación. El usuario conserva el control de copias exportadas y de otras instalaciones. Las copias internas en `personal/migration-backups` se limpian por cuenta. Si hay un archivo corrupto o un fallo de disco, permanece una marca duradera para reintentar: conservar el archivo y revisar los eventos `erasure_cleanup_pending`. No se destruyen archivos desconocidos ni datos de otras cuentas para aparentar éxito.

Linux requiere un servicio de llavero activo y `secret-tool` (por ejemplo, paquete `libsecret-tools` en Debian/Ubuntu). Sin él la app autónoma falla de forma segura; no escribe claves en texto plano. Windows usa DPAPI del usuario actual. En Apple, el llavero debe estar disponible y puede requerir autorización del sistema.

Instalar todas las dependencias de empaquetado de escritorio:

```sh
uv sync --frozen --extra desktop --group desktop-build
uv run python scripts/build_desktop.py
```

## Operación y observabilidad

Los hosts autónomos configuran `LOG_DIRECTORY` en `personal/logs`. Para un servidor, definir una carpeta privada del servicio. `requests.log` y hasta tres rotaciones tienen permisos privados; los logs solo contienen metadatos operativos saneados. El ID de la respuesta permite buscar una petición sin introducir datos de salud en logs.

```sh
.venv/bin/python scripts/log_metrics.py ruta/requests.log \
  --max-server-errors 0 --max-transfer-failures 0 --max-p95-ms 1000
```

Código de salida 1 indica umbral superado, no que se haya enviado una notificación. Los errores de transmisión se contabilizan aparte del código HTTP inicial. Cada fichero de entrada está limitado a 16 MiB; analizar rotaciones por separado. Los límites y umbrales son presupuestos operativos elegidos, no un SLA ni una prueba de carga de producción.

## Validación y problemas encontrados

Se registraron ciclos de prueba primero para los siguientes comportamientos: recuperación/borrado, tamaño real del cuerpo y almacén acotado, rotación/stream, vault, migración de claves, puerto de repositorio, umbrales, exportación iOS y preflight de empaquetado. Se conservaron logs Red locales. El E2E nuevo necesitó corregir primero un selector ambiguo y esperar el resultado de guardado; esos fallos del harness no se presentan como defectos del producto.

La prueba nativa de iOS detectó un fallo real de reapertura de bases migradas desde WAL. Se reprodujo antes de corregir y se conservó la regresión. Se aplica la conversión de cabecera documentada por [SQLite](https://www.sqlite.org/c3ref/deserialize.html). El fallo de empaquetado macOS por ausencia de pywebview también queda bloqueado ahora antes de construir. El cliente de pruebas sigue la [migración recomendada por Starlette](https://starlette.dev/testclient/).

Al pulsar «He olvidado mi contraseña», las apps sin SMTP abren el código de recuperación. El cambio de contraseña y el reset por correo invalidan los códigos anteriores.

La suite final contiene **197 casos**: 48 unitarios, 46 de componentes, 92 de integración, cuatro de sistema y siete E2E. La cobertura de líneas Python es **85,47 %**; los 92 casos de integración también pasan en PostgreSQL. El directorio original de evidencias de 1.1.0 no se incluyó en Git. La [validación de 1.1.1](VALIDACION_1.1.1.md) corresponde a una revisión posterior. La integración se repite en PostgreSQL desechable, con migraciones desde base vacía y esquema anterior. No se suman las repeticiones por motor a los casos únicos.

Los recorridos completos de navegador pasan en escritorio/móvil, ambos temas y teclado. El ejecutable macOS registra datos y los conserva al reiniciar. Android debug comprueba Excel/SAF, descargas, copia cifrada, modo avión, reinicio y aviso con actividad en segundo plano. La release conserva certificado e identificador; la actualización firmada tiene evidencia separada. iOS mantiene la instalación anterior, migra la base y conserva datos tras reiniciar. Hay compilación para simulador y ARM64 de dispositivo **sin firma Apple**; no es un instalador de iPhone.

Bandit pasa con supresiones revisadas para el adaptador Linux: ejecución de `secret-tool` sin shell, argumentos separados y secreto únicamente en stdin. No se han silenciado reglas de complejidad ni advertencias de TestClient. pip-audit se ejecutó sobre el entorno final, incluidos extras de escritorio; no audita toda la cadena de herramientas nativas.

## Deuda residual y aceptación que no se puede inventar

- **Windows/Linux:** adaptadores y workflow de build preparados; faltan ejecución nativa y UX/accesibilidad con llavero real. No se garantiza «cualquier SO».
- **Apple:** hacen falta Team/certificado/perfil y aceptación en iPhone. El simulador no cubre entrega física ni toda la integración de documentos/avisos.
- **Android físico:** falta aceptación en un teléfono, incluida la política de instalación y ahorro de batería del fabricante.
- **Credenciales GitHub:** el token que anteriormente estuvo incrustado en la URL del remoto debe revocarse en GitHub. Retirarlo de la configuración local no lo revoca; no se reproduce su valor ni se recupera para publicarlo.
- **GitHub:** el conector devuelve 404 para el repositorio. No se verificó Actions remoto ni se ha hecho push de este trabajo.
- **Arquitectura:** persiste acoplamiento transaccional de algunos servicios a SQLAlchemy; la separación de repositorio y cálculos implementada reduce esa deuda sin afirmar que la elimine por completo.
- **Copias ajenas a la app:** se purgan los históricos internos gestionados, pero los archivos exportados, snapshots del SO y otras instalaciones requieren eliminación por su propietario. Un archivo histórico corrupto queda pendiente de revisión con reintentos registrados; no se declara borrado forense.

Estos puntos permanecen abiertos. No se presenta la app como libre de deuda ni se cambia una limitación por una casilla «completada».
