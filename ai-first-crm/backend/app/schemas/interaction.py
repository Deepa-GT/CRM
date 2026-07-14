"""Interaction schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class ProductItem(BaseModel):
    """Product discussed in an interaction."""

    product_name: str = Field(..., min_length=1, max_length=255)
    quantity: int = Field(default=1, ge=0)
    notes: str | None = None


class InteractionCreate(BaseModel):
    """Create interaction request."""

    doctor_id: int
    hospital: str = Field(..., min_length=2, max_length=255)
    specialization: str = Field(..., min_length=2, max_length=255)
    visit_date: date
    visit_type: str = "detail"
    products_discussed: list[ProductItem] = []
    samples_given: str | None = None
    discussion: str | None = None
    summary: str | None = None
    outcome: str = "pending"
    sentiment: str = "neutral"
    action_items: str | None = None
    follow_up_date: date | None = None
    ai_generated: bool = False


class InteractionUpdate(BaseModel):
    """Update interaction request."""

    doctor_id: int | None = None
    hospital: str | None = None
    specialization: str | None = None
    visit_date: date | None = None
    visit_type: str | None = None
    products_discussed: list[ProductItem] | None = None
    samples_given: str | None = None
    discussion: str | None = None
    summary: str | None = None
    outcome: str | None = None
    sentiment: str | None = None
    action_items: str | None = None
    follow_up_date: date | None = None


class ProductResponse(BaseModel):
    """Product response."""

    id: int
    product_name: str
    quantity: int
    notes: str | None

    model_config = {"from_attributes": True}


class InteractionResponse(BaseModel):
    """Interaction response."""

    id: int
    user_id: int
    doctor_id: int
    doctor_name: str = ""
    hospital: str
    specialization: str
    visit_date: date
    visit_type: str
    discussion: str | None
    summary: str | None
    outcome: str
    sentiment: str
    samples_given: str | None
    action_items: str | None
    follow_up_date: date | None
    ai_generated: bool
    products: list[ProductResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SummaryRequest(BaseModel):
    """Request to generate interaction summary."""

    discussion: str = Field(..., min_length=10)
    doctor_name: str | None = None
    products: list[str] = []
