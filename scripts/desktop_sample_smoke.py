"""Exercise the built macOS backend and its SPA with the five fictional sample packs."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

import httpx
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.desktop_native_smoke import start, stop  # noqa: E402
from scripts.sample_scenarios import SCENARIOS, call, replay, rows, sample  # noqa: E402
from scripts.sample_browser import browse  # noqa: E402


def verify_isolation(client, accounts):
    attempts = 0
    for auth in accounts:
        client.headers['Authorization'] = 'Bearer ' + auth['token']
        for other in accounts:
            if other['id'] == auth['id']:
                continue
            call(client, 'GET', '/tasks/' + other['task'], 404)
            attempts += 1
    return attempts


def verify_restart(client, accounts):
    for auth in accounts:
        login = call(client, 'POST', '/auth/login', json={'email':auth['email'],'password':auth['password']})
        assert login['user']['id'] == auth['id']
        client.headers['Authorization'] = 'Bearer ' + login['access_token']
        auth['token'] = login['access_token']
        assert len(rows(client, 'workouts')) == sample(auth['slug'])['expected']['counts']['workouts'] + 1
        assert call(client, 'GET', '/tasks/' + auth['task'])['title'] == auth['task_title']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary',type=Path,default=ROOT/'dist/FitLife.app/Contents/MacOS/FitLife')
    parser.add_argument('--report',type=Path,default=ROOT/'artifacts/quality/desktop-five-20261206/report.json')
    args = parser.parse_args()
    if sys.platform != 'darwin':
        raise SystemExit('Este runner valida el ejecutable macOS; no acredita Windows/Linux.')
    binary = args.binary.resolve(strict=True)
    if not binary.is_relative_to(ROOT/'dist'):
        raise SystemExit('El binario debe estar en dist/.')
    if len(SCENARIOS) != 5:
        raise SystemExit('Falta el paquete publicado de cinco perfiles.')
    args.report.parent.mkdir(parents=True,exist_ok=True)
    reports = {}
    with tempfile.TemporaryDirectory(prefix='fitlife-five-native-') as folder:
        with args.report.with_suffix('.log').open('w') as log:
            process, origin = start(binary,Path(folder),log)
            accounts = []
            try:
                with httpx.Client(base_url=origin, timeout=30, trust_env=False) as client:
                    for slug in SCENARIOS:
                        auth, result = replay(client,slug)
                        task = rows(client,'tasks')[0]
                        accounts.append(dict(auth,slug=slug,task=task['id'],task_title=task['title']))
                        reports[slug] = result
                        print(slug + ': API, Excel y copia pasan',flush=True)
                    attempts = verify_isolation(client,accounts)
            finally:
                stop(process)
            process, origin = start(binary,Path(folder),log)
            try:
                with httpx.Client(base_url=origin,timeout=30,trust_env=False) as client:
                    verify_restart(client,accounts)
                with sync_playwright() as pw:
                    browser = pw.chromium.launch()
                    try:
                        for auth in accounts:
                            with browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True) as context:
                                reports[auth['slug']]['browser'] = browse(context.new_page(),origin,auth,
                                    args.report.parent/auth['slug'])
                            print(auth['slug'] + ': SPA escritorio, temas y recarga pasan',flush=True)
                    finally:
                        browser.close()
            finally:
                stop(process)
    report = {'tested_at':'2026-12-06','product_version':'1.2.0','platform':'macOS ARM64',
              'executable_sha256':hashlib.file_digest(binary.open('rb'),'sha256').hexdigest(),
              'source':'published outputs/pruebas-fitlife-20261125','profiles':reports,
              'cross_account_reads_forbidden':attempts,'all_five_survive_native_restart':True,
              'vault_in_temporary_directory':True,'personal_data_touched':False,
              'ui_engine':'Playwright Chromium connected to the built macOS backend',
              'native_window_ui_automation':False,'ios_android_retested':False}
    args.report.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('Informe: ' + str(args.report))


if __name__ == '__main__':
    main()
