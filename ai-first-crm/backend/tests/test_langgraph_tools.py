"""LangGraph tool tests."""

from unittest.mock import MagicMock, patch

from app.langgraph.tools import INTENT_TO_TOOL, TOOL_REGISTRY


def test_tool_registry_has_required_tools():
    required = [
        "log_interaction",
        "edit_interaction",
        "search_doctor",
        "interaction_history",
        "follow_up_recommendation",
    ]
    for tool in required:
        assert tool in TOOL_REGISTRY
        assert callable(TOOL_REGISTRY[tool])


def test_intent_to_tool_mapping():
    assert INTENT_TO_TOOL["log_interaction"] == "log_interaction"
    assert INTENT_TO_TOOL["search_doctor"] == "search_doctor"
    assert len(INTENT_TO_TOOL) >= 5


@patch("app.langgraph.tools.llm_service")
def test_log_interaction_tool_mock(mock_llm):
    mock_llm.invoke_json.return_value = {
        "doctor_name": "Dr. Test",
        "hospital": "Test Hospital",
        "specialization": "General",
        "visit_date": "2026-07-12",
        "products": ["TestProduct"],
        "summary": "Test visit",
        "sentiment": "positive",
        "outcome": "successful",
        "action_items": ["Follow up"],
    }

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    db.flush = MagicMock()
    db.commit = MagicMock()
    db.refresh = MagicMock()

    mock_interaction = MagicMock()
    mock_interaction.id = 1
    db.add = MagicMock()

    from app.langgraph.tools import log_interaction_tool

    with patch("app.langgraph.tools.Interaction") as MockInteraction:
        instance = MagicMock()
        instance.id = 1
        MockInteraction.return_value = instance
        result = log_interaction_tool(db, 1, "Visited Dr Test today")
        assert result["success"] is True
