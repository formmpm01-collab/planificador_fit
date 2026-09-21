"""Consistent SQLite backup; refuses to overwrite an existing target."""

import sqlite3
import sys
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit("Uso: python scripts/backup_sqlite.py origen.db copia.db")
source, destination = map(Path, sys.argv[1:])
if not source.is_file() or destination.exists():
    raise SystemExit("El origen debe existir y el destino debe ser un archivo nuevo")
with sqlite3.connect(f"file:{source.resolve()}?mode=ro", uri=True) as src:
    with sqlite3.connect(destination) as dst:
        src.backup(dst)
destination.chmod(0o600)
print("Copia SQLite creada correctamente.")
