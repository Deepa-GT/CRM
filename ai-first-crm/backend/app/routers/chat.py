"""Chat and LangGraph routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.langgraph.agent import LangGraphAgent
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse, LangGraphRunRequest, LangGraphRunResponse

router = APIRouter(tags=["AI Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send a message to the AI assistant via LangGraph."""
    agent = LangGraphAgent(db)
    result = agent.run(
        user_id=current_user.id,
        message=data.message,
        session_id=data.session_id,
    )

    interaction_id = result.get("tool_result", {}).get("interaction_id")

    return ChatResponse(
        session_id=result["session_id"],
        message=result["response"],
        extracted_data=result.get("extracted_data") or None,
        tool_used=result.get("tool_used"),
        interaction_id=interaction_id,
        metadata=result.get("tool_result", {}),
    )


@router.post("/langgraph/run", response_model=LangGraphRunResponse)
def run_langgraph(
    data: LangGraphRunRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Directly run the LangGraph workflow."""
    agent = LangGraphAgent(db)
    result = agent.run(
        user_id=current_user.id,
        message=data.message,
        session_id=data.session_id,
        context=data.context,
    )

    return LangGraphRunResponse(
        session_id=result["session_id"],
        intent=result.get("intent", ""),
        tool_used=result.get("tool_used"),
        response=result.get("response", ""),
        extracted_data=result.get("extracted_data", {}),
        metadata=result.get("tool_result", {}),
    )
