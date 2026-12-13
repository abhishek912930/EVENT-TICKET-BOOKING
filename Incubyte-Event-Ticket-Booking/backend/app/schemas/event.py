from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Literal

Category = Literal["concert", "conference", "sports", "theatre"]


class EventCreate(BaseModel):
    event_code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=180)
    venue: str = Field(min_length=2, max_length=180)
    category: Category
    starts_at: datetime
    ticket_price: float = Field(gt=0)
    seats_available: int = Field(strict=True, ge=0)

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, value: object) -> object:
        return value.lower() if isinstance(value, str) else value

    @field_validator("event_code", "name", "venue")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("value cannot be blank")
        return value


class EventUpdate(BaseModel):
    event_code: str | None = Field(default=None, min_length=2, max_length=40)
    name: str | None = Field(default=None, min_length=2, max_length=180)
    venue: str | None = Field(default=None, min_length=2, max_length=180)
    category: Category | None = None
    starts_at: datetime | None = None
    ticket_price: float | None = Field(default=None, gt=0)
    seats_available: int | None = Field(default=None, strict=True, ge=0)

    @field_validator("event_code", "name", "venue")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("value cannot be blank")
        return value

    @field_validator("category", mode="before")
    @classmethod
    def normalize_update_category(cls, value: object) -> object:
        return value.lower() if isinstance(value, str) else value


class EventOut(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int
    model_config = ConfigDict(from_attributes=True)


class AddSeatsRequest(BaseModel):
    seats: int = Field(strict=True, ge=1)
