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

- Las apps autónomas usan el vault SQLite autenticado y el llavero del SO. No introducir fallback a claves o BD plaintext; no regenerar claves si falta una entrada de llavero existente. Probar migración WAL, reapertura, fallo de disco, rollback y bloqueo entre procesos. La SQLite de desarrollo se reserva a datos ficticios.
- Los códigos de recuperación son credenciales de un solo uso: solo guardar hashes, mostrar el valor una vez, revocar sesiones al usarlos y nunca incluirlos en copias de datos o logs. El borrado de cuenta necesita contraseña actual y confirmación y conserva el aislamiento. La cola de borrado de históricos internos es transaccional, reintenta fallos y preserva otras cuentas; probar snapshots cifrados/WAL y fallo de disco. No prometer borrado de copias exportadas, snapshots del SO u otros dispositivos.
- Para construir escritorio usar `uv sync --frozen --extra desktop --group desktop-build`; fallar antes del build si faltan pywebview/PyInstaller. Validar versión de Android e iOS y hash del binario probado. En Android comprobar PendingIntent/entrega del aviso, sin exigir títulos plaintext en preferencias.

- Los proveedores externos son opcionales: Open-Meteo mediante consulta manual de ciudad y Groq mediante consentimiento y plan gratuito confirmado. Mantener destinos HTTPS fijos, tiempos y tamaños limitados, sin redirecciones ni credenciales empaquetadas. No adjuntar datos personales de FitLife a la IA. La cuota de cinco respuestas por cuenta e instalación debe ser atómica, persistente e idempotente; claves y respuestas cifradas y excluidas de exportaciones. Probar concurrencia, indisponibilidad y aislamiento sin llamar a proveedores reales en CI.
