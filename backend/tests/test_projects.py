import pytest
from fastapi.testclient import TestClient

from app.models import Role
from tests.conftest import PROJECT, LoginAs


def test_homeowner_creates_and_reads_own_project(login_as: LoginAs) -> None:
    owner = login_as(Role.HOMEOWNER, "owner@x.com")

    created = owner.post("/api/projects", json=PROJECT)
    assert created.status_code == 201
    project = created.json()
    # camelCase out, money as an exact string, the owner sees the address.
    assert project == PROJECT | {"id": 1, "status": "open", "createdAt": project["createdAt"]}

    assert owner.get(f"/api/projects/{project['id']}").json() == project

    newer = owner.post("/api/projects", json=PROJECT | {"zipCode": "10001", "state": "NY"}).json()
    assert [p["id"] for p in owner.get("/api/projects").json()] == [newer["id"], project["id"]]


def test_other_homeowner_gets_404(login_as: LoginAs) -> None:
    owner1 = login_as(Role.HOMEOWNER, "owner1@x.com")
    project_id = owner1.post("/api/projects", json=PROJECT).json()["id"]
    owner2 = login_as(Role.HOMEOWNER, "owner2@x.com")

    not_mine = owner2.get(f"/api/projects/{project_id}")
    missing = owner2.get("/api/projects/999")

    # Identical answers, so owner2 can't even tell that owner1's project exists.
    assert not_mine.status_code == missing.status_code == 404
    assert not_mine.json() == missing.json() == {"detail": "Project not found"}
    assert owner2.get("/api/projects").json() == []


def test_only_homeowners_create_projects(client: TestClient, login_as: LoginAs) -> None:
    installer = login_as(Role.INSTALLER, "installer@x.com")

    assert installer.post("/api/projects", json=PROJECT).status_code == 403
    assert client.post("/api/projects", json=PROJECT).status_code == 401


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("streetAddress", "   "),  # only spaces: trimmed to empty
        ("zipCode", "1234"),
        ("state", "XX"),
        ("monthlyBill", "0"),
        ("monthlyBill", "10.001"),  # more than 2 decimals: rejected, never rounded
    ],
)
def test_invalid_project_input(login_as: LoginAs, field: str, value: str) -> None:
    owner = login_as(Role.HOMEOWNER, "owner@x.com")

    response = owner.post("/api/projects", json=PROJECT | {field: value})

    assert response.status_code == 422
    assert [error["loc"][-1] for error in response.json()["detail"]] == [field]
