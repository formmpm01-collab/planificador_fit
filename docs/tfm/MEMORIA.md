# FitLife
## Desarrollo asistido por IA de una aplicación personal multiplataforma con almacenamiento local y validación automatizada

Primera versión de memoria técnica, preparada el 15 de noviembre de 2026. Autor, correo de matrícula, convocatoria y fecha de entrega se completan por el alumno en la ficha de entrega. No se publica el correo de matrícula en el repositorio.

## Resumen

FitLife reúne planificación y registro de entrenamiento, alimentación y organización personal. El proyecto utiliza un núcleo Python compartido y una interfaz web servida localmente, con adaptadores de escritorio, Android e iOS. La contribución técnica combina importación de planes, registro guiado, persistencia, controles de cuenta y pruebas automatizadas. La IA participa como herramienta de desarrollo bajo restricciones explícitas y verificación.

El alcance demostrado incluye una SPA funcional, un ejecutable macOS y recorridos específicos de Android emulado. iOS dispone de backend validado en simulador, con integraciones nativas pendientes. El trabajo distingue funcionamiento observado, código preparado y aceptación final. Las limitaciones de seguridad se documentan sin atribuir certificación OWASP.

## 1. Contexto y problema

Las hojas de cálculo permiten definir planes, pero registrar ejecución y consultar evolución puede exigir trabajo manual. Por otra parte, repartir tareas, alimentación y agenda entre herramientas dificulta obtener una visión diaria. FitLife aborda esa fragmentación con una aplicación personal, sin entrenadores, administradores ni datos compartidos entre cuentas.

El interés del proyecto reside en enlazar planificación con actividad realizada: subir una rutina no debe simular entrenamientos completados y una dieta prevista no debe contar como consumo. La aplicación también facilita volver al histórico para comprobar pesos, repeticiones y medidas.

No se ha realizado un estudio de mercado ni un ensayo con una muestra representativa. El problema parte de necesidades expresadas por el promotor y se valida mediante recorridos de aceptación. La originalidad se defiende por la implementación, decisiones e integración concreta, sin afirmar que no existan soluciones similares.

## 2. Objetivos

El objetivo general es construir una herramienta personal utilizable que conserve los datos localmente y cuyo funcionamiento pueda verificarse. Los objetivos específicos son: importar rutinas y dietas; registrar entrenamiento ejercicio a ejercicio; calcular nutrición desde cantidades reales; integrar tareas, agenda y compra en el resumen; aislar cuentas y preservar datos; y reutilizar reglas entre plataformas.

El objetivo formativo consiste en dirigir asistencia de IA con contexto y criterios de aceptación, revisar sus propuestas y validar resultados. No incluye medir una mejora de productividad sin una línea base. La tabla de requisitos y sus pruebas se conserva en [REQUISITOS.md](REQUISITOS.md).

## 3. Alcance y evolución del producto

El planteamiento inicial incluía integración OpenAI, calendario Google y colaboración profesional. El promotor pidió simplificar hacia uso personal y autónomo. Esas capacidades se retiraron y no forman parte de la solución actual.

La navegación final agrupa Hoy, Plan, Organización y Ajustes. Las capturas y peticiones del promotor orientaron cambios de UX: barra inferior en móvil, lateral en escritorio, resumen compacto y entrenamiento guiado. Esta evolución muestra que gestionar alcance incluye quitar funciones para adecuar el producto a su uso.

La defensa se apoya en escritorio local con datos ficticios y Android emulado como adaptación adicional. iOS, compatibilidad nativa Windows/Linux y dispositivos físicos quedan delimitados como trabajo pendiente. Esa delimitación no altera la regla de mantener coherente el código compartido para las tres plataformas.

## 4. Análisis funcional

Entrenamiento separa planes, borradores y sesiones finalizadas. Una rutina define ejercicios; durante la ejecución se guardan series con carga, repeticiones o segundos. Las series pendientes se conservan sin transformarlas en actividad. Los descansos abren un temporizador de pantalla completa con control de silencio.

Nutrición conserva alimentos e ingredientes con valores por 100 g. El consumo procede de gramos reales de comidas registradas. Una comida tomada del plan se convierte en instantánea editable para que el histórico no dependa de futuros cambios de la dieta.

Organización incluye tareas con estados y prioridades, compra agrupada por supermercado, histórico de compras y agenda local. El resumen integra objetivos, actividad y recordatorios de hoy y los dos días posteriores según la zona del perfil. Metas, hábitos, favoritos y copia de semana completan la gestión personal.

Las importaciones Excel validan límites, encabezados, contenido y filas antes de escribir. La variante por series conserva valores incompletos y rechaza VBA. Las fórmulas de entrada no se ejecutan. La copia portable cifra datos personales y restaura conservando relaciones y sin duplicar una operación repetida.

## 5. Arquitectura y stack

La solución es un monolito modular con frontend SPA y adaptadores de plataforma. FastAPI/Uvicorn ejecutan el backend Python 3.14. Pydantic valida entradas y configuración, SQLAlchemy 2 modela persistencia y Alembic versiona el esquema. SQLite sirve el uso autónomo y PostgreSQL está disponible como alternativa de servidor. HTML, CSS, JavaScript nativo y Bootstrap local componen la interfaz.

Las rutas se encuentran en `app/api`, los esquemas en `app/schemas`, los casos de uso en `app/services` y las entidades persistentes en `app/database/models.py`. La separación es práctica, pero algunos servicios conocen SQLAlchemy. Por tanto, no se presenta como Clean Architecture estricta. [DECISIONES.md](DECISIONES.md) explica alternativas y costes.

En escritorio, pywebview abre el servidor loopback y PyInstaller puede empaquetar para el sistema anfitrión. Android combina WebView y Chaquopy con adaptadores Java para documentos y alarmas. iOS utiliza Toga/Briefcase y WKWebView. Todos ejecutan reglas Python, pero la disponibilidad de paquetes nativos y las API del sistema requieren compilación y pruebas separadas.

La arquitectura local evita depender de un servidor externo para registrar datos. A cambio, no existe sincronización automática y las credenciales/SQLite dependen de la protección del dispositivo. Una copia portable no equivale a sincronización. El backend no utiliza Node.js; tampoco integra un LLM ni un scheduler APScheduler operativo en la versión actual.

## 6. Metodología y uso de IA

El proceso parte de requisitos del promotor y utiliza agentes para investigar, implementar, probar y documentar. `agents.md` mantiene restricciones que el asistente debe respetar: aislamiento, control de versiones, seguridad de importaciones y actualización coherente de plataformas. `prompt.md` recoge la especificación reproducible.

La aportación humana documentada incluye definir el producto, modificar alcance y cuestionar UX y calidad. La generación de código y pruebas recibió asistencia de IA. La memoria no inventa autoría manual ni resultados de aprendizaje personales. [DESARROLLO_CON_IA.md](DESARROLLO_CON_IA.md) proporciona casos concretos que el alumno debe comprender y revisar antes de defenderlos.

Se aplicó prueba previa a corrección en regresiones documentadas. Los ejemplos incluyen eliminación de rutinas con histórico y el rechazo de Linux en el empaquetador. No se puede deducir del estado final de los tests que todo el proyecto haya seguido TDD desde su origen. El nuevo lanzador de demo añade una comprobación explícita de aislamiento antes de su implementación.

## 7. Seguridad y privacidad

La autenticación combina hashes Argon2, acceso JWT de corta duración y renovación revocable mediante cookie HttpOnly con CSRF. Los servicios comprueban propiedad de los registros, las entradas rechazan campos desconocidos y ciertas escrituras aplican versión o idempotencia. Se escapa texto de usuarios y las respuestas API no se cachean. Las copias utilizan cifrado autenticado.

La revisión toma como referencia [OWASP ASVS](https://asvs.owasp.org/) y [MASVS](https://mas.owasp.org/MASVS/). Verificar una selección de controles no equivale a cumplir todos sus requisitos. Se identificaron pendientes de almacenamiento seguro, borrado completo, recuperación autónoma y paridad iOS. SQLite y settings locales no están cifrados por la aplicación y no se integran todavía con Keychain/Keystore.

También se detectó una credencial incrustada en la URL local de Git. Se retiró sin mostrarla, pero debe revocarse en GitHub. Este hallazgo ilustra que revisar seguridad incluye herramientas y configuración del desarrollo, además de endpoints. Los detalles y límites constan en [SECURITY.md](../../SECURITY.md) y el informe QA.

La cuenta pública de evaluación se crea únicamente mediante un lanzador con base temporal independiente. Sus datos son ficticios y desaparecen al cerrar normalmente la demo. No se incorpora esa cuenta a APK, IPA o bases personales.

## 8. Estrategia de validación y resultados

La ampliación final clasifica y ejecuta **152 casos**: 40 unitarios, 27 de componentes, 76 de integración, 4 de sistema y 5 E2E. Los 76 de integración pasan también en PostgreSQL. Se mantiene 87,10 % de líneas Python y una puerta del 80 % en CI. Contratos, seguridad, accesibilidad, propiedades, observabilidad, concurrencia y rendimiento son aspectos transversales; no suman casos nuevos al total. Un ensayo de cinco mutaciones de la regla de volumen detecta las cinco. El diagnóstico C901 señala nueve funciones como deuda. [CALIDAD.md](CALIDAD.md) recoge los comandos, resultados y límites. Los párrafos siguientes conservan el contexto de la revisión inicial.

La revisión del 15/11/2026 ejecutó 95 casos con SQLite y 95 con PostgreSQL, junto con comprobaciones de migración vacía y actualización. La cobertura observada fue 1.925 de 2.210 líneas Python, un 87 % redondeado. Ruff y Bandit pasaron; pip-audit no encontró vulnerabilidades conocidas en los 84 paquetes del entorno Python consultado.

Chromium cubrió los recorridos de la SPA, temas, teclado, importaciones y casos de red/concurrencia. WebKit pasó un alcance adicional de rutas, formularios, XSS y zonas horarias. Firefox se bloqueó antes de cargar la app por su perfil temporal de pruebas. La ausencia de ejecución no se registró como éxito.

El ejecutable macOS arrancó y conservó datos tras reiniciar. Android debug 1.0.5 pasó recorridos de documentos SAF, importación de rutinas/dietas, descarga, uso sin red, copia cifrada y aviso nativo en segundo plano. iOS 1.0.5 pasó pruebas contra el backend del proceso real del simulador, incluido reinicio. Eso no demuestra todos los gestos ni los selectores y avisos de WKWebView.

El informe [QA_2026-11-15.md](../QA_2026-11-15.md) vincula evidencia a hashes y limita cada conclusión. La prueba de demo se añadió después de esa revisión: su resultado y el recuento actualizado se anotan separadamente al preparar la entrega. El pipeline de GitHub existe, pero su ejecución remota para el commit final debe adjuntarse, sin sustituirla por resultados locales.

## 9. Entrega reproducible y demostración

La instalación desde fuentes requiere Python 3.14 y las dependencias bloqueadas. El README documenta instalación local, esquema y ejecución. `scripts/run_tfm_demo.py` reserva loopback, crea configuración y base en una carpeta temporal, migra el esquema y carga una cuenta ficticia con planes e histórico. Se usa para repetir la defensa sin acceder a datos personales.

El vídeo debe incluir la explicación del alumno y la captura de pantalla conforme al PDF de la convocatoria. [DEMO_Y_VIDEO.md](DEMO_Y_VIDEO.md) propone un recorrido que enlaza necesidad, uso, arquitectura, IA, pruebas y límites. No es obligatorio mostrar el rostro y la duración propuesta no es un requisito de la convocatoria.

La presentación se adjunta al código. El repositorio debe ser accesible al evaluador, público o privado justificado según las instrucciones. La URL del vídeo y los datos del formulario se completan al publicar la entrega. El uso local no se anuncia como un despliegue cloud existente.

## 10. Limitaciones y evolución

Los pendientes prioritarios son protección nativa de secretos/datos, recuperación sin SMTP, borrado integral de cuenta y aceptación en dispositivos físicos. iOS necesita completar documentos y avisos. Windows/Linux necesitan compilación y ejecución nativas; un test que simula sus argumentos no acredita su funcionamiento. Debe revisarse la persistencia de preferencias web al cambiar el puerto loopback.

No se ha realizado auditoría independiente, evaluación con usuarios representativos, prueba de carga exhaustiva ni medición de productividad de IA. Tampoco se promete compatibilidad universal o seguridad permanente. La siguiente iteración debería cerrar esos límites antes de ampliar funciones.

## 11. Conclusión técnica

FitLife demuestra cómo un núcleo compartido puede conectar planes con registros reales y conservarlos en una aplicación personal. El resultado incluye funcionalidades persistentes, importación de datos, pruebas y adaptaciones nativas con grados distintos de aceptación. El trabajo con IA aporta generación y exploración, pero exige especificaciones, revisión y evidencias para sostener conclusiones.

La conclusión académica debe completarse con una reflexión auténtica del alumno: decisiones comprendidas, errores detectados, aprendizajes y prioridades futuras. La existencia del software y las métricas de pruebas no sustituyen esa defensa personal.

## Referencias y anexos

- Documentación de convocatoria: `Documentacion-TFM.pdf`, dos páginas facilitadas por el alumno, revisadas el 15/11/2026. El original no se redistribuye en el repositorio.
- [Programa público BigSchool](https://thebigschool.com/master-desarrollo-con-ia/), utilizado como contexto; prevalecen las instrucciones específicas de la convocatoria.
- [OWASP ASVS](https://asvs.owasp.org/) y [OWASP MASVS](https://mas.owasp.org/MASVS/).
- [PyInstaller: empaquetado por plataforma](https://pyinstaller.org/en/stable/operating-mode.html).
- [Requisitos de pywebview](https://pywebview.flowrl.com/guide/installation.html).
- Código, tests, `agents.md`, `prompt.md`, `SECURITY.md`, informes QA y anexos de esta carpeta.
