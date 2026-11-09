# Preparación de entrega Android e iOS

Estado: Android ya dispone de compilación autónoma privada firmada; su evidencia se conserva por binario. iOS sigue en preparación, sin IPA compilado. La entrega pública en tiendas no está aprobada. El escritorio conserva su configuración, dependencias y base. Cada móvil conserva datos propios: no hay sincronización automática entre dispositivos.

## Rutas de compilación

- Android: `python scripts/build_android_offline.py` para debug y `--release` para APK/AAB firmados. Requiere Python 3.14, JDK 17, Gradle 8.9 y SDK Android 35. Antes de publicar revisar el target requerido por el canal en ese momento.
- Firma Android: variables `FITLIFE_ANDROID_KEYSTORE`, `FITLIFE_ANDROID_STORE_PASSWORD`, `FITLIFE_ANDROID_KEY_ALIAS`, `FITLIFE_ANDROID_KEY_PASSWORD`. Guardar la clave fuera del repositorio y conservarla para futuras actualizaciones. No registrar variables, passwords ni invocaciones con secretos en logs. La release no usa la firma debug como alternativa.
- iOS: `python scripts/build_ios_offline.py` desde un entorno móvil aislado con Briefcase; requiere Xcode completo. Firma y exportación en Xcode, usando certificados propios y un identificador disponible. Revisar las instrucciones de `ios-offline/README.md`.
- Preparación de código: `scripts/stage_android_offline.py` y `scripts/stage_ios.py` excluyen datos y credenciales. Tras modificar código compartido, regenerar paquetes. La inclusión de Python no garantiza disponibilidad de todas las wheels nativas en ambas plataformas.

## Requisitos pendientes para aceptación final

1. Resolver dependencias nativas de Python 3.14 para cada ABI/plataforma; compilar sin sustituir algoritmos de seguridad. Registrar versiones exactas de herramientas, SDK, Python y wheels.
2. Completar documentos nativos: importar Excel mediante selector del sistema y exportar lista/copias sin permisos generales de almacenamiento. Validar archivos maliciosos y restauración con contraseña errónea.
3. Completar notificaciones locales nativas; permisos, zona horaria, cambio de hora, compra completada, cancelación y app cerrada. No depender del proceso Python en segundo plano.
4. Proteger almacenamiento/secretos según plataforma, revisar acceso de otras apps al loopback, evitar backups del sistema no autorizados y añadir copia previa a migraciones. No afirmar que SQLite está cifrada: la copia portable sí lo está.
5. Completar eliminación de datos/cuenta local y verificar recuperación/cambio de contraseña sin correo configurado. Verificar que el borrado elimina tokens, archivos y notificaciones.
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

Xcode completo y el equipo/certificados Apple continúan pendientes para iOS. Los controles de distribución final exigen evidencia física y revisiones adicionales: un APK privado probado en emulador no equivale a aprobar todos los puntos de publicación.
