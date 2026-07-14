"""LangGraph tool implementations for CRM operations."""

import json
import logging
from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session, joinedload

from app.langgraph.prompts import (
    DOCTOR_PROFILE_PROMPT,
    ENTITY_EXTRACTION_PROMPT,
    FOLLOW_UP_RECOMMENDATION_PROMPT,
    MEETING_SUMMARY_PROMPT,
    SALES_OPPORTUNITY_PROMPT,
)
from app.models.doctor import Doctor
from app.models.followup import FollowUp, FollowUpStatus
from app.models.interaction import Interaction, InteractionProduct, Outcome, Sentiment, VisitType
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)


def _parse_date(value: str | None) -> date | None:
    """Parse date string safely."""
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _find_or_create_doctor(db: Session, name: str, hospital: str, specialization: str, user_id: int) -> Doctor:
    """Find existing doctor or create new one."""
    doctor = (
        db.query(Doctor)
        .filter(Doctor.name.ilike(f"%{name}%"), Doctor.created_by == user_id)
        .first()
    )
    if not doctor:
        doctor = Doctor(
            name=name,
            hospital=hospital or "Unknown Hospital",
            specialization=specialization or "General",
            created_by=user_id,
        )
        db.add(doctor)
        db.flush()
    return doctor


def log_interaction_tool(db: Session, user_id: int, message: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Tool 1: Extract and log interaction from natural language."""
    today = date.today().isoformat()
    prompt = ENTITY_EXTRACTION_PROMPT.format(message=message, today=today)
    extracted = llm_service.invoke_json(prompt)

    doctor_name = extracted.get("doctor_name") or "Unknown Doctor"
    hospital = extracted.get("hospital") or "Unknown Hospital"
    specialization = extracted.get("specialization") or "General"

    doctor = _find_or_create_doctor(db, doctor_name, hospital, specialization, user_id)

    visit_date = _parse_date(extracted.get("visit_date")) or date.today()
    follow_up_date = _parse_date(extracted.get("follow_up_date"))

    sentiment_str = (extracted.get("sentiment") or "neutral").lower()
    try:
        sentiment = Sentiment(sentiment_str)
    except ValueError:
        sentiment = Sentiment.NEUTRAL

    outcome_str = (extracted.get("outcome") or "pending").lower()
    try:
        outcome = Outcome(outcome_str)
    except ValueError:
        outcome = Outcome.PENDING

    visit_type_str = (extracted.get("visit_type") or "detail").lower()
    try:
        visit_type = VisitType(visit_type_str)
    except ValueError:
        visit_type = VisitType.DETAIL

    action_items = extracted.get("action_items", [])
    if isinstance(action_items, list):
        action_items_str = "; ".join(action_items)
    else:
        action_items_str = str(action_items) if action_items else None

    interaction = Interaction(
        user_id=user_id,
        doctor_id=doctor.id,
        hospital=hospital,
        specialization=specialization,
        visit_date=visit_date,
        visit_type=visit_type,
        discussion=extracted.get("discussion"),
        summary=extracted.get("summary"),
        outcome=outcome,
        sentiment=sentiment,
        samples_given=extracted.get("samples_given"),
        action_items=action_items_str,
        follow_up_date=follow_up_date,
        ai_generated=True,
    )
    db.add(interaction)
    db.flush()

    products = extracted.get("products", [])
    for product_name in products:
        if product_name:
            db.add(InteractionProduct(interaction_id=interaction.id, product_name=product_name))

    if follow_up_date:
        followup = FollowUp(
            interaction_id=interaction.id,
            doctor_id=doctor.id,
            user_id=user_id,
            scheduled_date=follow_up_date,
            status=FollowUpStatus.PENDING,
            notes=extracted.get("follow_up_notes"),
            priority="medium",
        )
        db.add(followup)

    db.commit()
    db.refresh(interaction)

    return {
        "success": True,
        "interaction_id": interaction.id,
        "doctor_id": doctor.id,
        "doctor_name": doctor.name,
        "extracted_data": extracted,
        "message": f"Successfully logged interaction with {doctor.name}",
    }


def edit_interaction_tool(
    db: Session, user_id: int, message: str, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Tool 2: Edit an existing interaction."""
    interaction_id = (context or {}).get("interaction_id")
    if not interaction_id:
        latest = (
            db.query(Interaction)
            .filter(Interaction.user_id == user_id)
            .order_by(Interaction.created_at.desc())
            .first()
        )
        interaction_id = latest.id if latest else None

    if not interaction_id:
        return {"success": False, "message": "No interaction found to edit"}

    interaction = (
        db.query(Interaction)
        .options(joinedload(Interaction.products))
        .filter(Interaction.id == interaction_id, Interaction.user_id == user_id)
        .first()
    )
    if not interaction:
        return {"success": False, "message": f"Interaction {interaction_id} not found"}

    today = date.today().isoformat()
    prompt = ENTITY_EXTRACTION_PROMPT.format(message=message, today=today)
    extracted = llm_service.invoke_json(prompt)

    if extracted.get("discussion"):
        interaction.discussion = extracted["discussion"]
    if extracted.get("summary"):
        interaction.summary = extracted["summary"]
    if extracted.get("samples_given"):
        interaction.samples_given = extracted["samples_given"]
    if extracted.get("sentiment"):
        try:
            interaction.sentiment = Sentiment(extracted["sentiment"].lower())
        except ValueError:
            pass
    if extracted.get("outcome"):
        try:
            interaction.outcome = Outcome(extracted["outcome"].lower())
        except ValueError:
            pass
    follow_up = _parse_date(extracted.get("follow_up_date"))
    if follow_up:
        interaction.follow_up_date = follow_up

    action_items = extracted.get("action_items", [])
    if action_items:
        interaction.action_items = "; ".join(action_items) if isinstance(action_items, list) else str(action_items)

    products = extracted.get("products", [])
    if products:
        db.query(InteractionProduct).filter(InteractionProduct.interaction_id == interaction.id).delete()
        for product_name in products:
            if product_name:
                db.add(InteractionProduct(interaction_id=interaction.id, product_name=product_name))

    db.commit()
    db.refresh(interaction)

    return {
        "success": True,
        "interaction_id": interaction.id,
        "extracted_data": extracted,
        "message": f"Successfully updated interaction #{interaction.id}",
    }


def search_doctor_tool(
    db: Session, user_id: int, message: str, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Tool 3: Search doctors by name, specialization, or hospital."""
    search_term = message.strip()
    query = db.query(Doctor).filter(Doctor.created_by == user_id)

    if search_term:
        query = query.filter(
            (Doctor.name.ilike(f"%{search_term}%"))
            | (Doctor.hospital.ilike(f"%{search_term}%"))
            | (Doctor.specialization.ilike(f"%{search_term}%"))
        )

    doctors = query.limit(10).all()
    results = []
    for doc in doctors:
        recent = (
            db.query(Interaction)
            .filter(Interaction.doctor_id == doc.id)
            .order_by(Interaction.visit_date.desc())
            .limit(3)
            .all()
        )
        results.append({
            "id": doc.id,
            "name": doc.name,
            "hospital": doc.hospital,
            "specialization": doc.specialization,
            "email": doc.email,
            "phone": doc.phone,
            "recent_interactions": [
                {"id": i.id, "visit_date": i.visit_date.isoformat(), "summary": i.summary}
                for i in recent
            ],
        })

    return {
        "success": True,
        "count": len(results),
        "doctors": results,
        "message": f"Found {len(results)} doctor(s) matching '{search_term}'",
    }


def interaction_history_tool(
    db: Session, user_id: int, message: str, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Tool 4: Return interaction history timeline."""
    doctor_name = (context or {}).get("doctor_name")
    limit = (context or {}).get("limit", 20)

    query = (
        db.query(Interaction)
        .options(joinedload(Interaction.products), joinedload(Interaction.doctor))
        .filter(Interaction.user_id == user_id)
    )

    if doctor_name:
        query = query.join(Doctor).filter(Doctor.name.ilike(f"%{doctor_name}%"))

    interactions = query.order_by(Interaction.visit_date.desc()).limit(limit).all()

    timeline = []
    for interaction in interactions:
        timeline.append({
            "id": interaction.id,
            "doctor_name": interaction.doctor.name if interaction.doctor else "Unknown",
            "hospital": interaction.hospital,
            "visit_date": interaction.visit_date.isoformat(),
            "visit_type": interaction.visit_type.value,
            "summary": interaction.summary,
            "sentiment": interaction.sentiment.value,
            "outcome": interaction.outcome.value,
            "products": [p.product_name for p in interaction.products],
            "follow_up_date": interaction.follow_up_date.isoformat() if interaction.follow_up_date else None,
            "action_items": interaction.action_items,
        })

    return {
        "success": True,
        "count": len(timeline),
        "timeline": timeline,
        "message": f"Retrieved {len(timeline)} interaction(s) from history",
    }


def follow_up_recommendation_tool(
    db: Session, user_id: int, message: str, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Tool 5: AI follow-up recommendation based on visit history."""
    doctor_name = (context or {}).get("doctor_name") or message
    doctor = (
        db.query(Doctor)
        .filter(Doctor.name.ilike(f"%{doctor_name}%"), Doctor.created_by == user_id)
        .first()
    )

    if not doctor:
        return {"success": False, "message": f"Doctor '{doctor_name}' not found"}

    interactions = (
        db.query(Interaction)
        .options(joinedload(Interaction.products))
        .filter(Interaction.doctor_id == doctor.id)
        .order_by(Interaction.visit_date.desc())
        .limit(10)
        .all()
    )

    history_text = ""
    for i in interactions:
        products = ", ".join(p.product_name for p in i.products)
        history_text += (
            f"- {i.visit_date}: {i.visit_type.value}, Products: {products}, "
            f"Sentiment: {i.sentiment.value}, Summary: {i.summary or 'N/A'}\n"
        )

    prompt = FOLLOW_UP_RECOMMENDATION_PROMPT.format(
        doctor_name=doctor.name,
        specialization=doctor.specialization,
        interaction_history=history_text or "No previous interactions",
    )
    recommendation = llm_service.invoke_json(prompt)

    suggested_date = _parse_date(recommendation.get("suggested_date"))
    if not suggested_date:
        suggested_date = date.today() + timedelta(days=14)

    followup = FollowUp(
        doctor_id=doctor.id,
        user_id=user_id,
        scheduled_date=suggested_date,
        status=FollowUpStatus.PENDING,
        ai_recommendation=json.dumps(recommendation),
        notes=recommendation.get("recommendation"),
        priority=recommendation.get("priority", "medium"),
    )
    db.add(followup)
    db.commit()

    return {
        "success": True,
        "doctor_name": doctor.name,
        "recommendation": recommendation,
        "follow_up_id": followup.id,
        "message": recommendation.get("recommendation", "Follow-up recommendation generated"),
    }


def meeting_summary_tool(
    db: Session, user_id: int, message: str, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Bonus Tool: Generate meeting summary."""
    interaction_id = (context or {}).get("interaction_id")
    interaction = None

    if interaction_id:
        interaction = db.query(Interaction).filter(
            Interaction.id == interaction_id, Interaction.user_id == user_id
        ).first()
    else:
        interaction = (
            db.query(Interaction)
            .options(joinedload(Interaction.products), joinedload(Interaction.doctor))
            .filter(Interaction.user_id == user_id)
            .order_by(Interaction.created_at.desc())
            .first()
        )

    if not interaction:
        details = message
    else:
        products = ", ".join(p.product_name for p in interaction.products)
        details = (
            f"Doctor: {interaction.doctor.name if interaction.doctor else 'Unknown'}\n"
            f"Date: {interaction.visit_date}\n"
            f"Type: {interaction.visit_type.value}\n"
            f"Products: {products}\n"
            f"Discussion: {interaction.discussion or message}\n"
            f"Outcome: {interaction.outcome.value}\n"
            f"Sentiment: {interaction.sentiment.value}"
        )

    prompt = MEETING_SUMMARY_PROMPT.format(interaction_details=details)
    summary = llm_service.invoke_json(prompt)

    if interaction and summary.get("detailed_summary"):
        interaction.summary = summary["detailed_summary"]
        db.commit()

    return {
        "success": True,
        "summary": summary,
        "interaction_id": interaction.id if interaction else None,
        "message": summary.get("executive_summary", "Meeting summary generated"),
    }


def sales_opportunity_tool(
    db: Session, user_id: int, message: str, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Bonus Tool: Detect sales opportunities."""
    doctor_name = (context or {}).get("doctor_name") or message
    doctor = (
        db.query(Doctor)
        .filter(Doctor.name.ilike(f"%{doctor_name}%"), Doctor.created_by == user_id)
        .first()
    )

    if not doctor:
        return {"success": False, "message": f"Doctor '{doctor_name}' not found"}

    interactions = (
        db.query(Interaction)
        .options(joinedload(Interaction.products))
        .filter(Interaction.doctor_id == doctor.id)
        .order_by(Interaction.visit_date.desc())
        .limit(10)
        .all()
    )

    history_text = ""
    for i in interactions:
        products = ", ".join(p.product_name for p in i.products)
        history_text += f"- {i.visit_date}: {products}, Sentiment: {i.sentiment.value}\n"

    latest = interactions[0] if interactions else None
    latest_text = ""
    if latest:
        latest_text = f"Date: {latest.visit_date}, Discussion: {latest.discussion}, Sentiment: {latest.sentiment.value}"

    prompt = SALES_OPPORTUNITY_PROMPT.format(
        doctor_name=doctor.name,
        specialization=doctor.specialization,
        interaction_history=history_text or "No history",
        latest_interaction=latest_text or message,
    )
    analysis = llm_service.invoke_json(prompt)

    return {
        "success": True,
        "doctor_name": doctor.name,
        "analysis": analysis,
        "message": f"Sales opportunity score: {analysis.get('opportunity_score', 'N/A')}",
    }


def doctor_profile_tool(
    db: Session, user_id: int, message: str, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Bonus Tool: Analyze doctor profile."""
    doctor_name = (context or {}).get("doctor_name") or message
    doctor = (
        db.query(Doctor)
        .filter(Doctor.name.ilike(f"%{doctor_name}%"), Doctor.created_by == user_id)
        .first()
    )

    if not doctor:
        return {"success": False, "message": f"Doctor '{doctor_name}' not found"}

    interactions = (
        db.query(Interaction)
        .options(joinedload(Interaction.products))
        .filter(Interaction.doctor_id == doctor.id)
        .order_by(Interaction.visit_date.desc())
        .all()
    )

    profile = {
        "name": doctor.name,
        "hospital": doctor.hospital,
        "specialization": doctor.specialization,
        "total_interactions": len(interactions),
    }

    history_text = ""
    for i in interactions:
        products = ", ".join(p.product_name for p in i.products)
        history_text += (
            f"- {i.visit_date}: {i.visit_type.value}, Products: {products}, "
            f"Sentiment: {i.sentiment.value}, Outcome: {i.outcome.value}\n"
        )

    prompt = DOCTOR_PROFILE_PROMPT.format(
        doctor_profile=json.dumps(profile),
        interaction_history=history_text or "No interactions yet",
    )
    analysis = llm_service.invoke_json(prompt)

    return {
        "success": True,
        "doctor": profile,
        "analysis": analysis,
        "message": f"Profile analysis for {doctor.name} completed",
    }


TOOL_REGISTRY = {
    "log_interaction": log_interaction_tool,
    "edit_interaction": edit_interaction_tool,
    "search_doctor": search_doctor_tool,
    "interaction_history": interaction_history_tool,
    "follow_up_recommendation": follow_up_recommendation_tool,
    "meeting_summary": meeting_summary_tool,
    "sales_opportunity": sales_opportunity_tool,
    "doctor_profile": doctor_profile_tool,
}

INTENT_TO_TOOL = {
    "log_interaction": "log_interaction",
    "edit_interaction": "edit_interaction",
    "search_doctor": "search_doctor",
    "interaction_history": "interaction_history",
    "follow_up_recommendation": "follow_up_recommendation",
    "meeting_summary": "meeting_summary",
    "sales_opportunity": "sales_opportunity",
    "doctor_profile": "doctor_profile",
}
