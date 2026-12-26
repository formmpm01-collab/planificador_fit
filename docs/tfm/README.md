# FitLife: entrega del Proyecto Final de Máster

> Versión actual [FitLife 1.8.6](../VALIDACION_1.8.6.md). [Abrir FitLife](../../README.md#abrir-fitlife) y [consultar las funciones](../FUNCIONALIDADES.md).

**Título:** FitLife: desarrollo asistido por IA de una aplicación personal multiplataforma con almacenamiento local y validación automatizada.

El acceso a Alex TFM se facilita de forma privada. El revisor también puede crear sus propios perfiles en la aplicación. La ficha de entrega recoge los elementos pendientes del campus.

## Material de evaluación

| Material | Ubicación | Estado |
|---|---|---|
| README | [README principal](../../README.md) | Descripción, tecnologías, ejecución, estructura, funcionalidades y acceso del revisor. |
| Memoria | [MEMORIA.md](MEMORIA.md) | Arquitectura, decisiones, evolución y resultados históricos. |
| Requisitos y aceptación | [REQUISITOS.md](REQUISITOS.md) | Trazabilidad de producto y convocatoria |
| Arquitectura | [DECISIONES.md](DECISIONES.md) | Alternativas, costes y deuda residual |
| Trabajo asistido por IA | [DESARROLLO_CON_IA.md](DESARROLLO_CON_IA.md) | Casos concretos y límites de TDD/autoría |
| Reflexión personal | [REFLEXION_PERSONAL.md](REFLEXION_PERSONAL.md) | Aprendizaje aportado por el alumno y preguntas de ensayo |
| Pruebas | [CALIDAD.md](CALIDAD.md) | 406 casos locales, 130 repetidos con PostgreSQL y evidencias históricas |
| GitHub Actions | [Validación](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652393) y [compatibilidad](https://github.com/formmpm01-collab/planificador_fit/actions/runs/51765652383) | [Resultados de la rama y de la propuesta de cambios](evidencias/actions-aefeb6d.json) para `aefeb6d` |
| Plataformas y seguridad | [Validación 1.8.6](../VALIDACION_1.8.6.md) | Alcance de las comprobaciones y límites por plataforma. |
| Verificación documental | [VALIDACION.md](VALIDACION.md) | Cotejo del README de 1.8.5 con la convocatoria y comprobaciones del 24 y 25/12/2026 |
| Entrega | [ENTREGA.md](ENTREGA.md) | Ficha, pasos pendientes y acceso privado propuesto |

## Interpretación de la convocatoria

Las dos páginas de `Documentacion-TFM.pdf`, contrastadas el 24/12/2026, exigen README, código en GitHub, cuenta de prueba si hay login, slides y vídeo con explicación propia y captura de pantalla. La cámara del rostro es opcional. El despliegue se recomienda cuando sea posible. El temario recoge el plazo de cada edición. [Identificación del PDF revisado](evidencias/convocatoria.json).

GitHub confirma que el repositorio es privado. La convocatoria exige justificar esa opción y conceder acceso al revisor. La [ficha de entrega](ENTREGA.md) recoge los pendientes. El PDF original se conserva fuera del repositorio.

## Alcance de defensa y evidencia

El lanzador web crea un espacio local por copia. El primer acceso autorizado a Alex importa los datos ficticios con fechas relativas. La cuenta personal del autor, su configuración de Groq y los datos de las instalaciones autónomas quedan fuera de ese espacio.

[Evidencias 1.1.1](evidencias/cierre-1.1.1/) conserva la validación de producto del 21/11 y los hashes. [Evidencias de entrega del 22/11](evidencias/entrega-20261122/) registra la repetición de tests y actualización de slides. Las líneas base [calidad](evidencias/calidad/) y [refactor](evidencias/refactor/) se conservan como historia y no sustituyen el estado actual.

Estos límites no eliminan plataformas. Los futuros cambios de código compartido siguen la regla de Android, iOS y escritorio de `agents.md`. Esta revisión de documentación y scripts de prueba mantiene el código y los recursos de la aplicación. Se conservan los binarios de 1.8.5.

La revisión de escritorio del 06/12, la corrección del checkout Windows y las 236 pruebas de aquella versión están en [sus evidencias](evidencias/escritorio-20261206/).

## Revisiones históricas

### Ampliación del producto 1.3.0 del 07/12/2026

El tiempo se ofrece ahora mediante XML público AEMET, con tarjeta permanente al inicio de Hoy y municipio opcional en el alta (búsqueda manual o ubicación aproximada vía IGN, con permiso). Solo se persiste el código municipal. La previsión se consulta automáticamente tras elegirlo; no se envían datos de salud. La arquitectura sigue siendo Python/SPA compartidos y adaptadores nativos. Se han añadido pruebas de análisis XML seguro, aislamiento/versionado de ubicación, permiso y alternativa manual, caché y cambio de día. [Resultados, hashes y límites por plataforma](../VALIDACION_1.3.0.md). Las evidencias académicas anteriores mantienen sus fechas y no acreditan esta ampliación.

### Corrección visual 1.3.1 (07/12/2026)

La tarjeta AEMET se reduce a un resumen cerrado de hasta 190 px, con cinco días desplegables. Se corrige el versionado de CSS/entrada y se acotan los SVG aun sin estilos. 254 pruebas pasan y se reconstruyen los tres paquetes. [Alcance, límites y hashes](../VALIDACION_1.3.1.md).

### Simplificación de uso 1.4.0 (08/12/2026)

Hoy prioriza acciones/pedientes y conserva el progreso semanal desplegable; Plan reúne entrenamiento/nutrición y Organización incorpora Agenda. Comidas de Hoy, históricos por fecha de actividad, repetición editable, Lista/Tablero y herramientas avanzadas plegadas conservan los contratos. 261 pruebas y 116 integraciones PostgreSQL; [resultados, límites y binarios](../VALIDACION_1.4.0.md).

### Aviso de compra 1.4.1 (08/12/2026)

Hoy incorpora aviso no modal de pendientes, acceso a Compra y cierre en memoria por apertura, sin permisos nuevos. Las pruebas nativas detectaron y permitieron corregir una carrera de navegación sin pérdida de datos: respuestas antiguas ya no publican registros en una vista nueva. [Validación y hashes](../VALIDACION_1.4.1.md).
