"""Reuse exactly the Android Python host adapter and shared application bundle on iOS."""
from pathlib import Path
import importlib.util
import shutil
import re

ROOT = Path(__file__).resolve().parents[1]


def stage(destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location('stage_android', ROOT / 'scripts/stage_android_offline.py')
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    shared.stage(destination / '_backend.zip')
    shutil.copy2(ROOT / 'android-offline/app/src/main/python/mobile_runtime.py', destination / '_runtime.py')
    shutil.copy2(ROOT / 'android-offline/app/src/main/assets/mobile-downloads.js', destination / '_host.js')


def prepare(folder):
    stage(folder / 'src/fitlife_mobile')
    pins = re.findall(r'^([\w-]+==[^\s\\]+)', (ROOT / 'requirements.txt').read_text(), re.M)
    pins = [p for p in pins if not p.lower().startswith(('psycopg==','psycopg-binary=='))]
    requires = ',\n    '.join(repr(p) for p in [*pins, 'toga-iOS==0.5.7'])
    template = (ROOT / 'ios-offline/pyproject.template.toml').read_text()
    (folder / 'pyproject.toml').write_text(template.replace('# MOBILE_REQUIREMENTS', requires))
    print('iOS staged. Xcode, native wheels, signing and device validation are still required.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', type=Path, default=ROOT / 'ios-offline')
    prepare(parser.parse_args().folder)
