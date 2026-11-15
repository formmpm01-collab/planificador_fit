"""Enforce complexity without exemptions or changing application behavior."""
import json
from pathlib import Path
import subprocess
import sys


def test_backend_complexity_stays_at_or_below_ten():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, '-m', 'ruff', 'check', '--select', 'C901',
                             '--output-format', 'json', 'app'], cwd=root, capture_output=True, text=True)
    assert result.returncode in (0, 1), result.stderr
    assert json.loads(result.stdout) == [], 'Reduce the reported functions; do not suppress C901'
