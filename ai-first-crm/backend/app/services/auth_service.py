"""Authentication service."""

from sqlalchemy.orm import Session

from app.auth.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User, UserRole
from app.schemas.auth import UserLogin, UserRegister
from app.utils.audit import log_audit
from app.utils.exceptions import BadRequestError, UnauthorizedError


class AuthService:
    """Handle user authentication operations."""

    @staticmethod
    def register(db: Session, data: UserRegister) -> User:
        """Register a new user."""
        existing = db.query(User).filter(User.email == data.email).first()
        if existing:
            raise BadRequestError("Email already registered")

        try:
            role = UserRole(data.role)
        except ValueError:
            role = UserRole.REP

        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        log_audit(db, "register", "user", user_id=user.id, entity_id=user.id)
        return user

    @staticmethod
    def login(db: Session, data: UserLogin) -> dict:
        """Authenticate user and return tokens."""
        user = db.query(User).filter(User.email == data.email).first()
        if not user or not verify_password(data.password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")

        if not user.is_active:
            raise UnauthorizedError("Account is deactivated")

        access_token = create_access_token({"sub": str(user.id), "email": user.email, "role": user.role.value})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        user.refresh_token = refresh_token
        db.commit()

        log_audit(db, "login", "user", user_id=user.id, entity_id=user.id)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    @staticmethod
    def refresh(db: Session, refresh_token: str) -> dict:
        """Refresh access token using refresh token."""
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedError("Invalid refresh token")

        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == int(user_id), User.is_active.is_(True)).first()
        if not user or user.refresh_token != refresh_token:
            raise UnauthorizedError("Invalid refresh token")

        access_token = create_access_token({"sub": str(user.id), "email": user.email, "role": user.role.value})
        new_refresh = create_refresh_token({"sub": str(user.id)})
        user.refresh_token = new_refresh
        db.commit()

        return {
            "access_token": access_token,
            "refresh_token": new_refresh,
            "token_type": "bearer",
        }
