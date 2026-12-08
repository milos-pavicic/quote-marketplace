from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Role(StrEnum):
    HOMEOWNER = "homeowner"
    INSTALLER = "installer"


class RoofType(StrEnum):
    ASPHALT_SHINGLE = "asphalt_shingle"
    METAL = "metal"
    TILE = "tile"
    FLAT = "flat"


class ProjectStatus(StrEnum):
    OPEN = "open"
    CLOSED = "closed"


class QuoteStatus(StrEnum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    WITHDRAWN = "withdrawn"


def _enum_column(enum: type[StrEnum], constraint: str) -> Enum:
    """A VARCHAR holding the enum's lowercase values, guarded by a named CHECK constraint."""
    return Enum(
        enum,
        native_enum=False,
        create_constraint=True,
        name=constraint,
        length=20,
        values_callable=lambda members: [member.value for member in members],
    )


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    name: Mapped[str] = mapped_column(String(120))
    role: Mapped[Role] = mapped_column(_enum_column(Role, "user_role_valid"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint(r"zip_code ~ '^\d{5}$'", name="project_zip_code_format"),
        CheckConstraint("state ~ '^[A-Z]{2}$'", name="project_state_format"),
        CheckConstraint("monthly_bill > 0", name="project_monthly_bill_positive"),
        Index("projects_status_state", "status", "state"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    street_address: Mapped[str] = mapped_column(String(200))
    zip_code: Mapped[str] = mapped_column(String(5))
    state: Mapped[str] = mapped_column(String(2))
    monthly_bill: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    roof_type: Mapped[RoofType] = mapped_column(_enum_column(RoofType, "project_roof_type_valid"))
    note: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ProjectStatus] = mapped_column(
        _enum_column(ProjectStatus, "project_status_valid"), server_default=ProjectStatus.OPEN
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    owner: Mapped[User] = relationship()
    quotes: Mapped[list["Quote"]] = relationship(back_populates="project")


class Quote(Base):
    __tablename__ = "quotes"
    __table_args__ = (
        CheckConstraint("system_size_kw > 0", name="quote_system_size_positive"),
        CheckConstraint("total_price > 0", name="quote_total_price_positive"),
        CheckConstraint("panel_manufacturer <> ''", name="quote_panel_manufacturer_not_empty"),
        CheckConstraint("panel_count > 0", name="quote_panel_count_positive"),
        CheckConstraint("warranty_years > 0", name="quote_warranty_years_positive"),
        CheckConstraint("annual_production_kwh > 0", name="quote_annual_production_positive"),
        # One winner: at most one accepted quote per project, whatever the app does.
        Index(
            "one_winner_per_project",
            "project_id",
            unique=True,
            postgresql_where="status = 'accepted'",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), index=True)
    installer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    system_size_kw: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    panel_manufacturer: Mapped[str] = mapped_column(String(100))
    panel_count: Mapped[int]
    warranty_years: Mapped[int]
    annual_production_kwh: Mapped[int]
    message: Mapped[str | None] = mapped_column(Text)
    status: Mapped[QuoteStatus] = mapped_column(
        _enum_column(QuoteStatus, "quote_status_valid"), server_default=QuoteStatus.PENDING
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    project: Mapped[Project] = relationship(back_populates="quotes")
    installer: Mapped[User] = relationship()

    @property
    def installer_name(self) -> str:
        return self.installer.name


class UserSession(Base):
    __tablename__ = "user_sessions"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
