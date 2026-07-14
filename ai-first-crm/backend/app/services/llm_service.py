"""Reusable Groq LLM service."""

import json
import logging
import re
from typing import Any

from groq import Groq

from app.config.settings import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Groq LLM wrapper with JSON parsing and fallback model support."""

    def __init__(self) -> None:
        self.client = Groq(api_key=settings.groq_api_key) if settings.groq_api_key else None
        self.model = settings.groq_model
        self.fallback_model = settings.groq_fallback_model

    def _extract_json(self, text: str) -> dict[str, Any]:
        """Extract JSON from LLM response text."""
        text = text.strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        brace_match = re.search(r"\{[\s\S]*\}", text)
        if brace_match:
            try:
                return json.loads(brace_match.group(0))
            except json.JSONDecodeError:
                pass

        return {"raw_response": text}

    def invoke(self, prompt: str, model: str | None = None) -> str:
        """Invoke Groq LLM with a prompt."""
        if not self.client:
            logger.warning("Groq API key not configured, using mock response")
            return self._mock_response(prompt)

        use_model = model or self.model
        try:
            response = self.client.chat.completions.create(
                model=use_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=2048,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            logger.error("LLM invoke failed with %s: %s", use_model, exc)
            if use_model != self.fallback_model:
                return self.invoke(prompt, model=self.fallback_model)
            raise

    def invoke_json(self, prompt: str, model: str | None = None) -> dict[str, Any]:
        """Invoke LLM and parse JSON response."""
        response_text = self.invoke(prompt, model=model)
        return self._extract_json(response_text)

    def _mock_response(self, prompt: str) -> str:
        """Provide mock JSON when API key is not configured."""
        if "intent" in prompt.lower() or "classify" in prompt.lower():
            return json.dumps({
                "intent": "log_interaction",
                "confidence": 0.85,
                "entities": {},
                "reasoning": "Mock intent detection",
            })
        if "extract" in prompt.lower() or "doctor_name" in prompt.lower():
            return json.dumps({
                "doctor_name": "Dr. Sharma",
                "hospital": "City General Hospital",
                "specialization": "Endocrinology",
                "visit_date": "2026-07-12",
                "visit_type": "detail",
                "products": ["Glucare"],
                "samples_given": "Glucare sample pack",
                "discussion": "Discussed efficacy and dosing",
                "summary": "Productive visit discussing Glucare efficacy",
                "sentiment": "positive",
                "outcome": "successful",
                "action_items": ["Follow up in 2 weeks", "Send clinical data"],
                "follow_up_date": "2026-07-26",
                "follow_up_notes": "Check sample usage feedback",
            })
        return json.dumps({"response": "Mock LLM response - configure GROQ_API_KEY for live AI"})


llm_service = LLMService()
