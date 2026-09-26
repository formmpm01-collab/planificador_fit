"""Fixed administrative identity for FitLife."""

ADMIN_EMAIL = "form.mpm.01@gmail.com"


def is_administrator(user) -> bool:
    return bool(user and user.active and user.is_admin and user.email.casefold() == ADMIN_EMAIL)
