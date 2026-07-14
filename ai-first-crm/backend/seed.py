"""Database seed script."""

import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.auth.security import hash_password
from app.database.session import SessionLocal
from app.models.doctor import Doctor
from app.models.followup import FollowUp, FollowUpStatus
from app.models.interaction import Interaction, InteractionProduct, Outcome, Sentiment, VisitType
from app.models.user import User, UserRole


def seed():
    """Seed the database with sample data."""
    db = SessionLocal()
    try:
        if db.query(User).first():
            print("Database already seeded. Skipping.")
            return

        admin = User(
            email="admin@aifirstcrm.com",
            hashed_password=hash_password("Admin@123"),
            full_name="Admin User",
            role=UserRole.ADMIN,
        )
        rep = User(
            email="rep@aifirstcrm.com",
            hashed_password=hash_password("Rep@12345"),
            full_name="Field Representative",
            role=UserRole.REP,
        )
        db.add_all([admin, rep])
        db.flush()

        doctors_data = [
            ("Dr. Rajesh Sharma", "City General Hospital", "Endocrinology"),
            ("Dr. Priya Patel", "Apollo Medical Center", "Cardiology"),
            ("Dr. Amit Kumar", "Max Healthcare", "Neurology"),
            ("Dr. Sunita Reddy", "Fortis Hospital", "Oncology"),
            ("Dr. Vikram Singh", "AIIMS Delhi", "Orthopedics"),
        ]

        doctors = []
        for name, hospital, spec in doctors_data:
            doc = Doctor(name=name, hospital=hospital, specialization=spec, created_by=rep.id)
            doctors.append(doc)
            db.add(doc)
        db.flush()

        products_list = [
            ["Glucare", "InsuMax"],
            ["CardioShield", "HeartGuard"],
            ["NeuroFlex", "BrainBoost"],
            ["OncoTarget", "CancerCare"],
            ["OrthoFix", "BoneHeal"],
        ]

        today = date.today()
        for i, doctor in enumerate(doctors):
            for j in range(3):
                visit_date = today - timedelta(days=(i * 3 + j * 7))
                interaction = Interaction(
                    user_id=rep.id,
                    doctor_id=doctor.id,
                    hospital=doctor.hospital,
                    specialization=doctor.specialization,
                    visit_date=visit_date,
                    visit_type=VisitType.DETAIL if j == 0 else VisitType.FOLLOW_UP,
                    discussion=f"Discussed product efficacy and patient outcomes with {doctor.name}",
                    summary=f"Productive visit with {doctor.name} discussing {products_list[i][0]}",
                    outcome=Outcome.SUCCESSFUL if j < 2 else Outcome.PARTIAL,
                    sentiment=Sentiment.POSITIVE if j == 0 else Sentiment.NEUTRAL,
                    samples_given=f"{products_list[i][0]} sample pack" if j == 0 else None,
                    action_items="Follow up in 2 weeks; Send clinical data",
                    follow_up_date=visit_date + timedelta(days=14) if j == 0 else None,
                    ai_generated=False,
                )
                db.add(interaction)
                db.flush()

                for product in products_list[i]:
                    db.add(InteractionProduct(
                        interaction_id=interaction.id,
                        product_name=product,
                        quantity=1,
                    ))

                if j == 0:
                    db.add(FollowUp(
                        interaction_id=interaction.id,
                        doctor_id=doctor.id,
                        user_id=rep.id,
                        scheduled_date=visit_date + timedelta(days=14),
                        status=FollowUpStatus.PENDING,
                        notes=f"Follow up on {products_list[i][0]} feedback",
                        priority="high" if i < 2 else "medium",
                    ))

        db.commit()
        print("Database seeded successfully!")
        print("Login credentials:")
        print("  Admin: admin@aifirstcrm.com / Admin@123")
        print("  Rep:   rep@aifirstcrm.com / Rep@12345")
    except Exception as exc:
        db.rollback()
        print(f"Seed failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
