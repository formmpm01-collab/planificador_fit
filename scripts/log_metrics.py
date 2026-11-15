"""Summarize trusted FitLife JSON request logs locally, without uploading telemetry."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path


def _request_event(event):
    duration = event.get('duration_ms')
    status = event.get('status')
    return (event.get('event') == 'http_request' and isinstance(event.get('route'), str)
            and isinstance(status, int) and 100 <= status <= 599
            and isinstance(duration, (int, float)) and math.isfinite(duration) and duration >= 0)


def _summary(events):
    latencies = sorted(event['duration_ms'] for event in events)
    return {'requests': len(events), 'client_errors': sum(400 <= e['status'] < 500 for e in events),
            'server_errors': sum(e['status'] >= 500 for e in events),
            'slow_requests': sum(e.get('slow') is True for e in events),
            'p95_ms': latencies[math.ceil(len(latencies) * .95) - 1] if latencies else None}


def aggregate(events):
    events = list(events)
    valid = [event for event in events if _request_event(event)]
    failed = sum(e.get('event') == 'http_transfer' and e.get('outcome') in ('failed', 'incomplete') for e in events)
    cancelled = sum(e.get('event') == 'http_transfer' and e.get('outcome') == 'cancelled' for e in events)
    groups = defaultdict(list)
    for event in valid:
        groups[event['route']].append(event)
    return {**_summary(valid), 'transfer_failures': failed, 'cancelled_transfers': cancelled, 'routes': {route: _summary(rows) for route, rows in sorted(groups.items())}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--max-server-errors', type=int)
    parser.add_argument('--max-p95-ms', type=float)
    parser.add_argument('--max-transfer-failures', type=int)
    args = parser.parse_args()
    if args.file.stat().st_size > 16 * 1024 * 1024:
        parser.error('El log supera 16 MiB; analiza un fichero rotado cada vez')
    events = []
    with args.file.open(encoding='utf-8') as source:
        for line in source:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(event, dict):
                events.append(event)
    result = aggregate(events)
    print(json.dumps(result, indent=2))
    exceeded = (args.max_server_errors is not None and result['server_errors'] > args.max_server_errors)
    slow = (args.max_p95_ms is not None and result['p95_ms'] is not None
            and result['p95_ms'] > args.max_p95_ms)
    transfer_failed = (args.max_transfer_failures is not None
                       and result['transfer_failures'] > args.max_transfer_failures)
    if exceeded or slow or transfer_failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
