# FitLife Android autónomo

El empaquetado incluye Python 3.14, FastAPI, SQLite y los recursos web dentro del APK. Arranca automáticamente un servidor interno en `127.0.0.1` del propio teléfono; no pide URL, no usa el servidor del ordenador y no requiere desplegar infraestructura.

## Instalación privada

El archivo de entrega se prepara como `dist/FitLife-Android-1.0.2.apk`. Es para Android 8 o posterior con procesador ARM de 64 bits. Enviarlo al móvil por un medio privado, abrir el archivo y conceder a esa aplicación permiso para instalarlo cuando Android lo solicite. No confundir con `FitLife-privada-debug.apk`, el contenedor antiguo que requiere un servidor externo.

La cuenta se crea localmente dentro de la nueva aplicación. Los datos del PC no se copian automáticamente: se pueden trasladar con una copia portable cifrada. No se incluyen cuentas, contraseñas, bases de datos ni claves del desarrollador dentro del APK.

## Funciones adaptadas a Android

- WebView con insets de barras/teclado y conservación de la vista al rotar.
- Selección de Excel/copia mediante `ACTION_OPEN_DOCUMENT` y exportación mediante `ACTION_CREATE_DOCUMENT`, sin permisos generales de almacenamiento.
- Descargas Blob manejadas por FileReader; no se relaja la CSP para permitir `fetch(blob:)`.
- Recordatorios locales programados mediante AlarmManager/NotificationManager y permiso de notificaciones. Se guardan y reprograman al reiniciar el dispositivo, sin necesitar abierto el servidor Python para entregar el aviso. Android puede retrasar avisos por ahorro de batería; no se solicita acceso de alarmas exactas.
- Cancelación de recordatorios y notificaciones al borrar/desactivar o cerrar sesión; recurrencias con zona horaria local. Tras forzar la detención desde Ajustes, Android puede suspenderlos hasta volver a abrir la app.
- SQLite/claves en almacenamiento privado, backup automático del sistema desactivado, servidor solo loopback, release no depurable. La copia portable está cifrada; SQLite no se anuncia como cifrada.

## Compilación

```sh
.venv/bin/python scripts/build_android_offline.py
.venv/bin/python scripts/build_android_private_release.py
```

Se detectan JDK 17 y Gradle 8.9 aislados en `.cache/android-tools`, y el SDK de Android Studio. La firma privada estable se conserva en `.private/android-signing/` con permisos restrictivos y excluida de Git. **Guardar una copia segura de esta carpeta: es necesaria para firmar futuras actualizaciones sin desinstalar y perder datos. No compartirla con el APK.** Para otra firma explícita usar las variables descritas en `mobile-release/README.md`.

El script release genera APK y AAB en `dist/android-release`. No publica en Google Play ni sube datos. Antes de distribuir una nueva versión, incrementar `versionCode`/`versionName`, verificar firma, alineación de 16 KB y recorridos Android.

## Dependencias nativas y pruebas

Las cinco dependencias que no tenían ruedas Android compatibles se compilan desde sus fuentes, manteniendo las versiones del escritorio: Argon2 bindings, CFFI, cryptography, greenlet y pydantic-core. Ver `mobile-release/android-native/README.md`. Conservar las wheels arm64 y el manifiesto de hashes para reconstrucciones. No cambiar algoritmos ni degradar Python para eludir dependencias.

Prueba real del APK debug en emulador arm64:

```sh
.venv/bin/python scripts/android_apk_smoke.py --serial emulator-5554 --reset-test-data
```

El último argumento borra únicamente la cuenta/datos sintéticos de FitLife en ese emulador. El script rechaza teléfonos reales. La evidencia queda en `artifacts/android-smoke.json`; la firma y el binario release deben comprobarse además por separado. Las pruebas de host no sustituyen las del emulador; las de emulador no certifican todos los modelos de teléfono ni la aceptación de una tienda.

El proyecto antiguo `android/`, la aplicación de escritorio, las dependencias de `.venv` y la base personal del ordenador permanecen independientes.

### Actualización 1.0.1: menú móvil

El menú móvil ocupa la pantalla completa, con una superficie opaca sin transformaciones ni desenfoques, botones amplios y cierre accesible por teclado. La navegación inferior y el menú de escritorio se conservan. La versión tiene `versionCode 2` y usa la misma firma local para actualizar sin desinstalar. Pruebas: `mobile_menu_review` en `scripts/browser_smoke.py`, ambos temas, 320–667 px y orientación horizontal; capturas en `artifacts/mobile-menu-*.png`.

### Actualización 1.0.2: Plan simplificado

En móvil, un selector permite elegir Entrenamiento, Nutrición o Agenda. La acción guiada aparece antes de las herramientas secundarias; se han acortado las instrucciones y eliminado accesos redundantes al diario. Favoritos, copiar semana y opciones avanzadas se encuentran en «Más opciones». Las acciones de compra solo aparecen en Compra. Se conservan las pestañas del escritorio y la barra inferior del móvil. La versión usa `versionCode 3` y la misma firma privada.
