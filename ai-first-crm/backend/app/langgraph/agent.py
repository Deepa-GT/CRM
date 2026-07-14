"""LangGraph agent orchestrator."""

import uuid
import logging

from sqlalchemy.orm import Session

from app.langgraph.graph import run_graph
from app.models.chat_history import ChatHistory

logger = logging.getLogger(__name__)


class LangGraphAgent:
    """High-level agent interface for LangGraph workflow."""

    def __init__(self, db: Session):
        self.db = db

    def run(
        self,
        user_id: int,
        message: str,
        session_id: str | None = None,
        context: dict | None = None,
    ) -> dict:
        """Run the agent workflow and persist chat history."""
        session_id = session_id or str(uuid.uuid4())

        user_chat = ChatHistory(
            user_id=user_id,
            session_id=session_id,
            role="user",
            content=message,
        )
        self.db.add(user_chat)
        self.db.commit()

        result = run_graph(
            db=self.db,
            user_id=user_id,
            message=message,
            session_id=session_id,
            context=context,
        )

        assistant_chat = ChatHistory(
            user_id=user_id,
            session_id=session_id,
            role="assistant",
            content=result.get("response", ""),
            extracted_data=str(result.get("extracted_data", {})),
            tool_used=result.get("tool_used"),
        )
        self.db.add(assistant_chat)
        self.db.commit()

        return result
