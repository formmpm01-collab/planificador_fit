import importlib.util
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def test_android_bundle_excludes_personal_data_and_preserves_desktop(tmp_path):
    spec = importlib.util.spec_from_file_location('stage', ROOT / 'scripts/stage_android_offline.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    target = tmp_path / 'backend.zip'
    module.stage(target)
    with ZipFile(target) as archive:
        names = archive.namelist()
        assert 'app/main.py' in names
        assert 'app/static/js/app.js' in names
        for source in ['app/services/resources.py', 'app/services/calendar_view.py',
                       'app/static/js/forms.js', 'app/static/css/app.css']:
            assert archive.read(source) == (ROOT / source).read_bytes()
        assert any(n.startswith('alembic/versions/') for n in names)
        assert not any(n.endswith(('.db','.env','.pyc')) or '__pycache__' in n for n in names)
        assert not any(n.startswith(('backups/','tests/','android/')) for n in names)
    assert (ROOT / 'android-offline/app/src/main/java/com/fitlife/offline/MainActivity.java').is_file()
    assert (ROOT / 'app/desktop.py').is_file()


def test_embedded_runtime_persists_without_desktop_database(tmp_path):
    import os
    import subprocess
    import sys
    # A separate process is essential: mobile configuration must never mutate the desktop process.
    stage_spec = importlib.util.spec_from_file_location('stage', ROOT / 'scripts/stage_android_offline.py')
    stage = importlib.util.module_from_spec(stage_spec)
    stage_spec.loader.exec_module(stage)
    bundle = tmp_path / 'backend.zip'
    stage.stage(bundle)
    program = r'''
import sys
from pathlib import Path
import httpx
sys.path.insert(0, sys.argv[1])
import mobile_runtime
import json
class TestStore:
    def get(self, key):
        p=Path(sys.argv[2])/'qa-keys.json'
        return p.read_text() if p.exists() else None
    def set(self, key, value):
        (Path(sys.argv[2])/'qa-keys.json').write_text(value)
url = mobile_runtime.start(sys.argv[2], sys.argv[3], TestStore())
try:
    assert url.startswith('http://127.0.0.1:')
    assert httpx.get(url + '/health/ready').status_code == 200
    credentials = {'email':'mobile-test@example.com','password':'strong-mobile-test-password'}
    if sys.argv[4] == 'first':
        response = httpx.post(url + '/api/auth/register',json={**credentials,'name':'Prueba móvil'})
        assert response.status_code == 201, response.text
    else:
        response = httpx.post(url + '/api/auth/login',json=credentials)
        assert response.status_code == 200, response.text
    headers = {'Authorization':'Bearer ' + response.json()['access_token']}
    if sys.argv[4] == 'first':
        assert httpx.post(url + '/api/shopping',headers=headers,json={'title':'Compra local Android','supermarket':'Mi tienda'}).status_code == 201
    else:
        assert httpx.get(url + '/api/shopping',headers=headers).json()['items'][0]['supermarket'] == 'Mi tienda'
finally:
    mobile_runtime._server.should_exit = True
    mobile_runtime._thread.join(timeout=5)
'''
    for mode in ('first', 'restart'):
        result = subprocess.run([sys.executable, '-c', program,
                                 str(ROOT / 'android-offline/app/src/main/python'),
                                 str(tmp_path / 'private'), str(bundle), mode],
                                env={**os.environ}, capture_output=True, text=True, timeout=45)
        assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / 'private/personal/fitlife.db').is_file()
