"""Build the macOS .app or Windows executable with bundled local assets."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    if sys.platform not in {"darwin", "win32"}:
        raise SystemExit("Este empaquetador admite macOS y Windows")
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
