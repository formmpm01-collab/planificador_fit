"""Rebuild pinned iOS wheels with the isolated Xcode/Python toolchain.

Static libffi/OpenSSL prefixes must be prepared as documented in mobile-release/ios-native/README.md.
Never substitutes desktop dependencies or changes their security versions.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = {'argon2-cffi-bindings': '26.1.0', 'cffi': '2.1.1', 'greenlet': '3.5.6',
            'pydantic-core': '2.50.4', 'cryptography': '50.0.2'}


def target_info(sdk):
    return {
        'iphoneos': {'arch': 'arm64-iphoneos', 'rust': 'aarch64-apple-ios', 'framework': 'ios-arm64'},
        'iphonesimulator': {'arch': 'arm64-iphonesimulator', 'rust': 'aarch64-apple-ios-sim',
                            'framework': 'ios-arm64_x86_64-simulator'},
    }[sdk]


def source(base, name, version):
    with urllib.request.urlopen(f'https://pypi.org/pypi/{name}/{version}/json', timeout=30) as response:  # nosec B310
        metadata = json.load(response)
    entry = next(row for row in metadata['urls'] if row['packagetype'] == 'sdist')
    if not entry['url'].startswith('https://files.pythonhosted.org/'):
        raise ValueError('Unexpected source host')
    archive = base / 'sources' / entry['filename']
    archive.parent.mkdir(parents=True, exist_ok=True)
    if not archive.exists():
        cached = ROOT / '.cache/android-native/sources' / entry['filename']
        if cached.exists():
            archive.write_bytes(cached.read_bytes())
        else:
            with urllib.request.urlopen(entry['url'], timeout=60) as response:  # nosec B310
                archive.write_bytes(response.read())
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    if checksum != entry['digests']['sha256']:
        raise ValueError('Source checksum mismatch')
    directory = archive.parent / entry['filename'].removesuffix('.tar.gz')
    if not directory.exists():
        with tarfile.open(archive) as package:
            package.extractall(archive.parent, filter='data')
    return directory, checksum


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', choices=['iphoneos', 'iphonesimulator'], required=True)
    parser.add_argument('packages', nargs='*', choices=list(PACKAGES), default=list(PACKAGES))
    args = parser.parse_args()
    target = target_info(args.sdk)
    base = ROOT / '.cache/ios-native'
    tools = ROOT / '.cache/ios-tools'
    support = ROOT / 'ios-offline/build/fitlife_mobile/ios/xcode/Support'
    framework = support / 'Python.xcframework' / target['framework']
    interpreter = base / ('venv-' + args.sdk) / 'bin/python'
    ffi = base / ('prefix-' + args.sdk)
    ssl = base / ('openssl-prefix-' + args.sdk)
    rust = ROOT / '.cache/android-native'
    if not (framework / 'include/python3.14/Python.h').exists():
        raise SystemExit('Falta el framework Python iOS. Ejecutar primero create iOS con Briefcase.')
    if any(not path.exists() for path in [tools / 'bin/maturin', ffi / 'lib/libffi.a', ssl / 'lib/libcrypto.a']):
        raise SystemExit('Faltan Maturin o los prefijos estáticos iOS. Consultar mobile-release/ios-native/README.md.')
    env = {**os.environ, 'DEVELOPER_DIR': '/Applications/Xcode.app/Contents/Developer',
           'XBUILD_CACHE': str(ROOT / '.cache/ios-xbuild'), 'IPHONEOS_DEPLOYMENT_TARGET': '13.0',
           'RUSTUP_HOME': str(rust / 'rustup'), 'CARGO_HOME': str(rust / 'cargo')}
    env['PATH'] = str(rust / 'cargo/bin') + os.pathsep + env.get('PATH', '')
    if not interpreter.exists():
        subprocess.run([str(tools / 'bin/python'), '-m', 'xvenv', '--platform', 'ios', '--arch', target['arch'],
                        '--archive', str(support), str(interpreter.parent.parent)], env=env, check=True)
    wheels = base / 'wheels'
    wheels.mkdir(parents=True, exist_ok=True)
    provenance = {}
    for name in args.packages:
        directory, checksum = source(base, name, PACKAGES[name])
        build_env = {**env}
        if name in ('pydantic-core', 'cryptography'):
            build_env.update(RUSTFLAGS=f'-L native={framework / "lib"}',
                             PYO3_CROSS_LIB_DIR=str(framework / 'lib-arm64/python3.14'),
                             PYTHONPATH=str(tools / 'lib/python3.14/site-packages'))
            manifest = directory / ('src/rust/Cargo.toml' if name == 'cryptography' else 'Cargo.toml')
            if name == 'cryptography':
                # Let openssl-sys detect the static-only prefix. OPENSSL_STATIC=1 activates
                # upstream's older macOS runtime workaround, which is invalid for iOS.
                build_env.pop('OPENSSL_STATIC', None)
                build_env['OPENSSL_DIR'] = str(ssl)
                build_env['CFLAGS_' + target['rust'].replace('-', '_')] = f'-I{framework / "include/python3.14"}'
            command = [str(tools / 'bin/maturin'), 'build', '--release', '--target', target['rust'],
                       '--interpreter', str(interpreter), '--manifest-path', str(manifest), '--out', str(wheels)]
        else:
            if name == 'cffi':
                build_env.update(CFLAGS=f'-I{ffi / "include"}', LDFLAGS=f'-L{ffi / "lib"}')
            command = [str(tools / 'bin/python'), '-m', 'xbuild', '--platform', 'ios', '--arch', target['arch'],
                       '--archive', str(support), '--outdir', str(wheels), str(directory)]
        subprocess.run(command, env=build_env, check=True)
        provenance[name] = {'version': PACKAGES[name], 'sdist_sha256': checksum}
    result = {'sdk': args.sdk, 'sources': provenance,
              'wheels': {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in wheels.glob('*.whl')}}
    (base / ('provenance-' + args.sdk + '.json')).write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
