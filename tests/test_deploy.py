"""Cloud startup must fail closed before serving an unmigrated database."""
from types import SimpleNamespace

import pytest

from app import deploy


@pytest.mark.parametrize('environment,port', [('development', '8000'), ('production', 'bad'), ('production', '0')])
def test_invalid_deployment_never_migrates_or_starts(monkeypatch, environment, port):
    monkeypatch.setattr(deploy, 'get_settings', lambda: SimpleNamespace(app_env=environment))
    monkeypatch.setenv('PORT', port)
    calls = []
    monkeypatch.setattr(deploy, 'migrate', lambda: calls.append('migrate'))
    monkeypatch.setattr(deploy.os, 'execv', lambda *args: calls.append('start'))
    with pytest.raises(SystemExit) as result:
        deploy.main()
    assert result.value.code == 1
    assert calls == []


def test_migration_failure_does_not_start_or_log_credentials(monkeypatch, capsys):
    monkeypatch.setattr(deploy, 'get_settings', lambda: SimpleNamespace(app_env='production'))
    monkeypatch.setenv('PORT', '8000')
    def failure():
        raise RuntimeError('postgresql://PRIVATE_DATABASE_PASSWORD@host/db')
    monkeypatch.setattr(deploy, 'migrate', failure)
    calls = []
    monkeypatch.setattr(deploy.os, 'execv', lambda *args: calls.append('start'))
    with pytest.raises(SystemExit):
        deploy.main()
    assert calls == []
    output = capsys.readouterr()
    assert 'PRIVATE_DATABASE_PASSWORD' not in output.out + output.err
    assert 'RuntimeError' in output.err


def test_migrations_finish_before_starting_the_single_web_process(monkeypatch):
    monkeypatch.setattr(deploy, 'get_settings', lambda: SimpleNamespace(app_env='production'))
    monkeypatch.setenv('PORT', '10000')
    calls = []
    monkeypatch.setattr(deploy, 'migrate', lambda: calls.append('migrated'))
    monkeypatch.setattr(deploy.os, 'execv', lambda executable, args: calls.append(args))
    deploy.main()
    assert calls[0] == 'migrated'
    assert calls[1][1:4] == ['-m', 'uvicorn', 'app.main:app']
    assert calls[1][calls[1].index('--port') + 1] == '10000'
    assert calls[1][calls[1].index('--workers') + 1] == '1'
