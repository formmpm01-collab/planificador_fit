"""Fail closed: an experimental build must never be presented as a verified final app."""
import argparse
import hashlib
import json
from pathlib import Path

CHECKS = ('airplane_mode', 'restart_persistence', 'excel_import', 'encrypted_backup_roundtrip',
          'notifications_background', 'timer_audio', 'migration_existing_data',
          'account_password_change', 'account_deletion', 'privacy_review', 'signature_verified')


def check(platform, directory):
    directory = Path(directory)
    extension = 'apk' if platform == 'android' else 'ipa'
    artifacts = list(directory.glob('*.' + extension))
    errors = []
    if len(artifacts) != 1:
        errors.append(f'Se requiere exactamente un {extension.upper()} firmado en la carpeta de entrega')
    path = directory / (platform + '-evidence.json')
    if not path.is_file():
        return errors + ['Falta evidence de validación en dispositivo: ' + path.name]
    try:
        data = json.loads(path.read_text())
    except (ValueError, OSError):
        return errors + ['Evidence inválida']
    if not isinstance(data, dict):
        return errors + ['Evidence debe ser un objeto JSON']
    for key in ('device', 'os_version', 'tester', 'tested_at', 'source_commit'):
        if not data.get(key):
            errors.append('Falta ' + key)
    checks = data.get('checks', {})
    for key in CHECKS:
        if not isinstance(checks, dict) or checks.get(key) is not True:
            errors.append('Pendiente: ' + key)
    if len(artifacts) == 1:
        digest = hashlib.sha256(artifacts[0].read_bytes()).hexdigest()
        if digest != data.get('sha256'):
            errors.append('La evidencia no corresponde al hash del binario')
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('platform', choices=['android','ios'])
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    errors = check(args.platform, args.directory)
    if errors:
        raise SystemExit('\n'.join(errors))
    print('Evidencia completa para este binario; revisar y aprobar distribución por separado.')


if __name__ == '__main__':
    main()
