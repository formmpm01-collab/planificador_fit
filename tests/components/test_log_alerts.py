import pytest
import json
import subprocess
import sys
from pathlib import Path


pytestmark = [pytest.mark.observability]

def test_log_monitor_signals_failures_without_reprinting_events(tmp_path):
    path=tmp_path/'requests.log'
    path.write_text(json.dumps({'event':'http_request','route':'/api/tasks','status':500,
                                'duration_ms':5,'private':'NEVER_PRINT_THIS'})+'\n')
    result=subprocess.run([sys.executable, str(Path(__file__).resolve().parents[2]/'scripts/log_metrics.py'),
                           str(path), '--max-server-errors','0'],capture_output=True,text=True)
    assert result.returncode == 1
    assert 'server_errors' in result.stdout and 'NEVER_PRINT_THIS' not in result.stdout + result.stderr
