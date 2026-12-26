# FitLife para iOS: compilación experimental 1.8.6

El arranque desde el [README](../README.md#abrir-fitlife) usa un perfil web local independiente. Los paquetes móviles no contienen el perfil de Alex, su contraseña ni conexiones de Groq. En Rutinas se inicia o continúa la sesión. Historial muestra la actividad y los registros. En Nutrición, elegir un alimento completa la primera fila vacía.

**Fuentes y compilación de simulador iOS 1.8.6 (26/12/2026).** El asistente admite tres respuestas totales por cuenta. La conexión compartida se configura en el servidor. El uso local funciona sin despliegue. La firma para iPhone y la aceptación física siguen pendientes. [Validación de esta versión](../docs/VALIDACION_1.8.6.md).


**Histórico 1.7.6, Android código 25 (12/12/2026).** SPA y CSS modularizados desde una única fuente compartida, conservando diseño, firma e identificadores. [Arquitectura frontend](../docs/FRONTEND.md) y [validación de entrega](../docs/VALIDACION_1.7.6.md). Las versiones anteriores son históricas. El paquete iOS de simulador no se instala en un iPhone; la firma y aceptación física siguen pendientes.

**Histórico 1.2.1 (Android código 11):** recursos rediseñados de Tiempo y Asistente FitLife, reconstruidos desde una fuente común. [Validación actual](../docs/VALIDACION_1.2.1.md). Los apartados 1.2.0 siguientes son históricos; no identifican los nuevos binarios.

**Actualización 06/12/2026 — versión histórica 1.2.0 (Android código 10).** Se han regenerado y compilado los recursos compartidos de tiempo y asistente Groq opcionales. [Validación actual](../docs/VALIDACION_1.2.0.md) y [configuración de proveedores](../docs/INTEGRACIONES_EXTERNAS.md). Los apartados 1.1.1 siguientes son históricos; sus cifras y hashes no identifican los paquetes nuevos. No hay IPA firmado instalable ni aceptación física.

La aplicación reutiliza la SPA, FastAPI, SQLite y las migraciones Python 3.14 dentro del dispositivo. No usa un servidor remoto ni requiere Node.js. El contenedor Toga abre el servidor privado en loopback. Versión preparada: 1.8.6; identificador de proyecto `com.fitlife.offline.fitlife-mobile`.

## Histórico: validación 1.2.0 del 06/12/2026

Xcode y los SDK de dispositivo y simulador están instalados en el equipo de validación. FitLife 1.2.0 compila y ejecuta su backend real en el simulador ARM64: 14 recursos, cálculos, Excel, copias, reinicio, recuperación y borrado. El vault SQLite está cifrado con AES-256-GCM y sus claves se conservan en Keychain. [Informe y límites](../docs/VALIDACION_1.2.0.md); [hashes de paquetes probados](../docs/tfm/evidencias/release-1.2.0/manifest.json).

En la versión anterior se compiló ARM64 de dispositivo sin firma. Para 1.2.0 se ha reconstruido el simulador; el build de dispositivo y su firma están pendientes. No hay IPA instalable en un iPhone. Faltan Team/certificado/perfil, aceptación completa de Document Picker y notificaciones y pruebas en dispositivo físico. Las pruebas API del backend no acreditan por sí solas todos los recorridos táctiles ni los puentes nativos.

Entregas generadas localmente, excluidas de Git:

- `dist/ios-simulator/FitLife-iOS-1.2.0-simulador.zip`: app para simulador ARM64, no iPhone.
- `dist/ios-source/FitLife-iOS-source.zip`: fuentes preparadas, no instalador.
- Proyecto Xcode: `ios-offline/build/fitlife_mobile/ios/xcode/FitLife.xcodeproj`.

La suite compartida registra 224 casos y 86,60 % de líneas Python, ejecutada el 06/12; no es cobertura de todo el código iOS ni aceptación física. La evidencia nativa mantiene la fecha del 06/12. Las wheels de dispositivo/simulador se preparan según `mobile-release/ios-native/README.md`; Toga Dummy es un contrato adicional, nunca un sustituto del simulador. Esta ampliación incluye reconstrucción del paquete del simulador y de las fuentes.

El ZIP de fuentes y el ZIP del simulador se han regenerado para 1.2.0 y tienen hashes nuevos en el manifest de esta versión. Los hashes de noviembre se conservan únicamente como históricos.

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
- Completar la aceptación de los adaptadores de documentos y notificaciones locales ya implementados: permisos, cancelación/reprogramación, zona y ciclo de vida. Los avisos web requieren la vista abierta.
- Ampliar la aceptación nativa de protección de archivos, backups del sistema, cookies, ciclo de vida y loopback. Vault, recuperación y borrado ya tienen evidencia de backend/simulador, con los límites del informe 1.2.0.
- Inventariar las API realmente usadas antes de preparar `PrivacyInfo.xcprivacy`, motivos de API y declaraciones de cifrado/privacidad. No se han inventado declaraciones de tienda.
- Probar modo avión, migraciones, interrupciones, audio, teclado, rotación, VoiceOver, tamaños de texto, documentos y actualización conservando datos en simulador y iPhone físico.

Seguir también `mobile-release/README.md`. **No apto todavía para distribución final en iOS.**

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
