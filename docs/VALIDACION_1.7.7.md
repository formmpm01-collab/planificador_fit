# FitLife 1.7.7 — README, instalación limpia y cuota de IA

Fecha: 12/12/2026. No se ha desplegado infraestructura ni publicado la aplicación.
El despliegue Render/Supabase queda apartado por decisión del usuario. Su
configuración preparada es opcional y no interviene en la instalación local.

## Documentación solicitada

El README se ha reorganizado para incluir, en este orden:

1. Idea general del proyecto y alcance personal/local.
2. Stack tecnológico real y dependencias.
3. Instalación, demo temporal, desarrollo persistente y aplicación de escritorio.
4. Estructura del código y límites de la arquitectura modular.
5. Funcionalidades, Excel, IA opcional, seguridad y pruebas.
6. Al final, los proyectos de iOS y Android y sus límites de entrega.

Se han retirado del README las notas de versiones que mezclaban cifras históricas
con el estado actual. Las evidencias históricas siguen en sus documentos y Git.
No se afirma aceptación universal de sistemas operativos ni firma válida de iPhone.

## Instalación limpia y arranque

Se ha copiado la instantánea actual del árbol de trabajo a una carpeta temporal
nueva, sin `.env`, `.venv`, bases personales ni `.private/`. Es una instalación de
las fuentes actuales, **no un clon del remoto**: los cambios deben subirse antes
de que otra persona pueda obtener esta versión mediante `git clone`.

En esa copia se han ejecutado realmente:

```sh
uv sync --frozen
uv run --frozen python scripts/run_tfm_demo.py --check
uv run --frozen python scripts/configure_local.py
uv run --frozen alembic upgrade head
uv run --frozen alembic check
uv run --frozen alembic upgrade head
uv sync --frozen --extra desktop --group desktop-build
```

Resultado: dependencias instaladas en un entorno nuevo, demo aislada correcta,
configuración local creada y migraciones correctas desde vacío y sobre el esquema
actual. Se han usado artefactos disponibles en la caché del gestor; no se afirma
una descarga sin caché de todas las dependencias.

También se ha arrancado Uvicorn con el Python del entorno nuevo y se ha probado:

- HTML, Swagger, OpenAPI 1.7.7 y `/health/ready`.
- Registro, acceso e independencia entre dos cuentas ficticias; el acceso a la
  tarea de otra cuenta se rechaza con 403, según el contrato existente.
- Creación y consulta de los 14 tipos de recursos del recorrido compartido.
- Cálculos de nutrientes y volumen, plantillas/previsualización Excel de rutina
  y dieta, copia cifrada y restauración sin duplicados.
- Navegador Chromium a 390 y 1440 px, ambos temas, teclado y devolución del foco
  del asistente, sin errores JavaScript ni desbordamiento horizontal.
- Reinicio del servidor y acceso a los mismos registros persistidos.

Se ha ajustado `PUBLIC_URL` al puerto temporal de prueba, como indica el README.
Una prueba inicial sin ese ajuste fue rechazada por la protección de origen:
se corrigió la configuración del experimento, sin relajar la aplicación.
Los datos de desarrollo siguen reservados a pruebas ficticias, sin vault.

Informes locales: `artifacts/quality/1.7.7/clean-install-location.json`,
`clean-installed-runtime.json` y capturas `installed-*.png`. La ruta temporal
contenida en el primer informe es local y no es una ruta de instalación universal.

## Cambios de IA heredados del trabajo anterior

La versión incorpora tres respuestas **totales por cuenta y base**, sin renovación
diaria, conservando el contador previo y el histórico. El saldo nunca es negativo.
La reserva concurrente y la idempotencia siguen en la base de datos. Una clave
compartida confirmada del servidor tiene prioridad y no se copia en los usuarios;
la interfaz no solicita clave personal en ese modo. Sin servidor configurado se
conserva la configuración personal de las instalaciones autónomas.

Modelo: `openai/gpt-oss-20b` a través de Groq, no a través de la API de OpenAI.
Los tests usan proveedores simulados; no se han usado claves reales ni verificado
facturación o disponibilidad real de Groq. La cuota del proveedor es independiente.

Se comprobaron primero los fallos de la cuota antigua y después la corrección.
La primera suite encontró expectativas antiguas de cinco usos en los escenarios
de muestras y la versión antigua de la plantilla iOS. Se actualizaron y se repitió
la suite completa, sin omitir los casos fallidos.

## Validación automatizada

- Suite completa con `--run-e2e`: **339 casos correctos**, sin omisiones, en
  161,94 segundos. Cobertura de líneas Python: **87,63 %**.
- Ruff y Ruff adicional: correctos.
- Bandit: correcto. Las dos excepciones acotadas del lanzador cloud explican
  el ejecutable fijo y la escucha de contenedor solo en modo producción; el
  escritorio conserva loopback. No se ha iniciado ese lanzador en la instalación local.
- pip-audit: sin vulnerabilidades conocidas.
- PostgreSQL 17 desechable: **123 casos correctos**; migraciones desde vacío,
  `alembic check` y repetición de `upgrade head` correctas.
- Smoke de navegador: correcto, incluidos ambos temas, móvil y teclado.
- Mutación: los cinco mutantes controlados de la regla de volumen son detectados;
  no representa la cobertura de mutación de todo el producto.

## Estado por plataforma

### Escritorio

Instalación limpia Python/SPA validada como se describe arriba. El ejecutable
macOS se ha reconstruido con PyInstaller y se comprueba con una carpeta de datos
nueva: arranque, registro, persistencia al reiniciar, código de recuperación,
borrado y vault/llavero. La prueba no equivale a automatizar todas las interacciones
de su ventana pywebview. Windows y Linux nativos siguen pendientes de aceptación.

### Android

Código compartido actualizado, versión 1.7.7/código 26 y release reconstruida con
la firma privada existente. No se ha regenerado la clave ni se han incorporado
credenciales del proveedor. La actualización 1.7.6 → 1.7.7 se ha instalado sin desinstalar en el emulador
aislado de QA, conservando una cuenta ficticia y su tarea. Backend real, saldo
de tres, autenticación, recuperación y controles de seguridad correctos. No
acredita un recorrido táctil completo ni dispositivo físico.

### iOS

Fuentes y plantilla actualizadas a 1.7.7; construcción de simulador reconstruida.
La primera preparación conservaba un metadato 1.7.6 en la plantilla, detectado por
la suite y corregido antes de entregar. La actualización 1.7.6 → 1.7.7 se ha instalado en el simulador de QA sin
desinstalar, conservando una cuenta ficticia y su tarea. Backend real, saldo de
tres, autenticación, recuperación y controles de seguridad correctos. No se ha
validado un recorrido táctil completo. Firma de distribución, IPA instalable y
aceptación en un iPhone físico pendientes.

Los hashes y el estado final de los paquetes están en
[el manifest de 1.7.7](tfm/evidencias/release-1.7.7/manifest.json). Los 149 archivos
del backend incluido en Android/iOS coinciden byte a byte con las fuentes; los
recursos de escritorio también. La firma Android coincide con 1.7.6. No se presentan binarios anteriores como si
fueran esta actualización. No se ha hecho commit/push ni verificado una nueva
GitHub Actions remota.
