"""Generate missing development secrets without displaying them or replacing real credentials."""

from pathlib import Path
import secrets
from cryptography.fernet import Fernet

path = Path(".env")
source = path.read_text() if path.exists() else Path(".env.example").read_text()
lines = source.splitlines()
values = {
    "SECRET_KEY": lambda: secrets.token_urlsafe(48),
    "ENCRYPTION_KEY": lambda: Fernet.generate_key().decode(),
    "POSTGRES_PASSWORD": lambda: secrets.token_urlsafe(32),
}
for key, generate in values.items():
    index = next((i for i, line in enumerate(lines) if line.startswith(key + "=")), None)
    if index is None:
        lines.append(key + "=" + generate())
    elif not lines[index].partition("=")[2] or lines[index].partition("=")[2].startswith(
        ("replace-", "local-")
    ):
        lines[index] = key + "=" + generate()
path.write_text("\n".join(lines) + "\n")
path.chmod(0o600)
print("Configuración local preparada en .env. Las credenciales existentes se han conservado.")
