# Guía para agentes que trabajan en FitLife

FitLife es una SPA en español servida por FastAPI. Todo código de servidor y toda tarea programada deben permanecer en Python 3.14. El navegador usa JavaScript nativo, CSS y Bootstrap local; no se necesita Node.js.

## Estructura

- `app/api`: contratos HTTP y dependencias de autenticación.
- `app/schemas`: entradas Pydantic; rechazar campos desconocidos.
- `app/services`: reglas y casos de uso; conservar el aislamiento estricto entre cuentas.
- `app/database/models.py` y `alembic/versions`: esquema y migraciones. Nunca sustituir migraciones por `create_all` en producción.
- `app/static`: SPA. Escapar todo texto procedente de usuarios al insertar HTML.
- `tests`: PyTest con SQLite y, mediante `TEST_DATABASE_URL`, PostgreSQL desechable.

## Forma de trabajar

1. Añadir primero una prueba del comportamiento o del fallo; comprobar que falla.
2. Implementar el cambio mínimo, ejecutar la prueba concreta y luego toda la suite.
3. Si cambia el esquema, añadir y probar una migración desde una base vacía y otra existente.
4. Si cambia la SPA, ejecutar `scripts/browser_smoke.py` y comprobar móvil, teclado y ambos temas.
5. Antes de integrar, ejecutar `ruff check`, `pytest`, `bandit` y `pip-audit`. Consultar `SECURITY.md`.

## Entrega obligatoria en Android, iOS y escritorio

Todo cambio de la aplicación, tanto funcional como visual, debe aplicarse en **Android, iOS y escritorio**. Esta es la regla por defecto para cualquier petición, aunque el usuario mencione solo una plataforma. No dar por terminado un cambio únicamente porque funcione en el navegador local o en un simulador.

1. Antes de editar, revisar el impacto en las tres plataformas: código Python/SPA compartido, adaptadores nativos, permisos, almacenamiento, recursos, configuración, pruebas y documentación.
2. Implementar la lógica compartida en una única fuente. Adaptar las integraciones nativas cuando corresponda, manteniendo el mismo comportamiento de producto y sin romper la aplicación de escritorio.
3. Después de modificar código o recursos, regenerar los paquetes móviles desde las fuentes actuales y reconstruir Android e iOS. No entregar APK, IPA o aplicaciones de simulador anteriores al cambio. En escritorio comprobar el servidor local y reconstruir también el ejecutable si forma parte de la entrega.
4. Verificar el recorrido afectado en escritorio y en las aplicaciones Android e iOS, además de las pruebas automatizadas. En cambios de interfaz comprobar ambos temas, teclado, controles táctiles, orientación y tamaños de pantalla. Una prueba de navegador móvil no sustituye la validación del contenedor nativo.
5. Conservar identificadores de aplicación, firmas y datos existentes. Al generar una actualización, incrementar las versiones y números de compilación correspondientes, comprobar que el paquete contiene las fuentes nuevas y validar la actualización sin desinstalar ni borrar datos de usuario.
6. Actualizar las instrucciones y evidencias de entrega. Informar por separado del estado de **escritorio, Android e iOS**, indicando qué se implementó, qué se compiló, qué se probó y dónde están los archivos resultantes. Distinguir navegador, emulador/simulador y dispositivo físico; asociar las evidencias al binario mediante su SHA-256.

Si una plataforma queda impedida por herramientas, dependencias, certificados o perfiles de firma, completar el trabajo posible en las otras y dejar preparado el código de la afectada. Indicar el impedimento concreto y la acción necesaria para resolverlo; esa plataforma queda **pendiente**, no completada. Nunca presentar fuentes, una app de simulador o un IPA sin firma válida como una aplicación instalable en un iPhone.

Los cambios exclusivos de documentación deben mantener coherentes las instrucciones de las tres plataformas; no requieren reconstruir binarios cuyo código y recursos no hayan cambiado.

Consultar `android-offline/README.md`, `ios-offline/README.md` y `mobile-release/README.md` para las herramientas, comandos y límites de cada entrega.

## Invariantes de seguridad y datos

- FitLife es una aplicación personal y no tiene roles ni paneles de administración. Nunca exponer contraseñas ni hashes.
- FitLife es personal: no introducir entrenadores, clientes, vínculos, invitaciones, datos compartidos ni parámetros `owner_id`.
- No aceptar `owner_id`, `is_admin` ni `active` en el registro o edición del perfil.
- La recuperación de contraseña usa tokens de un solo uso y caducidad; no revelar si un correo existe ni devolver tokens fuera del entorno local.
- Mantener claves y tokens en el servidor; no imprimir secretos ni datos de salud en logs.
- Validar Excel completo antes de guardarlo. Rechazar macros VBA, archivos grandes, filas inválidas y fórmulas en las celdas de entrada. En libros de sesiones por series, ignorar las fórmulas de resumen externas sin evaluarlas y recalcular el volumen en Python. Admitir `.xlsm` solo si no contiene VBA. Mantener los macros nutricionales por 100 g y calcular totales usando gramos.
- Las series individuales conservan pesos y repeticiones, incluidos valores pendientes. El volumen suma únicamente pares completos. No inventar fechas, duración ni esfuerzo al importar; las sesiones sin fecha quedan fuera de los resúmenes por día o semana. Validar el conjunto e importar rutina y sesiones en una operación atómica e idempotente.
- Guardar instantes en UTC y usar la zona del usuario para sus días y agenda.
- Las escrituras sensibles deben conservar versiones, auditoría o idempotencia según el contrato existente.
- El tablero de tareas cambia estado/prioridad con PATCH e If-Match, conservando los demás campos y su auditoría. Comprobar arrastre con ratón y asa táctil, alternativa con selector, conflictos, fallos de red y paginación por columna. No mover una tarjeta definitivamente antes de confirmar el guardado.
- La navegación principal es Hoy, Plan, Organización y Ajustes. Los colores de progreso siempre deben acompañarse de cifras y etiquetas accesibles.
- Mantener la identidad índigo/azul noche con acentos violeta, coral, cian y ámbar; no reintroducir el fondo verde. En móvil conservar la barra inferior y comprobar formularios, diálogos, calendario y todas las categorías de Ajustes de 320 a 1920 px en ambos temas.
- Las copias portables son cifradas y no incluyen credenciales ni sesiones. La restauración valida antes de escribir, conserva relaciones y evita sobrescrituras y duplicados.
- El resumen sin conexión es una instantánea opcional cifrada y de solo lectura. Nunca cachear respuestas de la API ni almacenar claves o contraseñas de cifrado.
- Los recordatorios locales necesitan la aplicación abierta; no prometer ejecución de notificaciones con el navegador cerrado.

## Comandos útiles

```sh
.venv/bin/ruff check app tests scripts
.venv/bin/pytest -q
.venv/bin/alembic upgrade head
.venv/bin/alembic check
.venv/bin/python scripts/browser_smoke.py
```

- El diario guiado separa las sesiones en curso de los entrenamientos finalizados. Los borradores se guardan con If-Match y solo al finalizar se registra actividad, de forma atómica e idempotente. Las series vacías no deben convertirse en resultados realizados. Preservar segundos por serie al editar, exportar y restaurar entrenamientos.
- Registrar una comida desde una dieta crea una instantánea editable y calcula nutrientes desde gramos reales; los planes no suman consumo automáticamente. Probar los reintentos de `/api/diary/meals` y el aislamiento de `/api/training-sessions`.
- El entrenamiento presenta un ejercicio cada vez y guarda antes de avanzar o retroceder. Comprobar que las series de los ejercicios ocultos se conservan. Los descansos son modales de pantalla completa; comprobar el aviso visual, la programación de audio, el silencio, Escape, devolución del foco y limpieza de temporizadores sin prometer ejecución con la app cerrada.
- El adaptador Android se instala al inicio del documento y solo en su origen loopback. El punto opcional `fitlifeAfterWrite` de la SPA recibe resultados ya guardados; sus errores no deben invalidar la escritura. Probar descargas sin relajar CSP, importación Excel mediante SAF y avisos nativos con la actividad en segundo plano.
- Mantener firma y contraseñas Android en `.private/` ignorada por Git, nunca dentro del APK. No sustituir una clave existente al actualizar. Diferenciar validación en emulador, arranque de release firmada y aceptación pendiente en dispositivo físico.

- En Plan móvil, priorizar la acción guiada y mantener un selector de sección; las herramientas secundarias van en «Más opciones». Las acciones de compra solo pertenecen a Compra. Probar selector, acceso a favoritos/copiar semana y acción principal visible antes de 600 px en 390×844.

- El resumen de progreso móvil usa dos tarjetas para entrenamiento/hábitos y una fila de peso. Comprobar altura de hasta 310 px en 320/390/430 px, ambos temas y con/sin objetivo de peso; conservar cifras y etiquetas, y tres tarjetas en escritorio.

- En móvil no hay panel lateral ni botón hamburguesa: usar solo la barra inferior, también en horizontal táctil. Apariencia está en Ajustes → Aplicación y cerrar sesión en Ajustes → Mi cuenta. Mantener el lateral del escritorio y probar teclado, temas y cierre de sesión sin vistas privadas residuales.
- En escritorio, el lateral conserva la misma geometría entre Hoy, Plan, Organización y Ajustes: ancho según el breakpoint, logo, márgenes y enlaces definidos en `03-shell.css`. No añadir reducciones específicas de `#summary-dashboard`. Probar medidas y tipografía en ambos temas al navegar entre secciones.

- Las apps autónomas usan el vault SQLite autenticado y el llavero del SO. No introducir fallback a claves o BD plaintext; no regenerar claves si falta una entrada de llavero existente. Probar migración WAL, reapertura, fallo de disco, rollback y bloqueo entre procesos. La SQLite de desarrollo se reserva a datos ficticios.
- Los códigos de recuperación son credenciales de un solo uso: solo guardar hashes, mostrar el valor una vez, revocar sesiones al usarlos y nunca incluirlos en copias de datos o logs. El borrado de cuenta necesita contraseña actual y confirmación y conserva el aislamiento. La cola de borrado de históricos internos es transaccional, reintenta fallos y preserva otras cuentas; probar snapshots cifrados/WAL y fallo de disco. No prometer borrado de copias exportadas, snapshots del SO u otros dispositivos.
- Para construir escritorio usar `uv sync --frozen --extra desktop --group desktop-build`; fallar antes del build si faltan pywebview/PyInstaller. Validar versión de Android e iOS y hash del binario probado. En Android comprobar PendingIntent/entrega del aviso, sin exigir títulos plaintext en preferencias.

- Los proveedores externos son opcionales: AEMET con municipio opcional elegido en el alta o resumen, consulta automática después de elegirlo, y ubicación mediante IGN solo con permiso explícito y coordenadas aproximadas no persistidas y Groq mediante consentimiento y plan gratuito confirmado. Mantener destinos HTTPS fijos, tiempos y tamaños limitados, sin redirecciones ni credenciales empaquetadas. No adjuntar datos personales de FitLife a la IA. La cuota de tres respuestas por cuenta e instalación debe ser atómica, persistente e idempotente; claves y respuestas cifradas y excluidas de exportaciones. Probar concurrencia, indisponibilidad y aislamiento sin llamar a proveedores reales en CI.

- Conservar `.gitattributes`: las copias `.fitlife` y demás formatos binarios no admiten conversión de saltos de línea; los textos de paquetes con hashes usan LF. Antes de publicar muestras, probar un checkout Git con `core.autocrlf=true`, verificar el manifest y restaurar las copias sin relajar su formato.

- El tiempo de Hoy es compacto (hasta 190 px cerrado en 320/390/1440/1920 px, ambos temas); los cinco días se despliegan a petición. Los stickers SVG deben tener dimensiones intrínsecas aun sin CSS. Cambiar la versión de recursos al modificarlos y revalidar CSS para evitar mezclar módulos nuevos con estilos antiguos.

- Priorizar uso diario con pocas opciones visibles: los indicadores de progreso semanal están visibles de forma compacta; Excel y detalles secundarios se despliegan. Plan contiene entrenamiento/nutrición; Agenda pertenece a Organización y conserva `#calendar`. Nutrición inicia en el día local, con historial y repetición editable sin guardar antes de confirmar. Ordenar entrenamientos/comidas por `occurred_at` descendente, sin fecha al final y desempate estable para paginación. Probar ambos modos de tareas (Lista/Tablero) con el mismo guardado y mantener todas las operaciones secundarias accesibles con teclado.

- El aviso de compra de Hoy usa únicamente el recuento de pendientes de la cuenta actual. Es no modal, cerrable y no se repite tras cerrarlo durante esa apertura. Limpiar su estado al salir; no almacenar información de cesta/cuenta en almacenamiento web ni solicitar permisos para este aviso. Probar vacío, singular/plural, navegación, teclado y temas.

- Hoy permite elegir rutinas/días reales y continuar sesiones sin duplicarlas. Mantener el aislamiento, no convertir objetivos en series realizadas. El resumen de escritorio usa paneles con desplazamiento interno; móvil conserva desplazamiento natural y bot flotante cerrable con Escape. Probar tareas por día/sin fecha, selección de rutina y foco de retorno.

- El diseño bento de Hoy usa datos reales: anillo/macros con objetivos o «—», barra semanal de sesiones registradas y ejercicios previstos sin marcarlos como realizados. Los atajos de comida abren un formulario editable y no guardan al pulsarlos. Mantener contraste de lateral y tiempo en ambos temas; no inventar Premium, Comunidad, voz, adjuntos ni cuota diaria de IA.

- Conservar la paleta azul noche/violeta anterior a 1.6.0. En Hoy los ejercicios previstos y los tres indicadores semanales se muestran directamente; los gráficos se abren en un diálogo y la configuración avanzada se despliega. Adaptar el resumen al ancho/alto disponible, sin límites que dejen márgenes grandes, con listas largas desplazables y navegación móvil intacta. Probar 1440×900 y 2560×1440 además de móvil.

- El tiempo de Hoy vive en la barra superior como municipio/temperatura y abre su previsión a petición. El asistente empieza cerrado: panel derecho acoplado en escritorio y ventana adaptada en móvil, con Escape y foco de retorno. El progreso es una tira breve de sesiones/hábitos/peso; los gráficos detallados se abren en un diálogo sin comprimir la portada. Limpiar utilidades de cabecera y sus datos al salir o cambiar de sección.

- El bloque semanal de Hoy va junto al saludo en escritorio y debajo de él en móvil. Distribuir los ejercicios dentro de su tarjeta sin dejar un gran hueco antes de iniciar; conservar filas legibles y desplazamiento para rutinas largas. Probar 1440×900 y 2560×1440, ambos temas, y mantener accesible la acción de inicio.

- El saludo y la semana comparten una cabecera integrada, con separadores sutiles. La compra pendiente se destaca en ámbar con contador numérico grande y acceso claro, manteniendo el cierre por apertura en memoria, sin bloquear ni solicitar permisos. Comprobar singular/plural, vacío, ambos temas, teclado y ancho de 320 px.

- El resumen semanal usa `summary-week.css`, con ancho acotado en escritorio, etiquetas y cifras alineadas a la izquierda, iconos de línea y barras breves. No reutilizar los estilos de las tarjetas de evolución para este bloque. Mantener el aviso ámbar y los estados sin objetivo explícitos.

- La cabecera tiene dos estados: con aviso, saludo compacto y compra ámbar; sin aviso (cerrado o sin pendientes), saludo y acciones ampliados. En escritorio mantener la altura y posición de las tarjetas semanales. Derivar la presentación del aviso visible, sin añadir almacenamiento ni cambiar la cesta. Probar cierre, recarga sin pendientes, teclado, ambos temas y móvil.

- La entrada `app/static/js/app.js` solo arranca la SPA. Mantener navegación/ciclo de sesión en `application.js` y controladores especializados en `*-page.js`, `resource-editor.js` y `resource-actions.js`; no volver a concentrar las pantallas en la entrada. Los resultados asíncronos deben comprobar la generación de vista/editor antes de modificar el DOM o mostrar errores. Las escrituras ya confirmadas no se deshacen al navegar.
- `app/static/css/app.css` declara el orden de `css/components/`; editar el componente propietario, sin apéndices de overrides. Conservar shorthands con variables y fallbacks válidos. Todo módulo SPA/estilo nuevo debe estar en la caché pública del service worker, con versiones de recursos/caché nuevas. Probar `tests/test_frontend_structure.py` y `tests/e2e/test_workspace_lifecycle.py`, además de equivalencia visual por tema/tamaño antes de una refactorización de cascada. Ver `docs/FRONTEND.md`.

- En escritorio amplio con puntero fino, Plan, Organización y Ajustes usan el marco disponible: sin ancho máximo centrado, con historiales/columnas/formularios desplazables y acciones alcanzables. Agrupar las herramientas secundarias de Plan sin ocultarlas. En móvil mantener desplazamiento natural. Probar contenido largo, foco de Guardar, ambas vistas de tareas, temas y 1440×900/2560×1440.

- El historial de entrenamiento usa filas legibles con fecha local y métricas reales, no una cuadrícula densa. Mantener notas/series y acciones secundarias al desplegar, Editar accesible, etiquetas de contexto para teclado/lectores y ausencia explícita de fecha/duración. El resumen indica últimos 28 días; su indisponibilidad no bloquea el diario. Probar paginación, carga parcial, XSS, 320/390/1440/2560 px y ambos temas.

- El historial visual de entrenamiento se mantiene en `training-history.js` y `24-training-history.css`: fechas locales, métricas y contexto de lectura, sin convertir el listado en una cuadrícula densa. Desplegar series/notas/acciones secundarias con teclado, conservar Editar y la paginación. Mostrar últimos 28 días desde la API, permitir uso manual si falla y no inventar duración/fecha.

- Los gráficos de Evolución muestran ejes/unidades, fechas reales y valores accesibles mediante selector/tabla. Peso usa las últimas 365 mediciones no futuras, con aviso de truncación y objetivo solo si existe; actividad agrupa 28 días locales en cuatro periodos de siete días, sin inventar semanas naturales ni duración. Probar vacío/un punto/serie plana, DST, aislamiento, teclado, ambos temas y etiquetas legibles fuera del relleno. Limpiar ResizeObserver/listeners al salir y renovar recursos/caché compartidos.

- Plan abre en Evolución y ordena Evolución → Rutinas → Historial. Organización abre en Mi día: tareas, recordatorios y eventos se reúnen por fecha, conservando tipos, contratos y recurrencias. Mantener Compra aparte, rutas #tasks/#calendar/#reminders y herramientas de lista/tablero/calendario. Mostrar vencidas/sin fecha y límites de lectura; completar por PATCH/If-Match sin retirada optimista. Probar conflictos/red, fechas locales/DST, eventos multidiarios, teclado y respuestas tardías al navegar.
