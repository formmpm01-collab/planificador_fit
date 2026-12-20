"""Keep iOS preparation reproducible without requiring Xcode in ordinary CI."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def builder():
    spec = importlib.util.spec_from_file_location('ios_builder', ROOT / 'scripts/build_ios_offline.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ios_environment_does_not_change_global_xcode_selection(tmp_path):
    directory = tmp_path / 'Applications/Xcode.app/Contents/Developer'
    directory.mkdir(parents=True)
    original = {'PATH': '/usr/bin'}
    env = builder().build_environment(tmp_path, original, xcode=directory)
    assert env['DEVELOPER_DIR'] == str(directory)
    assert env['BRIEFCASE_HOME'].startswith(str(tmp_path / '.cache'))
    assert original == {'PATH': '/usr/bin'}


def test_ios_plan_updates_existing_project_instead_of_reusing_stale_source():
    module = builder()
    assert module.project_commands(False) == [('create',), ('build',)]
    assert module.project_commands(True) == [('update', '-r'), ('build',)]


def test_ios_stage_only_delivers_current_clean_sources_without_xcode(tmp_path):
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/build_ios_offline.py'), '--stage-only', '--output', str(tmp_path)],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    archive = tmp_path / 'FitLife-iOS-source.zip'
    with ZipFile(archive) as package:
        assert 'src/fitlife_mobile/_backend.zip' in package.namelist()
        assert 'pyproject.toml' in package.namelist()
        assert 'LICENSE' in package.namelist()
        assert not any(name.endswith(('.db','.env','.jks')) for name in package.namelist())
    manifest = json.loads((tmp_path / 'preparation.json').read_text())
    import hashlib
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert digest == manifest['archive_sha256']
    assert archive.with_suffix('.zip.sha256').read_text() == f'{digest}  {archive.name}\n'
    with ZipFile(archive) as package:
        assert all(i.date_time == (1980, 1, 1, 0, 0, 0) for i in package.infolist())
    subprocess.run(result.args, check=True)
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == digest
    assert manifest['compiled'] is False and manifest['signed'] is False


def test_ios_build_uses_project_wheels_without_changing_desktop_environment(tmp_path):
    wheels = tmp_path / '.cache/ios-native/wheels'
    wheels.mkdir(parents=True)
    original = {'PATH': '/usr/bin'}
    env = builder().build_environment(tmp_path, original)
    assert env['PIP_FIND_LINKS'] == wheels.as_uri()
    assert 'PIP_FIND_LINKS' not in original


def test_ios_update_refreshes_version_without_replacing_other_plist_settings(tmp_path):
    import plistlib
    project = tmp_path / 'ios-offline'
    info = project / 'build/fitlife_mobile/ios/xcode/FitLife/FitLife-Info.plist'
    info.parent.mkdir(parents=True)
    info.write_bytes(plistlib.dumps({'CFBundleShortVersionString':'1.0.3', 'CFBundleVersion':'1',
                                    'CFBundleIdentifier':'com.fitlife.offline.fitlife-mobile'}))
    (project / 'pyproject.toml').write_text('[tool.briefcase]\nversion = "1.0.4"\n')
    builder().sync_project_version(tmp_path)
    values = plistlib.loads(info.read_bytes())
    assert values['CFBundleShortVersionString'] == '1.0.4'
    assert values['CFBundleVersion'] == '1.0.4'
    assert values['CFBundleIdentifier'] == 'com.fitlife.offline.fitlife-mobile'
