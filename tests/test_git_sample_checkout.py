"""A Windows-style checkout must preserve encrypted samples and their manifest."""
import hashlib
import json
import shutil
import subprocess

from scripts.sample_scenarios import PACK, ROOT, SCENARIOS, sample


def test_windows_autocrlf_checkout_preserves_sample_bytes(tmp_path):
    git = shutil.which('git')
    assert git, 'Git is required to verify the cross-platform sample distribution'
    repo = tmp_path / 'checkout'
    repo.mkdir()
    subprocess.run([git,'init','--quiet',str(repo)],check=True,capture_output=True)
    def run(*args):
        return subprocess.run([git,'-c','core.hooksPath=/dev/null',*args],cwd=repo,
                              check=True,capture_output=True)
    run('config','core.autocrlf','true')
    attributes = ROOT / '.gitattributes'
    if attributes.exists():
        shutil.copy2(attributes,repo/'.gitattributes')
    destination = repo / 'samples'
    shutil.copytree(PACK,destination)
    run('add','--all')
    shutil.rmtree(destination)
    run('checkout-index','--all','--force')
    manifest = json.loads((destination/'MANIFIESTO_SHA256.json').read_text())
    for slug in SCENARIOS:
        content = (destination/slug/'04_ESCENARIO_COMPLETO.fitlife').read_bytes()
        assert content.startswith(b'FITLIFE2\n'), 'Git converted the binary backup header to CRLF'
        assert content == (PACK/slug/'04_ESCENARIO_COMPLETO.fitlife').read_bytes()
        from app.services.backup import _decode_bundle
        assert _decode_bundle(content,sample(slug)['passphrase'])
    for name,digest in manifest['files'].items():
        with (destination/name).open('rb') as stream:
            assert hashlib.file_digest(stream,'sha256').hexdigest() == digest, name
    # Plain source text also needs stable LF because the package records exact hashes.
    assert b'\r\n' not in (destination/'LEEME.md').read_bytes()
