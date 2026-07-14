"""LangGraph workflow graph definition."""

import logging
from functools import partial
from typing import Any

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.langgraph.nodes import (
    choose_tool_node,
    execute_tool_node,
    llm_response_node,
    understand_intent_node,
)
from app.langgraph.state import AgentState

logger = logging.getLogger(__name__)


def build_graph(db: Session) -> Any:
    """
    Build the LangGraph workflow:
    START -> Understand Intent -> Choose Tool -> Execute Tool -> LLM Response -> END
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("understand_intent", partial(understand_intent_node, db=db))
    workflow.add_node("choose_tool", choose_tool_node)
    workflow.add_node("execute_tool", partial(execute_tool_node, db=db))
    workflow.add_node("llm_response", llm_response_node)

    workflow.add_edge(START, "understand_intent")
    workflow.add_edge("understand_intent", "choose_tool")
    workflow.add_edge("choose_tool", "execute_tool")
    workflow.add_edge("execute_tool", "llm_response")
    workflow.add_edge("llm_response", END)

    return workflow.compile()


def run_graph(
    db: Session,
    user_id: int,
    message: str,
    session_id: str,
    context: dict | None = None,
) -> dict[str, Any]:
    """Execute the LangGraph workflow and return results."""
    graph = build_graph(db)

    initial_state: AgentState = {
        "messages": [],
        "user_id": user_id,
        "session_id": session_id,
        "user_message": message,
        "intent": "",
        "confidence": 0.0,
        "selected_tool": None,
        "tool_input": context or {},
        "tool_result": {},
        "extracted_data": {},
        "response": "",
        "error": None,
    }

    result = graph.invoke(initial_state)

    return {
        "session_id": session_id,
        "intent": result.get("intent", ""),
        "tool_used": result.get("selected_tool"),
        "response": result.get("response", ""),
        "extracted_data": result.get("extracted_data", {}),
        "tool_result": result.get("tool_result", {}),
        "error": result.get("error"),
    }
