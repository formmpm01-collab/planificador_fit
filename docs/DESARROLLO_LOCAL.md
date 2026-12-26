# Desarrollo local y mantenimiento

Para usar FitLife desde el repositorio sigue el [arranque del README](../README.md#abrir-fitlife).
Las opciones de este documento son para desarrollo y compilación. Ejecuta los comandos en la raíz del proyecto.

## Servidor de desarrollo con recarga

```sh
uv run --frozen python scripts/configure_local.py
uv run --frozen alembic upgrade head
uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --no-access-log
```

Abrir <http://127.0.0.1:8000>. Crear una cuenta desde la pantalla de acceso.
Swagger está en `/docs` y la comprobación de disponibilidad en `/health/ready`.
Detener con **Ctrl+C**; los registros permanecen para el siguiente arranque.

`configure_local.py` crea `.env` si falta, genera los secretos de ejemplo y
conserva los existentes sin mostrarlos. No sobrescribir ni publicar un `.env`
personal. Este modo usa SQLite de desarrollo **sin vault**: reservarlo para datos
ficticios. Las migraciones siempre se aplican con Alembic.

Si 8000 está ocupado, utiliza `--port 8001` y ajusta `PUBLIC_URL` en tu `.env` a
`http://127.0.0.1:8001`. No es necesario exponer el servidor a Internet para probar.

## Aplicación autónoma de escritorio

El flujo [FitLife desktop native builds](https://github.com/formmpm01-collab/planificador_fit/actions/workflows/desktop-native-build.yml)
compila para Windows, macOS y Ubuntu cuando cambian las fuentes del paquete. En la rama y en la PR
comprueba el ejecutable, compara los recursos con el código fuente y deja el SHA-256 en el resumen de cada trabajo.
Al integrar esos cambios en `main` publica los tres paquetes durante siete días. También puedes obtenerlos
con **Run workflow** en GitHub Actions. Así se evita guardar varias copias del mismo paquete por cada cambio.

La ventana de escritorio usa un perfil persistente. Las cuentas de la web local y los datos de esta ventana se guardan por separado.
Ejecuta estos dos comandos desde la raíz en el ordenador de destino.

```sh
uv sync --frozen --extra desktop --group desktop-build
uv run --frozen --extra desktop python -m app.desktop
```

Abre una ventana nativa, inicia FastAPI en un puerto loopback y conserva los datos
en un vault cifrado fuera del ejecutable. No necesitas escribir una URL. Para
probar con un perfil separado, cierra la ventana y usa una carpeta de prueba.
En el primer inicio crea tu propia cuenta. Al repetir el comando, FitLife
conserva esa cuenta.

```sh
uv run --frozen --extra desktop python -m app.desktop --data-dir .cache/escritorio-prueba
```

| SO | Datos predeterminados | Custodia de claves |
|---|---|---|
| macOS | `~/Library/Application Support/FitLife` | Keychain |
| Windows | `%APPDATA%/FitLife` | DPAPI del usuario |
| Linux | `$XDG_DATA_HOME/FitLife` o `~/.local/share/FitLife` | Secret Service |

Linux necesita un llavero activo, `secret-tool` y las dependencias gráficas de
pywebview de su distribución. No hay alternativa de guardar claves en texto
plano si falla el llavero. La ejecución nativa de Windows/Linux sigue pendiente
de aceptación: el diseño portable no equivale a haber probado todos los SO.

Para construir un ejecutable en el SO de destino:

```sh
uv run --frozen --extra desktop --group desktop-build python scripts/build_desktop.py
```

Genera `dist/FitLife.app` en macOS y `dist/FitLife/` en Windows/Linux. Cada paquete se construye en el sistema operativo de destino.

## Comprobaciones de calidad

Prepara las herramientas con `uv sync --frozen` y ejecuta estos comandos.

```sh
uv run --frozen playwright install chromium
uv run --frozen ruff check iniciar.py app tests scripts
uv run --frozen ruff check --select C901,B006,B012,B018,B904,C4 app
uv run --frozen bandit -q -r app -x app/static
uv run --frozen pip-audit
uv run --frozen pytest -q --run-e2e --cov=app --cov-fail-under=80
uv run --frozen python scripts/browser_smoke.py
uv run --frozen python scripts/mutation_training.py
```

En Linux, si faltan bibliotecas del sistema, instala Chromium con
`uv run --frozen playwright install --with-deps chromium`.
Sin `--run-e2e` se omiten los casos de navegador y los de `tests/system`.
La mutación solo cubre
cinco variantes de una regla de volumen, no toda la aplicación. PostgreSQL se
prueba mediante `TEST_DATABASE_URL` en una base **desechable**: las fixtures borran
sus tablas. Consulta [los resultados y su alcance](tfm/VALIDACION.md).
