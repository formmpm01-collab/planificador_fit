"""Build a host-native macOS, Windows or Linux package with local assets."""

import subprocess
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ensure_dependencies(finder=importlib.util.find_spec):
    missing = [name for name in ('webview', 'PyInstaller') if finder(name) is None]
    if missing:
        raise SystemExit('Faltan dependencias de escritorio: ejecuta uv sync --frozen --extra desktop --group desktop-build')


def main():
    if sys.platform not in {"darwin", "win32", "linux"}:
        raise SystemExit("Este empaquetador admite macOS, Windows y Linux")
    ensure_dependencies()
    separator = ";" if sys.platform == "win32" else ":"
    args = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--windowed",
        "--name", "FitLife", "--add-data", f"app/static{separator}app/static",
        "--add-data", f"app/templates{separator}app/templates",
        "--add-data", f"alembic{separator}alembic",
        "--collect-all", "alembic", "--collect-all", "mako",
        "scripts/desktop_entry.py",
    ]
    subprocess.run(args, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
