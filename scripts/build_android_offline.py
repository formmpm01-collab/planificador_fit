"""Build the independent Android experiment without altering desktop or the old APK."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def build_environment(root=ROOT, environment=None):
    env = dict(os.environ if environment is None else environment)
    tools = Path(root) / '.cache/android-tools'
    local_gradle = tools / 'gradle-8.9/bin/gradle'
    gradle = str(local_gradle) if local_gradle.is_file() else shutil.which('gradle', path=env.get('PATH'))
    candidates = sorted(tools.glob('jdk-*/Contents/Home/bin/java'))
    if candidates:
        env['JAVA_HOME'] = str(candidates[-1].parent.parent)
    if env.get('JAVA_HOME'):
        env['PATH'] = str(Path(env['JAVA_HOME']) / 'bin') + os.pathsep + env.get('PATH', '')
    env.setdefault('ANDROID_HOME', env.get('ANDROID_SDK_ROOT') or str(Path.home() / 'Library/Android/sdk'))
    env.setdefault('GRADLE_USER_HOME', str(tools / 'gradle-home'))
    return gradle, env


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--release', action='store_true', help='APK y AAB firmados con una clave externa')
    args = parser.parse_args()
    if args.release:
        required = ('FITLIFE_ANDROID_KEYSTORE','FITLIFE_ANDROID_STORE_PASSWORD',
                    'FITLIFE_ANDROID_KEY_ALIAS','FITLIFE_ANDROID_KEY_PASSWORD')
        if any(not os.environ.get(name) for name in required):
            raise SystemExit('Falta configuración de firma externa. No se construirá una release sin firma.')
        if not Path(os.environ['FITLIFE_ANDROID_KEYSTORE']).is_file():
            raise SystemExit('No existe el almacén de firma indicado.')
    gradle, env = build_environment()
    sdk = Path(env['ANDROID_HOME'])
    if not gradle or not sdk.is_dir():
        raise SystemExit('Falta Gradle 8.9 o el SDK Android. Consulta android-offline/README.md. No se ha generado un APK.')
    java_command = str(Path(env['JAVA_HOME']) / 'bin/java') if env.get('JAVA_HOME') else 'java'
    java = subprocess.run([java_command, '-version'], capture_output=True, env=env)
    if java.returncode:
        raise SystemExit('Falta JDK compatible. No se ha generado un APK.')
    subprocess.run([sys.executable, str(ROOT / 'scripts/stage_android_offline.py')], check=True)
    tasks = [':app:assembleRelease', ':app:bundleRelease'] if args.release else [':app:assembleDebug']
    subprocess.run([gradle, '--no-daemon', '-p', str(ROOT / 'android-offline'), *tasks], check=True, env=env)
    if args.release:
        destination = ROOT / 'dist/android-release'
        destination.mkdir(parents=True, exist_ok=True)
        base = ROOT / 'android-offline/app/build/outputs'
        shutil.copy2(base / 'apk/release/app-release.apk', destination / 'FitLife.apk')
        shutil.copy2(base / 'bundle/release/app-release.aab', destination / 'FitLife.aab')
        print('Binarios firmados preparados. Pendiente validación en dispositivos y mobile_release_check.')
        return
    source = ROOT / 'android-offline/app/build/outputs/apk/debug/app-debug.apk'
    destination = ROOT / 'dist/FitLife-autonoma-experimental-debug.apk'
    destination.parent.mkdir(exist_ok=True)
    shutil.copy2(source, destination)
    print(destination)


if __name__ == '__main__':
    main()
