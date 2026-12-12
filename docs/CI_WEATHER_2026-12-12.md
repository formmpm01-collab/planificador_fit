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
