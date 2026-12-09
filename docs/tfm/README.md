# FitLife: entrega del Proyecto Final de Máster

> Revisión vigente del 06/12/2026: FitLife 1.2.0. [Catálogo funcional](../FUNCIONALIDADES.md), [APIs opcionales](../INTEGRACIONES_EXTERNAS.md) y [aceptación de escritorio con cinco perfiles](../PRUEBAS_ESCRITORIO_20261206.md). Las evidencias de noviembre conservan su fecha histórica.

**Título:** FitLife: desarrollo asistido por IA de una aplicación personal multiplataforma con almacenamiento local y validación automatizada.

Revisión del **06/12/2026**, versión de producto 1.2.0. La preparación técnica y documental está disponible; **la entrega académica no está completada**: faltan explicación personal/vídeo, acceso del revisor y formulario del campus. No se presenta como producto certificado ni universalmente aceptado.

## Material vigente

| Material | Ubicación | Estado |
|---|---|---|
| README exigido | [README principal](../../README.md) | Descripción, stack, ejecución, estructura, funciones y credenciales ficticias |
| Memoria | [MEMORIA.md](MEMORIA.md) | Actualizada al alcance 1.2.0 |
| Requisitos y aceptación | [REQUISITOS.md](REQUISITOS.md) | Trazabilidad de producto y convocatoria |
| Arquitectura | [DECISIONES.md](DECISIONES.md) | Alternativas, costes y deuda residual |
| Trabajo asistido por IA | [DESARROLLO_CON_IA.md](DESARROLLO_CON_IA.md) | Casos concretos y límites de TDD/autoría |
| Reflexión personal | [REFLEXION_PERSONAL.md](REFLEXION_PERSONAL.md) | Aprendizaje aportado por el alumno y preguntas de ensayo |
| Pruebas | [CALIDAD.md](CALIDAD.md) | 236 casos, 87,07 % Python; integración PostgreSQL separada |
| Plataformas y seguridad | [Aceptación escritorio](../PRUEBAS_ESCRITORIO_20261206.md) | Hashes y alcance nativo de macOS, Android e iOS |
| Presentación | [PowerPoint de defensa](presentacion/FitLife_TFM_Defensa_2026.pptx) | 21 diapositivas académicas, estilo uniforme y sin transiciones ni animaciones; adjunto al código |
| Demo y vídeo | [DEMO_Y_VIDEO.md](DEMO_Y_VIDEO.md) | Demo aislada y guion; grabación personal pendiente |
| Verificación documental | [VALIDACION.md](VALIDACION.md) | Estado actual y evidencias fechadas |
| Entrega | [ENTREGA.md](ENTREGA.md) | Ficha, pasos pendientes y acceso privado propuesto |

## Interpretación de la convocatoria

Las dos páginas de `Documentacion-TFM.pdf`, aportadas por el alumno y contrastadas de nuevo el 22/11, exigen README, código en GitHub, cuenta de prueba si hay login, slides y vídeo con explicación propia y pantalla. La cámara del rostro es opcional. El despliegue se recomienda cuando sea posible. No fija duración del vídeo ni extensión de memoria, ni exige un LLM dentro del producto.

El repositorio privado requiere justificación y acceso del revisor indicado. El conector devuelve 404; acceso y Actions remotos no están verificados. No se han cambiado permisos ni publicado material. El PDF original no se redistribuye.

## Alcance de defensa y evidencia

La demo principal es de escritorio/navegador local con datos ficticios. macOS tiene ejecutable probado; Android distingue actualización release firmada y recorridos debug en emulador; iOS tiene pruebas de backend real en simulador y build ARM64 sin firma. Faltan teléfono físico, aceptación completa de documentos/avisos iOS y ejecución nativa Windows/Linux. Un simulador no es una app instalable en iPhone.

[Evidencias 1.1.1](evidencias/cierre-1.1.1/) conserva la validación de producto del 21/11 y los hashes. [Evidencias de entrega del 22/11](evidencias/entrega-20261122/) registra la repetición de tests y actualización de slides. Las líneas base [calidad](evidencias/calidad/) y [refactor](evidencias/refactor/) se conservan como historia y no sustituyen el estado actual.

Estos límites no eliminan plataformas. Los futuros cambios de código compartido siguen la regla de Android, iOS y escritorio de `agents.md`. Esta actualización exclusiva de documentos no requiere nuevos binarios.

Para ensayar la defensa, consultar [la guía de la presentación](presentacion/GUIA_PRESENTACION.md). Toda la información aparece directamente, sin efectos ni pasos de revelado.

La revisión actual de escritorio, la corrección del checkout Windows y las 236 pruebas están en [evidencias del 06/12](evidencias/escritorio-20261206/). Los informes anteriores conservan sus propios binarios, cifras y fechas.


## Ampliación del producto 07/12/2026 — 1.3.0

El tiempo se ofrece ahora mediante XML público AEMET, con tarjeta permanente al inicio de Hoy y municipio opcional en el alta (búsqueda manual o ubicación aproximada vía IGN, con permiso). Solo se persiste el código municipal. La previsión se consulta automáticamente tras elegirlo; no se envían datos de salud. La arquitectura sigue siendo Python/SPA compartidos y adaptadores nativos. Se han añadido pruebas de análisis XML seguro, aislamiento/versionado de ubicación, permiso y alternativa manual, caché y cambio de día. [Resultados, hashes y límites por plataforma](../VALIDACION_1.3.0.md). Las evidencias académicas anteriores mantienen sus fechas y no acreditan esta ampliación.


### Corrección visual 1.3.1 (07/12/2026)

La tarjeta AEMET se reduce a un resumen cerrado de hasta 190 px, con cinco días desplegables. Se corrige el versionado de CSS/entrada y se acotan los SVG aun sin estilos. 254 pruebas pasan y se reconstruyen los tres paquetes. [Alcance, límites y hashes](../VALIDACION_1.3.1.md).


### Simplificación de uso 1.4.0 (08/12/2026)

Hoy prioriza acciones/pedientes y conserva el progreso semanal desplegable; Plan reúne entrenamiento/nutrición y Organización incorpora Agenda. Comidas de Hoy, históricos por fecha de actividad, repetición editable, Lista/Tablero y herramientas avanzadas plegadas conservan los contratos. 261 pruebas y 116 integraciones PostgreSQL; [resultados, límites y binarios](../VALIDACION_1.4.0.md). No se ha rehecho la presentación; estas evidencias amplían su alcance histórico.


### Aviso de compra 1.4.1 (08/12/2026)

Hoy incorpora aviso no modal de pendientes, acceso a Compra y cierre en memoria por apertura, sin permisos nuevos. Las pruebas nativas detectaron y permitieron corregir una carrera de navegación sin pérdida de datos: respuestas antiguas ya no publican registros en una vista nueva. [Validación y hashes](../VALIDACION_1.4.1.md).
