# FitLife Android autónomo

El arranque desde el [README](../README.md#abrir-fitlife) usa un perfil web local independiente. Los paquetes móviles no contienen el perfil de Alex, su contraseña ni conexiones de Groq. En Rutinas se inicia o continúa la sesión. Historial muestra la actividad y los registros. En Nutrición, elegir un alimento completa la primera fila vacía.

**Fuentes vigentes 1.8.6, Android código 35 (26/12/2026).** El asistente admite tres respuestas totales por cuenta y una conexión compartida solo en el servidor que la configure. Nunca empaquetar la clave del servidor. El uso local no requiere despliegue. [Instalación y validación actuales](../docs/VALIDACION_1.8.6.md). Las evidencias de versiones anteriores se conservan como históricas; la aceptación física y la firma de iPhone siguen pendientes.


**Histórico 1.7.6, Android código 25 (12/12/2026).** SPA y CSS modularizados desde una única fuente compartida, conservando diseño, firma e identificadores. [Arquitectura frontend](../docs/FRONTEND.md) y [validación de entrega](../docs/VALIDACION_1.7.6.md). Las versiones anteriores son históricas. El paquete iOS de simulador no se instala en un iPhone; la firma y aceptación física siguen pendientes.

**Histórico 1.2.1 (Android código 11):** recursos rediseñados de Tiempo y Asistente FitLife, reconstruidos desde una fuente común. [Validación actual](../docs/VALIDACION_1.2.1.md). Los apartados 1.2.0 siguientes son históricos; no identifican los nuevos binarios.

**Actualización 06/12/2026 — versión histórica 1.2.0 (Android código 10).** Se han regenerado y compilado los recursos compartidos de tiempo y asistente Groq opcionales. [Validación actual](../docs/VALIDACION_1.2.0.md) y [configuración de proveedores](../docs/INTEGRACIONES_EXTERNAS.md). Los apartados 1.1.1 siguientes son históricos; sus cifras y hashes no identifican los paquetes nuevos. No hay IPA firmado instalable ni aceptación física.

El empaquetado incluye Python 3.14, FastAPI, SQLite y los recursos web dentro del APK. Arranca automáticamente un servidor interno en `127.0.0.1` del propio teléfono; no pide URL, no usa el servidor del ordenador y no requiere desplegar infraestructura.

**Estado vigente:** [validación 1.8.6](../docs/VALIDACION_1.8.6.md), con hashes en [las evidencias por binario](../docs/tfm/evidencias/release-1.8.6/manifest.json). Actualización firmada y persistencia verificadas en emulador. Recorrido visual nativo y teléfono físico pendientes. Las cifras y paquetes de los apartados históricos no sustituyen esta entrega.

## Instalación privada

La entrega vigente es **1.8.6, código 35**, en `dist/android-release/FitLife.apk` (archivo generado localmente, excluido de Git). Es para Android 8 o posterior con procesador ARM de 64 bits. Enviarlo al móvil por un medio privado, abrir el archivo y conceder a esa aplicación permiso para instalarlo cuando Android lo solicite. No confundir con `FitLife-privada-debug.apk`, el contenedor antiguo que requiere un servidor externo.

La cuenta se crea localmente dentro de la nueva aplicación. Los datos del PC no se copian automáticamente: se pueden trasladar con una copia portable cifrada. No se incluyen cuentas, contraseñas, bases de datos ni claves del desarrollador dentro del APK.

## Funciones adaptadas a Android

- WebView con insets de barras/teclado y conservación de la vista al rotar.
- Selección de Excel/copia mediante `ACTION_OPEN_DOCUMENT` y exportación mediante `ACTION_CREATE_DOCUMENT`, sin permisos generales de almacenamiento.
- Descargas Blob manejadas por FileReader; no se relaja la CSP para permitir `fetch(blob:)`.
- Recordatorios locales programados mediante AlarmManager/NotificationManager y permiso de notificaciones. Se guardan y reprograman al reiniciar el dispositivo, sin necesitar abierto el servidor Python para entregar el aviso. Android puede retrasar avisos por ahorro de batería; no se solicita acceso de alarmas exactas.
- Cancelación de recordatorios y notificaciones al borrar/desactivar o cerrar sesión; recurrencias con zona horaria local. Tras forzar la detención desde Ajustes, Android puede suspenderlos hasta volver a abrir la app.
- SQLite/claves en almacenamiento privado, backup automático del sistema desactivado, servidor solo loopback, release no depurable. En la versión vigente, el vault SQLite usa AES-256-GCM y las claves se protegen con Android Keystore. La copia portable también está cifrada. El vault admite 128 MiB y un proceso.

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

La versión Android vigente es este proyecto autónomo. El prototipo antiguo que cargaba una URL se ha retirado. La aplicación de escritorio, las dependencias de `.venv` y la base personal del ordenador permanecen independientes.

## Historial de versiones anteriores

Los apartados siguientes conservan el estado de cada revisión. Para instalar o evaluar hoy, usar 1.8.6 y su validación enlazada al principio.

### Actualización 1.0.1: menú móvil

El menú móvil ocupa la pantalla completa, con una superficie opaca sin transformaciones ni desenfoques, botones amplios y cierre accesible por teclado. La navegación inferior y el menú de escritorio se conservan. La versión tiene `versionCode 2` y usa la misma firma local para actualizar sin desinstalar. Pruebas: `mobile_menu_review` en `scripts/browser_smoke.py`, ambos temas, 320–667 px y orientación horizontal; capturas en `artifacts/mobile-menu-*.png`.

### Actualización 1.0.2: Plan simplificado

En móvil, un selector permite elegir Entrenamiento, Nutrición o Agenda. La acción guiada aparece antes de las herramientas secundarias; se han acortado las instrucciones y eliminado accesos redundantes al diario. Favoritos, copiar semana y opciones avanzadas se encuentran en «Más opciones». Las acciones de compra solo aparecen en Compra. Se conservan las pestañas del escritorio y la barra inferior del móvil. La versión usa `versionCode 3` y la misma firma privada.

### Actualización 1.0.3: revisión funcional completa

`versionCode 4`, con la misma firma que 1.0.2. Incluye el Plan simplificado, el menú móvil y las correcciones de QA: fechas de recurrencias de día completo, zona del evento al editarlo, objetivos nutricionales duplicados y protección de rutinas con histórico/borradores. Las pruebas de empaquetado comparan los archivos compartidos con el código incluido.

Entregas locales: `dist/FitLife-Android-1.0.5.apk` y `dist/FitLife-Android-1.0.3.aab`, con SHA-256 adjunto. El APK sirve para instalación privada; el AAB es un paquete de publicación, no se instala directamente. No hay publicación automática en tiendas.

Comprobación nativa realizada en un AVD exclusivo (`FitLife_QA_20261114`), sin modificar el emulador personal: registro, Plan simplificado, entrenamiento por series, compra/tareas, modo avión, reinicio, descarga mediante selector del sistema, importación de rutinas y dietas Excel, restauración cifrada y notificación nativa en segundo plano. Estos recorridos se ejecutaron sobre la variante debug construida con el mismo código; los hashes y resultados quedan en `artifacts/android-smoke.json`. Las comprobaciones de la release firmada se registran por separado. La aceptación en teléfono físico sigue pendiente.

Actualizar instalando sobre la versión anterior; no desinstalar ni borrar almacenamiento si quieres conservar datos. Protección Avanzada puede impedir la instalación directa en un teléfono: no es necesario desactivarla para probar en emulador.

La release firmada se ha actualizado de 1.0.2 a 1.0.3 en el AVD de pruebas conservando una cuenta sintética. Se han comprobado su arranque, menú y depuración desactivada. Evidencia: `artifacts/android-1.0.3-signed-update.json` y `artifacts/android-1.0.3-release-menu.png`. Esto no sustituye la prueba de actualización con datos reales en un teléfono físico.

### Actualización 1.0.4: progreso compacto

Entrenamientos y hábitos comparten fila en móvil; el peso ocupa una tarjeta baja. Sin meta definida no se presenta un porcentaje ficticio. El bloque se comprueba con una altura de hasta 310 px a 320, 390 y 430 px, ambos temas y con/sin objetivo de peso; se mantienen tres tarjetas en escritorio. 91 pruebas pasan y el recorrido de navegador pasa. Se ha comprobado visualmente en iPhone simulado. APK firmado: `dist/FitLife-Android-1.0.5.apk`, código 5; no se ha repetido el recorrido nativo completo Android ni la prueba de teléfono físico.

### Versión 1.0.5: navegación móvil sin menú duplicado

En Android e iOS se usa solo la barra inferior, también en horizontal táctil. Se elimina el botón hamburguesa. Apariencia pasa a Ajustes → Aplicación y cerrar sesión a Ajustes → Mi cuenta. El lateral del escritorio se mantiene. El cierre de sesión limpia la vista privada. Las pruebas comprueban ambos temas, teclado, formularios sin perder cambios y recuperación de contraseña tras cerrar sesión. Pasan 91 pruebas y el recorrido de navegador; verificación visual en simulador iPhone. Las comprobaciones completas de Android nativo y de teléfonos físicos no se han repetido para este cambio.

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
