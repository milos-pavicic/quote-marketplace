from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, computed_field
from pydantic.alias_generators import to_camel

from app.models import ProjectStatus, QuoteStatus, Role, RoofType
from app.services import pricing


class ApiModel(BaseModel):
    """camelCase in JSON, snake_case in Python. Text is trimmed, so "   " fails min_length."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        validate_by_alias=True,
        str_strip_whitespace=True,
    )


# Passwords are kept exactly as typed: a space can be part of one.
Password = Annotated[str, StringConstraints(strip_whitespace=False)]


class RegisterRequest(ApiModel):
    email: EmailStr
    password: Password = Field(min_length=8)
    name: str = Field(min_length=1, max_length=120)
    role: Role


class LoginRequest(ApiModel):
    email: str
    password: Password


class UserRead(ApiModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    role: Role


# The 50 states plus DC. A Literal, so OpenAPI lists them and the frontend gets the exact union.
UsState = Literal[
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "HI", "ID",
    "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO",
    "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA",
    "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
]  # fmt: skip


class ProjectCreate(ApiModel):
    street_address: str = Field(min_length=1, max_length=200)
    zip_code: str = Field(pattern=r"^\d{5}$")
    state: UsState
    monthly_bill: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    roof_type: RoofType
    note: str | None = Field(default=None, max_length=1000)


class ProjectPublic(ApiModel):
    """A project without its street address: what installers see."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    zip_code: str
    state: str
    monthly_bill: Decimal
    roof_type: RoofType
    note: str | None
    status: ProjectStatus
    created_at: datetime


class ProjectDetail(ProjectPublic):
    """The full project, address included: what the owner sees."""

    street_address: str


# Quote field rules, shared by create and update. Sizes match the database columns,
# so anything that passes here also fits there (a 422, never a database error).
SystemSizeKw = Annotated[Decimal, Field(gt=0, max_digits=6, decimal_places=2)]
TotalPrice = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
PanelManufacturer = Annotated[str, Field(min_length=1, max_length=100)]
PositiveInt = Annotated[int, Field(gt=0, le=2_147_483_647)]  # Postgres INTEGER
Message = Annotated[str | None, Field(max_length=1000)]


class QuoteCreate(ApiModel):
    system_size_kw: SystemSizeKw
    total_price: TotalPrice
    panel_manufacturer: PanelManufacturer
    panel_count: PositiveInt
    warranty_years: PositiveInt
    annual_production_kwh: PositiveInt
    message: Message = None


class QuoteUpdate(ApiModel):
    """Only the fields sent change. Leaving a field out keeps its value; sending null for
    a required field is a 422, because the types don't allow None. The None defaults are
    never validated, which is what makes "left out" possible (hence the type: ignores)."""

    system_size_kw: SystemSizeKw = None  # type: ignore[assignment]
    total_price: TotalPrice = None  # type: ignore[assignment]
    panel_manufacturer: PanelManufacturer = None  # type: ignore[assignment]
    panel_count: PositiveInt = None  # type: ignore[assignment]
    warranty_years: PositiveInt = None  # type: ignore[assignment]
    annual_production_kwh: PositiveInt = None  # type: ignore[assignment]
    message: Message = None


class QuoteRead(ApiModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    installer_name: str
    system_size_kw: Decimal
    total_price: Decimal
    panel_manufacturer: str
    panel_count: int
    warranty_years: int
    annual_production_kwh: int
    message: str | None
    status: QuoteStatus
    created_at: datetime

    @computed_field  # type: ignore[prop-decorator]
    @property
    def price_per_watt(self) -> Decimal:
        return pricing.calculate_price_per_watt(self.total_price, self.system_size_kw)


QuoteSort = Literal["installer", "systemSize", "totalPrice", "pricePerWatt", "warranty", "status"]
SortOrder = Literal["asc", "desc"]


class QuoteWithProject(QuoteRead):
    # Detail first: a project with an address is only ever built for the winner
    # (see redact_project_for_installer), and must not be cut down to Public.
    project: ProjectDetail | ProjectPublic
