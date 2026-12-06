"""Acceptance of the actual published fictional Excel/backup files."""
import pytest
from scripts.sample_scenarios import SCENARIOS, replay


@pytest.mark.parametrize('slug', SCENARIOS)
def test_published_sample_full_lifecycle(client, slug):
    _, report = replay(client, slug)
    assert report['baseline_counts']
    assert report['series_excel']
    assert report['meal_from_plan']
