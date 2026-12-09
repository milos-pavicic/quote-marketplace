from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from app.models import Role

LoginAs = Callable[[Role, str], TestClient]

PROJECT = {
    "streetAddress": "1 Main St",
    "zipCode": "94103",
    "state": "CA",
    "monthlyBill": "150.00",
    "roofType": "asphalt_shingle",
    "note": "South-facing roof",
}


def test_homeowner_creates_and_reads_own_project(login_as: LoginAs) -> None:
    ann = login_as(Role.HOMEOWNER, "ann@x.com")

    created = ann.post("/api/projects", json=PROJECT)
    assert created.status_code == 201
    project = created.json()
    # camelCase out, money as an exact string, the owner sees the address.
    assert project == PROJECT | {"id": 1, "status": "open", "createdAt": project["createdAt"]}

    assert ann.get(f"/api/projects/{project['id']}").json() == project

    newer = ann.post("/api/projects", json=PROJECT | {"zipCode": "10001", "state": "NY"}).json()
    assert [p["id"] for p in ann.get("/api/projects").json()] == [newer["id"], project["id"]]


def test_other_homeowner_gets_404(login_as: LoginAs) -> None:
    ann = login_as(Role.HOMEOWNER, "ann@x.com")
    project_id = ann.post("/api/projects", json=PROJECT).json()["id"]
    bob = login_as(Role.HOMEOWNER, "bob@x.com")

    others = bob.get(f"/api/projects/{project_id}")
    missing = bob.get("/api/projects/999")

    # Identical answers, so Bob can't even tell that Ann's project exists.
    assert others.status_code == missing.status_code == 404
    assert others.json() == missing.json() == {"detail": "Project not found"}
    assert bob.get("/api/projects").json() == []


def test_only_homeowners_create_projects(client: TestClient, login_as: LoginAs) -> None:
    installer = login_as(Role.INSTALLER, "sun@x.com")

    assert installer.post("/api/projects", json=PROJECT).status_code == 403
    assert client.post("/api/projects", json=PROJECT).status_code == 401


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("zipCode", "1234"),
        ("state", "XX"),
        ("monthlyBill", "0"),
        ("monthlyBill", "10.001"),  # more than 2 decimals: rejected, never rounded
    ],
)
def test_invalid_project_input(login_as: LoginAs, field: str, value: str) -> None:
    ann = login_as(Role.HOMEOWNER, "ann@x.com")

    response = ann.post("/api/projects", json=PROJECT | {field: value})

    assert response.status_code == 422
    assert [error["loc"][-1] for error in response.json()["detail"]] == [field]
