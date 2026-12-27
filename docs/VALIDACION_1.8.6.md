# FitLife 1.8.6 · 26 de diciembre de 2026

[Arranque y acceso](../README.md#abrir-fitlife) · [Manifiesto SHA-256](tfm/evidencias/release-1.8.6/manifest.json) · [Versión anterior](VALIDACION_1.8.5.md)

## Uso desde el repositorio

Se abrió una copia limpia con `uv run --frozen --no-dev python iniciar.py`. El proceso prepara las migraciones, elige un puerto de 127.0.0.1 e indica la dirección de la aplicación. La primera entrada de Alex requiere la contraseña facilitada por el autor. Se comprobó el rechazo de una contraseña errónea y la creación de otra cuenta aislada. Tras reiniciar se conservaron los cambios, incluida la retirada de una tarea.

En Chromium y WebKit se comprobó la primera visita sin sesión y la recarga después de entrar. La petición de renovación devuelve 401 cuando falta la sesión y 200 al renovarla. El lanzador web muestra una indicación de acceso en la primera visita. Los demás avisos, las comprobaciones de autenticación y los registros del servidor se mantienen. El lanzador `iniciar.py` es exclusivo del arranque desde el repositorio y queda fuera de los paquetes autónomos.

El 27 de diciembre se simuló en Chromium y WebKit la caducidad del acceso durante la consulta de recordatorios. Al recibir un 401 en `GET /api/reminders`, el navegador renovó la sesión y repitió la consulta con éxito. Al cerrar sesión en otra pestaña, la renovación falló y FitLife volvió a pedir el acceso. En ambos casos, la terminal omitió el aviso técnico de la consulta. Si la consulta rechazada es lenta, el lanzador conserva un aviso de demora. El filtro afecta solo a la salida de `iniciar.py` en la terminal.

El archivo `scripts/alex-tfm.fitlife` contiene una copia cifrada de datos ficticios. El primer acceso correcto ajusta las fechas al día local de Madrid, valida los datos y crea la cuenta con el historial en la misma transacción. Incluye 33 entrenamientos, 276 comidas y 20 mediciones. La aplicación conserva los cambios posteriores. Cada copia del proyecto tiene una base local independiente. Las conexiones externas y las respuestas del asistente quedan fuera de la copia.

## Recorridos comprobados

- **Rutinas** permite elegir rutina y día, iniciar un borrador y reanudarlo desde la tarjeta o el selector sin duplicarlo. El selector propone una rutina activa cuando está disponible.
- **Historial** muestra la actividad de 28 días a todo lo ancho, el registro manual y la lista de sesiones. Se verificaron la carga parcial, la paginación y el teclado.
- **Registrar comida** reutiliza la fila vacía al seleccionar un alimento y lleva el foco a los gramos. Conserva las filas que ya tenían datos y los valores nutricionales por 100 g.
- **Excel** conserva el destino de descarga de cada plataforma. Las plantillas de rutina y dieta se descargaron desde Chromium y WebKit y se abrieron con OpenPyXL. Se habilitaron las descargas solicitadas por el usuario en la ventana de pywebview.
- Se revisaron las pantallas en ambos temas, desde 320 hasta 2560 píxeles, incluida la orientación horizontal. Las pruebas web y las del proceso nativo se registran por separado.

## Paquetes y límites

| Plataforma | Comprobación | Pendiente |
|---|---|---|
| macOS | `dist/FitLife.app` con firma ad hoc verificada, recursos contrastados con las fuentes. La primera compilación abrió y conservó un perfil aislado. | El Llavero denegó el acceso a un perfil de ensayo procedente de 1.8.5. La reapertura de ese perfil con el nuevo ejecutable queda pendiente. Windows y Linux requieren aceptación de su ventana nativa. |
| Android | Versión 1.8.6, código 35. APK y AAB firmados con la clave existente. Se instaló el APK sobre 1.8.5 en emulador y se verificó la actualización del paquete final, sin desinstalar. | Interacción completa con el selector de archivos del sistema y dispositivo físico. |
| iOS | Versión y compilación 1.8.6 en simulador. Se actualizó 1.8.5, se reinstaló el paquete final y se verificó la persistencia. El ZIP de simulador solo sirve para simuladores. | Selector de documentos, validación táctil en dispositivo, certificado, perfil de aprovisionamiento y firma para iPhone. |

En ambos contenedores móviles se comprobó la API del proceso instalado. Se validaron la conservación de la cuenta y una tarea, el borrador de entrenamiento, el cálculo de la comida y los tres libros de Excel. El manifiesto distingue la actualización inicial del paquete final, identifica los binarios y permite cotejar su integridad. Los archivos generados permanecen fuera del repositorio.
