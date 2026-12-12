# Preparación de entrega Android e iOS

**Fuentes vigentes 1.7.7, Android código 26 (12/12/2026).** El asistente admite tres respuestas totales por cuenta y una conexión compartida solo en el servidor que la configure. Nunca empaquetar la clave del servidor. El uso local no requiere despliegue. [Instalación y validación actuales](../docs/VALIDACION_1.7.7.md). Las evidencias de versiones anteriores se conservan como históricas; la aceptación física y la firma de iPhone siguen pendientes.


**Histórico 1.7.6, Android código 25 (12/12/2026).** SPA y CSS modularizados desde una única fuente compartida, conservando diseño, firma e identificadores. [Arquitectura frontend](../docs/FRONTEND.md) y [validación de entrega](../docs/VALIDACION_1.7.6.md). Las versiones anteriores son históricas. El paquete iOS de simulador no se instala en un iPhone; la firma y aceptación física siguen pendientes.

**Histórico 1.2.1 (Android código 11):** recursos rediseñados de Tiempo y Asistente FitLife, reconstruidos desde una fuente común. [Validación actual](../docs/VALIDACION_1.2.1.md). Los apartados 1.2.0 siguientes son históricos; no identifican los nuevos binarios.

**Actualización 06/12/2026 — versión histórica 1.2.0 (Android código 10).** Se han regenerado y compilado los recursos compartidos de tiempo y asistente Groq opcionales. [Validación actual](../docs/VALIDACION_1.2.0.md) y [configuración de proveedores](../docs/INTEGRACIONES_EXTERNAS.md). Los apartados 1.1.1 siguientes son históricos; sus cifras y hashes no identifican los paquetes nuevos. No hay IPA firmado instalable ni aceptación física.

Estado: Android ya dispone de compilación autónoma privada firmada; su evidencia se conserva por binario. iOS ya compila y arranca en simulador; no hay IPA firmado para iPhone. La entrega pública en tiendas no está aprobada. El escritorio conserva su configuración, dependencias y base. Cada móvil conserva datos propios: no hay sincronización automática entre dispositivos.

## Histórico 1.2.0 y alcance

**FitLife 1.2.0**: Android código 10, APK firmado `dist/FitLife-Android-1.2.0.apk`; iOS simulador `dist/ios-simulator/FitLife-iOS-1.2.0-simulador.zip` y fuentes `dist/ios-source/FitLife-iOS-source.zip`. Son archivos generados localmente, excluidos de Git. [Validación actual](../docs/VALIDACION_1.2.0.md) y [hashes por binario](../docs/tfm/evidencias/release-1.2.0/manifest.json). Teléfonos físicos, aceptación completa de documentos/avisos iOS y firma Apple siguen pendientes. No hay IPA instalable ni publicación en tiendas.

Las apps autónomas ya usan vault SQLite AES-256-GCM y llavero del SO; recuperación por código de un uso y borrado por cuenta están implementados. Las secciones antiguas conservan su fecha y no describen el estado vigente.

El ZIP de fuentes y el ZIP del simulador se han regenerado para 1.2.0 y tienen hashes nuevos en el manifest de esta versión. Los hashes de noviembre se conservan únicamente como históricos.

## Rutas de compilación

- Android: `python scripts/build_android_offline.py` para debug y `--release` para APK/AAB firmados. Requiere Python 3.14, JDK 17, Gradle 8.9 y SDK Android 35. Antes de publicar revisar el target requerido por el canal en ese momento.
- Firma Android: variables `FITLIFE_ANDROID_KEYSTORE`, `FITLIFE_ANDROID_STORE_PASSWORD`, `FITLIFE_ANDROID_KEY_ALIAS`, `FITLIFE_ANDROID_KEY_PASSWORD`. Guardar la clave fuera del repositorio y conservarla para futuras actualizaciones. No registrar variables, passwords ni invocaciones con secretos en logs. La release no usa la firma debug como alternativa.
- iOS: `python scripts/build_ios_offline.py` desde un entorno móvil aislado con Briefcase; requiere Xcode completo. Firma y exportación en Xcode, usando certificados propios y un identificador disponible. Revisar las instrucciones de `ios-offline/README.md`.
- Preparación de código: `scripts/stage_android_offline.py` y `scripts/stage_ios.py` excluyen datos y credenciales. Tras modificar código compartido, regenerar paquetes. La inclusión de Python no garantiza disponibilidad de todas las wheels nativas en ambas plataformas.

## Requisitos pendientes para aceptación final

1. Conservar y verificar las wheels nativas ya compiladas de Python 3.14 para los destinos ARM64 aceptados. Otras ABI necesitan su propia compilación y validación. Registrar herramientas, SDK, Python y hashes sin sustituir algoritmos de seguridad.
2. Ampliar la aceptación de documentos nativos: Android SAF ya está probado en emulador; iOS aún requiere el recorrido completo con Document Picker. Repetir importación/exportación y restauración en dispositivos físicos.
3. Validar los avisos nativos en dispositivos físicos y completar la aceptación iOS. Android tiene evidencia en emulador con actividad en segundo plano; no garantiza entrega puntual ni después de una detención forzada.
4. Mantener vault AES-256-GCM y llavero del SO, sin fallback plaintext. Repetir migración, recuperación y protección de backups/loopback en cada destino. Límite del vault: 128 MiB y un proceso; no cubre un host comprometido.
5. Ampliar las pruebas físicas de recuperación/cambio de contraseña, borrado operativo y limpieza de históricos ya implementados. Verificar cancelación de avisos; no prometer eliminación de exportaciones, snapshots del SO u otras instalaciones.
6. Revisar privacidad y metadatos de las tiendas a partir del binario real; no añadir tracking/analítica ni permisos innecesarios. No enviar datos a revisión pública mientras la distribución sea privada.
7. Verificar recorridos completos en modo avión, reinicio, interrupciones, cambios de orientación, VoiceOver/TalkBack, aumento de fuente y ambos temas. Revisar todos los módulos, no solo el inicio.
8. APK e IPA firmados, actualización sobre una versión anterior sin pérdida, escaneo de dependencias y evidencias del dispositivo. Un simulador no reemplaza el dispositivo físico.

## Evidencia por binario

En una carpeta privada de entrega conservar un único APK o IPA y `android-evidence.json` o `ios-evidence.json` con `device`, `os_version`, `tester`, `tested_at`, `source_commit`, `sha256` y `checks`. Cada prueba debe describirse además en un informe del dispositivo; no marcar pruebas pendientes como realizadas. Los nombres de checks están en `scripts/mobile_release_check.py`.

```sh
python scripts/mobile_release_check.py android dist/android-release
python scripts/mobile_release_check.py ios dist/ios-release
```

La comprobación rechaza entregas sin pruebas o cuyo hash no corresponde al binario. Verifica la integridad/completitud del registro, no certifica que las pruebas declaradas se hayan ejecutado. La aprobación humana y cualquier subida a tiendas siguen siendo pasos separados. No introducir certificados, perfiles, claves ni datos de salud en las evidencias versionadas.

## Estado del equipo

Android Studio, SDK 35, JDK 17 y Gradle 8.9 están preparados. Las dependencias nativas Android se han compilado para Python 3.14/arm64 manteniendo los pins de escritorio; ver `android-native/README.md`. La firma de la entrega privada se guarda fuera de Git en `.private/android-signing/`; conservar una copia segura para futuras actualizaciones. No se ha publicado nada en tiendas.

Xcode completo y los SDK ya están instalados; el equipo/certificados/perfil Apple continúan pendientes para iPhone físico. Los controles de distribución final exigen evidencia física y revisiones adicionales: un APK privado probado en emulador no equivale a aprobar todos los puntos de publicación.

## Historial: actualización del 14 de noviembre de 2026

Android 1.0.3 (código 4) incorpora la revisión funcional actual y mantiene la firma anterior. APK y AAB están en `dist/`, junto con sus checksums. Evidencia nativa de debug y de firma/alineación se conserva por separado en `artifacts/`; no equivale a aceptación en dispositivo físico.

iOS 1.0.3 dispone de fuentes limpias en `dist/ios-source/FitLife-iOS-source.zip`, generadas con `--stage-only`. Se ha instalado Briefcase 0.4.7 en `.cache/ios-tools` y verificado el contenedor con Toga Dummy. `--doctor` confirma que faltan Xcode y ambos SDK. No se ha compilado ni firmado un IPA. Véase `ios-offline/README.md` para continuar sin modificar el entorno del escritorio.

Avance iOS: Xcode 27.2 y runtime iOS 27.2 instalados; aplicación compilada y arrancada en simulador. Pasan registro, 14 recursos, cálculos, copias cifradas, Excel y reinicio contra el backend embebido. Compilación de dispositivo comprobada sin firma Apple. Entregas y límites en `ios-offline/README.md`; 91 casos automatizados pasan. No se ha publicado ni generado un IPA instalable.

Actualización visual 1.0.4: resumen de progreso móvil compacto, objetivos sin meta identificados sin porcentaje engañoso y caché de recursos renovada. Verificado en navegador (320/390/430 px, ambos temas, estado con y sin objetivo) y en el simulador iPhone. 91 pruebas pasan. Android se entrega con código 5 y la firma anterior; los recorridos nativos completos de Android no se han repetido en esta revisión visual.

### Versión 1.0.5: navegación móvil sin menú duplicado

En Android e iOS se usa solo la barra inferior, también en horizontal táctil. Se elimina el botón hamburguesa. Apariencia pasa a Ajustes → Aplicación y cerrar sesión a Ajustes → Mi cuenta. El lateral del escritorio se mantiene. El cierre de sesión limpia la vista privada. Las pruebas comprueban ambos temas, teclado, formularios sin perder cambios y recuperación de contraseña tras cerrar sesión. Pasan 91 pruebas y el recorrido de navegador; verificación visual en simulador iPhone. Las comprobaciones completas de Android nativo y de teléfonos físicos no se han repetido para este cambio.

## Revisión del 15/11/2026

Estado de aquella revisión en [QA multiplataforma](../docs/QA_2026-11-15.md). Se repitió el smoke nativo de Android debug 1.0.5, incluida entrega de aviso en segundo plano, y el smoke de API/persistencia de iOS 1.0.5 en el simulador. Los apartados anteriores son históricos. Los recorridos físicos, la paridad nativa iOS y su firma de distribución siguen pendientes. No hay aprobación final de tiendas.

## Refactor y observabilidad: versión 1.0.6

La [revisión actual de mantenibilidad](../docs/tfm/MANTENIBILIDAD_Y_OBSERVABILIDAD.md) documenta 160 pruebas completas, 80 de integración PostgreSQL y 88,21 % de cobertura. Se resuelven los nueve avisos C901 sin elevar el umbral y se añade correlación HTTP incluso en rechazos y errores. macOS, Android e iOS simulador se reconstruyeron con el mismo núcleo; los 77 ficheros compartidos de Android e iOS coinciden con el árbol actual. APK firmada 1.0.6 en `dist/FitLife-Android-1.0.6.apk`; ZIP de simulador en `dist/ios-simulator/FitLife-iOS-1.0.6-simulador.zip`. Persistencia comprobada en los tres anfitriones; sin aceptación física ni firma Apple de distribución. Los apartados anteriores conservan su fecha y alcance.

## Versión 1.1.0: almacenamiento y cuenta

Vault SQLite autenticado, llavero del sistema, recuperación sin correo y borrado operativo. Se mantienen identificadores y claves anteriores; no desinstalar para actualizar ni copiar solo la base cifrada a otro dispositivo. Usar copias portables cifradas. [Estado y límites de la entrega](../docs/DEUDA_TECNICA_1.1.0.md). iOS requiere todavía firma Apple y aceptación nativa/física; Android conserva la firma existente.

## Validación 1.1.1 (21/11/2026)

Entrega reconstruida desde las fuentes actuales. Se conservan identificadores y firma Android; el código Android sube a 9. [Resultados, artefactos y pendientes](../docs/VALIDACION_1.1.1.md). iOS sigue requiriendo firma Apple para instalar en un iPhone.

## Revisión de escritorio del 06/12/2026

La [aceptación ampliada](../docs/PRUEBAS_ESCRITORIO_20261206.md) registra 236 casos y 87,07 % Python en la suite compartida, más los cinco escenarios del ejecutable macOS. Se añaden pruebas, documentos y atributos Git para preservar copias cifradas al clonar en Windows. No cambia el código de la app ni los hashes de los binarios móviles. Por decisión del usuario, Android e iOS se validarán después; esta revisión no amplía su aceptación nativa.


En 1.4.1 Hoy avisa si hay compras pendientes, permite abrir la lista y cerrar el aviso. El cierre dura esa apertura, solo en memoria; no añade permisos ni avisos en segundo plano.

En 1.5.0 Hoy incorpora selección de rutina/día y continuación de borradores, tareas separadas por día y asistente flotante en móvil. Escritorio conserva el lateral y una columna derecha para IA. Validación nativa y límites en `docs/VALIDACION_1.5.0.md`.

1.6.0 actualiza Hoy al diseño bento: nutrición con anillo y macros, atajos editables de comidas, vista de ejercicios y barra semanal real. Móvil conserva su navegación inferior y bot flotante; escritorio mantiene el lateral. Véase `docs/VALIDACION_1.6.0.md` para los binarios y límites de aceptación.

1.6.1 recupera azul noche/violeta, aprovecha el tamaño de pantalla y muestra ejercicios e indicadores semanales sin abrir acordeones. Los gráficos detallados siguen disponibles. Código compartido en las tres plataformas; evidencias y límites en `docs/VALIDACION_1.6.1.md`.

1.7.0 lleva el tiempo a la cabecera, abre el chat bajo demanda y resume la semana en tres indicadores. Los gráficos se abren en una ventana aparte. SPA/Python compartidos; ver `docs/VALIDACION_1.7.0.md` para alcance nativo y hashes.

1.7.1 alinea el resumen semanal con el saludo en escritorio y lo apila en móvil; redistribuye los ejercicios dentro de su tarjeta y alinea nutrición. Mismas fuentes SPA/Python en las tres plataformas; ver `docs/VALIDACION_1.7.1.md`.

1.7.2 integra la cabecera y destaca la compra pendiente con contador y botón. Mantiene cierre en memoria y aislamiento por cuenta. Mismas fuentes SPA/Python en las tres plataformas; ver `docs/VALIDACION_1.7.2.md`.

1.7.3 limita el ancho del resumen semanal y alinea cada cifra bajo su etiqueta, con iconos y estilos propios. Mantiene el aviso de compra, las funciones y la adaptación móvil. Fuentes comunes SPA/Python; ver `docs/VALIDACION_1.7.3.md`.

1.7.4 implementa los estados con aviso de compra y sin aviso: saludo/acciones ampliados al cerrarlo o sin pendientes, con tarjetas semanales estables en escritorio y adaptación móvil. Fuentes comunes SPA/Python; ver `docs/VALIDACION_1.7.4.md`.
