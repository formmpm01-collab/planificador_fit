"""Activate one encrypted, synthetic profile only in the local web launcher."""
from datetime import UTC, date, datetime, timedelta
import secrets
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.security import hasher
from app.database.models import User
from app.domain.errors import DomainError
from app.services import backup

REFERENCE = date(2026, 12, 26)
ZONE = ZoneInfo('Europe/Madrid')


def align_dates(bundle, now):
    """Align the sample once, preserving Madrid wall times across DST changes."""
    today = now.astimezone(ZONE).date()
    shift = today - REFERENCE

    def weekday(number):
        return (number - 1 + shift.days) % 7 + 1

    def move(value):
        local = datetime.fromisoformat(value).astimezone(ZONE)
        return (local + shift).astimezone(UTC).isoformat()

    def update(item):
        for key in ('date', 'due_date', 'week_start'):
            if item.get(key):
                day = date.fromisoformat(item[key]) + shift
                if key == 'week_start':
                    day -= timedelta(days=day.weekday())
                item[key] = day.isoformat()
        for key in ('occurred_at', 'start_at', 'end_at', 'remind_at', 'purchased_at'):
            if item.get(key):
                item[key] = move(item[key])
        if item.get('occurred_at') and datetime.fromisoformat(item['occurred_at']) > now:
            item['occurred_at'] = now.isoformat()
        for entry in item.get('days', []):
            entry['day'] = weekday(entry['day'])
        if item.get('days'):
            item['days'].sort(key=lambda entry: entry['day'])

    for rows in bundle.resources.values():
        for record in rows:
            update(record.data)
            if isinstance(record.data.get('data'), dict):
                update(record.data['data'])
    for record in bundle.checkins + bundle.purchases:
        update(record.data)
    for ident, value in bundle.shopping_state.items():
        bundle.shopping_state[ident] = datetime.fromisoformat(move(value.isoformat()))
    settings = bundle.settings
    settings.training_days = sorted(map(weekday, settings.training_days))
    for habit in settings.habits:
        habit.days = sorted(map(weekday, habit.days))


class LocalProfile:
    email = 'alex.tfm@example.com'

    def __init__(self, path, folder):
        self.path = path
        self.completed = folder / '.alex-inicializado'

    def activate(self, db, password):
        """Never reset credentials or restore data over an existing or deleted profile."""
        if self.completed.exists() or db.scalar(select(User.id).where(User.email == self.email)):
            return
        try:
            bundle, *_ = backup._decode_bundle(self.path.read_bytes(), password)
        except DomainError:
            # The normal login path returns the same 401 for all invalid credentials.
            return
        align_dates(bundle, datetime.now(UTC))
        salt = secrets.token_bytes(16)
        payload = backup.MAGIC + salt + backup.cipher(password, salt).encrypt(bundle.model_dump_json().encode())
        actor = User(email=self.email, name='Alex TFM', password_hash=hasher.hash(password))
        try:
            db.add(actor)
            db.flush()
            # restore_data commits the account and all validated records together.
            backup.restore_data(db, actor, payload, password)
        except IntegrityError:
            db.rollback()
            if db.scalar(select(User.id).where(User.email == self.email)):
                return
            raise
        self.completed.touch(mode=0o600)
