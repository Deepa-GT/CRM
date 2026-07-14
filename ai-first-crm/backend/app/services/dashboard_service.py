"""Dashboard and analytics service."""

from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.doctor import Doctor
from app.models.followup import FollowUp, FollowUpStatus
from app.models.interaction import Interaction, InteractionProduct, Sentiment


class DashboardService:
    """Provide dashboard and analytics data."""

    @staticmethod
    def get_dashboard(db: Session, user_id: int) -> dict:
        """Get dashboard overview data."""
        today = date.today()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        total_interactions = db.query(func.count(Interaction.id)).filter(Interaction.user_id == user_id).scalar() or 0
        total_doctors = db.query(func.count(Doctor.id)).filter(Doctor.created_by == user_id).scalar() or 0
        todays_visits_count = (
            db.query(func.count(Interaction.id))
            .filter(Interaction.user_id == user_id, Interaction.visit_date == today)
            .scalar()
            or 0
        )
        pending_followups = (
            db.query(func.count(FollowUp.id))
            .filter(FollowUp.user_id == user_id, FollowUp.status == FollowUpStatus.PENDING)
            .scalar()
            or 0
        )

        week_interactions = (
            db.query(func.count(Interaction.id))
            .filter(Interaction.user_id == user_id, Interaction.visit_date >= week_ago)
            .scalar()
            or 0
        )
        prev_week = (
            db.query(func.count(Interaction.id))
            .filter(
                Interaction.user_id == user_id,
                Interaction.visit_date >= week_ago - timedelta(days=7),
                Interaction.visit_date < week_ago,
            )
            .scalar()
            or 0
        )
        change = ((week_interactions - prev_week) / prev_week * 100) if prev_week else 0

        recent = (
            db.query(Interaction)
            .options(joinedload(Interaction.doctor), joinedload(Interaction.products))
            .filter(Interaction.user_id == user_id)
            .order_by(Interaction.created_at.desc())
            .limit(5)
            .all()
        )

        todays_visits = (
            db.query(Interaction)
            .options(joinedload(Interaction.doctor))
            .filter(Interaction.user_id == user_id, Interaction.visit_date == today)
            .all()
        )

        upcoming = (
            db.query(FollowUp)
            .options(joinedload(FollowUp.doctor))
            .filter(
                FollowUp.user_id == user_id,
                FollowUp.status == FollowUpStatus.PENDING,
                FollowUp.scheduled_date >= today,
            )
            .order_by(FollowUp.scheduled_date.asc())
            .limit(5)
            .all()
        )

        positive_count = (
            db.query(func.count(Interaction.id))
            .filter(Interaction.user_id == user_id, Interaction.sentiment == Sentiment.POSITIVE)
            .scalar()
            or 0
        )

        ai_suggestions = []
        if pending_followups > 0:
            ai_suggestions.append(f"You have {pending_followups} pending follow-ups. Consider scheduling them this week.")
        if positive_count > total_interactions * 0.6 and total_interactions > 0:
            ai_suggestions.append("Strong positive sentiment trend. Good time to expand product discussions.")
        if todays_visits_count == 0:
            ai_suggestions.append("No visits logged today. Plan your HCP outreach for the afternoon.")
        if not ai_suggestions:
            ai_suggestions.append("Keep logging interactions to unlock personalized AI suggestions.")

        monthly_data = []
        for i in range(5, -1, -1):
            month_start = (today.replace(day=1) - timedelta(days=i * 30)).replace(day=1)
            month_end = (month_start + timedelta(days=32)).replace(day=1)
            count = (
                db.query(func.count(Interaction.id))
                .filter(
                    Interaction.user_id == user_id,
                    Interaction.visit_date >= month_start,
                    Interaction.visit_date < month_end,
                )
                .scalar()
                or 0
            )
            monthly_data.append({"month": month_start.strftime("%b"), "count": count})

        sentiment_data = {}
        for s in Sentiment:
            count = (
                db.query(func.count(Interaction.id))
                .filter(Interaction.user_id == user_id, Interaction.sentiment == s)
                .scalar()
                or 0
            )
            sentiment_data[s.value] = count

        return {
            "stats": [
                {"label": "Total Interactions", "value": total_interactions, "change": round(change, 1), "trend": "up" if change >= 0 else "down"},
                {"label": "Total Doctors", "value": total_doctors},
                {"label": "Today's Visits", "value": todays_visits_count},
                {"label": "Pending Follow-ups", "value": pending_followups},
            ],
            "recent_interactions": [
                {
                    "id": i.id,
                    "doctor_name": i.doctor.name if i.doctor else "Unknown",
                    "visit_date": i.visit_date.isoformat(),
                    "summary": i.summary,
                    "sentiment": i.sentiment.value,
                }
                for i in recent
            ],
            "todays_visits": [
                {
                    "id": i.id,
                    "doctor_name": i.doctor.name if i.doctor else "Unknown",
                    "hospital": i.hospital,
                    "visit_type": i.visit_type.value,
                }
                for i in todays_visits
            ],
            "upcoming_followups": [
                {
                    "id": f.id,
                    "doctor_name": f.doctor.name if f.doctor else "Unknown",
                    "scheduled_date": f.scheduled_date.isoformat(),
                    "priority": f.priority,
                    "notes": f.notes,
                }
                for f in upcoming
            ],
            "ai_suggestions": ai_suggestions,
            "chart_data": {
                "monthly_interactions": monthly_data,
                "sentiment_breakdown": sentiment_data,
            },
        }

    @staticmethod
    def get_analytics(db: Session, user_id: int) -> dict:
        """Get detailed analytics data."""
        total_interactions = db.query(func.count(Interaction.id)).filter(Interaction.user_id == user_id).scalar() or 0
        total_doctors = db.query(func.count(Doctor.id)).filter(Doctor.created_by == user_id).scalar() or 0

        sentiment_breakdown = {}
        for s in Sentiment:
            sentiment_breakdown[s.value] = (
                db.query(func.count(Interaction.id))
                .filter(Interaction.user_id == user_id, Interaction.sentiment == s)
                .scalar()
                or 0
            )

        from app.models.interaction import VisitType
        visit_type_breakdown = {}
        for vt in VisitType:
            visit_type_breakdown[vt.value] = (
                db.query(func.count(Interaction.id))
                .filter(Interaction.user_id == user_id, Interaction.visit_type == vt)
                .scalar()
                or 0
            )

        today = date.today()
        monthly = []
        for i in range(5, -1, -1):
            month_start = (today.replace(day=1) - timedelta(days=i * 30)).replace(day=1)
            month_end = (month_start + timedelta(days=32)).replace(day=1)
            count = (
                db.query(func.count(Interaction.id))
                .filter(
                    Interaction.user_id == user_id,
                    Interaction.visit_date >= month_start,
                    Interaction.visit_date < month_end,
                )
                .scalar()
                or 0
            )
            monthly.append({"month": month_start.strftime("%Y-%m"), "count": count})

        top_products = (
            db.query(InteractionProduct.product_name, func.count(InteractionProduct.id).label("count"))
            .join(Interaction)
            .filter(Interaction.user_id == user_id)
            .group_by(InteractionProduct.product_name)
            .order_by(func.count(InteractionProduct.id).desc())
            .limit(10)
            .all()
        )

        top_doctors = (
            db.query(Doctor.name, func.count(Interaction.id).label("count"))
            .join(Interaction)
            .filter(Doctor.created_by == user_id)
            .group_by(Doctor.name)
            .order_by(func.count(Interaction.id).desc())
            .limit(10)
            .all()
        )

        return {
            "total_interactions": total_interactions,
            "total_doctors": total_doctors,
            "sentiment_breakdown": sentiment_breakdown,
            "visit_type_breakdown": visit_type_breakdown,
            "monthly_interactions": monthly,
            "top_products": [{"product": p[0], "count": p[1]} for p in top_products],
            "top_doctors": [{"doctor": d[0], "count": d[1]} for d in top_doctors],
        }

    @staticmethod
    def get_followups(db: Session, user_id: int, status: str | None = None) -> list[dict]:
        """Get follow-up list."""
        query = (
            db.query(FollowUp)
            .options(joinedload(FollowUp.doctor))
            .filter(FollowUp.user_id == user_id)
        )
        if status:
            query = query.filter(FollowUp.status == FollowUpStatus(status))

        followups = query.order_by(FollowUp.scheduled_date.asc()).all()
        return [
            {
                "id": f.id,
                "interaction_id": f.interaction_id,
                "doctor_id": f.doctor_id,
                "doctor_name": f.doctor.name if f.doctor else "",
                "user_id": f.user_id,
                "scheduled_date": f.scheduled_date,
                "status": f.status.value,
                "notes": f.notes,
                "ai_recommendation": f.ai_recommendation,
                "priority": f.priority,
                "created_at": f.created_at,
            }
            for f in followups
        ]
