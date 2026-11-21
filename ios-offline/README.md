# FitLife para iOS — fuentes preparadas, compilación pendiente

La aplicación reutiliza la SPA, FastAPI, SQLite y las migraciones Python 3.14 dentro del dispositivo. No usa un servidor remoto ni requiere Node.js. El contenedor Toga abre el servidor privado en loopback. Versión preparada: 1.0.5; identificador de proyecto `com.fitlife.offline.fitlife-mobile`.

## Estado verificado el 14 de noviembre de 2026

Xcode 27.2, SDK iOS 27.2 y runtime del simulador ya están instalados. **FitLife 1.0.3 ha compilado y arrancado en un simulador iPhone ARM64**. Se han probado el registro, creación/consulta de los 14 tipos de registros, cálculos nutricionales y de volumen, exportación/restauración cifrada, previsualización de plantillas Excel y persistencia tras reiniciar el proceso. Son pruebas de API contra el Python embebido y comprobación visual del acceso en WKWebView; no certifican todos los recorridos táctiles ni los puentes nativos.

También compila la variante ARM64 para iPhone, con firmas ad hoc internas solo para comprobar el enlace. **No hay IPA firmado ni instalable en un iPhone físico**: faltan el equipo/certificados/perfil de Apple y completar la validación nativa. Los datos de las pruebas quedan en el contenedor privado del simulador, fuera de los paquetes de aplicación.

Las diez wheels nativas de iPhone/simulador están en `.cache/ios-native/wheels`; receta y versiones en `mobile-release/ios-native/README.md`. La suite automatizada completa pasa 91 casos. La prueba Toga Dummy sigue siendo un contrato adicional, no un sustituto del simulador.

Entregas locales:

- `dist/ios-simulator/FitLife-iOS-1.0.5-simulador.zip`: aplicación para simulador ARM64; no sirve para instalar en iPhone.
- `dist/ios-device/FitLife-iOS-1.0.5-SIN-FIRMA-NO-INSTALABLE.ipa`: compilación de dispositivo para revisión técnica; no es un instalador.
- Proyecto Xcode: `ios-offline/build/fitlife_mobile/ios/xcode/FitLife.xcodeproj`.
- Evidencia: `artifacts/ios-simulator-smoke.json` y `artifacts/ios-first-launch.png`.

## Continuar en Xcode

Abre el proyecto y selecciona el esquema FitLife. Para probar, elige el simulador **FitLife QA iOS** y ejecuta. Para un iPhone físico, configura tu cuenta en Xcode, elige tu equipo en **Signing & Capabilities** y un método de instalación válido. TestFlight y la exportación para distribución requieren la configuración Apple correspondiente. No se han utilizado credenciales Apple ni publicado la app.

## Instalar Xcode

1. Instalar Xcode desde <https://apps.apple.com/app/xcode/id497799835>.
2. Abrirlo, completar su instalación y aceptar la licencia.
3. Descargar el SDK y un simulador iOS desde los componentes de Xcode.

El script usa `/Applications/Xcode.app/Contents/Developer` si existe; no cambia `xcode-select` del sistema. También acepta `DEVELOPER_DIR` para otra instalación.

## Herramientas aisladas

Desde la raíz del repositorio:

```sh
.venv/bin/python -m venv .cache/ios-tools
.cache/ios-tools/bin/python -m pip install -r ios-offline/requirements-build.txt
.cache/ios-tools/bin/python scripts/build_ios_offline.py --doctor
.cache/ios-tools/bin/python scripts/build_ios_offline.py
```

Briefcase está fijado en 0.4.7 y Toga iOS en 0.5.7. El script prepara primero el código compartido y comprueba Xcode, ambos SDK y Briefcase. Si existen wheels locales en `.cache/ios-native/wheels`, las pasa al instalador mediante su entorno privado. Si ya existe el proyecto Xcode, ejecuta `update iOS -r` antes de compilar para incluir los cambios actuales y sus dependencias. El caché de Briefcase queda en `.cache/ios-briefcase`, separado del escritorio.

Para preparar fuentes sin Xcode:

```sh
.venv/bin/python scripts/build_ios_offline.py --stage-only
```

Se genera `dist/ios-source/FitLife-iOS-source.zip`, con el backend, runtime, interfaz y configuración de Briefcase actuales. Es un paquete de fuentes, **no un instalador para iPhone**. El archivo `preparation.json` registra hashes y marca explícitamente `compiled: false` y `signed: false`.

Si se extrae el ZIP en otro Mac, instalar Python 3.14 y las herramientas de `requirements-build.txt` en un entorno aislado; después ejecutar desde esa carpeta `python -m briefcase create iOS` y `python -m briefcase build iOS`. Tras modificar fuentes de un proyecto ya creado, usar `python -m briefcase update iOS -r` antes de compilar de nuevo.

Prueba del contenedor sin iOS (no se incluye Toga Dummy en la app):

```sh
.cache/ios-tools/bin/python -m pip install toga-dummy==0.5.7
.venv/bin/python scripts/stage_ios.py
.cache/ios-tools/bin/python scripts/ios_shell_smoke.py
```

## Firma y distribución privada

Una vez compile y se valide en simulador, abrir el proyecto en Xcode, seleccionar un equipo Apple y comprobar que el identificador esté disponible. Certificados y perfiles permanecen en Keychain o un almacén privado, nunca en Git. La exportación de IPA y su instalación requieren un método de firma válido; un IPA no se instala universalmente como un APK. No se ha subido nada a App Store Connect.

## Trabajo que aún requiere Xcode y pruebas nativas

- Las wheels ARM64 de dispositivo y simulador ya están compiladas; falta aceptación en iPhone físico. No bajar versiones ni suprimir controles al reconstruir.
- Completar y comprobar selección/importación y descarga de documentos (Excel, lista de compra y copias cifradas). No se afirma que el selector y las descargas de WKWebView funcionen con el contenedor inicial.
- Integrar notificaciones locales nativas y cancelación/reprogramación al editar, cerrar sesión o cambiar de zona. Los recordatorios web requieren la vista abierta.
- Revisar protección de archivos y exclusión de backups del sistema, cookies, ciclo de vida, loopback y borrado de datos.
- Inventariar las API realmente usadas antes de preparar `PrivacyInfo.xcprivacy`, motivos de API y declaraciones de cifrado/privacidad. No se han inventado declaraciones de tienda.
- Probar modo avión, migraciones, interrupciones, audio, teclado, rotación, VoiceOver, tamaños de texto, documentos y actualización conservando datos en simulador y iPhone físico.

Seguir también `mobile-release/README.md`. **No apto todavía para distribución final en iOS.**

## Versión 1.1.0: almacenamiento y cuenta

Vault SQLite autenticado, llavero del sistema, recuperación sin correo y borrado operativo. Se mantienen identificadores y claves anteriores; no desinstalar para actualizar ni copiar solo la base cifrada a otro dispositivo. Usar copias portables cifradas. [Estado y límites de la entrega](../docs/DEUDA_TECNICA_1.1.0.md). iOS requiere todavía firma Apple y aceptación nativa/física; Android conserva la firma existente.

## Validación 1.1.1 (21/11/2026)

Entrega reconstruida desde las fuentes actuales. Se conservan identificadores y firma Android; el código Android sube a 9. [Resultados, artefactos y pendientes](../docs/VALIDACION_1.1.1.md). iOS sigue requiriendo firma Apple para instalar en un iPhone.
