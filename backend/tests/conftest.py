import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client(tmp_path):
    """API client backed by a fresh database for every test."""
    engine = create_engine(f"sqlite:///{tmp_path}/test.db",
                           connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    def override_get_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()
from contextlib import contextmanager
from sqlalchemy import select


def login_headers(client, email, role="user"):
    """Register a user, give them a role and return their auth header."""
    credentials = {"email": email, "password": "secret123"}
    client.post("/api/auth/register", json=credentials)

    from app.models import User
    with contextmanager(app.dependency_overrides[get_db])() as db:
        db.scalar(select(User).where(User.email == email)).role = role
        db.commit()

    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_headers(client):
    return login_headers(client, "user@example.com")


@pytest.fixture
def admin_headers(client):
    return login_headers(client, "admin@example.com", "admin")