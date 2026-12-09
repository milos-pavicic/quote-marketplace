from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel

from app.models import ProjectStatus, Role, RoofType


class ApiModel(BaseModel):
    """camelCase in JSON, snake_case in Python."""

    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_name=True, validate_by_alias=True
    )


class RegisterRequest(ApiModel):
    email: EmailStr
    password: str = Field(min_length=8)
    name: str = Field(min_length=1, max_length=120)
    role: Role


class LoginRequest(ApiModel):
    email: str
    password: str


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
