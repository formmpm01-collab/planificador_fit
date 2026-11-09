# Wheels nativas Android Python 3.14

Las fuentes originales se descargaron de PyPI y sus SHA-256 se verificaron antes de compilar. Se usa cibuildwheel 4.3.5/uv 0.13.7 en `.cache/android-wheels-venv`, CPython Android 3.14.10, NDK 27.3.13750724, Rust 1.99.1 con target aarch64-linux-android y JDK 17 aislados. No cambiar `.venv` del escritorio.

Toolchain local usada:

- `.cache/android-tools`: JDK 17 verificado de Eclipse Adoptium, Gradle 8.9 verificado con su checksum oficial.
- `.cache/android-native/sdk`: herramientas oficiales Google Command-line Tools para macOS aarch64 verificadas contra la metadata XML; licencias copiadas de la instalación Android Studio ya aceptada. cibuildwheel instala el NDK aquí.
- `.cache/android-native/target-python`: extracción del paquete oficial `python-3.14.10-aarch64-linux-android.tar.gz` descargado por cibuildwheel. Aporta cabeceras CPython y OpenSSL.
- `.cache/android-native/rustup` y `cargo`: instalación aislada de Rust con `--no-modify-path` y target aarch64-linux-android.
- `.cache/android-native/native-prefix`: libffi 3.5.2 de la publicación oficial, compilada estática con el clang del NDK, `--host=aarch64-linux-android --build=aarch64-apple-darwin --disable-shared --with-pic`, `CFLAGS=-O2 -fPIC` y `LDFLAGS=-Wl,-z,max-page-size=16384`.

Tras preparar esos directorios, se puede repetir la construcción con:

```sh
.cache/android-wheels-venv/bin/python scripts/build_android_native_wheels.py
.venv/bin/python scripts/build_android_offline.py
```

Las wheels se conservan en `.cache/android-native/wheels`; conservar una copia de esta carpeta y de la toolchain para reconstruir esta entrega. El script falla si no está preparada la toolchain; no la instala globalmente. Registra los hashes de fuentes y wheels en `wheel-provenance.json`. El empaquetado incorpora sus hashes en los requisitos generados para no reutilizar una instalación obsoleta.

Cambios solo de compilación:

- Argon2 bindings: wheel específica cp314, enlace explícito a libpython3.14 en CMake; no se cambia el código Argon2 ni sus parámetros de contraseñas.
- CFFI: libffi estática Android propia, sin librerías del host.
- Cryptography: cabeceras CPython Android explícitas y enlace Rust a libpython3.14. Sin este último, el APK instala pero falla con PyExc_ValueError al cargar el cifrado.
- Pydantic-core y greenlet: compilación de sus fuentes sin cambios funcionales. auditwheel revisa dependencias ELF; las extensiones usan páginas compatibles de 16 KB.

Estas ruedas arm64 no se deben usar para emuladores Intel ni para iOS. CIBW_TEST_SKIP solo omite la prueba de rueda aislada: el APK completo debe probarse después en Android. No confundir una wheel compilada con una app validada.
