"""Doctor management routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.doctor import DoctorCreate, DoctorResponse, DoctorUpdate
from app.services.doctor_service import DoctorService

router = APIRouter(prefix="/doctors", tags=["Doctors"])


@router.get("", response_model=dict)
def list_doctors(
    search: str | None = Query(None),
    specialization: str | None = Query(None),
    sort_by: str = Query("name"),
    sort_order: str = Query("asc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all doctors with search, sort, and pagination."""
    doctors, total = DoctorService.list_doctors(
        db, current_user.id, search, specialization, sort_by, sort_order, page, page_size
    )
    return {"items": doctors, "total": total, "page": page, "page_size": page_size}


@router.post("", response_model=DoctorResponse, status_code=201)
def create_doctor(
    data: DoctorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new doctor record."""
    doctor = DoctorService.create_doctor(db, data, current_user.id)
    return {**doctor.__dict__, "interaction_count": 0}


@router.get("/{doctor_id}", response_model=DoctorResponse)
def get_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a doctor by ID."""
    doctor = DoctorService.get_doctor(db, doctor_id, current_user.id)
    return {**doctor.__dict__, "interaction_count": 0}


@router.put("/{doctor_id}", response_model=DoctorResponse)
def update_doctor(
    doctor_id: int,
    data: DoctorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a doctor record."""
    doctor = DoctorService.update_doctor(db, doctor_id, data, current_user.id)
    return {**doctor.__dict__, "interaction_count": 0}


@router.delete("/{doctor_id}", status_code=204)
def delete_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a doctor record."""
    DoctorService.delete_doctor(db, doctor_id, current_user.id)
