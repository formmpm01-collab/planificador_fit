"""The published demo credentials must only create a disposable, local database."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_tfm_demo_seeds_disposable_data_without_touching_existing_database(tmp_path):
    sentinel = tmp_path / 'personal.db'
    sentinel.write_bytes(b'PERSONAL_DATA_MUST_NOT_CHANGE')
    result = subprocess.run(
        [sys.executable, str(ROOT / 'scripts/run_tfm_demo.py'), '--check'],
        cwd=tmp_path, env={**os.environ, 'DATABASE_URL': 'sqlite:///' + str(sentinel)},
        capture_output=True, text=True, timeout=45,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout.strip().splitlines()[-1])
    assert report['isolated'] and report['loopback_only'] and report['demo_login']
    assert report['routine_and_diet'] and report['workout_volume'] == 480
    assert report['nutrition_calories'] == 300
    assert not Path(report['temporary_directory']).exists()
    assert sentinel.read_bytes() == b'PERSONAL_DATA_MUST_NOT_CHANGE'
    assert 'access_token' not in result.stdout and 'secret_key' not in result.stdout
