from fastapi.testclient import TestClient

from app.models import Role
from tests.conftest import PROJECT, QUOTE, LoginAs, post_quote


def _post_project(owner: TestClient) -> int:
    return int(owner.post("/api/projects", json=PROJECT).json()["id"])


def _accept(owner: TestClient, project_id: int, quote_id: int) -> tuple[int, dict[str, str]]:
    response = owner.post(f"/api/projects/{project_id}/quotes/{quote_id}/accept")
    return response.status_code, response.json()


def test_accept_closes_project_and_declines_others(login_as: LoginAs) -> None:
    owner = login_as(Role.HOMEOWNER, "owner@x.com")
    project_id = _post_project(owner)
    installer1 = login_as(Role.INSTALLER, "installer1@x.com")
    installer2 = login_as(Role.INSTALLER, "installer2@x.com")
    a1 = post_quote(installer1, project_id)["id"]
    a2 = post_quote(installer1, project_id)["id"]
    b1 = post_quote(installer2, project_id)["id"]
    b2 = post_quote(installer2, project_id)["id"]
    installer2.post(f"/api/quotes/{b2}/withdraw")

    status_code, accepted = _accept(owner, project_id, a1)

    assert status_code == 200
    assert accepted["status"] == "accepted"
    all_quotes = installer1.get("/api/quotes").json() + installer2.get("/api/quotes").json()
    statuses = {quote["id"]: quote["status"] for quote in all_quotes}
    assert statuses == {a1: "accepted", a2: "declined", b1: "declined", b2: "withdrawn"}
    assert owner.get(f"/api/projects/{project_id}").json()["status"] == "closed"

    # Closed: no new quotes, no second winner.
    late = installer2.post(f"/api/marketplace/projects/{project_id}/quotes", json=QUOTE)
    assert (late.status_code, late.json()) == (409, {"detail": "Project is closed"})
    assert _accept(owner, project_id, b1) == (409, {"detail": "Project is closed"})


def test_winner_sees_address_loser_does_not(login_as: LoginAs) -> None:
    owner = login_as(Role.HOMEOWNER, "owner@x.com")
    project_id = _post_project(owner)
    winner = login_as(Role.INSTALLER, "installer1@x.com")
    loser = login_as(Role.INSTALLER, "installer2@x.com")
    winning_id = post_quote(winner, project_id)["id"]
    post_quote(loser, project_id)
    _accept(owner, project_id, winning_id)
    url = f"/api/marketplace/projects/{project_id}"

    assert winner.get(url).json()["streetAddress"] == PROJECT["streetAddress"]
    assert winner.get("/api/quotes").json()[0]["project"]["streetAddress"] == "1 Main St"
    assert "streetAddress" not in loser.get(url).json()
    assert "streetAddress" not in loser.get("/api/quotes").json()[0]["project"]

    # An installer who never quoted can't see the closed project at all.
    stranger = login_as(Role.INSTALLER, "installer3@x.com")
    assert stranger.get(url).status_code == 404


def test_accept_withdrawn_quote_is_409(login_as: LoginAs) -> None:
    owner = login_as(Role.HOMEOWNER, "owner@x.com")
    project_id = _post_project(owner)
    installer = login_as(Role.INSTALLER, "installer@x.com")
    quote_id = post_quote(installer, project_id)["id"]
    installer.post(f"/api/quotes/{quote_id}/withdraw")

    assert _accept(owner, project_id, quote_id) == (409, {"detail": "Quote is no longer pending"})
    assert owner.get(f"/api/projects/{project_id}").json()["status"] == "open"


def test_sort_orders_with_stable_ties(login_as: LoginAs) -> None:
    owner = login_as(Role.HOMEOWNER, "owner@x.com")
    project_id = _post_project(owner)
    installer = login_as(Role.INSTALLER, "installer@x.com")
    # $2.80, $2.80 and $2.50 per watt; the first two tie, the oldest comes first.
    first = post_quote(installer, project_id, warrantyYears=25)["id"]
    second = post_quote(installer, project_id, warrantyYears=20)["id"]
    cheapest = post_quote(
        installer, project_id, totalPrice="10000.00", systemSizeKw="4.00", warrantyYears=30
    )["id"]
    withdrawn = post_quote(installer, project_id)["id"]
    installer.post(f"/api/quotes/{withdrawn}/withdraw")

    def ids(query: str) -> list[int]:
        return [
            quote["id"] for quote in owner.get(f"/api/projects/{project_id}/quotes?{query}").json()
        ]

    assert ids("sort=pricePerWatt") == [cheapest, first, second]  # asc is the default
    assert ids("sort=pricePerWatt&order=desc") == [first, second, cheapest]
    assert ids("sort=totalPrice&order=asc") == [cheapest, first, second]
    assert ids("sort=warranty&order=desc") == [cheapest, first, second]
    assert owner.get(f"/api/projects/{project_id}/quotes?sort=size").status_code == 422


def test_accept_requires_own_project_and_its_quote(login_as: LoginAs) -> None:
    owner1 = login_as(Role.HOMEOWNER, "owner1@x.com")
    project_id = _post_project(owner1)
    other_project_id = _post_project(owner1)
    installer = login_as(Role.INSTALLER, "installer@x.com")
    quote_id = post_quote(installer, project_id)["id"]
    owner2 = login_as(Role.HOMEOWNER, "owner2@x.com")

    assert _accept(owner2, project_id, quote_id) == (404, {"detail": "Project not found"})
    assert owner2.get(f"/api/projects/{project_id}/quotes?sort=warranty").status_code == 404
    # The quote exists, but belongs to a different project of the same owner.
    assert _accept(owner1, other_project_id, quote_id) == (404, {"detail": "Quote not found"})
