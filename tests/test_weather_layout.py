from pathlib import Path


def test_entrypoint_versions_styles_and_stylesheets_revalidate(client):
    page = client.get('/').text
    assert 'app.css?v=20261213-release182c' in page
    response = client.get('/static/css/app.css')
    assert response.headers['cache-control'] == 'no-cache'


def test_weather_stickers_have_intrinsic_size_without_styles():
    source = (Path(__file__).parents[1] / 'app/static/js/weather-art.js').read_text()
    assert 'width="64" height="64"' in source
