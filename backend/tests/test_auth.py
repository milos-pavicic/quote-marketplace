from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import update

from app.models import UserSession
from tests.conftest import TestSessionLocal

SIGNUP_DATA = {
    "email": "owner@example.com",
    "password": "password123",
    "name": "Owner",
    "role": "homeowner",
}


def test_session_lifecycle(client: TestClient) -> None:
    registered = client.post("/api/auth/register", json=SIGNUP_DATA)
    assert registered.status_code == 201
    cookie = registered.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=lax" in cookie
    token = client.cookies["session_token"]

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json() == {
        "id": 1,
        "email": "owner@example.com",
        "name": "Owner",
        "role": "homeowner",
    }

    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/me").status_code == 401

    # Replaying the old cookie still fails: logout deleted the session on the server.
    client.cookies.set("session_token", token)
    assert client.get("/api/auth/me").status_code == 401


def test_login_error_does_not_reveal_email(client: TestClient) -> None:
    client.post("/api/auth/register", json=SIGNUP_DATA)

    unknown_email = client.post(
        "/api/auth/login", json={"email": "unknown@x.com", "password": "password123"}
    )
    wrong_password = client.post(
        "/api/auth/login", json={"email": SIGNUP_DATA["email"], "password": "wrong-pass"}
    )

    assert unknown_email.status_code == wrong_password.status_code == 401
    assert unknown_email.json() == wrong_password.json() == {"detail": "Invalid email or password"}


def test_email_is_case_insensitive(client: TestClient) -> None:
    client.post("/api/auth/register", json=SIGNUP_DATA | {"email": "Owner@Example.com"})

    login = client.post(
        "/api/auth/login", json={"email": " OWNER@example.COM ", "password": "password123"}
    )
    assert login.status_code == 200
    assert login.json()["email"] == "owner@example.com"

    duplicate = client.post("/api/auth/register", json=SIGNUP_DATA | {"email": "OWNER@EXAMPLE.COM"})
    assert duplicate.status_code == 409
    assert duplicate.json() == {"detail": "Email already registered"}


def test_expired_session(client: TestClient) -> None:
    client.post("/api/auth/register", json=SIGNUP_DATA)
    with TestSessionLocal() as db:
        yesterday = datetime.now(UTC) - timedelta(days=1)
        db.execute(update(UserSession).values(expires_at=yesterday))
        db.commit()

    assert client.get("/api/auth/me").status_code == 401

    # Logging out still works and clears the cookie, so a week-old tab can log out.
    assert client.post("/api/auth/logout").status_code == 204
    assert "session_token" not in client.cookies


def test_logout_without_cookie_changes_nothing(client: TestClient) -> None:
    # Like a cross-site POST: SameSite=Lax keeps the cookie off, so another site
    # must not be able to clear it either.
    response = client.post("/api/auth/logout")

    assert response.status_code == 204
    assert "set-cookie" not in response.headers
