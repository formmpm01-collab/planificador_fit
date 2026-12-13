"""Build the distributable sample ZIP from the integrity-checked source folder."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / 'outputs/pruebas-fitlife-20261125'


def package_samples(source, destination):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if destination.is_relative_to(source):
        raise ValueError('El ZIP debe guardarse fuera de las muestras')
    manifest_bytes = (source / 'MANIFIESTO_SHA256.json').read_bytes()
    manifest = json.loads(manifest_bytes)
    files = {'MANIFIESTO_SHA256.json': manifest_bytes}
    for name, digest in manifest['files'].items():
        relative = PurePosixPath(name)
        path = source / name
        if (relative.is_absolute() or '..' in relative.parts or '\\' in name or ':' in name
                or not path.resolve().is_relative_to(source) or path.is_symlink()):
            raise ValueError(f'Ruta no válida en el manifiesto: {name}')
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f'Error de integridad: {name}')
        files[name] = content
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, suffix='.zip', delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with ZipFile(temporary, 'w') as archive:
            for name, content in sorted(files.items()):
                entry = ZipInfo(source.name + '/' + name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                entry.compress_type = ZIP_DEFLATED
                archive.writestr(entry, content)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    checksum = hashlib.sha256(destination.read_bytes()).hexdigest()
    destination.with_suffix(destination.suffix + '.sha256').write_bytes(
        f'{checksum}  {destination.name}\n'.encode())
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'artifacts/FitLife-Pruebas-5-Usuarios-20261125.zip')
    args = parser.parse_args()
    print(package_samples(DEFAULT_SOURCE, args.output))


if __name__ == '__main__':
    main()
