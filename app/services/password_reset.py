"""Password-reset link delivery kept outside HTTP and persistence layers."""

import smtplib
from email.message import EmailMessage
from urllib.parse import quote

from app.core.config import Settings


def reset_link(settings: Settings, token: str) -> str:
    return f"{settings.public_url.rstrip('/')}/#reset/{quote(token, safe='')}"


def send(settings: Settings, recipient: str, link: str) -> bool:
    """Send through configured SMTP; callers intentionally keep failures private."""
    if not settings.smtp_host or not settings.smtp_from:
        return False
    message = EmailMessage()
    message["Subject"] = "Recupera tu contraseña de FitLife"
    message["From"] = settings.smtp_from
    message["To"] = recipient
    message.set_content(
        "Hemos recibido una solicitud para recuperar tu contraseña. "
        f"Abre este enlace en los próximos 30 minutos: {link}\n\n"
        "Si no la solicitaste, puedes ignorar este mensaje."
    )
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
            server.starttls()
            if settings.smtp_username:
                server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(message)
    except (OSError, smtplib.SMTPException):
        return False
    return True
