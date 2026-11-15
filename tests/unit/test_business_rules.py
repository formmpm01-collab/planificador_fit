"""Pure rules: no HTTP client, database, filesystem or provider doubles."""
from copy import deepcopy
from datetime import UTC, date, datetime, timedelta
from itertools import permutations

import pytest
from pydantic import ValidationError

from app.domain.time import aware, day_bounds
from app.domain.training import exercise_volume
from app.schemas.resources import ExerciseSet, Ingredient, TaskBoardChange
from app.services.resources import totals


@pytest.mark.parametrize('exercise,expected', [
    ({'sets': 3, 'reps': 8, 'weight_kg': 20}, 480),
    ({'sets': 1, 'reps': 0, 'weight_kg': 20}, 0),
    ({'sets': 2, 'reps': 10, 'weight_kg': 0}, 0),
    ({'set_details': [{'weight_kg': 22.5, 'reps': 8}, {'weight_kg': 20, 'reps': 6}]}, 300),
    ({'set_details': [{'weight_kg': None, 'reps': 8}, {'weight_kg': 25, 'reps': None}]}, 0),
    ({'set_details': [{'duration_seconds': 45}, {'weight_kg': 20, 'reps': 5}]}, 100),
    ({'sets': 99, 'reps': 99, 'weight_kg': 99, 'set_details': [{'weight_kg': 10, 'reps': 2}]}, 20),
])
def test_training_volume_counts_only_complete_pairs(exercise, expected):
    original = deepcopy(exercise)
    assert exercise_volume(exercise) == expected
    assert exercise == original


@pytest.mark.parametrize('grams,calories,expected', [(100, 250, 250), (150, 200, 300), (25, 400, 100),
                                                    (50, 0, 0), (12.5, 80, 10)])
def test_macros_use_actual_grams(grams, calories, expected):
    assert totals([{'grams': grams, 'calories': calories}]) == {
        'calories': expected, 'protein': 0, 'carbs': 0, 'fat': 0,
    }


@pytest.mark.parametrize('day,zone,hours', [
    (date(2026, 3, 29), 'Europe/Madrid', 23),
    (date(2026, 10, 25), 'Europe/Madrid', 25),
    (date(2026, 3, 8), 'America/New_York', 23),
    (date(2026, 11, 1), 'America/New_York', 25),
    (date(2026, 11, 15), 'UTC', 24),
])
def test_calendar_days_have_correct_dst_duration(day, zone, hours):
    lo, hi = day_bounds(day, zone)
    assert lo.tzinfo is UTC and hi.tzinfo is UTC
    assert hi - lo == timedelta(hours=hours)
    assert hi == day_bounds(day + timedelta(days=1), zone)[0]


def test_aware_preserves_an_aware_instant_and_treats_legacy_naive_as_utc():
    naive = datetime(2026, 11, 15, 10)
    assert aware(naive) == naive.replace(tzinfo=UTC)
    instant = datetime(2026, 11, 15, 10, tzinfo=UTC)
    assert aware(instant) is instant


@pytest.mark.parametrize('body', [{'reps': -1}, {'reps': 1001}, {'duration_seconds': -1},
                                  {'duration_seconds': 86401}, {'weight_kg': -1},
                                  {'weight_kg': float('nan')}, {'weight_kg': float('inf')},
                                  {'owner_id': 'foreign'}])
def test_series_reject_invalid_boundary_values(body):
    with pytest.raises(ValidationError):
        ExerciseSet.model_validate(body)


@pytest.mark.parametrize('grams', [0, -1, 10001, float('nan'), float('inf')])
def test_ingredients_require_finite_positive_grams(grams):
    with pytest.raises(ValidationError):
        Ingredient(name='Ejemplo', grams=grams)


@pytest.mark.parametrize('body', [{}, {'status': None}, {'status': 'unknown'}, {'title': 'overwrite'}])
def test_board_patch_cannot_clear_or_overwrite_unrelated_fields(body):
    with pytest.raises(ValidationError):
        TaskBoardChange.model_validate(body)


@pytest.mark.property
def test_bounded_properties_for_volume_and_nutrients():
    # Exhaustive bounded cases, not an unbounded or Hypothesis-generated proof.
    for weight in [0, 0.5, 10, 22.5, 100]:
        for reps in [0, 1, 8, 20]:
            complete = {'weight_kg': weight, 'reps': reps}
            assert exercise_volume({'set_details': [complete, {'reps': None}]}) == weight * reps
            assert exercise_volume({'set_details': [complete, complete]}) == 2 * weight * reps
    items = [{'grams': 25, 'calories': 400}, {'grams': 150, 'calories': 200}, {'grams': 50, 'calories': 60}]
    for order in permutations(items):
        assert totals(order)['calories'] == 430
    assert totals([]) == dict(calories=0, protein=0, carbs=0, fat=0)
