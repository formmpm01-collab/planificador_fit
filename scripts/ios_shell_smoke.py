"""Headless Toga contract check; this is NOT an iOS simulator or device test."""
import asyncio
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ['TOGA_BACKEND'] = 'toga_dummy'
os.environ['TOGA_DUMMY_HOME'] = str(ROOT / '.cache/ios-dummy')
sys.path.insert(0, str(ROOT / 'ios-offline/src'))


def main():
    from briefcase.config import parse_config
    from briefcase.console import Console
    parse_config(ROOT / 'ios-offline/pyproject.toml', platform='iOS', output_format='Xcode', console=Console())
    from fitlife_mobile import app as shell
    origin = 'http://127.0.0.1:49123'
    shell._runtime.start = lambda *args: origin
    application = shell.main()
    loop = asyncio.get_event_loop()
    loop.run_until_complete(asyncio.sleep(.1))
    assert application.app_id == 'com.fitlife.offline.fitlife-mobile'
    assert application.web.url == origin + '/'
    assert application.web.style.flex == 1
    assert application.navigation(None, origin + '/#plan')
    assert not application.navigation(None, 'https://example.com/')
    assert not application.navigation(None, origin + '@example.com/')
    assert not application.navigation(None, 'file:///etc/passwd')
    def fail(*args):
        raise RuntimeError('PRIVATE_CONFIGURATION_MUST_NOT_APPEAR')
    shell._runtime.start = fail
    loop.run_until_complete(application.prepare())
    assert 'PRIVATE_CONFIGURATION' not in application.main_window.content.text
    loop.close()
    print(json.dumps({'headless_shell': True, 'navigation': True, 'layout_flex': True,
                      'safe_startup_error': True, 'ios_simulator_tested': False}))


if __name__ == '__main__':
    main()
