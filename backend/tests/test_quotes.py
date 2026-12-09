from itertools import count
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.models import Role
from tests.conftest import PROJECT, LoginAs

QUOTE = {
    "systemSizeKw": "7.50",
    "totalPrice": "21000.00",
    "panelManufacturer": "REC",
    "panelCount": 18,
    "warrantyYears": 25,
    "annualProductionKwh": 9800,
    "message": "Can start next month",
}


_owner_numbers = count(1)


def _collect_keys(data: Any) -> set[str]:
    """Every key anywhere in a JSON value, however deeply nested."""
    if isinstance(data, dict):
        return set(data) | {key for value in data.values() for key in _collect_keys(value)}
    if isinstance(data, list):
        return {key for item in data for key in _collect_keys(item)}
    return set()


def _post_project(login_as: LoginAs, **changes: str) -> int:
    """A new homeowner posts an open project; returns its id."""
    owner = login_as(Role.HOMEOWNER, f"owner{next(_owner_numbers)}@x.com")
    return int(owner.post("/api/projects", json=PROJECT | changes).json()["id"])


def _post_quote(installer: TestClient, project_id: int) -> dict[str, Any]:
    response = installer.post(f"/api/marketplace/projects/{project_id}/quotes", json=QUOTE)
    assert response.status_code == 201, response.text
    return dict(response.json())


def test_installer_never_sees_address_before_acceptance(login_as: LoginAs) -> None:
    project_id = _post_project(login_as)
    installer = login_as(Role.INSTALLER, "installer@x.com")
    _post_quote(installer, project_id)

    for url in [
        "/api/marketplace/projects",
        f"/api/marketplace/projects/{project_id}",
        "/api/quotes",
    ]:
        response = installer.get(url)
        assert response.status_code == 200, url
        keys = _collect_keys(response.json())
        assert "zipCode" in keys, url  # the project really is in the response...
        assert "streetAddress" not in keys, url  # ...just without its address


def test_quote_response(login_as: LoginAs) -> None:
    installer = login_as(Role.INSTALLER, "installer@x.com")

    quote = _post_quote(installer, _post_project(login_as))

    # $21,000 / 7,500 W, computed by the backend.
    assert quote["pricePerWatt"] == "2.80"
    assert quote["status"] == "pending"
    assert quote["installerName"] == "installer@x.com"
    assert quote["totalPrice"] == "21000.00"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("systemSizeKw", "0"),
        ("totalPrice", "-1"),
        ("systemSizeKw", "0.001"),  # too many decimals: a 422, not a database error
        ("panelCount", 0),
        ("annualProductionKwh", 3_000_000_000),  # too big for the database column
    ],
)
def test_quote_validation(login_as: LoginAs, field: str, value: str | int) -> None:
    installer = login_as(Role.INSTALLER, "installer@x.com")

    response = installer.post(
        f"/api/marketplace/projects/{_post_project(login_as)}/quotes", json=QUOTE | {field: value}
    )

    assert response.status_code == 422
    assert [error["loc"][-1] for error in response.json()["detail"]] == [field]


def test_patch_changes_only_sent_fields(login_as: LoginAs) -> None:
    installer = login_as(Role.INSTALLER, "installer@x.com")
    quote_id = _post_quote(installer, _post_project(login_as))["id"]
    url = f"/api/quotes/{quote_id}"

    # null can't erase a required field...
    assert installer.patch(url, json={"totalPrice": None}).status_code == 422

    # ...a sent field changes, the rest stay, and price per watt follows.
    updated = installer.patch(url, json={"totalPrice": "18000.00"}).json()
    assert updated["totalPrice"] == "18000.00"
    assert updated["systemSizeKw"] == "7.50"
    assert updated["pricePerWatt"] == "2.40"

    # The optional message can be cleared with null.
    assert installer.patch(url, json={"message": None}).json()["message"] is None


def test_quote_on_missing_project_is_404(login_as: LoginAs) -> None:
    installer = login_as(Role.INSTALLER, "installer@x.com")

    response = installer.post("/api/marketplace/projects/999/quotes", json=QUOTE)

    assert response.status_code == 404
    assert response.json() == {"detail": "Project not found"}


def test_installer_cannot_touch_other_installers_quote(login_as: LoginAs) -> None:
    installer1 = login_as(Role.INSTALLER, "installer1@x.com")
    quote_id = _post_quote(installer1, _post_project(login_as))["id"]
    installer2 = login_as(Role.INSTALLER, "installer2@x.com")

    edit = installer2.patch(f"/api/quotes/{quote_id}", json={"totalPrice": "1.00"})
    withdraw = installer2.post(f"/api/quotes/{quote_id}/withdraw")

    assert edit.status_code == withdraw.status_code == 404
    assert edit.json() == withdraw.json() == {"detail": "Quote not found"}
    assert installer2.get("/api/quotes").json() == []


def test_withdraw_then_edit_is_409(login_as: LoginAs) -> None:
    installer = login_as(Role.INSTALLER, "installer@x.com")
    quote_id = _post_quote(installer, _post_project(login_as))["id"]

    withdrawn = installer.post(f"/api/quotes/{quote_id}/withdraw")
    assert withdrawn.json()["status"] == "withdrawn"

    for response in [
        installer.patch(f"/api/quotes/{quote_id}", json={"totalPrice": "1.00"}),
        installer.post(f"/api/quotes/{quote_id}/withdraw"),
    ]:
        assert response.status_code == 409
        assert response.json() == {"detail": "Quote is no longer pending"}


def test_state_filter(login_as: LoginAs) -> None:
    ca_id = _post_project(login_as, state="CA")
    ny_id = _post_project(login_as, state="NY", zipCode="10001")
    installer = login_as(Role.INSTALLER, "installer@x.com")

    def get_ids(url: str) -> set[int]:
        return {project["id"] for project in installer.get(url).json()}

    assert get_ids("/api/marketplace/projects?state=CA") == {ca_id}
    assert get_ids("/api/marketplace/projects") == {ca_id, ny_id}
    assert installer.get("/api/marketplace/projects?state=XX").status_code == 422

    owner = login_as(Role.HOMEOWNER, "owner@x.com")
    assert owner.get("/api/marketplace/projects").status_code == 403
