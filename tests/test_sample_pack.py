"""Published data are fixed, complete and safe to pass to the real importers."""
import hashlib
import json
from openpyxl import load_workbook
from scripts.sample_scenarios import PACK, SCENARIOS


def test_five_sample_pack_files_are_complete_and_integrity_checked():
    assert len(SCENARIOS) == 5
    manifest = json.loads((PACK/'MANIFIESTO_SHA256.json').read_text())
    assert manifest
    for slug in SCENARIOS:
        folder = PACK/slug
        assert len(list(folder.glob('*.xlsx'))) == 4
        assert (folder/'04_ESCENARIO_COMPLETO.fitlife').read_bytes().startswith(b'FITLIFE2\n')
        for path in folder.glob('*.xlsx'):
            assert path.stat().st_size < 2*1024*1024
            with path.open('rb') as stream:
                book = load_workbook(stream,read_only=True,data_only=False)
                try:
                    assert not any(c.data_type == 'f' for sheet in book for row in sheet for c in row)
                finally:
                    book.close()
    # The bundle's documentation and binary files are all covered by its manifest.
    for name, digest in manifest['files'].items():
        assert hashlib.file_digest((PACK/name).open('rb'),'sha256').hexdigest() == digest
