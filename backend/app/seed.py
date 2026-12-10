"""Wipe the database and load demo data: `make seed`. Safe to run again.

Everything goes through the services, so the demo data obeys the same rules as the app.
"""

from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Project, Quote, Role, RoofType, User
from app.schemas import ProjectCreate, QuoteCreate
from app.services import projects, quotes, users

PASSWORD = "demo1234"


def seed(db: Session) -> None:
    db.execute(text("TRUNCATE users, projects, quotes, user_sessions RESTART IDENTITY CASCADE"))
    db.commit()

    homeowner = _register(db, "homeowner@demo.com", "Hannah Homeowner", Role.HOMEOWNER)
    installer = _register(db, "installer@demo.com", "Sunny Solar Co.", Role.INSTALLER)
    installer2 = _register(db, "installer2@demo.com", "Bright Roofs Inc.", Role.INSTALLER)

    # Open, with competing quotes: compare, sort and accept one.
    open_project = _create_project(db, homeowner, "12 Market St", "94103", "CA", "180.00")
    _create_quote(db, installer, open_project, "7.50", "21000.00", 25, "Can start next month")
    _create_quote(db, installer, open_project, "9.00", "24300.00", 25, "Bigger system, same panels")
    _create_quote(db, installer2, open_project, "8.00", "20000.00", 20, None)

    # Closed: shows every status. The installer won, so they see the street address.
    closed_project = _create_project(db, homeowner, "500 Congress Ave", "73301", "TX", "220.00")
    won = _create_quote(db, installer, closed_project, "10.00", "26000.00", 25, None)
    _create_quote(db, installer, closed_project, "12.00", "32400.00", 25, "Alternative: larger")
    withdrawn = _create_quote(db, installer, closed_project, "6.00", "18000.00", 20, None)
    _create_quote(db, installer2, closed_project, "10.00", "28000.00", 30, None)
    quotes.withdraw_quote(db, installer, withdrawn.id)
    quotes.accept_quote(db, homeowner, closed_project.id, won.id)

    # More open projects, so installers can filter by state.
    _create_project(db, homeowner, "88 Broadway", "10001", "NY", "140.00")
    _create_project(db, homeowner, "7 Larimer St", "80202", "CO", "160.00")


def _register(db: Session, email: str, name: str, role: Role) -> User:
    user, _token = users.register(db, email, PASSWORD, name, role)
    return user


def _create_project(
    db: Session, owner: User, street_address: str, zip_code: str, state: str, monthly_bill: str
) -> Project:
    data = ProjectCreate.model_validate(
        {
            "street_address": street_address,
            "zip_code": zip_code,
            "state": state,
            "monthly_bill": Decimal(monthly_bill),
            "roof_type": RoofType.ASPHALT_SHINGLE,
        }
    )
    return projects.create_project(db, owner, data)


def _create_quote(
    db: Session,
    installer: User,
    project: Project,
    system_size_kw: str,
    total_price: str,
    warranty_years: int,
    message: str | None,
) -> Quote:
    data = QuoteCreate(
        system_size_kw=Decimal(system_size_kw),
        total_price=Decimal(total_price),
        panel_manufacturer="REC",
        panel_count=int(Decimal(system_size_kw) * 1000 / 400),  # 400 W panels
        warranty_years=warranty_years,
        annual_production_kwh=int(Decimal(system_size_kw) * 1400),
        message=message,
    )
    return quotes.create_quote(db, installer, project.id, data)


if __name__ == "__main__":
    with SessionLocal() as session:
        seed(session)
    print("Seeded. Log in as homeowner@demo.com, installer@demo.com or installer2@demo.com,")
    print(f"password {PASSWORD}.")
