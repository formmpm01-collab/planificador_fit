"""Live HTTP experiments, distinct from browser E2E journeys."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
from time import perf_counter

import pytest


@pytest.mark.concurrency
def test_two_simultaneous_updates_have_one_winner_and_one_conflict(live_api):
    row = live_api.post('/api/tasks', json={'title': 'Concurrent task'}).json()
    def update(status):
        return live_api.patch('/api/tasks/' + row['id'], headers={'If-Match': '1'}, json={'status': status})
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(update, ['in_progress', 'done']))
    assert sorted(r.status_code for r in responses) == [200, 409]
    saved = live_api.get('/api/tasks/' + row['id']).json()
    assert saved['version'] == 2
    history = live_api.get('/api/tasks/' + row['id'] + '/history').json()['items']
    assert sum(r['action'] == 'update' for r in history) == 1


@pytest.mark.performance
def test_small_local_read_workload_meets_an_explicit_latency_budget(live_api):
    # QA budget for a tiny synthetic local dataset, not a production SLA or capacity test.
    for _ in range(5):
        live_api.get('/api/summary/today').raise_for_status()
    def measure(_):
        start = perf_counter()
        response = live_api.get('/api/summary/today')
        elapsed = (perf_counter() - start) * 1000
        assert response.status_code == 200
        return elapsed
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        values = sorted(pool.map(measure, range(40)))
    elapsed = perf_counter() - start
    p95 = values[math.ceil(len(values) * .95) - 1]
    report = {'requests': 40, 'workers': 4, 'warmup_requests': 5,
              'endpoint': '/api/summary/today', 'database': 'temporary SQLite',
              'dataset': 'synthetic TFM demo, plus preceding quality test writes',
              'p50_ms': round(values[19], 2), 'p95_ms': round(p95, 2),
              'max_ms': round(values[-1], 2), 'elapsed_seconds': round(elapsed, 3),
              'throughput_rps': round(40 / elapsed, 2), 'budget_p95_ms': 1500,
              'errors': 0, 'production_capacity_claim': False}
    destination = Path(__file__).resolve().parents[2] / 'artifacts/quality/performance.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2) + '\n')
    assert p95 < report['budget_p95_ms'], report
