from typing import TypedDict, List, Optional, Annotated
from operator import add


class EmotionHistory(TypedDict):
    emotion: str
    intensity: int
    turn: int


class SahayaState(TypedDict):
    # ── Core input ──────────────────────────────────────────────
    user_message: str
    session_id: str

    # ── Normalised input (spelling-corrected) ───────────────────
    normalised_message: Optional[str]

    # ── Intent routing ───────────────────────────────────────────
    # chat | greeting | general_knowledge | career | academic | safety | crisis | general
    intent: Optional[str]
    intent_confidence: float

    # ── Conversation history (append-only) ──────────────────────
    history: Annotated[List[dict], add]

    # ── Memory & Context ────────────────────────────────────────
    memory_context: Optional[str]
    user_preferences: Optional[dict]
    recurring_themes: Annotated[List[str], add]
    previous_concerns: Annotated[List[str], add]
    emotional_patterns: Optional[str]

    # ── Emotion tracking ────────────────────────────────────────
    emotion: Optional[str]
    secondary_emotions: Optional[List[str]]
    emotion_intensity: Optional[int]
    emotion_trigger: Optional[str]
    emotion_history: Annotated[List[EmotionHistory], add]

    # ── Situation ───────────────────────────────────────────────
    situation_category: Optional[str]
    situation_severity: Optional[str]

    # ── Clarification ────────────────────────────────────────────
    clarification_needed: bool
    clarification_question: Optional[str]
    clarification_answered: bool

    # ── Wellbeing ────────────────────────────────────────────────
    wellbeing_score: Optional[int]
    warning_signs: Optional[List[str]]
    coping_suggestions: Optional[List[str]]

    # ── Risk ─────────────────────────────────────────────────────
    risk_level: Optional[str]
    risk_factors: Optional[List[str]]
    risk_urgency: Optional[str]

    # ── Specialist guidance ──────────────────────────────────────
    legal_guidance: Optional[dict]
    career_guidance: Optional[dict]
    academic_guidance: Optional[dict]

    # ── Action plan ──────────────────────────────────────────────
    action_plan: Optional[dict]

    # ── Metadata ─────────────────────────────────────────────────
    therapeutic_style: Optional[str]
    pacing_mode: Optional[str]
    turn_count: int

    # ── Final response ───────────────────────────────────────────
    final_response: Optional[str]
