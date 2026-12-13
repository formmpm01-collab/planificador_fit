"""Distribute exactly the published sample files, without duplicating them in Git."""
import hashlib
import json
from zipfile import ZipFile

import pytest

from scripts.package_samples import package_samples


def sample_folder(tmp_path):
    source = tmp_path / 'samples'
    source.mkdir()
    content = b'FITLIFE2\n\x00\xff\r\n'
    (source / 'fixture.fitlife').write_bytes(content)
    manifest = {'files': {'fixture.fitlife': hashlib.sha256(content).hexdigest()}}
    (source / 'MANIFIESTO_SHA256.json').write_text(json.dumps(manifest))
    (source / '.env').write_text('must-not-be-exported')
    return source, content


def test_sample_archive_is_reproducible_complete_and_excludes_unlisted_files(tmp_path):
    source, content = sample_folder(tmp_path)
    first, second = tmp_path / 'out/first.zip', tmp_path / 'out/second.zip'
    package_samples(source, first)
    package_samples(source, second)
    assert first.read_bytes() == second.read_bytes()
    with ZipFile(first) as archive:
        assert set(archive.namelist()) == {'samples/fixture.fitlife', 'samples/MANIFIESTO_SHA256.json'}
        assert archive.read('samples/fixture.fitlife') == content
    checksum = first.with_suffix('.zip.sha256').read_text()
    assert checksum == hashlib.sha256(first.read_bytes()).hexdigest() + '  first.zip\n'


def test_corrupted_sample_does_not_replace_an_existing_archive(tmp_path):
    source, _ = sample_folder(tmp_path)
    target = tmp_path / 'published.zip'
    target.write_bytes(b'previous archive')
    (source / 'fixture.fitlife').write_bytes(b'corrupted')
    with pytest.raises(ValueError, match='integridad'):
        package_samples(source, target)
    assert target.read_bytes() == b'previous archive'


def test_manifest_cannot_export_files_outside_the_sample_folder(tmp_path):
    source, _ = sample_folder(tmp_path)
    (source / 'MANIFIESTO_SHA256.json').write_text(json.dumps({'files': {'../outside': 'digest'}}))
    with pytest.raises(ValueError, match='Ruta'):
        package_samples(source, tmp_path / 'export.zip')
