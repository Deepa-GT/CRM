"""LangGraph workflow node implementations."""

import json
import logging
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage
from sqlalchemy.orm import Session

from app.langgraph.prompts import INTENT_DETECTION_PROMPT, LLM_RESPONSE_PROMPT
from app.langgraph.state import AgentState
from app.langgraph.tools import INTENT_TO_TOOL, TOOL_REGISTRY
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)


def understand_intent_node(state: AgentState, db: Session) -> dict[str, Any]:
    """Node: Understand user intent from message."""
    message = state["user_message"]
    prompt = INTENT_DETECTION_PROMPT.format(message=message)
    result = llm_service.invoke_json(prompt)

    intent = result.get("intent", "general_chat")
    confidence = float(result.get("confidence", 0.5))

    logger.info("Detected intent: %s (confidence: %.2f)", intent, confidence)

    return {
        "intent": intent,
        "confidence": confidence,
        "tool_input": result.get("entities", {}),
        "messages": [HumanMessage(content=message)],
    }


def choose_tool_node(state: AgentState) -> dict[str, Any]:
    """Node: Choose the appropriate tool based on intent."""
    intent = state["intent"]
    selected_tool = INTENT_TO_TOOL.get(intent)

    if intent == "general_chat":
        selected_tool = None

    logger.info("Selected tool: %s for intent: %s", selected_tool, intent)

    return {"selected_tool": selected_tool}


def execute_tool_node(state: AgentState, db: Session) -> dict[str, Any]:
    """Node: Execute the selected tool."""
    tool_name = state.get("selected_tool")
    if not tool_name:
        return {
            "tool_result": {"success": True, "message": "General conversation"},
            "extracted_data": {},
        }

    tool_fn = TOOL_REGISTRY.get(tool_name)
    if not tool_fn:
        return {
            "tool_result": {"success": False, "message": f"Unknown tool: {tool_name}"},
            "error": f"Tool {tool_name} not found",
        }

    try:
        context = state.get("tool_input", {})
        result = tool_fn(db, state["user_id"], state["user_message"], context)
        extracted = result.get("extracted_data", result.get("recommendation", result.get("analysis", {})))
        if isinstance(extracted, dict):
            extracted_data = extracted
        else:
            extracted_data = {"data": extracted}

        return {"tool_result": result, "extracted_data": extracted_data}
    except Exception as exc:
        logger.exception("Tool execution failed: %s", tool_name)
        return {
            "tool_result": {"success": False, "message": str(exc)},
            "error": str(exc),
        }


def llm_response_node(state: AgentState) -> dict[str, Any]:
    """Node: Generate final LLM response based on tool result."""
    tool_result = state.get("tool_result", {})
    intent = state.get("intent", "general_chat")
    tool = state.get("selected_tool", "none")

    if intent == "general_chat" and not state.get("selected_tool"):
        response = llm_service.invoke(
            f"You are a helpful CRM assistant for pharmaceutical reps. "
            f"Respond to: {state['user_message']}"
        )
    else:
        prompt = LLM_RESPONSE_PROMPT.format(
            message=state["user_message"],
            intent=intent,
            tool=tool,
            result=json.dumps(tool_result, default=str),
        )
        response = llm_service.invoke(prompt)

    if not response and tool_result.get("message"):
        response = tool_result["message"]

    return {
        "response": response,
        "messages": [AIMessage(content=response)],
    }
