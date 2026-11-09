# Android autónomo: experimento aislado

Estado: fuentes y arranque Python preparados. **Todavía no hay un APK autónomo compilado ni validado en Android.** El APK de `dist/FitLife-privada-debug.apk` sigue siendo la versión que necesita el ordenador.

Esta variante usa un identificador separado `com.fitlife.offline.experiment`, Python 3.14 con Chaquopy 17.2.0 y el backend compartido FastAPI/SQLite. No modifica `app/desktop.py`, `android/`, los requisitos del ordenador ni su base. El ZIP generado contiene únicamente código, recursos de la SPA y migraciones, nunca cuentas, bases ni secretos. Android crea claves y SQLite bajo su almacenamiento privado y desactiva copias de seguridad automáticas. Desinstalar borra los datos: exportar antes una copia cifrada.

## Construcción reproducible de la prueba

Requisitos del equipo de compilación (no del móvil): JDK 17, Gradle 8.9, SDK Android con plataforma 35 y build-tools compatibles, Python 3.14. Configurar `ANDROID_HOME` y `JAVA_HOME` según la instalación. No hace falta Node.js.

Desde la raíz del repositorio:

```sh
.venv/bin/python scripts/build_android_offline.py
```

La preparación genera `backend.zip` y `requirements-mobile.txt`, excluyendo el driver PostgreSQL. Gradle debe resolver todas las dependencias nativas para arm64-v8a y x86_64, especialmente pydantic-core, argon2-cffi-bindings, cryptography, cffi y greenlet. Su compatibilidad con Python 3.14 Android **no está aún verificada**. No omitir ni sustituir seguridad o versiones silenciosamente si faltan wheels: detener la construcción y documentar qué paquete necesita una compilación Android específica.

Solo si Gradle termina correctamente se crea `dist/FitLife-autonoma-experimental-debug.apk`. Compartir ese archivo por un medio privado e instalarlo manualmente permite probar sin USB, ordenador, Wi-Fi o despliegue durante el uso. La primera compilación necesita Internet para herramientas/dependencias. El permiso INTERNET permite sockets locales; el backend escucha únicamente en 127.0.0.1 y no usa servidor remoto.

## Pruebas realizadas y pendientes

La prueba `tests/test_android_offline.py` verifica que el paquete no incluye datos personales y ejecuta el arranque Python en procesos separados del escritorio: migraciones, registro, compras y persistencia tras reiniciar. Esto valida el adaptador en el host, **no sustituye la ejecución Android**.

Antes de distribuir una versión de pruebas utilizable:

1. Conseguir una compilación con todas las wheels nativas y ejecutar en emulador/móvil arm64.
2. Probar en modo avión: registro, cierre/reapertura, rutinas, dietas, compras y temporizadores.
3. Implementar selección de Excel mediante Storage Access Framework y descargas/copias mediante documentos Android. El WebView inicial aún no incorpora esos puentes; la importación/exportación web no está lista en este contenedor.
4. Probar cookies, renovación de sesión, WebView, criptografía, cambios de versión y migraciones con datos existentes; hacer copia SQLite antes de migrar una instalación con datos reales.
5. Implementar recordatorios nativos y permisos Android para avisar con la app cerrada. Mientras tanto, los recordatorios solo funcionan con la vista abierta, como en escritorio.
6. Revisar acceso al loopback por otras apps, navegación, interrupciones de proceso, ciclo de vida y bloqueo de pantalla; no prometer temporizadores con la pantalla bloqueada.
7. Firmar con una clave de pruebas estable fuera del repositorio para que futuras APK actualicen sin perder datos. El certificado debug automático solo sirve para la prueba de compilación.

El proyecto web/escritorio continúa usando sus comandos actuales. Los datos del ordenador y móvil son independientes; las copias cifradas serán el mecanismo manual de traslado cuando se implemente el puente de documentos.

Referencias: https://chaquo.com/chaquopy/doc/current/android.html y https://docs.python.org/3.14/using/android.html

## Compilación real tras instalar Android Studio

Se han preparado JDK 17 (Eclipse Adoptium) y Gradle 8.9 en `.cache/android-tools/`, verificando sus checksums. El script detecta automáticamente esas herramientas y el SDK habitual de Android Studio; no cambia el Java global. La primera compilación real instaló SDK Platform 35 y Build-Tools 34 con las licencias existentes y llegó a `installDebugPythonRequirements`.

Bloqueo observado: `argon2-cffi-bindings==26.1.0` no tiene distribución compatible en los índices consultados para Python 3.14/arm64 Android. Por tanto no se ha generado un APK autónomo nuevo. Se necesita proporcionar una wheel Android compatible de esta dependencia (y comprobar las demás), conservando Argon2. No es un problema que se solucione reinstalando Android Studio. El APK antiguo sigue necesitando el ordenador.
