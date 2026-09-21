import json
from urllib.parse import quote
import httpx
from sqlalchemy import select
from app.database.models import CalendarConnection
from app.core.config import get_settings
from app.core.security import cipher
from app.domain.time import now
from app.domain.errors import DomainError

BASE = "https://www.googleapis.com/calendar/v3"


class GoogleError(Exception):
    def __init__(self, status, message="Google Calendar no está disponible"):
        self.status = status
        super().__init__(message)


def token_exchange(data):
    settings = get_settings()
    try:
        response = httpx.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                **data,
            },
            timeout=20,
        )
        if not response.is_success:
            raise DomainError(
                "Google no autorizó la conexión. Vuelve a conectar tu cuenta", 502, "google_auth"
            )
        return response.json()
    except httpx.HTTPError:
        raise DomainError("No se pudo contactar con Google", 502, "google_unavailable") from None


class GoogleClient:
    def __init__(self, db, owner_id):
        self.db, self.owner_id = db, owner_id

    def connection(self):
        self.db.expire_all()
        conn = self.db.scalar(select(CalendarConnection).where(CalendarConnection.owner_id == self.owner_id))
        if not conn or conn.status != "connected":
            raise DomainError("Conecta Google Calendar en Ajustes", 503, "not_connected")
        return conn

    def access(self):
        conn = self.connection()
        encrypted = conn.tokens
        self.db.commit()
        data = json.loads(cipher().decrypt(encrypted.encode()))
        if data.get("expires_at", 0) < now().timestamp() + 60:
            if not data.get("refresh_token"):
                raise DomainError("Vuelve a conectar Google", 503, "reconnect")
            fresh = token_exchange({"grant_type": "refresh_token", "refresh_token": data["refresh_token"]})
            data.update(fresh)
            data["expires_at"] = now().timestamp() + fresh.get("expires_in", 3600)
            conn = self.connection()
            conn.tokens = cipher().encrypt(json.dumps(data).encode()).decode()
            self.db.commit()
        return data["access_token"]

    def request(self, method, path, **kwargs):
        access = self.access()
        headers = kwargs.pop("headers", {})
        try:
            response = httpx.request(
                method,
                BASE + path,
                headers={"Authorization": f"Bearer {access}", **headers},
                timeout=20,
                **kwargs,
            )
        except httpx.HTTPError:
            raise GoogleError(503) from None
        if not response.is_success:
            raise GoogleError(response.status_code)
        return response.json() if response.content else {}

    def calendars(self):
        page, items = None, []
        while True:
            result = self.request("GET", "/users/me/calendarList", params={"pageToken": page} if page else {})
            items.extend(result.get("items", []))
            page = result.get("nextPageToken")
            if not page:
                return items

    def events(self, calendar, sync_token=None):
        params = {"maxResults": 250, "showDeleted": "true", "singleEvents": "false"}
        if sync_token:
            params["syncToken"] = sync_token
        items = []
        while True:
            result = self.request("GET", f"/calendars/{quote(calendar, safe='')}/events", params=params)
            items.extend(result.get("items", []))
            if not result.get("nextPageToken"):
                return items, result.get("nextSyncToken")
            params["pageToken"] = result["nextPageToken"]

    def write(self, calendar, google_id, payload, etag=None, deleted=False):
        path = f"/calendars/{quote(calendar, safe='')}/events"
        headers = {"If-Match": etag} if etag else {}
        if deleted:
            return self.request(
                "DELETE",
                path + "/" + quote(google_id, safe=""),
                headers=headers,
                params={"sendUpdates": "none"},
            )
        if etag:
            return self.request(
                "PATCH",
                path + "/" + quote(google_id, safe=""),
                json=payload,
                headers=headers,
                params={"sendUpdates": "none"},
            )
        return self.request("POST", path, json={"id": google_id, **payload}, params={"sendUpdates": "none"})

    def get_event(self, calendar, google_id):
        return self.request(
            "GET", f"/calendars/{quote(calendar, safe='')}/events/{quote(google_id, safe='')}"
        )
