"""Build a host-native macOS, Windows or Linux package with local assets."""

import subprocess
import importlib.util
import sys
import plistlib
import tomllib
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
    if sys.platform == 'darwin':
        bundle = ROOT / 'dist/FitLife.app'
        info = bundle / 'Contents/Info.plist'
        values = plistlib.loads(info.read_bytes())
        version = tomllib.loads((ROOT / 'pyproject.toml').read_text())['project']['version']
        values.update(CFBundleShortVersionString=version, CFBundleVersion=version)
        usage = 'FitLife solicita ubicación solo cuando eliges usarla para sugerir el municipio del tiempo. Puedes buscarlo manualmente.'
        values['NSLocationUsageDescription'] = usage
        values['NSLocationWhenInUseUsageDescription'] = usage
        info.write_bytes(plistlib.dumps(values))
        subprocess.run(['/usr/bin/codesign', '--force', '--deep', '--sign', '-', str(bundle)], check=True)


if __name__ == "__main__":
    main()
