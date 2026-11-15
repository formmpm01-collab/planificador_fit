import importlib.util
from pathlib import Path
import pytest


pytestmark = [pytest.mark.security]

def bridge():
    path=Path(__file__).resolve().parents[1]/'ios-offline/src/fitlife_mobile/native_bridge.py'
    spec=importlib.util.spec_from_file_location('native_bridge_validation',path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ios_downloads_reject_path_traversal_invalid_base64_and_large_files():
    module=bridge()
    assert module.download_data('rutina.xlsx','aGVsbG8=') == ('rutina.xlsx', b'hello')
    for name,data in [('../secret.txt','aA=='),('path/file.txt','aA=='),('ok.txt','%%%'),('ok.txt','x'*8000000)]:
        with pytest.raises(ValueError):
            module.download_data(name,data)
