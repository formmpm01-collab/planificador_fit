"""Exercise the embedded API in a named QA simulator, preserving existing accounts.

This checks the real iOS process, not document pickers or background notifications.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4

import httpx

ROOT = Path(__file__).resolve().parents[1]
APP_ID = 'com.fitlife.offline.fitlife-mobile'
ENV = {**os.environ, 'DEVELOPER_DIR': '/Applications/Xcode.app/Contents/Developer'}


def command(*args):
    return subprocess.check_output(['xcrun', 'simctl', *args], env=ENV, text=True, timeout=30)


def local_origin(pid):
    for _ in range(100):
        result = subprocess.run(
            ['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-iTCP', '-sTCP:LISTEN'],
            capture_output=True, text=True, timeout=5,
        )
        match = re.search(r'127\.0\.0\.1:(\d+)', result.stdout)
        if match:
            origin = 'http://127.0.0.1:' + match[1]
            try:
                if httpx.get(origin + '/health/ready', timeout=1).status_code == 200:
                    return origin
            except httpx.HTTPError:
                pass
        time.sleep(.2)
    raise RuntimeError('El servidor iOS no respondió')


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--udid', required=True)
    args = parser.parse_args()
    devices = json.loads(command('list', 'devices', '--json'))['devices']
    device = next((d for group in devices.values() for d in group if d['udid'] == args.udid), None)
    if not device or not device['name'].startswith('FitLife QA') or device['state'] != 'Booted':
        raise SystemExit('Selecciona un simulador arrancado cuyo nombre empiece por FitLife QA')
    app = Path(command('get_app_container', args.udid, APP_ID, 'app').strip())
    import plistlib
    info = plistlib.loads((app / 'Info.plist').read_bytes())
    executable_hash = hashlib.sha256((app / info['CFBundleExecutable']).read_bytes()).hexdigest()
    bundle_hash = hashlib.sha256((app / 'app/fitlife_mobile/_backend.zip').read_bytes()).hexdigest()
    pid = int(command('launch', '--terminate-running-process', args.udid, APP_ID).rsplit(':', 1)[1])
    credentials = {'email': f'ios-qa-{uuid4().hex[:12]}@example.com', 'password': 'strong-ios-qa-test-password'}
    spec = importlib.util.spec_from_file_location('journeys', ROOT / 'tests/test_resource_journeys.py')
    journeys = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(journeys)
    created = {}
    with httpx.Client(base_url=local_origin(pid), timeout=30) as client:
        assert client.get('/api/auth/recovery-options').json()['email_recovery'] is False
        response = client.post('/api/auth/register', json={**credentials, 'name': 'Prueba iOS QA'})
        assert response.status_code == 201, response.status_code
        identity = response.json()
        headers = {'Authorization': 'Bearer ' + identity['access_token']}
        for kind, body in journeys.CASES:
            response = client.post('/api/' + kind, headers=headers, json=body)
            assert response.status_code == 201, (kind, response.status_code)
            row = response.json()
            created[kind] = row
            assert client.get('/api/' + kind + '/' + row['id'], headers=headers).status_code == 200
        assert created['workouts']['volume_kg'] == 240
        assert created['nutrition']['totals']['calories'] == 300
        response = client.post('/api/backups/export', headers=headers,
                               json={'passphrase': 'private-ios-backup-passphrase'})
        assert response.status_code == 200
        restored = client.post('/api/backups/restore', headers=headers,
                               files={'file': ('qa.fitlife', response.content)},
                               data={'passphrase': 'private-ios-backup-passphrase'})
        assert restored.status_code == 200 and restored.json()['created'] == 0
        for kind in ('routine', 'diet'):
            template = client.get('/api/imports/' + kind + '/template', headers=headers)
            assert template.status_code == 200
            preview = client.post('/api/imports/' + kind + '/preview', headers=headers,
                                  files={'file': ('qa.xlsx', template.content)})
            assert preview.status_code == 200
        assert client.get('/api/summary/today', headers=headers).status_code == 200
        organization=client.get('/api/planning/overview',headers=headers)
        assert organization.status_code==200 and len(organization.json()['days'])==3
    command('terminate', args.udid, APP_ID)
    pid = int(command('launch', args.udid, APP_ID).rsplit(':', 1)[1])
    with httpx.Client(base_url=local_origin(pid), timeout=30) as client:
        login = client.post('/api/auth/login', json=credentials)
        assert login.status_code == 200 and login.json()['user']['id'] == identity['user']['id']
        headers = {'Authorization': 'Bearer ' + login.json()['access_token']}
        assert client.get('/api/tasks/' + created['tasks']['id'], headers=headers).status_code == 200
        code = client.post('/api/auth/recovery-code', headers=headers,
                           json={'current_password':credentials['password']})
        assert code.status_code == 201
        new_password = 'recovered-ios-qa-password'
        assert client.post('/api/auth/recovery-code/confirm', json={
            'email':credentials['email'], 'recovery_code':code.json()['recovery_code'],
            'new_password':new_password}).status_code == 204
        assert client.get('/api/profile', headers=headers).status_code == 401
        login = client.post('/api/auth/login', json={'email':credentials['email'],'password':new_password})
        assert login.status_code == 200
        headers = {'Authorization':'Bearer ' + login.json()['access_token']}
        container = Path(command('get_app_container', args.udid, APP_ID, 'data').strip())
        databases = [p for p in container.rglob('fitlife.db') if p.parent.name == 'personal']
        assert len(databases) == 1
        database = databases[0]
        assert database.read_bytes().startswith(b'FITLIFE-VAULT-1\x00')
        assert 'secret_key' not in json.loads(database.with_name('settings.json').read_text())
        history = database.parent / 'migration-backups' / ('qa-erasure-' + uuid4().hex + '.db')
        history.parent.mkdir(mode=0o700, exist_ok=True)
        snapshot = database.read_bytes()
        history.write_bytes(snapshot)
        history.chmod(0o600)
        assert client.request('DELETE','/api/profile', headers=headers, json={
            'current_password':new_password,'confirmation':'ELIMINAR'}).status_code == 204
        assert client.get('/api/profile', headers=headers).status_code == 401
        assert history.read_bytes() != snapshot and history.read_bytes().startswith(b'FITLIFE-VAULT-1\x00')
        history.unlink()

    report = {'version': info['CFBundleShortVersionString'], 'simulator_udid': args.udid,
              'tested_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
              'resource_create_read': list(created), 'registration': True,
              'nutrition_calculations': True, 'workout_volume': True, 'organization_overview': True,
              'encrypted_backup_roundtrip': True, 'routine_and_diet_excel_preview': True,
              'restart_persistence': True, 'offline_recovery_code': True, 'account_erasure': True,
              'managed_history_rewritten': True, 'vault_and_key_metadata_verified': True,
              'physical_iphone_tested': False,
              'native_document_picker_tested': False, 'native_notifications_tested': False,
              'app_executable_sha256': executable_hash, 'backend_sha256': bundle_hash}
    destination = ROOT / 'artifacts/qa/ios-simulator-20261115.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2) + '\n')
    command('io', args.udid, 'screenshot', str(ROOT / 'artifacts/qa/ios-20261115.png'))
    print(json.dumps(report))


if __name__ == '__main__':
    main()
