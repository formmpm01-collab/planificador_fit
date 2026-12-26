from pathlib import Path
import re
import tomllib


def test_entrypoint_versions_styles_and_stylesheets_revalidate(client):
    page = client.get('/').text
    metadata = tomllib.loads((Path(__file__).parents[1] / 'pyproject.toml').read_text(encoding='utf-8'))
    version = metadata['project']['version'].replace('.', '')
    stylesheet = re.search(rf'/static/css/app\.css\?v=(\d{{8}}-release{version})"', page)
    assert stylesheet, 'La revisión del CSS debe coincidir con la versión de FitLife'
    assert f'/static/js/app.js?v={stylesheet[1]}"' in page
    assert f'/static/css/summary-week.css?v={stylesheet[1]}"' in page
    response = client.get('/static/css/app.css')
    assert response.headers['cache-control'] == 'no-cache'


def test_weather_stickers_have_intrinsic_size_without_styles():
    source = (Path(__file__).parents[1] / 'app/static/js/weather-art.js').read_text()
    assert 'width="64" height="64"' in source
