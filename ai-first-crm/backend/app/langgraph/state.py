"""LangGraph agent state definition."""

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State passed through the LangGraph workflow."""

    messages: Annotated[list, add_messages]
    user_id: int
    session_id: str
    user_message: str
    intent: str
    confidence: float
    selected_tool: str | None
    tool_input: dict[str, Any]
    tool_result: dict[str, Any]
    extracted_data: dict[str, Any]
    response: str
    error: str | None
