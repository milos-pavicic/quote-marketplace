"""The database itself rejects bad data: the models do no validation, so every rejection here
comes from a Postgres constraint."""

from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Project, Quote, QuoteStatus, Role, RoofType, User
from tests.conftest import TestSessionLocal


def _open_project(db: Session) -> Project:
    owner = User(email="owner@test.com", password_hash="x", name="Owner", role=Role.HOMEOWNER)
    project = Project(
        owner=owner,
        street_address="1 Main St",
        zip_code="94103",
        state="CA",
        monthly_bill=Decimal("150.00"),
        roof_type=RoofType.ASPHALT_SHINGLE,
    )
    db.add(project)
    db.flush()
    return project


def _prepare_quote(project: Project, installer: User, **overrides: Any) -> Quote:
    """A valid quote; overrides break one field at a time."""
    fields: dict[str, Any] = {
        "system_size_kw": Decimal("7.50"),
        "total_price": Decimal("21000.00"),
        "panel_manufacturer": "REC",
        "panel_count": 18,
        "warranty_years": 25,
        "annual_production_kwh": 9800,
    }
    return Quote(project=project, installer=installer, **(fields | overrides))


def _prepare_installer() -> User:
    return User(email="installer@test.com", password_hash="x", name="Sun Co", role=Role.INSTALLER)


@pytest.mark.parametrize(
    ("field", "bad_value", "constraint"),
    [
        ("system_size_kw", Decimal("0"), "quote_system_size_positive"),
        ("total_price", Decimal("-1"), "quote_total_price_positive"),
    ],
)
def test_db_rejects_non_positive_quote_values(
    field: str, bad_value: Decimal, constraint: str
) -> None:
    with TestSessionLocal() as db:
        db.add(_prepare_quote(_open_project(db), _prepare_installer(), **{field: bad_value}))

        with pytest.raises(IntegrityError) as error:
            db.flush()

        assert error.value.orig.diag.constraint_name == constraint  # type: ignore[union-attr]


def test_db_rejects_second_accepted_quote() -> None:
    with TestSessionLocal() as db:
        project, installer = _open_project(db), _prepare_installer()
        db.add(_prepare_quote(project, installer, status=QuoteStatus.ACCEPTED))
        db.flush()

        db.add(_prepare_quote(project, installer, status=QuoteStatus.ACCEPTED))
        with pytest.raises(IntegrityError) as error:
            db.flush()

        constraint = error.value.orig.diag.constraint_name  # type: ignore[union-attr]
        assert constraint == "one_winner_per_project"
