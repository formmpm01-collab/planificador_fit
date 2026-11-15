"""Five controlled mutations of one pure rule. Never modifies application files."""
import ast
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def build(source, mutation):
    tree = ast.parse(source)
    if mutation == 'legacy_addition':
        tree.body[0].body[-1].value = ast.parse('exercise["sets"] + exercise["reps"] + exercise["weight_kg"]', mode='eval').body
    elif mutation == 'detail_double_volume':
        result = tree.body[0].body[1].body[0]
        result.value = ast.BinOp(left=result.value, op=ast.Mult(), right=ast.Constant(2))
    elif mutation == 'always_zero':
        tree.body[0].body = [ast.Return(value=ast.Constant(0))]
    elif mutation == 'truncate_detail_weight':
        generator = tree.body[0].body[1].body[0].value.args[0]
        generator.elt.left = ast.Call(func=ast.Name(id='int', ctx=ast.Load()), args=[generator.elt.left], keywords=[])
    elif mutation == 'drop_last_series':
        generator = tree.body[0].body[1].body[0].value.args[0]
        generator.generators[0].iter = ast.parse('details[:-1]', mode='eval').body
    ast.fix_missing_locations(tree)
    namespace = {}
    exec(compile(tree, '<controlled-training-mutation>', 'exec'), namespace)  # nosec B102: own, bounded source only
    return namespace['exercise_volume']


def main():
    source_path = ROOT / 'app/domain/training.py'
    source = source_path.read_text()
    digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
    module = runpy.run_path(str(ROOT / 'tests/unit/test_business_rules.py'))
    test = module['test_training_volume_counts_only_complete_pairs']
    cases = next(mark.args[1] for mark in test.pytestmark if mark.name == 'parametrize')
    original = test.__globals__['exercise_volume']
    def run(function):
        test.__globals__['exercise_volume'] = function
        for case, expected in cases:
            test(deepcopy(case), expected)
    results = []
    try:
        run(original)
        for name in ['legacy_addition', 'detail_double_volume', 'always_zero', 'truncate_detail_weight', 'drop_last_series']:
            function = build(source, name)
            try:
                run(function)
            except AssertionError:
                results.append({'mutation': name, 'status': 'killed_by_assertion'})
            else:
                results.append({'mutation': name, 'status': 'survived'})
    finally:
        test.__globals__['exercise_volume'] = original
    assert hashlib.sha256(source_path.read_bytes()).hexdigest() == digest
    report = {'scope': 'exercise_volume only, five controlled semantic mutants',
              'baseline_passed': True, 'mutants': results,
              'killed': sum(r['status'] == 'killed_by_assertion' for r in results),
              'total': len(results), 'application_source_unchanged': True,
              'application_wide_mutation_claim': False}
    destination = ROOT / 'artifacts/quality/mutations.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))
    if report['killed'] != report['total']:
        raise SystemExit('Surviving controlled mutant')


if __name__ == '__main__':
    main()
