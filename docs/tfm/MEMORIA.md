# FitLife

> Revisión vigente del 06/12/2026: FitLife 1.2.0. [Catálogo funcional](../FUNCIONALIDADES.md), [APIs opcionales](../INTEGRACIONES_EXTERNAS.md) y [aceptación de escritorio con cinco perfiles](../PRUEBAS_ESCRITORIO_20261206.md). Las evidencias de noviembre conservan su fecha histórica.
## Desarrollo asistido por IA de una aplicación personal multiplataforma con almacenamiento local y validación automatizada

Memoria técnica revisada el 6 de diciembre de 2026 para FitLife 1.2.0. Autor, correo de matrícula, convocatoria y fecha de entrega se completan por el alumno en la ficha de entrega. No se publica el correo de matrícula en el repositorio.

## Resumen

FitLife reúne planificación y registro de entrenamiento, alimentación y organización personal. El proyecto utiliza un núcleo Python compartido y una interfaz web servida localmente, con adaptadores de escritorio, Android e iOS. La contribución técnica combina importación de planes, registro guiado, persistencia, controles de cuenta y pruebas automatizadas. La IA participa como herramienta de desarrollo bajo restricciones explícitas y verificación.

El alcance demostrado incluye una SPA funcional, un ejecutable macOS y recorridos específicos de Android emulado. iOS dispone de backend validado en simulador y adaptadores compilados; la aceptación completa del selector de documentos y los avisos sigue pendiente. El trabajo distingue funcionamiento observado, código preparado y aceptación final. Las limitaciones de seguridad se documentan sin atribuir certificación OWASP.

## 1. Contexto y problema

Las hojas de cálculo permiten definir planes, pero registrar ejecución y consultar evolución puede exigir trabajo manual. Por otra parte, repartir tareas, alimentación y agenda entre herramientas dificulta obtener una visión diaria. FitLife aborda esa fragmentación con una aplicación personal, sin entrenadores, administradores ni datos compartidos entre cuentas.

El interés del proyecto reside en enlazar planificación con actividad realizada: subir una rutina no debe simular entrenamientos completados y una dieta prevista no debe contar como consumo. La aplicación también facilita volver al histórico para comprobar pesos, repeticiones y medidas.

No se ha realizado un estudio de mercado ni un ensayo con una muestra representativa. El problema parte de necesidades expresadas por el promotor y se valida mediante recorridos de aceptación. La originalidad se defiende por la implementación, decisiones e integración concreta, sin afirmar que no existan soluciones similares.

## 2. Objetivos

El objetivo general es construir una herramienta personal utilizable que conserve los datos localmente y cuyo funcionamiento pueda verificarse. Los objetivos específicos son: importar rutinas y dietas; registrar entrenamiento ejercicio a ejercicio; calcular nutrición desde cantidades reales; integrar tareas, agenda y compra en el resumen; aislar cuentas y preservar datos; y reutilizar reglas entre plataformas.

El objetivo formativo consiste en dirigir asistencia de IA con contexto y criterios de aceptación, revisar sus propuestas y validar resultados. No incluye medir una mejora de productividad sin una línea base. La tabla de requisitos y sus pruebas se conserva en [REQUISITOS.md](REQUISITOS.md).

## 3. Alcance y evolución del producto

El planteamiento inicial incluía integración OpenAI, calendario Google y colaboración profesional. El promotor pidió simplificar hacia uso personal y autónomo. Esas capacidades se retiraron. En 1.2.0 se añaden consultas voluntarias de tiempo y un asistente general Groq con cuota; no se recupera OpenAI, Google Calendar ni colaboración profesional.

La navegación final agrupa Hoy, Plan, Organización y Ajustes. Las capturas y peticiones del promotor orientaron cambios de UX: barra inferior en móvil, lateral en escritorio, resumen compacto y entrenamiento guiado. Esta evolución muestra que gestionar alcance incluye quitar funciones para adecuar el producto a su uso.

La defensa se apoya en escritorio local con datos ficticios y Android emulado como adaptación adicional. iOS acredita recorridos contra su backend real en simulador; la aceptación completa de documentos/avisos, la compatibilidad nativa Windows/Linux y los dispositivos físicos quedan delimitados como trabajo pendiente. Esa delimitación no altera la regla de mantener coherente el código compartido para las tres plataformas.

## 4. Análisis funcional

Entrenamiento separa planes, borradores y sesiones finalizadas. Una rutina define ejercicios; durante la ejecución se guardan series con carga, repeticiones o segundos. Las series pendientes se conservan sin transformarlas en actividad. Los descansos abren un temporizador de pantalla completa con control de silencio.

Nutrición conserva alimentos e ingredientes con valores por 100 g. El consumo procede de gramos reales de comidas registradas. Una comida tomada del plan se convierte en instantánea editable para que el histórico no dependa de futuros cambios de la dieta.

Organización incluye tareas con estados y prioridades, compra agrupada por supermercado, histórico de compras y agenda local. El resumen integra objetivos, actividad y recordatorios de hoy y los dos días posteriores según la zona del perfil. Metas, hábitos, favoritos y copia de semana completan la gestión personal.

Las importaciones Excel validan límites, encabezados, contenido y filas antes de escribir. La variante por series conserva valores incompletos y rechaza VBA. Las fórmulas de entrada no se ejecutan. La copia portable cifra datos personales y restaura conservando relaciones y sin duplicar una operación repetida.

## 5. Arquitectura y stack

La solución es un monolito modular con frontend SPA y adaptadores de plataforma. FastAPI/Uvicorn ejecutan el backend Python 3.14. Pydantic valida entradas y configuración, SQLAlchemy 2 modela persistencia y Alembic versiona el esquema. SQLite sirve el uso autónomo y PostgreSQL está disponible como alternativa de servidor. HTML, CSS, JavaScript nativo y Bootstrap local componen la interfaz.

Las rutas se encuentran en `app/api`, los esquemas en `app/schemas`, los casos de uso en `app/services` y las entidades persistentes en `app/database/models.py`. La separación es práctica, pero algunos servicios conocen SQLAlchemy. Por tanto, no se presenta como Clean Architecture estricta. [DECISIONES.md](DECISIONES.md) explica alternativas y costes.

En escritorio, pywebview abre el servidor loopback y PyInstaller puede empaquetar para el sistema anfitrión. Android combina WebView y Chaquopy con adaptadores Java para documentos y alarmas. iOS utiliza Toga/Briefcase y WKWebView. Todos ejecutan reglas Python, pero la disponibilidad de paquetes nativos y las API del sistema requieren compilación y pruebas separadas.

La arquitectura local evita depender de un servidor externo para registrar datos. A cambio, no existe sincronización automática. Las apps autónomas cifran su SQLite con AES-256-GCM y guardan las claves en el llavero del SO; el proceso desbloqueado sigue dependiendo de la seguridad del dispositivo. Una copia portable no equivale a sincronización. El backend no utiliza Node.js; tampoco integra un LLM ni un scheduler APScheduler operativo en la versión actual.

## 6. Metodología y uso de IA

El proceso parte de requisitos del promotor y utiliza agentes para investigar, implementar, probar y documentar. `agents.md` mantiene restricciones que el asistente debe respetar: aislamiento, control de versiones, seguridad de importaciones y actualización coherente de plataformas. `prompt.md` recoge la especificación reproducible.

La aportación humana documentada incluye definir el producto, modificar alcance y cuestionar UX y calidad. La generación de código y pruebas recibió asistencia de IA. La memoria no inventa autoría manual ni resultados de aprendizaje personales. [DESARROLLO_CON_IA.md](DESARROLLO_CON_IA.md) proporciona casos concretos que el alumno debe comprender y revisar antes de defenderlos.

Se aplicó prueba previa a corrección en regresiones documentadas. Los ejemplos incluyen eliminación de rutinas con histórico y el rechazo de Linux en el empaquetador. No se puede deducir del estado final de los tests que todo el proyecto haya seguido TDD desde su origen. El nuevo lanzador de demo añade una comprobación explícita de aislamiento antes de su implementación.

## 7. Seguridad y privacidad

La autenticación combina hashes Argon2, acceso JWT de corta duración y renovación revocable mediante cookie HttpOnly con CSRF. Los servicios comprueban propiedad de los registros, las entradas rechazan campos desconocidos y ciertas escrituras aplican versión o idempotencia. Se escapa texto de usuarios y las respuestas API no se cachean. Las copias utilizan cifrado autenticado.

La revisión toma como referencia [OWASP ASVS](https://asvs.owasp.org/) y [MASVS](https://mas.owasp.org/MASVS/). Verificar controles seleccionados no equivale a certificación ni cumplimiento completo. En las apps autónomas el vault SQLite usa AES-256-GCM autenticado y páginas en memoria, con persistencia atómica, rollback ante fallo de disco y bloqueo entre procesos. Las claves se protegen mediante Keychain en Apple, Keystore en Android, DPAPI en Windows o Secret Service en Linux. macOS, Android emulado e iOS simulado tienen evidencia; los adaptadores Windows/Linux necesitan aceptación en sus SO. No hay fallback a claves o BD en texto plano. El límite del vault es 128 MiB y un proceso; la SQLite de desarrollo se reserva a datos ficticios.

La recuperación local utiliza un código aleatorio de 384 bits mostrado una vez, hash persistido, caducidad de 365 días y consumo atómico. Cambiar contraseña o usar recuperación revoca las credenciales correspondientes. El reset por correo usa tokens de corta duración; SMTP valida certificado y nombre del servidor antes de autenticar. Las pruebas SMTP son simuladas, sin entregas reales. El borrado exige contraseña actual y confirmación; elimina registros operativos y una cola duradera limpia históricos internos cifrados por cuenta, conservando otras cuentas. No se promete borrar exportaciones, snapshots del SO ni otras instalaciones.

La observabilidad conserva metadatos HTTP saneados con correlación y rotación privada. Un CLI calcula P95 y umbrales de errores/fallos de transmisión; superar el umbral devuelve un código de salida, no envía por sí solo una alarma. No se transmite telemetría a Sentry ni a otros proveedores.

También se detectó una credencial incrustada en la URL local de Git. Se retiró sin mostrarla, pero debe revocarse en GitHub. Este hallazgo ilustra que revisar seguridad incluye herramientas y configuración del desarrollo, además de endpoints. Los detalles y límites constan en [SECURITY.md](../../SECURITY.md) y el informe QA.

La cuenta pública de evaluación se crea únicamente mediante un lanzador con base temporal independiente. Sus datos son ficticios y desaparecen al cerrar normalmente la demo. No se incorpora esa cuenta a APK, IPA o bases personales.

## 8. Estrategia de validación y resultados

La ejecución completa del **06/12/2026** sobre el árbol de trabajo 1.2.0 confirma **236 casos que pasan sin omisiones**: 48 unitarios, 61 de componentes, 107 de integración, cuatro de sistema y 16 E2E. Cobertura de líneas Python **87,07 %** (2.780/3.193), con puerta del 80 %. No representa JavaScript ni todos los adaptadores nativos. Los 107 casos de integración pasan también en PostgreSQL 17 desechable y no se suman de nuevo. No se atribuye esta revisión a un commit publicado. Las evidencias de noviembre se conservan como históricas.

Cada ID tiene un nivel exclusivo. Seguridad, observabilidad, contratos, accesibilidad, propiedades, regresión, concurrencia y rendimiento son aspectos que pueden solaparse. El ensayo acotado de mutación detecta cinco variantes de la regla de volumen, sin atribuir un score a toda la aplicación. Ruff pasa, incluidos C901 al umbral 10 y B006/B012/B018/B904/C4; no quedan los nueve avisos de complejidad de la línea base. Las auditorías de dependencias y Bandit se fechan en las evidencias, sin extender sus conclusiones a toda la cadena nativa. [CALIDAD.md](CALIDAD.md) describe reproducción y límites.

El smoke amplio repetido el 06/12 cubre la SPA en móvil/escritorio, ambos temas y teclado. La revisión adicional de WebKit es histórica; Firefox quedó bloqueado antes de cargar la aplicación y no se considera aceptado. No hay auditoría WCAG integral ni aceptación de VoiceOver/TalkBack en dispositivos físicos.

| Plataforma | Evidencia de FitLife 1.2.0 | Pendiente |
|---|---|---|
| macOS ARM64 | Ejecutable real y cinco escenarios con Excel/copias, 20 lecturas cruzadas rechazadas, reinicio y SPA en Chromium; smoke nativo de cuenta/vault previo de la misma versión | Notarización y más versiones del SO |
| Android ARM64 | Evidencia previa del 06/12: actualización firmada 1.1.1 → 1.2.0 conserva cuenta; recorrido debug separado: UI, Excel/SAF, descargas, copia, modo avión y aviso en segundo plano | Teléfono físico y restricciones del fabricante |
| iOS | Backend en proceso real del simulador: 14 recursos, cálculos, Excel, copia, reinicio, recuperación y borrado; build 1.2.0 de dispositivo pendiente | Selector/avisos completos, Team/certificado/perfil Apple e iPhone |
| Windows/Linux | Adaptadores y workflow preparados, contratos automatizados | Build y ejecución nativa con llavero real |

[La revisión 1.2.0](../VALIDACION_1.2.0.md) y [la aceptación de escritorio](../PRUEBAS_ESCRITORIO_20261206.md) vinculan los recorridos a los SHA-256 de los binarios. Android e iOS se validarán después por petición expresa del usuario. [La revisión académica del 22/11](evidencias/entrega-20261122/) registra la repetición de la suite y la presentación actualizada. Las revisiones anteriores se conservan como historia, no como resultados actuales. Esta revisión añade pruebas y documentos; no cambia el código/recursos de la aplicación ni necesita reconstruir los paquetes existentes.

El pipeline GitHub existe, pero consultar Actions sigue devolviendo 404. No puede deducirse de ello si el repositorio es privado o si el evaluador tiene permisos. La ejecución local no sustituye el acceso del revisor ni una ejecución remota del commit final.

## 9. Entrega reproducible y demostración

La instalación desde fuentes requiere Python 3.14 y las dependencias bloqueadas. El README documenta instalación local, esquema y ejecución. `scripts/run_tfm_demo.py` reserva loopback, crea configuración y base en una carpeta temporal, migra el esquema y carga una cuenta ficticia con planes e histórico. Se usa para repetir la defensa sin acceder a datos personales.

El vídeo debe incluir la explicación del alumno y la captura de pantalla conforme al PDF de la convocatoria. [DEMO_Y_VIDEO.md](DEMO_Y_VIDEO.md) propone un recorrido que enlaza necesidad, uso, arquitectura, IA, pruebas y límites. No es obligatorio mostrar el rostro y la duración propuesta no es un requisito de la convocatoria.

La presentación se adjunta al código. El repositorio debe ser accesible al evaluador, público o privado justificado según las instrucciones. La URL del vídeo y los datos del formulario se completan al publicar la entrega. El uso local no se anuncia como un despliegue cloud existente.

## 10. Limitaciones y evolución

Los pendientes de producto son la aceptación de dispositivos físicos, documentos y avisos iOS, firma de distribución Apple y ejecución nativa Windows/Linux. Persisten algunos servicios transaccionales acoplados a SQLAlchemy; la separación de repositorio y cálculos reduce esa deuda sin afirmar Clean Architecture estricta. El limitador HTTP comparte estado entre workers del mismo host, no entre máquinas con almacenes temporales independientes. Una instalación distribuida requiere un limitador compartido o ingress.

La recuperación autónoma, el vault/llaveros y la limpieza de históricos internos ya están implementados y probados en el alcance indicado; no se mantienen como tareas inexistentes. La revocación de la credencial GitHub anteriormente expuesta sigue pendiente de confirmación del titular.
No se ha realizado auditoría independiente, evaluación con usuarios representativos, prueba de carga exhaustiva ni medición de productividad de IA. Tampoco se promete compatibilidad universal o seguridad permanente. La siguiente iteración debería cerrar esos límites antes de ampliar funciones.

## 11. Conclusión técnica

FitLife demuestra cómo un núcleo compartido puede conectar planes con registros reales y conservarlos en una aplicación personal. El resultado incluye funcionalidades persistentes, importación de datos, pruebas y adaptaciones nativas con grados distintos de aceptación. El trabajo con IA aporta generación y exploración, pero exige especificaciones, revisión y evidencias para sostener conclusiones.

El alumno expresa su aprendizaje así: «Con FitLife he aprendido a montar una aplicación por dentro haciendo uso de la IA y guiándola para que cumpla los principios de diseño que hemos estudiado en el máster». La frase fue aportada el 22/11/2026 y se ha corregido ortográficamente sin añadir experiencias. [La reflexión personal](REFLEXION_PERSONAL.md) prepara ejemplos para explicar esa idea y distingue lo expresado por el alumno de las cuestiones aún por desarrollar. La existencia del software y las métricas no sustituyen su defensa personal.

## Referencias y anexos

- Documentación de convocatoria: `Documentacion-TFM.pdf`, dos páginas facilitadas por el alumno, contrastadas de nuevo el 22/11/2026. El original no se redistribuye en el repositorio.
- [Programa público BigSchool](https://thebigschool.com/master-desarrollo-con-ia/), utilizado como contexto; prevalecen las instrucciones específicas de la convocatoria.
- [OWASP ASVS](https://asvs.owasp.org/) y [OWASP MASVS](https://mas.owasp.org/MASVS/).
- [PyInstaller: empaquetado por plataforma](https://pyinstaller.org/en/stable/operating-mode.html).
- [Requisitos de pywebview](https://pywebview.flowrl.com/guide/installation.html).
- Código, tests, `agents.md`, `prompt.md`, `SECURITY.md`, informes QA y anexos de esta carpeta.

## 12. Integraciones externas y escenarios completos

Hoy incorpora una consulta Open-Meteo de tres días para seis ciudades, sin GPS, con caché de diez minutos y atribución. El asistente Groq recibe únicamente una pregunta voluntaria y una instrucción general; dispone de cinco respuestas por cuenta e instalación. La clave personal se cifra, exige reautenticación y confirmación de plan gratuito. Una instalación de servidor puede usar secretos de entorno. La IA no recibe contexto del perfil ni modifica registros. Las condiciones del proveedor y una reserva pendiente tras cierre del proceso son límites explícitos. [Detalle y diagrama de peticiones](../INTEGRACIONES_EXTERNAS.md).

Los cinco perfiles ficticios, sus 20 Excel y cinco copias cifradas se han reproducido con el ejecutable macOS. Los 43 entrenamientos originales, nutrientes y contadores coinciden con la referencia; después cada perfil registra actividad nueva. La prueba reinicia el proceso, verifica las cinco identidades y rechaza las 20 lecturas cruzadas. Quince secciones por perfil en ambos temas pasan con Chromium contra el backend empaquetado. No es un estudio con usuarios reales ni una aceptación de todos los SO o de los móviles.


## Ampliación del producto 07/12/2026 — 1.3.0

El tiempo se ofrece ahora mediante XML público AEMET, con tarjeta permanente al inicio de Hoy y municipio opcional en el alta (búsqueda manual o ubicación aproximada vía IGN, con permiso). Solo se persiste el código municipal. La previsión se consulta automáticamente tras elegirlo; no se envían datos de salud. La arquitectura sigue siendo Python/SPA compartidos y adaptadores nativos. Se han añadido pruebas de análisis XML seguro, aislamiento/versionado de ubicación, permiso y alternativa manual, caché y cambio de día. [Resultados, hashes y límites por plataforma](../VALIDACION_1.3.0.md). Las evidencias académicas anteriores mantienen sus fechas y no acreditan esta ampliación.


### Corrección visual 1.3.1 (07/12/2026)

La tarjeta AEMET se reduce a un resumen cerrado de hasta 190 px, con cinco días desplegables. Se corrige el versionado de CSS/entrada y se acotan los SVG aun sin estilos. 254 pruebas pasan y se reconstruyen los tres paquetes. [Alcance, límites y hashes](../VALIDACION_1.3.1.md).


### Simplificación de uso 1.4.0 (08/12/2026)

Hoy prioriza acciones/pedientes y conserva el progreso semanal desplegable; Plan reúne entrenamiento/nutrición y Organización incorpora Agenda. Comidas de Hoy, históricos por fecha de actividad, repetición editable, Lista/Tablero y herramientas avanzadas plegadas conservan los contratos. 261 pruebas y 116 integraciones PostgreSQL; [resultados, límites y binarios](../VALIDACION_1.4.0.md). No se ha rehecho la presentación; estas evidencias amplían su alcance histórico.


### Aviso de compra 1.4.1 (08/12/2026)

Hoy incorpora aviso no modal de pendientes, acceso a Compra y cierre en memoria por apertura, sin permisos nuevos. Las pruebas nativas detectaron y permitieron corregir una carrera de navegación sin pérdida de datos: respuestas antiguas ya no publican registros en una vista nueva. [Validación y hashes](../VALIDACION_1.4.1.md).
