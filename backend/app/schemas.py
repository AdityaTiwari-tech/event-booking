from pydantic import BaseModel, EmailStr, Field


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str
from datetime import datetime, timezone
from pydantic import AwareDatetime, ConfigDict, field_validator


class EventIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    venue: str = Field(min_length=1)
    category: str = Field(min_length=1)
    starts_at: AwareDatetime
    price: int = Field(ge=0)
    seats_available: int = Field(ge=0, strict=True)

    @field_validator("starts_at")
    @classmethod
    def to_utc(cls, value):
        return value.astimezone(timezone.utc).replace(tzinfo=None)


class EventOut(BaseModel):
    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: int
    seats_available: int

    @field_validator("starts_at")
    @classmethod
    def mark_utc(cls, value):
        return value.replace(tzinfo=timezone.utc)
class SeatsIn(BaseModel):
    seats: int = Field(ge=1, strict=True)
class TicketsIn(BaseModel):
    tickets: int = Field(ge=1, strict=True)


class BookingOut(BaseModel):
    id: int
    tickets: int
    total_price: int
    status: str
    booked_at: datetime
    event: EventOut

    @field_validator("booked_at")
    @classmethod
    def mark_utc(cls, value):
        return value.replace(tzinfo=timezone.utc)