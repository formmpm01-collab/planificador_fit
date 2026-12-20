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


def test_organization_template_belongs_to_view():
    controller = (ROOT / 'app/static/js/organization-page.js').read_text()
    assert '<div' not in controller


def test_light_text_contrast_on_tinted_surfaces():
    tokens = (ROOT / 'app/static/css/components/01-tokens.css').read_text()

    def luminance(color):
        channels = [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]
        linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
        return sum(a * b for a, b in zip(linear, (.2126, .7152, .0722), strict=True))

    for name, background in [('muted', 'e2e6f2'), ('blue', 'ebeffd'), ('coral', 'ffffff'),
                             ('mint', 'e1f0f3'), ('amber', 'f6efe6')]:
        foreground = re.search(fr'--{name}: #([a-f0-9]+)', tokens)[1]
        assert (luminance(background) + .05) / (luminance(foreground) + .05) >= 4.5, name
