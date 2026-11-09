import importlib.util
import re
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]


def read_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_native_pins_match_desktop_security_versions():
    native = read_module("native", ROOT / "scripts/build_android_native_wheels.py")
    pins = dict(re.findall(r"^([\w-]+)==([^\s\\]+)", (ROOT / "requirements.txt").read_text(), re.M))
    for name, version in native.PACKAGES.items():
        assert pins[name] == version


def test_changed_native_wheel_invalidates_generated_requirements(tmp_path, monkeypatch):
    stage = read_module("stage", ROOT / "scripts/stage_android_offline.py")
    monkeypatch.setattr(stage, "ROOT", tmp_path)
    (tmp_path / "app").mkdir()
    (tmp_path / "alembic").mkdir()
    (tmp_path / "requirements.txt").write_text("cffi==2.1.1\n")
    directory = tmp_path / ".cache/android-native/wheels"
    directory.mkdir(parents=True)
    wheel = directory / "cffi.whl"
    wheel.write_bytes(b"first build")
    stage.main()
    result = tmp_path / "android-offline/app/requirements-mobile.txt"
    original = result.read_text()
    wheel.write_bytes(b"fixed build")
    stage.main()
    assert result.read_text() != original
    assert "cffi==2.1.1" in result.read_text()


def test_runtime_error_diagnostics_never_expose_exception_body(monkeypatch):
    runtime = read_module("safe_runtime", ROOT / "android-offline/app/src/main/python/mobile_runtime.py")

    def fail(*args):
        raise ValueError("private-secret-and-health-data")

    monkeypatch.setattr(runtime, "_start", fail)
    with pytest.raises(RuntimeError) as caught:
        runtime.start("unused", "unused")
    assert "private-secret" not in str(caught.value)
    assert "ValueError" in str(caught.value)
