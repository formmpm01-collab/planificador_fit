"""Validate the built macOS bundle using disposable data, never the default profile."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from uuid import uuid4

import httpx

ROOT = Path(__file__).resolve().parents[1]


def start(binary, folder, log):
    process = subprocess.Popen([str(binary), '--data-dir', str(folder)], cwd=tempfile.gettempdir(),
                               stdout=log, stderr=log)
    try:
        for _ in range(150):
            if process.poll() is not None:
                raise RuntimeError('El ejecutable terminó antes de estar listo; revisa el log privado')
            result = subprocess.run(['/usr/sbin/lsof', '-nP', '-a', '-p', str(process.pid),
                                     '-iTCP', '-sTCP:LISTEN'], capture_output=True, text=True, timeout=5)
            match = re.search(r'127\.0\.0\.1:(\d+)', result.stdout)
            if match:
                origin = 'http://127.0.0.1:' + match[1]
                try:
                    if httpx.get(origin + '/health/ready', timeout=1).status_code == 200:
                        time.sleep(1)  # Let the native window finish initialization too.
                        return process, origin
                except httpx.HTTPError:
                    pass
            time.sleep(.2)
        raise RuntimeError('El ejecutable no respondió en su puerto loopback')
    except BaseException:
        stop(process)
        raise


def stop(process):
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, default=ROOT / 'dist/FitLife.app/Contents/MacOS/FitLife')
    parser.add_argument('--report', type=Path, default=ROOT / 'artifacts/quality/closure/desktop-smoke.json')
    args = parser.parse_args()
    if sys.platform != 'darwin':
        raise SystemExit('Este smoke nativo usa lsof/macOS; no acredita ventanas Windows/Linux')
    binary = args.binary.resolve(strict=True)
    if not binary.is_relative_to(ROOT / 'dist'):
        raise SystemExit('Selecciona un ejecutable construido dentro de dist/')
    args.report.parent.mkdir(parents=True, exist_ok=True)
    credentials = {'email':f'desktop-qa-{uuid4().hex[:12]}@example.com',
                   'password':'synthetic-desktop-qa-password'}
    with tempfile.TemporaryDirectory(prefix='fitlife-native-qa-') as directory:
        folder = Path(directory)
        with args.report.with_suffix('.log').open('w') as log:
            process, origin = start(binary, folder, log)
            try:
                with httpx.Client(base_url=origin, timeout=30, trust_env=False) as client:
                    assert client.get('/api/auth/recovery-options').json()['email_recovery'] is False
                    response = client.post('/api/auth/register', json={**credentials,'name':'QA Desktop'})
                    assert response.status_code == 201
                    headers = {'Authorization':'Bearer ' + response.json()['access_token']}
                    task = client.post('/api/tasks', headers=headers, json={'title':'Native persistence QA'})
                    assert task.status_code == 201
                    ident = task.json()['id']
            finally:
                stop(process)
            process, origin = start(binary, folder, log)
            try:
                with httpx.Client(base_url=origin, timeout=30, trust_env=False) as client:
                    login = client.post('/api/auth/login', json=credentials)
                    assert login.status_code == 200
                    headers = {'Authorization':'Bearer ' + login.json()['access_token']}
                    assert client.get('/api/tasks/' + ident, headers=headers).status_code == 200
                    code = client.post('/api/auth/recovery-code', headers=headers,
                                       json={'current_password':credentials['password']})
                    assert code.status_code == 201
                    new_password = 'recovered-desktop-qa-password'
                    assert client.post('/api/auth/recovery-code/confirm', json={
                        'email':credentials['email'], 'recovery_code':code.json()['recovery_code'],
                        'new_password':new_password}).status_code == 204
                    login = client.post('/api/auth/login', json={'email':credentials['email'],'password':new_password})
                    assert login.status_code == 200
                    headers = {'Authorization':'Bearer ' + login.json()['access_token']}
                    database = folder / 'fitlife.db'
                    snapshot = database.read_bytes()
                    assert snapshot.startswith(b'FITLIFE-VAULT-1\x00')
                    assert 'secret_key' not in json.loads((folder/'settings.json').read_text())
                    history = folder/'migration-backups'/'qa-history.db'
                    history.parent.mkdir()
                    history.write_bytes(snapshot)
                    assert client.request('DELETE', '/api/profile', headers=headers, json={
                        'current_password':new_password,'confirmation':'ELIMINAR'}).status_code == 204
                    assert history.read_bytes() != snapshot
            finally:
                stop(process)
    report = {'platform':'macOS', 'registration':True, 'restart_persistence':True,
              'offline_recovery_code':True, 'account_erasure':True,'managed_history_rewritten':True,
              'vault_and_key_metadata_verified':True, 'isolated_data_directory':True,
              'executable_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),
              'windows_tested':False,'linux_tested':False}
    args.report.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
