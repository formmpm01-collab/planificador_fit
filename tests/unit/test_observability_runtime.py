import asyncio
import json
import logging
import pytest




pytestmark = [pytest.mark.observability]

def test_transfer_failure_emits_safe_signal(caplog):
    from app.core.observability import TransferTelemetry
    async def stream(scope, receive, send):
        await send({'type':'http.response.start', 'status':200, 'headers':[(b'x-request-id',b'quality-correlation')]})
        raise RuntimeError('DO_NOT_LOG_STREAM_BODY')
    async def send(message):
        pass
    from concurrent.futures import ThreadPoolExecutor
    def invoke():
        return asyncio.run(TransferTelemetry(stream)({'type':'http','method':'GET'}, None, send))
    with caplog.at_level(logging.INFO, logger='fitlife.transport'), ThreadPoolExecutor(max_workers=1) as worker:
        with pytest.raises(RuntimeError, match='DO_NOT_LOG_STREAM_BODY'):
            worker.submit(invoke).result()
    event = json.loads(caplog.records[-1].message)
    assert event['event'] == 'http_transfer' and event['outcome'] == 'failed'
    assert event['request_id'] == 'quality-correlation'
    assert 'DO_NOT_LOG_STREAM_BODY' not in caplog.text
