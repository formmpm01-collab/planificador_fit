# Corrección de las pruebas E2E del tiempo — 12 de diciembre de 2026

## Fallo comunicado

La captura de GitHub Actions muestra tres fallos y 73 casos correctos en el bloque
`tests/e2e tests/system --run-e2e`: dos clics sobre la previsión de cinco días
que terminan con el elemento oculto y una lectura de `bounding_box()` que devuelve
`None`. El push y el resultado de las pruebas son operaciones distintas.

El conector de GitHub devuelve 404 para las ejecuciones del commit consultado;
esta revisión utiliza la captura y el checkout local. No acredita una nueva
ejecución remota correcta.

## Causa y corrección

La fixture de acceso espera al contenedor de la sesión, antes de terminar el
renderizado asíncrono de Hoy. Un `goto` que solo añade `#summary` puede reutilizar
ese documento y provocar otro renderizado. Las pruebas podían operar sobre una
cabecera que después se reemplazaba. Además, el texto «municipio» aparecía tanto
durante la carga como en el estado final: no demostraba que el widget estuviera
listo antes de medir sus elementos.

Los escenarios de servicios externos ahora navegan a un documento nuevo después
de instalar los proveedores simulados, esperan a que termine `aria-busy`, abren
el menú solo si está cerrado y comprueban su estado y visibilidad. El caso sin
ubicación espera el mensaje final concreto y la visibilidad del sticker antes
de medirlo. Se conserva el tema en la preferencia que lee la aplicación al
arrancar.

No se han añadido clics forzados, reintentos generales, mayores tiempos de espera
ni omisiones de escenarios. Se mantienen los controles de tamaño, consentimiento,
errores del proveedor, cuota y respuesta de IA como texto seguro.

## Regresión antes y después

Tres casos nuevos, de 390, 1280 y 1920 px, retienen la respuesta simulada de
ubicación hasta una liberación controlada. Detectan si la prueba intenta pulsar
la cabecera mientras sigue cargando. El helper anterior falla con
`clickedWhileLoading == true`; con la espera de estado final pasan los tres.
Esta regresión reproduce la falta de sincronización, no afirma reproducir cada
detalle del entorno Linux remoto. Los 14 casos originales pasaron también en una
ejecución local normal anterior al cambio, consistente con un fallo intermitente.

## Validación local

- Servicios externos: 17 casos correctos.
- Suite general: 253 correctos; 79 de navegador/sistema omitidos por defecto y
  ejecutados en el bloque separado con `--run-e2e`. Cobertura Python: 87,63 %.
- E2E/sistema completo: 79 casos correctos en 141,91 segundos; mismo comando
  funcional que el bloque de GitHub, incluyendo las tres nuevas regresiones.
- Integración PostgreSQL: 121 casos correctos en una instancia desechable de
  PostgreSQL 17; migración desde vacío, comprobación de esquema y segunda
  ejecución de `upgrade head` correctas.
- Recorrido `scripts/browser_smoke.py`: correcto; incluye temas, móvil, teclado,
  tareas, compras, calendario, Excel, copias, hábitos y recuperación de acceso.
- Ruff, Ruff adicional y Bandit: correctos. `pip-audit`: sin vulnerabilidades conocidas.
- Mutación de volumen: los cinco mutantes controlados son detectados; no es una
  medida global de mutación de la aplicación.

Informes locales en `artifacts/quality/ci-weather*.xml` y
`artifacts/quality/ci-weather-coverage.json`. Las bases de pruebas son desechables
y no se ha modificado el perfil personal.

## Plataformas y entrega

Solo cambian pruebas y documentación. Escritorio, Android e iOS conservan el
mismo código y recursos de aplicación; no corresponde regenerar sus binarios
por este cambio. Las pruebas usan Chromium con tamaños de escritorio y móvil:
no son una nueva aceptación de los contenedores nativos.

La confirmación final de GitHub Actions requiere subir la corrección y comprobar
la nueva ejecución. No se ha hecho commit ni push automáticamente.

## Seguimiento: consulta duplicada tras el commit `5b37cec`

El nuevo log aportado por el usuario muestra **1 fallo y 78 casos correctos**:
`assert calls == ['weather']` recibe `['weather', 'weather']` en 1280 px/tema claro.
La navegación a un documento nuevo evita reutilizar su cabecera, pero la fixture
seguía entregando `browser_page` cuando solo estaba visible `#shell`. El render
inicial y su consulta de municipio todavía podían seguir en curso. Al instalar
los mocks del escenario antes de terminar ese render, se contabilizaba su
consulta meteorológica junto con la del documento siguiente.

Se ha reproducido exactamente con latencia inyectada en resumen y municipio:
antes de corregir, la nueva regresión obtiene dos llamadas en lugar de una.
Una segunda regresión demuestra que la fixture entregaba una página sin el
resumen terminado. La corrección espera, antes de `yield`, al resumen visible,
al resultado meteorológico adjunto y al final de `aria-busy`. No espera a un
`networkidle` global ni cambia el comportamiento de la aplicación.

Se conserva intacta la aserción de una sola llamada del escenario original. No
se permite una segunda llamada, no se vacía artificialmente su contador, no se
amplían los tiempos de espera y no se introducen reintentos de CI. Los retrasos
de las regresiones simulan respuestas lentas; no se usan como espera de preparación.

Archivos: `tests/conftest.py` y `tests/e2e/test_browser_readiness.py`.
La aplicación y sus recursos no cambian: Android, iOS y escritorio conservan los
mismos binarios. No hay nuevas compilaciones nativas ni modificaciones de datos.

Validación de esta corrección:

- Regresiones nuevas y escenarios del tiempo: **19 correctos**.
- Suite completa con navegador/sistema: **341 correctos**, sin omisiones, en
  167,63 segundos; cobertura de líneas Python **87,63 %**.
- Ruff, Ruff adicional y Bandit correctos; pip-audit sin vulnerabilidades conocidas.
- Smoke de navegador correcto y cinco mutantes controlados de volumen detectados.
- Evidencia local: `artifacts/quality/ci-readiness-red.txt`,
  `ci-readiness-targeted.xml`, `ci-readiness-all.xml` y
  `ci-readiness-coverage.json`.

La ejecución remota de la corrección seguirá pendiente hasta hacer push y
comprobar GitHub Actions; el conector continúa devolviendo 404 y `gh` no tiene
una sesión autenticada. El diagnóstico se basa en el log completo aportado y en
la reproducción local exacta, no en una ejecución remota consultada directamente.

## Seguimiento: colores del resumen durante una carga lenta

El log del 12/12 a las 20:18 muestra otro escenario: **1 fallo y 80 casos
correctos**, en `test_light_summary_keeps_navigation_and_weather_text_readable`.
La prueba encontraba el resultado meteorológico de la cabecera anterior mientras
la navegación por hash había sustituido `#main` por su estado de carga. Medía el
color blanco predeterminado del lateral antes de que los selectores del resumen
nuevo estuvieran activos. La cabecera anterior no era una señal de que la nueva
vista estuviera preparada.

La reproducción introduce latencia controlada en `/api/summary/today` y se ejecuta
con preferencia del sistema clara y oscura. Antes de corregir obtiene el mismo
`assert False` de colores en ambos casos. La fixture `summary_view` abre un
documento nuevo, conserva la preferencia del tema y espera a su resumen y a que
termine la carga meteorológica. Comprueba también el tema realmente aplicado.
La comprobación original de los colores se conserva y se añade una recarga para
verificar que el modo claro persiste y mantiene el mismo color del lateral.

Se han revisado además los escenarios visuales que solo cambiaban el atributo
`data-bs-theme`: ahora usan la misma preparación con `summary_view`, conservan
`fitlife-theme` y esperan la vista real antes de medirla. La URL de prueba se
normaliza con `history.replaceState`, sin otra navegación: las transiciones por
hash posteriores siguen siendo SPA y conservan el cierre del aviso de compra
durante una misma apertura. Sus cinco escenarios se han comprobado por separado.

Las cinco pruebas específicas de diseño pasan, incluidas las dos variantes de
la regresión. Validación final: **342 pruebas correctas**, sin omisiones, con `--run-e2e`;
cobertura Python **87,63 %**. Ruff, Ruff adicional y Bandit correctos;
pip-audit sin vulnerabilidades conocidas. Smoke de navegador correcto y los
cinco mutantes controlados de volumen detectados. Evidencia local en
`artifacts/quality/ci-summary-theme-red.txt`, `ci-summary-theme.xml`,
`ci-summary-theme-all.xml` y `ci-summary-theme-coverage.json`.
Solo se modifican pruebas y esta documentación: el código y los binarios de
escritorio, Android e iOS no cambian. Confirmación remota pendiente de push y
nueva ejecución de GitHub Actions.
