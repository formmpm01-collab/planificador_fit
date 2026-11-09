"""Generate/build the isolated iOS Xcode project; never upload or sign implicitly."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    if sys.platform != 'darwin':
        raise SystemExit('iOS requiere macOS con Xcode completo. No se ha generado un IPA.')
    result = subprocess.run(['xcodebuild', '-version'], capture_output=True)
    if result.returncode:
        raise SystemExit('Falta Xcode completo y sus SDK iOS. No se ha generado un IPA.')
    subprocess.run([sys.executable, '-m', 'briefcase', '--version'], check=True)
    subprocess.run([sys.executable, str(ROOT / 'scripts/stage_ios.py')], check=True)
    for command in ('create', 'build'):
        subprocess.run([sys.executable, '-m', 'briefcase', command, 'iOS'], cwd=ROOT / 'ios-offline', check=True)
    print('Proyecto construido. La firma, archivo/exportación IPA y prueba en dispositivo siguen siendo pasos explícitos.')


if __name__ == '__main__':
    main()
