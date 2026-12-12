"""Packaging contracts for the three supported desktop families."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_builder():
    spec = importlib.util.spec_from_file_location('desktop_builder', ROOT / 'scripts/build_desktop.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize('platform', ['darwin', 'win32', 'linux'])
def test_desktop_package_includes_local_assets_on_each_os(monkeypatch, platform, tmp_path):
    import plistlib
    module = load_builder()
    monkeypatch.setattr(module, 'ROOT', tmp_path)
    bundle = tmp_path / 'dist/FitLife.app/Contents'
    bundle.mkdir(parents=True)
    (bundle / 'Info.plist').write_bytes(plistlib.dumps({}))
    (tmp_path / 'pyproject.toml').write_text('[project]\nversion="1.7.5"\n')
    calls = []
    monkeypatch.setattr(module, 'ensure_dependencies', lambda: None)
    monkeypatch.setattr(module.sys, 'platform', platform)
    monkeypatch.setattr(module.subprocess, 'run', lambda args, **kwargs: calls.append((args, kwargs)))
    module.main()
    command, options = calls[0]
    assert command[:3] == [module.sys.executable, '-m', 'PyInstaller']
    separator = ';' if platform == 'win32' else ':'
    for folder in ['app/static', 'app/templates', 'alembic']:
        assert f'{folder}{separator}{folder}' in command
    assert options == {'cwd': tmp_path, 'check': True}


def test_desktop_packaging_rejects_unvalidated_platform(monkeypatch):
    module = load_builder()
    monkeypatch.setattr(module.sys, 'platform', 'unvalidated-os')
    with pytest.raises(SystemExit, match='macOS, Windows y Linux'):
        module.main()


def test_desktop_packaging_fails_before_build_when_ui_dependency_is_missing():
    module = load_builder()
    with pytest.raises(SystemExit, match='desktop'):
        module.ensure_dependencies(lambda name: None)


def test_macos_bundle_carries_product_version_before_signing(tmp_path, monkeypatch):
    import plistlib
    module=load_builder()
    bundle=tmp_path/'dist/FitLife.app/Contents'
    bundle.mkdir(parents=True)
    info=bundle/'Info.plist'
    info.write_bytes(plistlib.dumps({'CFBundleShortVersionString':'0.0.0'}))
    (tmp_path/'pyproject.toml').write_text('[project]\nversion="1.7.5"\n')
    monkeypatch.setattr(module,'ROOT',tmp_path)
    monkeypatch.setattr(module,'ensure_dependencies',lambda:None)
    monkeypatch.setattr(module.sys,'platform','darwin')
    calls=[]
    monkeypatch.setattr(module.subprocess,'run',lambda *args,**kwargs:calls.append(args))
    module.main()
    values=plistlib.loads(info.read_bytes())
    assert values['CFBundleShortVersionString']=='1.7.5'
    assert values['CFBundleVersion']=='1.7.5'
    assert calls[-1][0][0]=='/usr/bin/codesign'
