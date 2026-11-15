"""Build an evidence report with exclusive levels and non-additive quality aspects."""
import argparse
from collections import Counter
from datetime import datetime, UTC
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def merge_results(existing, incoming):
    result = dict(existing)
    for ident, value in incoming.items():
        old = result.get(ident)
        if old and old['status'] != 'skipped' and value['status'] != 'skipped':
            raise ValueError('Executed test duplicated across input reports: ' + ident)
        if not old or old['status'] == 'skipped':
            result[ident] = value
    return result


def summarize(inventory, cases):
    ids = [item['id'] for item in inventory]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate inventory IDs')
    if set(cases) - set(ids):
        raise ValueError('Results not present in the collection inventory')
    statuses = Counter(cases.get(ident, {'status': 'not_run'})['status'] for ident in ids)
    return {'total': len(ids), 'passed': statuses['passed'], 'failed': statuses['failed'],
            'skipped': statuses['skipped'], 'not_run': statuses['not_run'],
            'levels': dict(Counter(item['level'] for item in inventory)),
            'aspects': dict(Counter(aspect for item in inventory for aspect in item['aspects']))}


def read_junit(path):
    result = {}
    for row in ET.parse(path).iter('testcase'):
        ident = row.attrib['classname'].replace('.', '/') + '.py::' + row.attrib['name']
        status = 'failed' if row.find('failure') is not None or row.find('error') is not None else (
            'skipped' if row.find('skipped') is not None else 'passed')
        result = merge_results(result, {ident: {'status': status, 'seconds': float(row.get('time', 0))}})
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--junit', nargs='+', required=True, type=Path)
    parser.add_argument('--inventory', type=Path, default=ROOT / 'artifacts/quality/inventory.json')
    parser.add_argument('--postgres', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'artifacts/quality/report.json')
    args = parser.parse_args()
    cases = {}
    for path in args.junit:
        cases = merge_results(cases, read_junit(path))
    inventory = json.loads(args.inventory.read_text())['tests']
    result = summarize(inventory, cases)
    result.update({'tested_at': datetime.now(UTC).isoformat(), 'host': platform.system() + ' ' + platform.machine(),
                   'levels_are_exclusive': True, 'aspects_are_additive': False,
                   'github_execution_verified': False})
    root = args.inventory.parent
    for key, name in [('performance', 'performance.json'), ('mutations', 'mutations.json')]:
        path = root / name
        if path.exists():
            result[key] = json.loads(path.read_text())
    coverage = root / 'coverage.json'
    if coverage.exists():
        result['coverage'] = json.loads(coverage.read_text())['totals']
    if args.postgres:
        results = read_junit(args.postgres)
        result['postgres_integration'] = {'passed': sum(r['status'] == 'passed' for r in results.values()),
                                          'failed': sum(r['status'] == 'failed' for r in results.values()),
                                          'included_in_overall_total': False}
    evidence_paths = [args.inventory.resolve(), *[x.resolve() for x in args.junit]]
    evidence_paths += [p.resolve() for p in [coverage, root / 'performance.json', root / 'mutations.json', args.postgres] if p and p.exists()]
    result['evidence_sha256'] = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else p.name:
                                hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in evidence_paths}
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    result['base_commit'] = commit
    result['workspace_has_uncommitted_changes'] = bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ['total', 'passed', 'failed', 'skipped', 'not_run', 'levels']}))
    if result['failed'] or result['not_run'] or result['skipped']:
        raise SystemExit('Incomplete quality execution')


if __name__ == '__main__':
    main()
