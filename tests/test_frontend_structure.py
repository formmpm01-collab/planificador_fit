"""Keep the shared frontend entry points small and independently maintainable."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]


def test_spa_entry_only_composes_the_application():
    entry=(ROOT/'app/static/js/app.js').read_text()
    assert len(entry.splitlines())<=40, 'Move page state, rendering and actions into cohesive controllers'
    assert 'innerHTML' not in entry


def test_application_styles_are_component_modules_with_bounded_size():
    entry=(ROOT/'app/static/css/app.css').read_text()
    modules=re.findall(r'@import\s+url\([\'\"]([^\'\"]+)',entry)
    assert modules, 'app.css must declare the explicit stylesheet order'
    assert len(entry.splitlines())<=40
    for name in modules:
        path=ROOT/'app/static/css'/name.split('?')[0]
        assert path.is_file()
        assert len(path.read_text().splitlines())<=650, str(path)


def test_spa_controllers_have_a_bounded_responsibility_surface():
    for name in ['application','navigation','shell','page-bindings','resource-page','resource-editor',
                 'resource-actions','resource-cards','shopping-page','calendar-page','summary-page']:
        path=ROOT/'app/static/js'/f'{name}.js'
        assert path.is_file(),name
        assert len(path.read_text().splitlines())<=320,name


def test_every_transitive_spa_module_and_style_is_available_offline():
    worker=(ROOT/'app/static/service-worker.js').read_text()
    pending=[ROOT/'app/static/js/app.js']
    seen=set()
    while pending:
        path=pending.pop()
        if path in seen:
            continue
        seen.add(path)
        assert '"/'+path.relative_to(ROOT/'app').as_posix()+'"' in worker,str(path)
        for name in re.findall(r'\bfrom\s*[\'\"](\./[^\'\"]+)[\'\"]',path.read_text()):
            pending.append((path.parent/name).resolve())
    for path in (ROOT/'app/static/css/components').glob('*.css'):
        assert '"/'+path.relative_to(ROOT/'app').as_posix()+'"' in worker,str(path)


def test_component_styles_do_not_contain_empty_serialized_declarations():
    for path in (ROOT/'app/static/css/components').glob('*.css'):
        assert not re.search(r'(?<!-)\b[a-z-]+\s*:\s*;',path.read_text()),str(path)
