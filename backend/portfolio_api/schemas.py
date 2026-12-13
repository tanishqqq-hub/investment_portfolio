from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SignupRequest(RequestModel):
    name: str = Field(min_length=2, max_length=60)
    email: str = Field(
        min_length=3,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=12, max_length=128)
    age: int = Field(ge=18, le=100)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class LoginRequest(RequestModel):
    email: str = Field(
        min_length=3,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class PortfolioRequest(RequestModel):
    age: int = Field(ge=18, le=100)
    risk_level: Literal["low", "medium", "high"]
    investment_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    investment_type: Literal["monthly", "lumpsum"]
    duration_years: int = Field(ge=1, le=100)
    liquidity_need: Literal["low", "medium", "high"]
    existing_investment: Literal["gold", "equity", "debt", "crypto", "none"]


class PortfolioItem(BaseModel):
    asset_name: str
    asset_type: str
    allocation_pct: Decimal = Field(ge=0, le=100, decimal_places=2)

    @field_serializer("allocation_pct", when_used="json")
    def serialize_allocation_pct(self, value: Decimal) -> float:
        return float(value)


class PortfolioResponse(BaseModel):
    profile_id: int
    portfolio: list[PortfolioItem]


class TokenResponse(BaseModel):
    accessToken: str
    tokenType: Literal["bearer"] = "bearer"
    expiresIn: int


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
