from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings
from app.db import get_db
from app.main import app
from app.models import Role

# Always a separate database, so TRUNCATE before each test can never hit app data.
TEST_URL = make_url(settings.database_url).set(database="solarmatch_test")
assert TEST_URL.database != make_url(settings.database_url).database


def _create_test_database() -> None:
    admin = create_engine(TEST_URL.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": TEST_URL.database}
        )
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{TEST_URL.database}"'))
    admin.dispose()


def _migrate_test_database() -> None:
    config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", TEST_URL.render_as_string(hide_password=False))
    command.upgrade(config, "head")


_create_test_database()
_migrate_test_database()
test_engine = create_engine(TEST_URL)
TestSessionLocal = sessionmaker(test_engine)


@pytest.fixture(autouse=True)
def clean_tables() -> None:
    with test_engine.begin() as conn:
        tables = conn.scalars(
            text(
                "SELECT tablename FROM pg_tables "
                "WHERE schemaname = 'public' AND tablename <> 'alembic_version'"
            )
        ).all()
        if tables:
            conn.execute(text(f"TRUNCATE {', '.join(tables)} RESTART IDENTITY CASCADE"))


def _get_test_db() -> Iterator[Session]:
    with TestSessionLocal() as session:
        yield session


@pytest.fixture
def client() -> Iterator[TestClient]:
    app.dependency_overrides[get_db] = _get_test_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def login_as(client: TestClient) -> Callable[[Role, str], TestClient]:
    """Registers a new user and returns a client logged in as them (its own cookies), so
    `ann = login_as(Role.HOMEOWNER, "ann@x.com")` then `ann.post(...)` is Ann's request.
    Uses `client` only for its database override."""

    def make(role: Role, email: str) -> TestClient:
        user_client = TestClient(app)
        body = {"email": email, "password": "password123", "name": email, "role": role}
        response = user_client.post("/api/auth/register", json=body)
        assert response.status_code == 201, response.text
        return user_client

    return make
