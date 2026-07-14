"""Chat and LangGraph schemas."""

from datetime import date
from typing import Any

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single chat message."""

    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str = Field(..., min_length=1)


class ChatRequest(BaseModel):
    """Chat API request."""

    message: str = Field(..., min_length=1, max_length=5000)
    session_id: str | None = None


class ExtractedInteractionData(BaseModel):
    """Structured data extracted from natural language."""

    doctor_name: str | None = None
    hospital: str | None = None
    specialization: str | None = None
    visit_date: date | None = None
    visit_type: str | None = None
    products: list[str] = []
    samples_given: str | None = None
    summary: str | None = None
    discussion: str | None = None
    sentiment: str | None = None
    outcome: str | None = None
    action_items: list[str] = []
    follow_up_date: date | None = None
    follow_up_notes: str | None = None


class ChatResponse(BaseModel):
    """Chat API response."""

    session_id: str
    message: str
    extracted_data: ExtractedInteractionData | None = None
    tool_used: str | None = None
    interaction_id: int | None = None
    metadata: dict[str, Any] = {}


class LangGraphRunRequest(BaseModel):
    """Direct LangGraph workflow run request."""

    message: str = Field(..., min_length=1, max_length=5000)
    session_id: str | None = None
    context: dict[str, Any] = {}


class LangGraphRunResponse(BaseModel):
    """LangGraph workflow response."""

    session_id: str
    intent: str
    tool_used: str | None
    response: str
    extracted_data: dict[str, Any] = {}
    metadata: dict[str, Any] = {}
