"""Verify both a new installation and the upgrade of an existing personal account."""

import os
from pathlib import Path
import sqlite3
from contextlib import closing
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("existing", [False, True])
def test_personal_tools_migration_preserves_existing_data(tmp_path, existing):
    path = tmp_path / "migration.db"
    env = {**os.environ, "DATABASE_URL": "sqlite:///" + str(path)}

    def alembic(*args):
        result = subprocess.run(
            [sys.executable, "-m", "alembic", *args], cwd=ROOT, env=env, capture_output=True, text=True
        )
        assert result.returncode == 0, result.stdout + result.stderr

    if existing:
        alembic("upgrade", "d5a1b2c3e4f5")
        with closing(sqlite3.connect(path)) as db, db:
            db.execute(
                "INSERT INTO users (id,email,password_hash,name,timezone,created_at) VALUES (?,?,?,?,?,?)",
                (
                    "legacy-user",
                    "legacy@example.com",
                    "test-fixture",
                    "Usuario existente",
                    "Europe/Madrid",
                    "2026-11-01 10:00:00",
                ),
            )
            db.execute(
                "INSERT INTO tasks (id,owner_id,version,created_at,updated_at,title,notes,priority,status) VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    "legacy-task",
                    "legacy-user",
                    1,
                    "2026-11-01",
                    "2026-11-01",
                    "Mi tarea",
                    "",
                    "medium",
                    "pending",
                ),
            )
            db.execute(
                "INSERT INTO workouts (id,owner_id,version,created_at,updated_at,title,occurred_at,duration_minutes,exercises,notes) VALUES (?,?,?,?,?,?,?,?,?,?)",
                ('legacy-workout', 'legacy-user', 1, '2026-11-01', '2026-11-01', 'Sesión previa',
                 '2026-11-01 12:00:00', 45, '[{"name":"Press","sets":3,"reps":10,"weight_kg":20}]', ''),
            )
    alembic("upgrade", "head")
    alembic("check")
    with closing(sqlite3.connect(path)) as db, db:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {
            "personal_settings",
            "habit_checkins",
            "favorites",
            "reminders",
            "personal_operations",
            "training_sessions",
        } <= tables
        workout_columns = {row[1]: row for row in db.execute('PRAGMA table_info(workouts)')}
        assert workout_columns['occurred_at'][3] == 0
        assert workout_columns['duration_minutes'][3] == 0
        if existing:
            workout = db.execute('SELECT title,duration_minutes,exercises FROM workouts').fetchone()
            assert workout[0] == 'Sesión previa' and workout[1] == 45 and 'weight_kg' in workout[2]
            assert (
                db.execute("SELECT title FROM tasks WHERE id=?", ("legacy-task",)).fetchone()[0] == "Mi tarea"
            )
            assert (
                db.execute("SELECT email FROM users WHERE id=?", ("legacy-user",)).fetchone()[0]
                == "legacy@example.com"
            )
    alembic("downgrade", "d5a1b2c3e4f5")
    alembic("upgrade", "head")
    alembic("check")
