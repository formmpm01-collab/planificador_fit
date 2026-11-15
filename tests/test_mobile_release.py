import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def test_ios_staging_contains_runtime_and_no_user_data(tmp_path):
    stage = module('stage_ios')
    stage.stage(tmp_path)
    assert (tmp_path / '_backend.zip').is_file()
    assert '127.0.0.1' in (tmp_path / '_runtime.py').read_text()
    assert not list(tmp_path.rglob('*.db'))


def test_mobile_release_gate_refuses_unverified_binaries(tmp_path):
    gate = module('mobile_release_check')
    problems = gate.check('ios', tmp_path)
    assert any('evidence' in p for p in problems)
    assert any('IPA' in p for p in problems)
    assert gate.check('android', tmp_path)


def test_release_evidence_must_match_exact_binary(tmp_path):
    import hashlib
    import json
    gate = module('mobile_release_check')
    artifact = tmp_path / 'FitLife.apk'
    artifact.write_bytes(b'test fixture, not an actual signed APK')
    evidence = {key:'fixture' for key in ('device','os_version','tester','tested_at','source_commit')}
    evidence['checks'] = dict.fromkeys(gate.CHECKS, True)
    evidence['sha256'] = hashlib.sha256(artifact.read_bytes()).hexdigest()
    (tmp_path / 'android-evidence.json').write_text(json.dumps(evidence))
    assert gate.check('android',tmp_path) == []
    artifact.write_bytes(b'different build')
    assert any('hash' in error for error in gate.check('android', tmp_path))


def test_android_and_ios_release_versions_are_consistent():
    import re
    import tomllib
    root = Path(__file__).resolve().parents[1]
    gradle = (root/'android-offline/app/build.gradle').read_text()
    android = re.search(r"versionName\s+['\"]([^'\"]+)['\"]", gradle).group(1)
    ios = tomllib.loads((root/'ios-offline/pyproject.template.toml').read_text())['tool']['briefcase']['version']
    assert android == ios
