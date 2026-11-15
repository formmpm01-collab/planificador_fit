# Dependencias nativas iOS de FitLife

Compilación local verificada el 14 de noviembre de 2026 con Xcode 27.2, SDK iOS 27.2, Python iOS 3.14.10 b14, Briefcase 0.4.7, xbuild 0.5.0 y Maturin 1.16.0. Las dependencias del escritorio no se modifican.

Se han construido diez wheels: versiones de iPhone ARM64 y simulador ARM64 de Argon2 bindings 26.1.0, CFFI 2.1.1, Greenlet 3.5.6, Pydantic Core 2.50.4 y Cryptography 50.0.2. Los sdists se verifican contra SHA-256 publicado en PyPI. OpenSSL 3.5.9 procede de la publicación oficial de OpenSSL y se verificó su SHA-256. No se modifica el código de los algoritmos ni se bajan versiones de seguridad.

## Componentes locales

- `.cache/ios-tools`: Briefcase, xbuild, Maturin 1.16.0 y CFFI del host para generar extensiones; no son dependencias del escritorio.
- `ios-offline/build/fitlife_mobile/ios/xcode/Support`: framework oficial de Python descargado y verificado por Briefcase.
- `.cache/ios-native/wheels`: paquetes iOS y simulador. `build_ios_offline.py` los proporciona a pip mediante `PIP_FIND_LINKS` solo en su proceso.
- `.cache/ios-native/prefix-iphoneos` y `prefix-iphonesimulator`: libffi 3.5.2 estática, compilada con el SDK correspondiente y `--disable-shared --with-pic`. Se usan compiladores `xcrun --sdk <SDK> clang -target arm64-apple-ios13.0[-simulator]`; no se usan bibliotecas del host.
- `.cache/ios-native/openssl-prefix-iphoneos` y `openssl-prefix-iphonesimulator`: OpenSSL 3.5.9 estático. Configuraciones `ios64-xcrun` e `iossimulator-xcrun`, `no-shared no-tests no-apps`, SDK correspondiente, destino mínimo 13.0. Se deshabilitan programas y pruebas de la biblioteca, no algoritmos de cifrado.
- `.cache/android-native/cargo` y `rustup`: Rust aislado, también con targets `aarch64-apple-ios` y `aarch64-apple-ios-sim`.

Las fuentes, compilaciones y prefijos están en `.cache/ios-native`, ignorada por Git. Conservarlos permite reconstruir. Para preparar otra máquina hacen falta esos prefijos, el framework Python oficial y las herramientas indicadas; el script falla explícitamente si faltan.

## Reconstrucción

```sh
.cache/ios-tools/bin/python scripts/build_ios_native_wheels.py --sdk iphoneos
.cache/ios-tools/bin/python scripts/build_ios_native_wheels.py --sdk iphonesimulator
.cache/ios-tools/bin/python scripts/build_ios_offline.py
```

El script verifica las fuentes, compila para cada destino y registra hashes de las wheels. Para Rust se enlaza el directorio `lib` del framework Python correspondiente. En Cryptography se permite la detección automática del prefijo estático: forzar `OPENSSL_STATIC=1` activa un ajuste upstream para macOS que intenta enlazar `clang_rt.osx`, incompatible con iOS. No es necesario modificar código criptográfico para evitarlo.

La compilación de wheels no constituye una prueba del dispositivo. Se han probado registro, CRUD básico, cálculos, copias, Excel y reinicio usando el Python embebido en el simulador; los selectores de documentos y notificaciones nativas requieren validación aparte. La aplicación para iPhone se ha compilado con firmas ad hoc internas de prueba, sin identidad Apple ni perfil de instalación.
