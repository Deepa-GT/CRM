"""Interaction management service."""

from sqlalchemy.orm import Session, joinedload

from app.langgraph.prompts import CRM_SUMMARIZATION_PROMPT
from app.models.followup import FollowUp, FollowUpStatus
from app.models.interaction import Interaction, InteractionProduct, Outcome, Sentiment, VisitType
from app.schemas.interaction import InteractionCreate, InteractionUpdate, SummaryRequest
from app.services.llm_service import llm_service
from app.utils.audit import log_audit
from app.utils.exceptions import NotFoundError


class InteractionService:
    """Handle interaction CRUD and AI summary generation."""

    @staticmethod
    def _to_response(interaction: Interaction) -> dict:
        """Convert interaction model to response dict."""
        return {
            "id": interaction.id,
            "user_id": interaction.user_id,
            "doctor_id": interaction.doctor_id,
            "doctor_name": interaction.doctor.name if interaction.doctor else "",
            "hospital": interaction.hospital,
            "specialization": interaction.specialization,
            "visit_date": interaction.visit_date,
            "visit_type": interaction.visit_type.value,
            "discussion": interaction.discussion,
            "summary": interaction.summary,
            "outcome": interaction.outcome.value,
            "sentiment": interaction.sentiment.value,
            "samples_given": interaction.samples_given,
            "action_items": interaction.action_items,
            "follow_up_date": interaction.follow_up_date,
            "ai_generated": interaction.ai_generated,
            "products": [
                {"id": p.id, "product_name": p.product_name, "quantity": p.quantity, "notes": p.notes}
                for p in interaction.products
            ],
            "created_at": interaction.created_at,
            "updated_at": interaction.updated_at,
        }

    @staticmethod
    def list_interactions(
        db: Session,
        user_id: int,
        doctor_id: int | None = None,
        sentiment: str | None = None,
        visit_type: str | None = None,
        sort_by: str = "visit_date",
        sort_order: str = "desc",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        """List interactions with filtering and pagination."""
        query = (
            db.query(Interaction)
            .options(joinedload(Interaction.products), joinedload(Interaction.doctor))
            .filter(Interaction.user_id == user_id)
        )

        if doctor_id:
            query = query.filter(Interaction.doctor_id == doctor_id)
        if sentiment:
            query = query.filter(Interaction.sentiment == Sentiment(sentiment))
        if visit_type:
            query = query.filter(Interaction.visit_type == VisitType(visit_type))

        total = query.count()
        sort_column = getattr(Interaction, sort_by, Interaction.visit_date)
        query = query.order_by(sort_column.desc() if sort_order == "desc" else sort_column.asc())
        interactions = query.offset((page - 1) * page_size).limit(page_size).all()

        return [InteractionService._to_response(i) for i in interactions], total

    @staticmethod
    def get_interaction(db: Session, interaction_id: int, user_id: int) -> dict:
        """Get a single interaction."""
        interaction = (
            db.query(Interaction)
            .options(joinedload(Interaction.products), joinedload(Interaction.doctor))
            .filter(Interaction.id == interaction_id, Interaction.user_id == user_id)
            .first()
        )
        if not interaction:
            raise NotFoundError("Interaction not found")
        return InteractionService._to_response(interaction)

    @staticmethod
    def create_interaction(db: Session, data: InteractionCreate, user_id: int) -> dict:
        """Create a new interaction."""
        try:
            visit_type = VisitType(data.visit_type)
        except ValueError:
            visit_type = VisitType.DETAIL
        try:
            sentiment = Sentiment(data.sentiment)
        except ValueError:
            sentiment = Sentiment.NEUTRAL
        try:
            outcome = Outcome(data.outcome)
        except ValueError:
            outcome = Outcome.PENDING

        interaction = Interaction(
            user_id=user_id,
            doctor_id=data.doctor_id,
            hospital=data.hospital,
            specialization=data.specialization,
            visit_date=data.visit_date,
            visit_type=visit_type,
            discussion=data.discussion,
            summary=data.summary,
            outcome=outcome,
            sentiment=sentiment,
            samples_given=data.samples_given,
            action_items=data.action_items,
            follow_up_date=data.follow_up_date,
            ai_generated=data.ai_generated,
        )
        db.add(interaction)
        db.flush()

        for product in data.products_discussed:
            db.add(InteractionProduct(
                interaction_id=interaction.id,
                product_name=product.product_name,
                quantity=product.quantity,
                notes=product.notes,
            ))

        if data.follow_up_date:
            db.add(FollowUp(
                interaction_id=interaction.id,
                doctor_id=data.doctor_id,
                user_id=user_id,
                scheduled_date=data.follow_up_date,
                status=FollowUpStatus.PENDING,
                priority="medium",
            ))

        db.commit()
        db.refresh(interaction)
        log_audit(db, "create", "interaction", user_id=user_id, entity_id=interaction.id)
        return InteractionService.get_interaction(db, interaction.id, user_id)

    @staticmethod
    def update_interaction(db: Session, interaction_id: int, data: InteractionUpdate, user_id: int) -> dict:
        """Update an existing interaction."""
        interaction = (
            db.query(Interaction)
            .options(joinedload(Interaction.products), joinedload(Interaction.doctor))
            .filter(Interaction.id == interaction_id, Interaction.user_id == user_id)
            .first()
        )
        if not interaction:
            raise NotFoundError("Interaction not found")

        update_data = data.model_dump(exclude_unset=True)
        products = update_data.pop("products_discussed", None)

        for field, value in update_data.items():
            if field == "visit_type":
                value = VisitType(value)
            elif field == "sentiment":
                value = Sentiment(value)
            elif field == "outcome":
                value = Outcome(value)
            setattr(interaction, field, value)

        if products is not None:
            db.query(InteractionProduct).filter(InteractionProduct.interaction_id == interaction.id).delete()
            for product in products:
                db.add(InteractionProduct(
                    interaction_id=interaction.id,
                    product_name=product["product_name"],
                    quantity=product.get("quantity", 1),
                    notes=product.get("notes"),
                ))

        db.commit()
        log_audit(db, "update", "interaction", user_id=user_id, entity_id=interaction.id)
        return InteractionService.get_interaction(db, interaction.id, user_id)

    @staticmethod
    def delete_interaction(db: Session, interaction_id: int, user_id: int) -> None:
        """Delete an interaction."""
        interaction = db.query(Interaction).filter(
            Interaction.id == interaction_id, Interaction.user_id == user_id
        ).first()
        if not interaction:
            raise NotFoundError("Interaction not found")
        db.delete(interaction)
        db.commit()
        log_audit(db, "delete", "interaction", user_id=user_id, entity_id=interaction_id)

    @staticmethod
    def generate_summary(data: SummaryRequest) -> dict:
        """Generate AI summary for interaction discussion."""
        prompt = CRM_SUMMARIZATION_PROMPT.format(
            doctor_name=data.doctor_name or "Unknown",
            products=", ".join(data.products) if data.products else "None",
            discussion=data.discussion,
        )
        return llm_service.invoke_json(prompt)
