"""Prepare current iOS sources; build only with complete Xcode and an isolated toolchain."""
import argparse
import hashlib
import json
import os
import plistlib
import re
import tomllib
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import shutil

ROOT = Path(__file__).resolve().parents[1]


def build_environment(root=ROOT, environment=None, xcode=Path('/Applications/Xcode.app/Contents/Developer')):
    env = dict(os.environ if environment is None else environment)
    # Selecting Xcode here never changes xcode-select or the desktop environment.
    if 'DEVELOPER_DIR' not in env and xcode.is_dir():
        env['DEVELOPER_DIR'] = str(xcode)
    cache = Path(root) / '.cache/ios-briefcase'
    cache.mkdir(parents=True, exist_ok=True)
    env.setdefault('BRIEFCASE_HOME', str(cache))
    wheels = Path(root) / '.cache/ios-native/wheels'
    if wheels.is_dir():
        env['PIP_FIND_LINKS'] = ' '.join(filter(None, [env.get('PIP_FIND_LINKS'), wheels.as_uri()]))
    return env


def project_commands(existing):
    return [('update', '-r'), ('build',)] if existing else [('create',), ('build',)]


def prepare_sources(output=None):
    if output is None:
        return package_sources(ROOT / 'ios-offline', ROOT / 'dist/ios-source')
    with TemporaryDirectory() as work:
        folder = Path(work)
        source = ROOT / 'ios-offline'
        for name in ('README.md', 'requirements-build.txt', 'LICENSE'):
            shutil.copyfile(source / name, folder / name)
        shutil.copytree(source / 'src', folder / 'src', ignore=shutil.ignore_patterns('__pycache__', '_backend.zip'))
        return package_sources(folder, output)


def package_sources(folder, target):
    subprocess.run([sys.executable, str(ROOT / 'scripts/stage_ios.py'), '--folder', str(folder)], check=True)
    target.mkdir(parents=True, exist_ok=True)
    archive = target / 'FitLife-iOS-source.zip'
    files = [folder / name for name in ('pyproject.toml', 'README.md', 'requirements-build.txt', 'LICENSE')]
    files += [p for p in (folder / 'src').rglob('*') if p.is_file()
              and p.suffix in ('.py', '.zip', '.js') and '__pycache__' not in p.parts]
    with ZipFile(archive, 'w', ZIP_DEFLATED) as package:
        for path in sorted(files):
            entry = ZipInfo(path.relative_to(folder).as_posix())
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            package.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    evidence = {
        'compiled': False, 'signed': False, 'python': '3.14',
        'archive_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
        'backend_sha256': hashlib.sha256((folder / 'src/fitlife_mobile/_backend.zip').read_bytes()).hexdigest(),
    }
    (target / 'preparation.json').write_text(json.dumps(evidence, indent=2) + '\n')
    archive.with_suffix('.zip.sha256').write_text(f"{evidence['archive_sha256']}  {archive.name}\n")
    return archive


def sync_project_version(root=ROOT):
    folder = Path(root) / 'ios-offline'
    configuration = tomllib.loads((folder / 'pyproject.toml').read_text())['tool']['briefcase']
    version = configuration['version']
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('iOS requiere una versión numérica de tres componentes')
    info = folder / 'build/fitlife_mobile/ios/xcode/FitLife/FitLife-Info.plist'
    values = plistlib.loads(info.read_bytes())
    values.update(CFBundleShortVersionString=version, CFBundleVersion=version)
    usage = configuration.get('app', {}).get('fitlife_mobile', {}).get('iOS', {}).get('info', {}).get('NSLocationWhenInUseUsageDescription')
    if usage:
        values['NSLocationWhenInUseUsageDescription'] = usage
    info.write_bytes(plistlib.dumps(values))


def doctor(env):
    checks = {}
    commands = {
        'xcode': ['xcodebuild', '-version'],
        'iphoneos_sdk': ['xcrun', '--sdk', 'iphoneos', '--show-sdk-version'],
        'simulator_sdk': ['xcrun', '--sdk', 'iphonesimulator', '--show-sdk-version'],
        'briefcase': [sys.executable, '-m', 'briefcase', '--version'],
    }
    for name, command in commands.items():
        try:
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=20)
            checks[name] = result.stdout.strip() if result.returncode == 0 else None
        except (OSError, subprocess.TimeoutExpired):
            checks[name] = None
    checks['ready_to_attempt_build'] = sys.platform == 'darwin' and all(checks.values())
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage-only', action='store_true', help='Preparar fuentes actuales sin Xcode ni firma')
    parser.add_argument('--doctor', action='store_true', help='Comprobar Xcode, SDK y Briefcase sin compilar')
    parser.add_argument('--output', type=Path, help='Destino aislado para las pruebas de fuentes')
    args = parser.parse_args()
    if args.output and not args.stage_only:
        parser.error('--output requiere --stage-only')
    env = build_environment()
    if args.doctor:
        checks = doctor(env)
        print(json.dumps(checks, indent=2))
        return 0 if checks['ready_to_attempt_build'] else 1
    archive = prepare_sources(args.output)
    if args.stage_only:
        print(f'Fuentes preparadas: {archive}. No es un IPA; no está compilado ni firmado.')
        return 0
    checks = doctor(env)
    if not checks['ready_to_attempt_build']:
        print(json.dumps(checks, indent=2))
        raise SystemExit('Faltan Xcode completo, SDK iOS o Briefcase. Las fuentes están preparadas; no se ha generado un IPA.')
    folder = ROOT / 'ios-offline'
    existing = any((folder / 'build').rglob('*.xcodeproj'))
    for command in project_commands(existing):
        if command[0] == 'build':
            sync_project_version()
        subprocess.run([sys.executable, '-m', 'briefcase', command[0], 'iOS', *command[1:]],
                       cwd=folder, env=env, check=True)
    print('Proyecto construido. Firma, exportación IPA y validación en dispositivo siguen pendientes.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
