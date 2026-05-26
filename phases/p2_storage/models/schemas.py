from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

BudgetTier = Literal["low", "medium", "high"]


class RawHfRow(BaseModel):
    """Subset of Hugging Face Zomato dataset columns."""

    name: str
    location: str
    cuisines: str
    rate: str | None = None
    address: str | None = None
    url: str | None = None
    approx_cost: str | None = Field(default=None, alias="approx_cost(for two people)")

    model_config = {"populate_by_name": True, "extra": "ignore"}


class RestaurantRecord(BaseModel):
    """Cleaned restaurant row after ETL."""

    name: str
    location: str
    locality: str | None = None
    cuisines: list[str]
    rating: float
    cost_for_two: int | None = None
    budget_tier: BudgetTier | None = None
    address: str | None = None
    url: str | None = None
    source: str = "huggingface"

    @field_validator("name", "location")
    @classmethod
    def strip_required(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be empty")
        return cleaned


class RestaurantOut(BaseModel):
    id: int
    name: str
    location: str
    locality: str | None
    cuisines: list[str]
    rating: float | None
    cost_for_two: int | None
    budget_tier: BudgetTier | None
    address: str | None
    url: str | None
    source: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class EtlReport(BaseModel):
    raw_rows: int
    valid_rows: int
    dropped_rows: int
    duplicate_rows_removed: int
    drop_reasons: dict[str, int]
