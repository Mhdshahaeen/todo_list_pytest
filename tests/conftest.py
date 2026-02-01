import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.db.session import get_db

# SQLite file per test run
TEST_DB_URL = "sqlite:///./test.db"


@pytest.fixture(scope="session")
def engine():
    # remove old test db
    if os.path.exists("test.db"):
        os.remove("test.db")

    engine = create_engine(
        TEST_DB_URL,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture()
def db_session(engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(db_session):
    # override FastAPI dependency
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


def register_user(client: TestClient, email: str, password: str):
    return client.post("/auth/register", json={"email": email, "password": password})


def login_user(client: TestClient, email: str, password: str):
    # OAuth2PasswordRequestForm => form-data
    return client.post(
        "/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


@pytest.fixture()
def user_token(client: TestClient):
    email = "user1@test.com"
    password = "123456"
    r = register_user(client, email, password)
    assert r.status_code in (201, 400)

    r = login_user(client, email, password)
    assert r.status_code == 200
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def user2_token(client: TestClient):
    email = "user2@test.com"
    password = "123456"
    r = register_user(client, email, password)
    assert r.status_code in (201, 400)

    r = login_user(client, email, password)
    assert r.status_code == 200
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
