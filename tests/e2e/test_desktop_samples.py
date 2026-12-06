from pathlib import Path
import pytest
from scripts.sample_scenarios import SCENARIOS, replay
from scripts.sample_browser import browse


@pytest.mark.parametrize('slug', SCENARIOS)
def test_five_sample_accounts_in_desktop_browser(live_api, live_app, quality_browser, slug):
    auth, _ = replay(live_api, slug)
    with quality_browser.new_context(viewport={'width':1440,'height':1000}, accept_downloads=True) as context:
        page = context.new_page()
        report = browse(page, live_app, auth, Path('artifacts/quality/sample-desktop') / slug)
        assert report['javascript_errors'] == 0
