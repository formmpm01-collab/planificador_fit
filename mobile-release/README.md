# Preparación de entrega Android e iOS

El arranque desde el [README](../README.md#abrir-fitlife) usa un perfil web local independiente. Los paquetes móviles no contienen el perfil de Alex, su contraseña ni conexiones de Groq. En Rutinas se inicia o continúa la sesión. Historial muestra la actividad y los registros. En Nutrición, elegir un alimento completa la primera fila vacía.

**Fuentes vigentes: 1.8.6; Android código 35.** Consultar la
[validación de esta versión](../docs/VALIDACION_1.8.6.md) y las guías
[Android](../android-offline/README.md) e [iOS](../ios-offline/README.md).

Android dispone de una compilación autónoma privada firmada. iOS dispone de
compilación para simulador; no hay IPA firmado instalable en iPhone. La aceptación
en teléfonos físicos y la publicación en tiendas siguen pendientes. Cada
instalación conserva datos propios: no hay sincronización entre dispositivos.

Las apps autónomas usan vault SQLite cifrado y llavero del SO. No empaquetar
credenciales de proveedores. Los cambios de documentación o herramientas de QA
no sustituyen la comprobación nativa del binario cuando cambia la aplicación.

Las evidencias y versiones anteriores se conservan en el
[historial de entregas](HISTORIAL.md).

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
