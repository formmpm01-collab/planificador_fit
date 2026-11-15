import pytest
import json


pytestmark = [pytest.mark.security, pytest.mark.observability]

def test_rotating_logs_are_bounded_and_private(tmp_path):
    from app.core.observability import configure_logging
    logger = configure_logging(tmp_path, max_bytes=256, backups=2)
    for i in range(25):
        logger.info(json.dumps({'event': 'test', 'status': 200, 'iteration': i}))
    files = list(tmp_path.glob('requests.log*'))
    assert 1 <= len(files) <= 3
    import os
    if os.name != 'nt':
        assert all(f.stat().st_mode & 0o077 == 0 for f in files)
    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)

