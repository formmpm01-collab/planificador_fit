"""Local operational summaries must not expose payloads or fabricate measurements."""
import pytest
from scripts.log_metrics import aggregate


pytestmark = [pytest.mark.observability]

def test_log_summary_aggregates_errors_latency_and_slow_requests_without_payloads():
    events = [{'event': 'http_request', 'route': '/api/tasks', 'status': 200, 'duration_ms': 10, 'slow': False},
              {'event': 'http_request', 'route': '/api/tasks', 'status': 403, 'duration_ms': 20, 'slow': False},
              {'event': 'http_request', 'route': '/unmatched', 'status': 500, 'duration_ms': 2000,
               'slow': True, 'payload': 'PRIVATE_MUST_NOT_APPEAR'}]
    report = aggregate(events)
    assert report['requests'] == 3 and report['client_errors'] == 1 and report['server_errors'] == 1
    assert report['slow_requests'] == 1 and report['p95_ms'] == 2000
    assert report['routes']['/api/tasks']['requests'] == 2
    assert 'PRIVATE_MUST_NOT_APPEAR' not in str(report)


def test_empty_logs_have_no_latency_instead_of_zero_as_a_measurement():
    report = aggregate([])
    assert report['requests'] == 0 and report['p95_ms'] is None


def test_non_request_or_invalid_metrics_are_not_accepted():
    report = aggregate([{'event': 'other'}, {'event': 'http_request', 'status': 200,
                        'duration_ms': float('nan'), 'route': '/api/tasks'}])
    assert report['requests'] == 0


def test_failed_transfers_are_counted_separately_from_http_status():
    result = aggregate([{'event':'http_transfer','outcome':'failed','status':200,'duration_ms':12,
                         'exception_payload':'PRIVATE_TRANSFER_VALUE'}])
    assert result['requests'] == 0
    assert result['transfer_failures'] == 1
    assert 'PRIVATE_TRANSFER_VALUE' not in str(result)
