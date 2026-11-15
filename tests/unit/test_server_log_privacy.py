import logging
import pytest

pytestmark = [pytest.mark.security, pytest.mark.observability]


def test_uvicorn_access_logs_do_not_emit_raw_query_strings(caplog, monkeypatch):
    logger = logging.getLogger('uvicorn.access')
    monkeypatch.setattr(logger, 'propagate', True)
    with caplog.at_level(logging.INFO, logger=logger.name):
        logger.info('GET /api/tasks?q=PRIVATE_HEALTH_QUERY HTTP/1.1')
    assert 'PRIVATE_HEALTH_QUERY' not in caplog.text


def test_uvicorn_errors_never_emit_exception_messages_or_traceback_payloads(caplog, monkeypatch):
    logger = logging.getLogger('uvicorn.error')
    monkeypatch.setattr(logger, 'propagate', True)
    with caplog.at_level(logging.ERROR, logger=logger.name):
        try:
            raise RuntimeError('PRIVATE_PROVIDER_EXCEPTION')
        except RuntimeError:
            logger.exception('PRIVATE_SQL_PARAMETERS')
    assert 'PRIVATE_PROVIDER_EXCEPTION' not in caplog.text and 'PRIVATE_SQL_PARAMETERS' not in caplog.text
    assert 'RuntimeError' in caplog.text
