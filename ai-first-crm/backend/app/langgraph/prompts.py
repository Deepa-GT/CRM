"""Prompt templates for LLM operations."""

ENTITY_EXTRACTION_PROMPT = """You are an expert CRM data extraction assistant for pharmaceutical field representatives.
Extract structured information from the user's natural language description of an HCP visit.

Return ONLY valid JSON with this exact structure:
{{
  "doctor_name": "string or null",
  "hospital": "string or null",
  "specialization": "string or null",
  "visit_date": "YYYY-MM-DD or null",
  "visit_type": "detail|sample_drop|follow_up|meeting|conference|other or null",
  "products": ["product names"],
  "samples_given": "string or null",
  "discussion": "string or null",
  "summary": "concise visit summary",
  "sentiment": "positive|neutral|negative|mixed",
  "outcome": "successful|partial|unsuccessful|pending",
  "action_items": ["list of action items"],
  "follow_up_date": "YYYY-MM-DD or null",
  "follow_up_notes": "string or null"
}}

User message:
{message}

Today's date: {today}
"""

CRM_SUMMARIZATION_PROMPT = """You are a pharmaceutical CRM summarization expert.
Create a professional, concise summary of the following HCP interaction.

Doctor: {doctor_name}
Products: {products}
Discussion: {discussion}

Return ONLY valid JSON:
{{
  "summary": "2-3 sentence professional summary",
  "key_points": ["list of key discussion points"],
  "sentiment": "positive|neutral|negative|mixed"
}}
"""

SENTIMENT_ANALYSIS_PROMPT = """Analyze the sentiment of this HCP interaction.

Text: {text}

Return ONLY valid JSON:
{{
  "sentiment": "positive|neutral|negative|mixed",
  "confidence": 0.0-1.0,
  "reasoning": "brief explanation"
}}
"""

ACTION_ITEM_EXTRACTION_PROMPT = """Extract action items from this HCP interaction description.

Text: {text}

Return ONLY valid JSON:
{{
  "action_items": ["specific actionable items"],
  "priority": "high|medium|low",
  "follow_up_required": true/false,
  "follow_up_days": number or null
}}
"""

FOLLOW_UP_RECOMMENDATION_PROMPT = """You are a pharmaceutical sales strategy advisor.
Based on the doctor's interaction history, recommend the next follow-up action.

Doctor: {doctor_name}
Specialization: {specialization}
Recent Interactions:
{interaction_history}

Return ONLY valid JSON:
{{
  "recommendation": "specific recommended action",
  "reasoning": "detailed reasoning",
  "priority": "high|medium|low",
  "suggested_date": "YYYY-MM-DD or null",
  "talking_points": ["suggested discussion topics"]
}}
"""

SALES_OPPORTUNITY_PROMPT = """Analyze this HCP interaction for sales opportunities.

Doctor: {doctor_name}
Specialization: {specialization}
Interaction History:
{interaction_history}
Latest Interaction: {latest_interaction}

Return ONLY valid JSON:
{{
  "opportunity_score": 0-100,
  "opportunity_level": "high|medium|low",
  "products_of_interest": ["products"],
  "reasoning": "detailed analysis",
  "recommended_actions": ["specific actions"]
}}
"""

INTENT_DETECTION_PROMPT = """Classify the user's intent from their message in a pharmaceutical CRM context.

Available intents:
- log_interaction: User wants to log a new HCP visit/interaction
- edit_interaction: User wants to modify an existing interaction
- search_doctor: User wants to find/search for a doctor
- interaction_history: User wants to see past interactions
- follow_up_recommendation: User wants follow-up advice
- meeting_summary: User wants a meeting summary generated
- sales_opportunity: User wants sales opportunity analysis
- doctor_profile: User wants doctor profile analysis
- general_chat: General question or conversation

User message: {message}

Return ONLY valid JSON:
{{
  "intent": "one of the intents above",
  "confidence": 0.0-1.0,
  "entities": {{"key": "value"}},
  "reasoning": "brief explanation"
}}
"""

MEETING_SUMMARY_PROMPT = """Generate a professional meeting summary for this HCP interaction.

Interaction Details:
{interaction_details}

Return ONLY valid JSON:
{{
  "executive_summary": "1-2 sentence overview",
  "detailed_summary": "full paragraph summary",
  "key_outcomes": ["outcomes"],
  "next_steps": ["next steps"],
  "sentiment": "positive|neutral|negative|mixed"
}}
"""

DOCTOR_PROFILE_PROMPT = """Analyze this doctor's profile and interaction patterns.

Doctor Profile:
{doctor_profile}

Interaction History:
{interaction_history}

Return ONLY valid JSON:
{{
  "engagement_level": "high|medium|low",
  "preferred_products": ["products"],
  "communication_style": "description",
  "relationship_strength": 0-100,
  "insights": ["key insights"],
  "recommendations": ["recommendations"]
}}
"""

LLM_RESPONSE_PROMPT = """You are a helpful AI assistant for pharmaceutical field representatives using an HCP CRM system.
Format a friendly, professional response based on the tool execution result.

User message: {message}
Intent: {intent}
Tool used: {tool}
Tool result: {result}

Provide a clear, helpful response summarizing what was done or found.
Keep the response concise and actionable.
"""
