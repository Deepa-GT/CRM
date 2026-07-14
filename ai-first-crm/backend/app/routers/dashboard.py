"""Dashboard and analytics routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.dashboard import AnalyticsResponse, DashboardResponse
from app.services.dashboard_service import DashboardService
from app.services.interaction_service import InteractionService

router = APIRouter(tags=["Dashboard"])


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard overview with stats, recent activity, and AI suggestions."""
    return DashboardService.get_dashboard(db, current_user.id)


@router.get("/followups", response_model=list)
def get_followups(
    status: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get follow-up tasks."""
    return DashboardService.get_followups(db, current_user.id, status)


@router.get("/analytics", response_model=AnalyticsResponse)
def get_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get detailed analytics data."""
    return DashboardService.get_analytics(db, current_user.id)


@router.get("/history", response_model=dict)
def get_history(
    doctor_id: int | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get interaction history timeline."""
    items, total = InteractionService.list_interactions(
        db, current_user.id, doctor_id=doctor_id, page=page, page_size=page_size
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}
