import ssl
import pytest
from app.core.config import Settings
from app.services import password_reset

pytestmark = [pytest.mark.security, pytest.mark.observability]


@pytest.mark.parametrize("invalid_certificate", [False, True])
def test_smtp_verifies_tls_before_auth_and_keeps_failure_private(monkeypatch, caplog, invalid_certificate):
    calls = []
    contexts = []

    class FakeSMTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def starttls(self, *, context=None):
            contexts.append(context)
            calls.append("tls")
            if invalid_certificate:
                raise ssl.SSLCertVerificationError("PRIVATE_SMTP_DETAIL")

        def login(self, *args):
            calls.append("auth")

        def send_message(self, message):
            calls.append("send")

    monkeypatch.setattr(password_reset.smtplib, "SMTP", FakeSMTP)
    settings = Settings(
        _env_file=None,
        smtp_host="smtp.example.com",
        smtp_from="sender@example.com",
        smtp_username="synthetic-user",
        smtp_password="synthetic-password",
    )
    sent = password_reset.send(settings, "recipient@example.com", "https://fitlife.invalid/#reset/synthetic")
    assert contexts[0] is not None
    assert contexts[0].check_hostname and contexts[0].verify_mode == ssl.CERT_REQUIRED
    assert sent is not invalid_certificate
    assert calls == (["tls"] if invalid_certificate else ["tls", "auth", "send"])
    assert "PRIVATE_SMTP_DETAIL" not in caplog.text
