"""Doctor schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class DoctorCreate(BaseModel):
    """Create doctor request."""

    name: str = Field(..., min_length=2, max_length=255)
    hospital: str = Field(..., min_length=2, max_length=255)
    specialization: str = Field(..., min_length=2, max_length=255)
    email: str | None = None
    phone: str | None = None
    address: str | None = None
    notes: str | None = None


class DoctorUpdate(BaseModel):
    """Update doctor request."""

    name: str | None = Field(None, min_length=2, max_length=255)
    hospital: str | None = Field(None, min_length=2, max_length=255)
    specialization: str | None = Field(None, min_length=2, max_length=255)
    email: str | None = None
    phone: str | None = None
    address: str | None = None
    notes: str | None = None


class DoctorResponse(BaseModel):
    """Doctor response."""

    id: int
    name: str
    hospital: str
    specialization: str
    email: str | None
    phone: str | None
    address: str | None
    notes: str | None
    created_by: int
    created_at: datetime
    updated_at: datetime
    interaction_count: int = 0

    model_config = {"from_attributes": True}
