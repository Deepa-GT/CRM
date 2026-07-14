"""Interaction and related product models."""

import enum
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class VisitType(str, enum.Enum):
    """Type of HCP visit."""

    DETAIL = "detail"
    SAMPLE_DROP = "sample_drop"
    FOLLOW_UP = "follow_up"
    MEETING = "meeting"
    CONFERENCE = "conference"
    OTHER = "other"


class Sentiment(str, enum.Enum):
    """Interaction sentiment classification."""

    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    MIXED = "mixed"


class Outcome(str, enum.Enum):
    """Interaction outcome classification."""

    SUCCESSFUL = "successful"
    PARTIAL = "partial"
    UNSUCCESSFUL = "unsuccessful"
    PENDING = "pending"


class Interaction(Base):
    """HCP interaction log entry."""

    __tablename__ = "interactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id"), nullable=False, index=True)
    hospital: Mapped[str] = mapped_column(String(255), nullable=False)
    specialization: Mapped[str] = mapped_column(String(255), nullable=False)
    visit_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    visit_type: Mapped[VisitType] = mapped_column(Enum(VisitType), default=VisitType.DETAIL, nullable=False)
    discussion: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    outcome: Mapped[Outcome] = mapped_column(Enum(Outcome), default=Outcome.PENDING, nullable=False)
    sentiment: Mapped[Sentiment] = mapped_column(Enum(Sentiment), default=Sentiment.NEUTRAL, nullable=False)
    samples_given: Mapped[str | None] = mapped_column(Text, nullable=True)
    action_items: Mapped[str | None] = mapped_column(Text, nullable=True)
    follow_up_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    ai_generated: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="interactions")
    doctor: Mapped["Doctor"] = relationship("Doctor", back_populates="interactions")
    products: Mapped[list["InteractionProduct"]] = relationship(
        "InteractionProduct", back_populates="interaction", cascade="all, delete-orphan"
    )
    followups: Mapped[list["FollowUp"]] = relationship("FollowUp", back_populates="interaction")


class InteractionProduct(Base):
    """Products discussed during an interaction."""

    __tablename__ = "interaction_products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    interaction_id: Mapped[int] = mapped_column(ForeignKey("interactions.id"), nullable=False, index=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    interaction: Mapped["Interaction"] = relationship("Interaction", back_populates="products")
