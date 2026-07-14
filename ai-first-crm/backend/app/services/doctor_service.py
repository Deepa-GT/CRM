"""Doctor management service."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.doctor import Doctor
from app.models.interaction import Interaction
from app.schemas.doctor import DoctorCreate, DoctorUpdate
from app.utils.audit import log_audit
from app.utils.exceptions import NotFoundError


class DoctorService:
    """Handle doctor CRUD operations."""

    @staticmethod
    def list_doctors(
        db: Session,
        user_id: int,
        search: str | None = None,
        specialization: str | None = None,
        sort_by: str = "name",
        sort_order: str = "asc",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        """List doctors with filtering and pagination."""
        query = db.query(Doctor).filter(Doctor.created_by == user_id)

        if search:
            query = query.filter(
                (Doctor.name.ilike(f"%{search}%"))
                | (Doctor.hospital.ilike(f"%{search}%"))
            )
        if specialization:
            query = query.filter(Doctor.specialization.ilike(f"%{specialization}%"))

        total = query.count()

        sort_column = getattr(Doctor, sort_by, Doctor.name)
        if sort_order == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())

        doctors = query.offset((page - 1) * page_size).limit(page_size).all()

        results = []
        for doc in doctors:
            count = db.query(func.count(Interaction.id)).filter(Interaction.doctor_id == doc.id).scalar()
            results.append({
                "id": doc.id,
                "name": doc.name,
                "hospital": doc.hospital,
                "specialization": doc.specialization,
                "email": doc.email,
                "phone": doc.phone,
                "address": doc.address,
                "notes": doc.notes,
                "created_by": doc.created_by,
                "created_at": doc.created_at,
                "updated_at": doc.updated_at,
                "interaction_count": count or 0,
            })

        return results, total

    @staticmethod
    def get_doctor(db: Session, doctor_id: int, user_id: int) -> Doctor:
        """Get a single doctor by ID."""
        doctor = db.query(Doctor).filter(Doctor.id == doctor_id, Doctor.created_by == user_id).first()
        if not doctor:
            raise NotFoundError("Doctor not found")
        return doctor

    @staticmethod
    def create_doctor(db: Session, data: DoctorCreate, user_id: int) -> Doctor:
        """Create a new doctor."""
        doctor = Doctor(**data.model_dump(), created_by=user_id)
        db.add(doctor)
        db.commit()
        db.refresh(doctor)
        log_audit(db, "create", "doctor", user_id=user_id, entity_id=doctor.id)
        return doctor

    @staticmethod
    def update_doctor(db: Session, doctor_id: int, data: DoctorUpdate, user_id: int) -> Doctor:
        """Update an existing doctor."""
        doctor = DoctorService.get_doctor(db, doctor_id, user_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(doctor, field, value)
        db.commit()
        db.refresh(doctor)
        log_audit(db, "update", "doctor", user_id=user_id, entity_id=doctor.id)
        return doctor

    @staticmethod
    def delete_doctor(db: Session, doctor_id: int, user_id: int) -> None:
        """Delete a doctor."""
        doctor = DoctorService.get_doctor(db, doctor_id, user_id)
        db.delete(doctor)
        db.commit()
        log_audit(db, "delete", "doctor", user_id=user_id, entity_id=doctor_id)
