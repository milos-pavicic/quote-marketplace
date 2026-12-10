from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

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


@pytest.fixture(autouse=True)
def use_test_database() -> Iterator[None]:
    """Every test: the app's get_db hands out test-database sessions instead."""
    app.dependency_overrides[get_db] = _get_test_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A logged-out client."""
    with TestClient(app) as test_client:
        yield test_client


LoginAs = Callable[[Role, str], TestClient]

# A valid project body, as the frontend sends it.
PROJECT = {
    "streetAddress": "1 Main St",
    "zipCode": "94103",
    "state": "CA",
    "monthlyBill": "150.00",
    "roofType": "asphalt_shingle",
    "note": "South-facing roof",
}


# A valid quote body, as the frontend sends it: $21,000 for 7.5 kW = $2.80 per watt.
QUOTE = {
    "systemSizeKw": "7.50",
    "totalPrice": "21000.00",
    "panelManufacturer": "REC",
    "panelCount": 18,
    "warrantyYears": 25,
    "annualProductionKwh": 9800,
    "message": "Can start next month",
}


def post_quote(installer: TestClient, project_id: int, **changes: Any) -> dict[str, Any]:
    """The installer submits QUOTE (with any changes) through the API; returns the quote."""
    url = f"/api/marketplace/projects/{project_id}/quotes"
    response = installer.post(url, json=QUOTE | changes)
    assert response.status_code == 201, response.text
    return dict(response.json())


@pytest.fixture
def login_as() -> LoginAs:
    """Registers a new user and returns a client logged in as them (its own cookies), so
    `owner = login_as(Role.HOMEOWNER, "owner@x.com")` then `owner.post(...)` is their request."""

    def make(role: Role, email: str) -> TestClient:
        user_client = TestClient(app)
        body = {"email": email, "password": "password123", "name": email, "role": role}
        response = user_client.post("/api/auth/register", json=body)
        assert response.status_code == 201, response.text
        return user_client

    return make
