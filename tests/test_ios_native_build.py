import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def native_builder():
    spec = importlib.util.spec_from_file_location('ios_native', ROOT / 'scripts/build_ios_native_wheels.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ios_native_dependencies_keep_desktop_security_pins():
    pins = dict(re.findall(r'^([\w-]+)==([^\s\\]+)', (ROOT / 'requirements.txt').read_text(), re.M))
    native = native_builder()
    assert len(native.PACKAGES) == 5
    assert all(pins[name] == version for name, version in native.PACKAGES.items())


def test_simulator_and_device_use_separate_python_and_crypto_libraries():
    native = native_builder()
    device = native.target_info('iphoneos')
    simulator = native.target_info('iphonesimulator')
    assert device['rust'] == 'aarch64-apple-ios'
    assert simulator['rust'] == 'aarch64-apple-ios-sim'
    assert device['framework'] != simulator['framework']
    assert device['arch'] == 'arm64-iphoneos'
    assert simulator['arch'] == 'arm64-iphonesimulator'
