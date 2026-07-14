"""Dashboard and analytics schemas."""

from datetime import date, datetime

from pydantic import BaseModel


class StatCard(BaseModel):
    """Dashboard statistic card."""

    label: str
    value: int | float | str
    change: float | None = None
    trend: str | None = None


class DashboardResponse(BaseModel):
    """Dashboard data response."""

    stats: list[StatCard]
    recent_interactions: list[dict]
    todays_visits: list[dict]
    upcoming_followups: list[dict]
    ai_suggestions: list[str]
    chart_data: dict


class FollowUpResponse(BaseModel):
    """Follow-up response."""

    id: int
    interaction_id: int | None
    doctor_id: int
    doctor_name: str = ""
    user_id: int
    scheduled_date: date
    status: str
    notes: str | None
    ai_recommendation: str | None
    priority: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalyticsResponse(BaseModel):
    """Analytics data response."""

    total_interactions: int
    total_doctors: int
    sentiment_breakdown: dict[str, int]
    visit_type_breakdown: dict[str, int]
    monthly_interactions: list[dict]
    top_products: list[dict]
    top_doctors: list[dict]
