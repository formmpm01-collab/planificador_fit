"""General questions only, with atomic quota reservation and no database context sent to AI."""
import hashlib
import json
import logging
import ssl
from urllib.request import build_opener, ProxyHandler, HTTPSHandler, Request
from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError

from app.core.config import get_settings
from app.database.models import AssistantAccount, AssistantQuestion, Audit
from app.domain.errors import DomainError
from app.services.weather import NoRedirect

MODEL = 'openai/gpt-oss-20b'
LIMIT = 3
SYSTEM = ('Responde en español, de forma breve y general sobre organización, alimentación y actividad física. '
          'No diagnostiques ni prescribas tratamientos o dietas médicas. No solicites datos personales o de salud. '
          'No tienes acceso a registros de FitLife ni puedes ejecutar acciones. No muestres razonamiento interno.')
log = logging.getLogger('fitlife')


def _cipher():
    try:
        return Fernet(get_settings().encryption_key.encode())
    except (ValueError, TypeError):
        raise DomainError('Configura el cifrado local antes de activar la IA.', 503, 'assistant_unconfigured') from None


def _server_key():
    value = get_settings().groq_api_key
    return value.get_secret_value() if hasattr(value, 'get_secret_value') else value


def _shared_available():
    return bool(_server_key() and get_settings().groq_free_plan_confirmed)


def account(db, owner):
    row = db.get(AssistantAccount, owner)
    if row:
        return row
    db.add(AssistantAccount(owner_id=owner, used=0))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    return db.get(AssistantAccount, owner)


def status(db, owner):
    row = db.get(AssistantAccount, owner)
    configured = bool(row and row.key_cipher) or _shared_available()
    return {'configured': configured, 'remaining': max(0, LIMIT - (row.used if row else 0)),
            'connection': 'shared' if _shared_available() else 'personal' if row and row.key_cipher else 'none',
            'limit': LIMIT, 'provider': 'Groq', 'model': MODEL,
            'answers': answers(db, owner)}


def answers(db, owner):
    result = []
    for row in db.scalars(select(AssistantQuestion).where(AssistantQuestion.owner_id == owner)
                          .order_by(AssistantQuestion.created_at).limit(10)):
        text = None
        if row.status == 'completed':
            try:
                text = _cipher().decrypt(row.answer_cipher.encode()).decode()
            except InvalidToken:
                text = 'La respuesta guardada no puede abrirse con las claves actuales.'
        result.append({'request_id': row.request_id, 'status': row.status, 'answer': text})
    return result


def save_key(db, owner, key):
    if key and _shared_available():
        raise DomainError('El asistente utiliza la conexión compartida del servidor.', 409, 'assistant_shared')
    encrypted = _cipher().encrypt(key.encode()).decode() if key else None
    row = account(db, owner)
    row.key_cipher = encrypted
    db.add(Audit(actor_id=owner, owner_id=owner, resource='assistant', resource_id=owner,
                 action='key_configured' if key else 'key_removed', snapshot=None))
    db.commit()
    return status(db, owner)


def _credential(db, owner):
    if _shared_available():
        return _server_key()
    row = db.get(AssistantAccount, owner)
    try:
        if row and row.key_cipher:
            return _cipher().decrypt(row.key_cipher.encode()).decode()
    except InvalidToken:
        raise DomainError('No se puede abrir la clave de IA. Vuelve a configurarla.', 503, 'assistant_unconfigured') from None
    raise DomainError('Configura una clave de Groq del plan gratuito para utilizar la IA.', 503, 'assistant_unconfigured')


def generate_answer(question, key):
    body = json.dumps({'model': MODEL, 'messages': [{'role': 'system', 'content': SYSTEM},
                       {'role': 'user', 'content': question}], 'max_completion_tokens': 1024,
                       'temperature': 0.2, 'stream': False}).encode()
    request = Request('https://api.groq.com/openai/v1/chat/completions', data=body,
                      headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json',
                               'User-Agent': 'FitLife/1.2'})
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=ssl.create_default_context()), NoRedirect())
    with opener.open(request, timeout=20) as response:  # nosec B310 - fixed HTTPS origin, redirects disabled
        data = response.read(65537)
    if len(data) > 65536:
        raise ValueError('Respuesta excesiva')
    answer = json.loads(data)['choices'][0]['message']['content']
    if not isinstance(answer, str) or not answer.strip() or len(answer) > 10000:
        raise ValueError('Respuesta no disponible')
    return answer.strip()


def _remaining(db, owner):
    return max(0, LIMIT - db.scalar(select(AssistantAccount.used).where(AssistantAccount.owner_id == owner)))


def _previous(db, owner, ident, fingerprint):
    old = db.get(AssistantQuestion, (owner, ident))
    if not old:
        return None
    if old.fingerprint != fingerprint or old.status != 'completed':
        raise DomainError('La consulta ya está en curso o la clave se usó con otra pregunta. No la reenvíes.',
                          409, 'assistant_conflict')
    try:
        answer = _cipher().decrypt(old.answer_cipher.encode()).decode()
    except InvalidToken:
        raise DomainError('La respuesta guardada no está disponible.', 503, 'assistant_unavailable') from None
    return {'answer': answer, 'remaining': _remaining(db, owner), 'limit': LIMIT, 'provider': 'Groq'}


def _reserve(db, owner, ident, fingerprint):
    account(db, owner)
    changed = db.execute(update(AssistantAccount).where(
        AssistantAccount.owner_id == owner, AssistantAccount.used < LIMIT).values(used=AssistantAccount.used + 1))
    if changed.rowcount != 1:
        db.rollback()
        raise DomainError('Has utilizado las tres preguntas disponibles en esta cuenta.', 429, 'assistant_quota')
    db.add(AssistantQuestion(owner_id=owner, request_id=ident, fingerprint=fingerprint))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DomainError('La consulta ya está registrada. Consulta su resultado.', 409, 'assistant_conflict') from None


def _release_failed(db, owner, ident):
    removed = db.execute(delete(AssistantQuestion).where(AssistantQuestion.owner_id == owner,
                         AssistantQuestion.request_id == ident, AssistantQuestion.status == 'pending'))
    if removed.rowcount:
        db.execute(update(AssistantAccount).where(AssistantAccount.owner_id == owner,
                   AssistantAccount.used > 0).values(used=AssistantAccount.used - 1))
    db.commit()


def ask(db, owner, ident, question):
    fingerprint = hashlib.sha256(question.encode()).hexdigest()
    previous = _previous(db, owner, ident, fingerprint)
    if previous:
        return previous
    key = _credential(db, owner)
    cipher = _cipher()
    _reserve(db, owner, ident, fingerprint)
    db.rollback()  # No database transaction is held during the external request.
    try:
        answer = generate_answer(question, key)
    except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
        _release_failed(db, owner, ident)
        log.warning(json.dumps({'event': 'assistant_fetch', 'outcome': 'unavailable',
                                'exception_type': type(error).__name__}))
        raise DomainError('La IA no está disponible o su cuota gratuita está agotada. No se ha consumido tu pregunta.',
                          503, 'assistant_unavailable') from None
    db.execute(update(AssistantQuestion).where(AssistantQuestion.owner_id == owner,
               AssistantQuestion.request_id == ident).values(status='completed',
               answer_cipher=cipher.encrypt(answer.encode()).decode()))
    db.commit()
    log.info('{"event":"assistant_fetch","outcome":"completed"}')
    return {'answer': answer, 'remaining': _remaining(db, owner), 'limit': LIMIT, 'provider': 'Groq'}
