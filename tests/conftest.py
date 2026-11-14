import os
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database.session import Base, get_db
from app.main import app, _attempts


@pytest.fixture
def db(tmp_path):
    # TEST_DATABASE_URL must point at a disposable database; tables are recreated.
    url = os.getenv("TEST_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    engine = create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {})
    if engine.dialect.name == 'sqlite':
        @event.listens_for(engine, 'connect')
        def enforce_foreign_keys(connection, _):
            connection.execute('PRAGMA foreign_keys=ON')
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory() as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    _attempts.clear()
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def users(client):
    result = []
    for index in range(3):
        response = client.post(
            "/api/auth/register",
            json={
                "email": f"user{index}@example.com",
                "password": "strong-test-password",
                "name": f"Persona {index}",
            },
        )
        assert response.status_code == 201, response.text
        data = response.json()
        result.append({"user": data["user"], "headers": {"Authorization": "Bearer " + data["access_token"]}})
    return result
