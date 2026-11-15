"""Reporting must never inflate totals or confuse unexecuted tests with passes."""
import pytest
from scripts.quality_report import merge_results, summarize


def test_a_later_e2e_run_replaces_a_skip_without_double_counting():
    result = merge_results({'a': {'status': 'skipped'}}, {'a': {'status': 'passed'}})
    assert result == {'a': {'status': 'passed'}}


def test_repeating_an_executed_case_is_rejected_instead_of_inflating_totals():
    with pytest.raises(ValueError, match='duplicated'):
        merge_results({'a': {'status': 'passed'}}, {'a': {'status': 'passed'}})


def test_levels_are_exclusive_and_security_is_an_overlapping_aspect():
    inventory = [{'id': 'a', 'level': 'unit', 'aspects': []},
                 {'id': 'b', 'level': 'integration', 'aspects': ['security', 'contract']}]
    report = summarize(inventory, {'a': {'status': 'passed'}, 'b': {'status': 'passed'}})
    assert report['total'] == 2 and report['passed'] == 2
    assert report['levels'] == {'unit': 1, 'integration': 1}
    assert report['aspects'] == {'security': 1, 'contract': 1}


def test_absent_results_stay_not_run():
    report = summarize([{'id': 'a', 'level': 'unit', 'aspects': []}], {})
    assert report['passed'] == 0 and report['not_run'] == 1
