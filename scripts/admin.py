"""Grant the administrator role to an existing account from a trusted server shell."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select  # noqa: E402

from app.core.admin import ADMIN_EMAIL  # noqa: E402
from app.database.models import User  # noqa: E402
from app.database.session import SessionLocal  # noqa: E402


def grant(email):
    if email.casefold() != ADMIN_EMAIL:
        raise SystemExit(f"Solo {ADMIN_EMAIL} puede tener acceso a administración.")
    with SessionLocal.begin() as db:
        user = db.scalar(select(User).where(User.email == email.lower()))
        if not user:
            raise SystemExit("La cuenta no existe. Regístrala primero.")
        if not user.active:
            raise SystemExit("Activa la cuenta antes de conceder administración.")
        user.is_admin = True
    print("Permiso de administración concedido.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Conceder administración a una cuenta existente")
    parser.add_argument("email")
    grant(parser.parse_args().email)
