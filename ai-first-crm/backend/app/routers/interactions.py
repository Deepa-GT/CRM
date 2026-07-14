"""Interaction management routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.interaction import InteractionCreate, InteractionResponse, InteractionUpdate, SummaryRequest
from app.services.interaction_service import InteractionService

router = APIRouter(prefix="/interactions", tags=["Interactions"])


@router.get("", response_model=dict)
def list_interactions(
    doctor_id: int | None = Query(None),
    sentiment: str | None = Query(None),
    visit_type: str | None = Query(None),
    sort_by: str = Query("visit_date"),
    sort_order: str = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List interactions with filtering and pagination."""
    items, total = InteractionService.list_interactions(
        db, current_user.id, doctor_id, sentiment, visit_type, sort_by, sort_order, page, page_size
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("", response_model=InteractionResponse, status_code=201)
def create_interaction(
    data: InteractionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new interaction log."""
    return InteractionService.create_interaction(db, data, current_user.id)


@router.get("/{interaction_id}", response_model=InteractionResponse)
def get_interaction(
    interaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get an interaction by ID."""
    return InteractionService.get_interaction(db, interaction_id, current_user.id)


@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction(
    interaction_id: int,
    data: InteractionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing interaction."""
    return InteractionService.update_interaction(db, interaction_id, data, current_user.id)


@router.delete("/{interaction_id}", status_code=204)
def delete_interaction(
    interaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an interaction."""
    InteractionService.delete_interaction(db, interaction_id, current_user.id)


@router.post("/summary/generate", response_model=dict)
def generate_summary(
    data: SummaryRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate AI summary from discussion text."""
    return InteractionService.generate_summary(data)
