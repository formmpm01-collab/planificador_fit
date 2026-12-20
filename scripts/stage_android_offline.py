"""Stage only application code for the standalone Android experiment."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import re
import hashlib

ROOT = Path(__file__).resolve().parents[1]


def stage(target):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, 'w', ZIP_DEFLATED) as archive:
        for folder in ('app', 'alembic'):
            for path in sorted((ROOT / folder).rglob('*')):
                if not path.is_file() or path.is_symlink():
                    continue
                if '__pycache__' in path.parts or path.suffix in ('.pyc', '.db'):
                    continue
                # Explicit allow-list: never bundle accounts, keys or local configuration.
                if path.relative_to(ROOT).as_posix() != 'app/static/data/aemet-municipalities.json' and path.suffix not in ('.py', '.html', '.css', '.js', '.svg', '.webmanifest', '.mako'):
                    continue
                entry = ZipInfo(path.relative_to(ROOT).as_posix())
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)


def main():
    destination = ROOT / 'android-offline/app/src/main/assets/backend.zip'
    stage(destination)
    # Preserve desktop pins, without its PostgreSQL-only driver on SQLite Android.
    pins = re.findall(r'^([\w-]+==[^\s\\]+)', (ROOT / 'requirements.txt').read_text(), re.M)
    pins = [p for p in pins if not p.lower().startswith(('psycopg==', 'psycopg-binary=='))]
    wheels = sorted((ROOT / '.cache/android-native/wheels').glob('*.whl'))
    provenance = ['# ' + w.name + ' sha256=' + hashlib.sha256(w.read_bytes()).hexdigest() for w in wheels]
    (ROOT / 'android-offline/app/requirements-mobile.txt').write_text('\n'.join([*provenance, *pins]) + '\n')
    print('Android sources staged; native dependency wheels still require a Gradle build.')


if __name__ == '__main__':
    main()
